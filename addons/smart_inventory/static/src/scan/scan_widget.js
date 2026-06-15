/** @odoo-module **/

import { Component, onMounted, onWillUnmount, useRef, useState } from "@odoo/owl";
import { _t } from "@web/core/l10n/translation";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";
import { Dialog } from "@web/core/dialog/dialog";
import { BinaryField } from "@web/views/fields/binary/binary_field";
import { CharField } from "@web/views/fields/char/char_field";
import {
    isBarcodeScannerSupported,
    scanBarcode,
} from "@web/webclient/barcode/barcode_scanner";

class DocumentCaptureDialog extends Component {
    setup() {
        this.videoRef = useRef("video");
        this.stream = null;
        this.state = useState({
            capturing: false,
            error: "",
            ready: false,
        });

        onMounted(() => this.startCamera());
        onWillUnmount(() => this.stopCamera());
    }

    async startCamera() {
        const mediaDevices = navigator.mediaDevices;
        if (!mediaDevices || !mediaDevices.getUserMedia) {
            this.state.error = _t("Camera access is not available in this browser.");
            return;
        }

        try {
            this.stream = await mediaDevices.getUserMedia({
                video: { facingMode: { ideal: "environment" } },
                audio: false,
            });
            const video = this.videoRef.el;
            video.srcObject = this.stream;
            if (video.readyState < 2) {
                await new Promise((resolve) => {
                    video.onloadedmetadata = resolve;
                });
            }
            await video.play();
            this.state.ready = true;
        } catch (error) {
            this.state.error = this.formatCameraError(error);
        }
    }

    stopCamera() {
        if (this.stream) {
            for (const track of this.stream.getTracks()) {
                track.stop();
            }
            this.stream = null;
        }
    }

    formatCameraError(error) {
        if (error?.name === "NotAllowedError") {
            return _t("Camera permission was denied.");
        }
        if (error?.name === "NotFoundError") {
            return _t("No camera was found on this device.");
        }
        return error?.message || _t("Could not start the camera.");
    }

    async takePhoto() {
        const video = this.videoRef.el;
        if (!video || !video.videoWidth || !video.videoHeight) {
            this.state.error = _t("Camera preview is not ready yet.");
            return;
        }

        this.state.capturing = true;
        try {
            const canvas = document.createElement("canvas");
            canvas.width = video.videoWidth;
            canvas.height = video.videoHeight;
            canvas.getContext("2d").drawImage(video, 0, 0, canvas.width, canvas.height);
            const dataUrl = canvas.toDataURL("image/jpeg", 0.9);
            await this.props.onCaptured({
                data: dataUrl.split(",")[1],
                name: "scan.jpg",
                type: "image/jpeg",
            });
            this.props.close();
        } catch (error) {
            this.state.error = error?.message || _t("Could not capture the photo.");
            this.state.capturing = false;
        }
    }
}

DocumentCaptureDialog.template = "smart_inventory.DocumentCaptureDialog";
DocumentCaptureDialog.components = { Dialog };
DocumentCaptureDialog.props = {
    close: Function,
    onCaptured: Function,
};

export class ScanUploader extends BinaryField {
    setup() {
        super.setup();
        this.dialog = useService("dialog");
    }

    captureDocument() {
        if (this.props.readonly) {
            return;
        }
        this.dialog.add(DocumentCaptureDialog, {
            onCaptured: async (file) => {
                await this.update(file);
            },
        });
    }
}

ScanUploader.template = "smart_inventory.ScanUploader";
ScanUploader.components = { BinaryField };
ScanUploader.displayName = _t("Scanned Document");
ScanUploader.supportedTypes = ["binary"];
ScanUploader.extractProps = BinaryField.extractProps;

export class BarcodeCameraField extends CharField {
    setup() {
        super.setup();
        this.notification = useService("notification");
    }

    async onScanCamera(ev) {
        ev.preventDefault();
        if (!isBarcodeScannerSupported()) {
            this.notification.add(_t("Camera scanning is not available in this browser."), {
                type: "warning",
            });
            return;
        }

        try {
            const barcode = await scanBarcode("environment");
            if (!barcode) {
                return;
            }
            await this.props.update(barcode);
            if (this.input.el) {
                this.input.el.value = barcode;
                this.input.el.focus();
            }
        } catch (error) {
            const cause = error?.error || error;
            this.notification.add(cause?.message || String(cause), {
                title: _t("Barcode scan failed"),
                type: "danger",
            });
        }
    }
}

BarcodeCameraField.template = "smart_inventory.BarcodeCameraField";
BarcodeCameraField.components = { CharField };
BarcodeCameraField.displayName = _t("Barcode Camera");
BarcodeCameraField.supportedTypes = ["char"];
BarcodeCameraField.extractProps = CharField.extractProps;

registry.category("fields").add("scan_uploader", ScanUploader);
registry.category("fields").add("barcode_camera", BarcodeCameraField);

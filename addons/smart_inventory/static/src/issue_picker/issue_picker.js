/** @odoo-module **/

import { Component, onWillStart, useState } from "@odoo/owl";
import { _t } from "@web/core/l10n/translation";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";
import { standardActionServiceProps } from "@web/webclient/actions/action_service";

export class SmartComponentIssuePicker extends Component {
    static template = "smart_inventory.SmartComponentIssuePicker";
    static props = { ...standardActionServiceProps };

    setup() {
        this.orm = useService("orm");
        this.action = useService("action");
        this.notification = useService("notification");
        this.state = useState({
            loading: true,
            saving: false,
            search: "",
            issue: {},
            components: [],
            lines: [],
        });
        const params = this.props.action.params || {};
        this.issueId = params.issue_id;
        onWillStart(() => this.loadComponents());
    }

    get warehouseId() {
        const warehouse = this.state.issue.warehouse_id;
        return Array.isArray(warehouse) ? warehouse[0] : warehouse || false;
    }

    async loadComponents() {
        this.state.loading = true;
        const issueData = await this.orm.read(
            "smart.component.issue",
            [this.issueId],
            ["name", "state", "warehouse_id", "line_ids"]
        );
        this.state.issue = issueData[0] || {};
        const domain = [["active", "=", true]];
        if (this.warehouseId) {
            domain.push("|", ["warehouse_id", "=", false], ["warehouse_id", "=", this.warehouseId]);
        }
        if (this.state.search) {
            domain.push(
                "|",
                ["name", "ilike", this.state.search],
                ["code", "ilike", this.state.search]
            );
        }
        this.state.components = await this.orm.searchRead(
            "smart.component",
            domain,
            [
                "display_name",
                "code",
                "category_complete_name",
                "use_unit_tracking",
                "qty_available",
                "uom",
            ],
            { limit: 80, order: "category_id, name" }
        );
        this.state.lines = await this.orm.searchRead(
            "smart.component.issue.line",
            [["issue_id", "=", this.issueId]],
            ["component_id", "quantity", "unit_codes_text", "is_checked"],
            { order: "sequence, id" }
        );
        this.state.loading = false;
    }

    onSearchInput(ev) {
        this.state.search = ev.target.value;
    }

    onSearchKeydown(ev) {
        if (ev.key === "Enter") {
            this.loadComponents();
        }
    }

    onDragStart(ev, component) {
        ev.dataTransfer.effectAllowed = "copy";
        ev.dataTransfer.setData("application/x-smart-component-id", String(component.id));
        ev.dataTransfer.setData("text/plain", String(component.id));
    }

    onDragOver(ev) {
        ev.preventDefault();
        ev.dataTransfer.dropEffect = "copy";
    }

    async onDrop(ev) {
        ev.preventDefault();
        const componentId = Number(
            ev.dataTransfer.getData("application/x-smart-component-id") ||
                ev.dataTransfer.getData("text/plain")
        );
        if (componentId) {
            await this.addComponent(componentId);
        }
    }

    async addComponent(componentId) {
        if (!this.issueId) {
            this.notification.add(_t("Save the issue first, then drag components into it."), {
                type: "warning",
            });
            return;
        }
        if (this.state.saving) {
            return;
        }
        this.state.saving = true;
        try {
            await this.orm.call("smart.component.issue", "action_picker_add_component", [
                [this.issueId],
                componentId,
            ]);
            await this.loadComponents();
            this.notification.add(_t("Component added."), { type: "success" });
        } catch (error) {
            this.notification.add(error.data?.message || error.message || String(error), {
                type: "danger",
            });
        } finally {
            this.state.saving = false;
        }
    }

    openIssue() {
        return this.action.doAction({
            type: "ir.actions.act_window",
            res_model: "smart.component.issue",
            res_id: this.issueId,
            views: [[false, "form"]],
            target: "current",
        });
    }
}

registry.category("actions").add("smart_component_issue_picker", SmartComponentIssuePicker);

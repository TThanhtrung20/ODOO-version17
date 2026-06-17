/** @odoo-module **/

import { Component, onWillStart, useState } from "@odoo/owl";
import { _t } from "@web/core/l10n/translation";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";
import { standardActionServiceProps } from "@web/webclient/actions/action_service";

export class SmartComponentBuilder extends Component {
    static template = "smart_inventory.ComponentBuilder";
    static props = { ...standardActionServiceProps };

    setup() {
        this.orm = useService("orm");
        this.notification = useService("notification");
        this.state = useState({
            loading: true,
            saving: false,
            search: "",
            categoryId: "",
            data: {
                target: {},
                categories: [],
                components: [],
                lines: [],
            },
        });
        const action = this.props.action || {};
        const params = action.params || {};
        const context = action.context || {};
        this.productTmplId =
            params.product_tmpl_id ||
            context.smart_product_tmpl_id ||
            (context.active_model === "product.template" ? context.active_id : false);
        this.productId =
            params.product_id ||
            context.smart_product_id ||
            (context.active_model === "product.product" ? context.active_id : false) ||
            false;

        onWillStart(async () => {
            await this.loadData();
        });
    }

    get lineCount() {
        return this.state.data.lines.length;
    }

    get totalQuantity() {
        return this.state.data.lines.reduce((sum, line) => sum + Number(line.quantity || 0), 0);
    }

    async loadData() {
        this.state.loading = true;
        this.state.data = await this.orm.call(
            "smart.product.component.line",
            "get_component_builder_data",
            [
                this.productTmplId,
                this.productId,
                this.state.search,
                this.state.categoryId || false,
            ]
        );
        this.state.loading = false;
    }

    onSearchInput(ev) {
        this.state.search = ev.target.value;
    }

    onSearchKeydown(ev) {
        if (ev.key === "Enter") {
            this.loadData();
        }
    }

    onCategoryChange(ev) {
        this.state.categoryId = ev.target.value;
        this.loadData();
    }

    async addComponent(componentId) {
        if (this.state.saving) {
            return;
        }
        this.state.saving = true;
        try {
            await this.orm.call(
                "smart.product.component.line",
                "component_builder_add",
                [this.productTmplId, this.productId, componentId, 1.0]
            );
            await this.loadData();
        } finally {
            this.state.saving = false;
        }
    }

    onDragStart(ev, component) {
        ev.dataTransfer.effectAllowed = "copy";
        ev.dataTransfer.setData("text/plain", String(component.id));
    }

    onDragOver(ev) {
        ev.preventDefault();
        ev.dataTransfer.dropEffect = "copy";
    }

    async onDrop(ev) {
        ev.preventDefault();
        const componentId = Number(ev.dataTransfer.getData("text/plain"));
        if (componentId) {
            await this.addComponent(componentId);
        }
    }

    async updateQuantity(line, ev) {
        const quantity = Number(ev.target.value);
        if (!quantity || quantity <= 0 || line.locked) {
            ev.target.value = line.quantity;
            return;
        }
        await this.orm.call(
            "smart.product.component.line",
            "component_builder_update_quantity",
            [line.id, quantity]
        );
        await this.loadData();
    }

    async removeLine(line) {
        if (line.locked) {
            this.notification.add(_t("This component line is locked."), { type: "warning" });
            return;
        }
        await this.orm.call("smart.product.component.line", "component_builder_remove", [line.id]);
        await this.loadData();
    }
}

registry.category("actions").add("smart_component_builder", SmartComponentBuilder);

/** @odoo-module **/

import { Component, markup, onWillStart, useState } from "@odoo/owl";
import { _t } from "@web/core/l10n/translation";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";
import { standardActionServiceProps } from "@web/webclient/actions/action_service";

export class SmartInventoryOverview extends Component {
    static template = "smart_inventory.Overview";
    static props = { ...standardActionServiceProps };

    setup() {
        this.orm = useService("orm");
        this.actionService = useService("action");
        this.state = useState({
            loading: true,
            data: null,
        });

        onWillStart(async () => {
            this.state.data = await this.orm.call(
                "stock.picking.type",
                "get_smart_inventory_overview",
                []
            );
            this.state.loading = false;
        });
    }

    tr(source) {
        return source ? _t(source) : "";
    }

    get title() {
        const name = this.props.action?.name;
        return name ? _t(name) : _t("Warehouse Overview");
    }

    get subtitle() {
        const warehouse = this.state.data?.smart_warehouse?.name;
        if (warehouse) {
            return _t("Default warehouse: %s", warehouse);
        }
        return _t("Inbound, outbound, transfers and stock alerts at a glance");
    }

    get sectionQuickLinks() {
        return _t("Quick access");
    }

    get sectionOperations() {
        return _t("Operations by warehouse");
    }

    get labelOpen() {
        return _t("Open");
    }

    get labelWaiting() {
        return _t("Waiting");
    }

    get labelLate() {
        return _t("Late");
    }

    get emptyOperationsMessage() {
        return _t("No warehouse operations configured yet.");
    }

    _prepareAction(action, extraContext = {}) {
        if (action.help && typeof action.help === "string") {
            action.help = markup(action.help);
        }
        action.context = { ...(action.context || {}), ...extraContext };
        return action;
    }

    async openXmlAction(xmlid, extraContext = {}) {
        const action = await this.actionService.loadAction(xmlid);
        return this.actionService.doAction(this._prepareAction(action, extraContext));
    }

    onKpiClick(kpi) {
        return this.openXmlAction(kpi.action_xmlid, kpi.action_context || {});
    }

    onQuickLinkClick(link) {
        return this.openXmlAction(link.action_xmlid);
    }

    async onOperationClick(operationId) {
        const action = await this.orm.call(
            "stock.picking.type",
            "action_smart_overview_open",
            [[operationId]]
        );
        return this.actionService.doAction(this._prepareAction(action));
    }

    operationLabel(operation) {
        if (operation.code === "incoming") {
            return _t("To Receive");
        }
        if (operation.code === "outgoing") {
            return _t("To Deliver");
        }
        return _t("To Process");
    }

    operationBadge(operation) {
        if (operation.code === "incoming") {
            return _t("IN");
        }
        if (operation.code === "outgoing") {
            return _t("OUT");
        }
        return _t("INT");
    }

    kpiLabel(kpi) {
        return this.tr(kpi.label);
    }

    linkLabel(link) {
        return this.tr(link.label);
    }

    operationName(operation) {
        return this.tr(operation.name);
    }
}

registry.category("actions").add("smart_inventory_overview", SmartInventoryOverview);

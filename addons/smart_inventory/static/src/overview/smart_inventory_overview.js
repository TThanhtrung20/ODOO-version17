/** @odoo-module **/

import { Component, markup, onWillStart, useState } from "@odoo/owl";
import { _t } from "@web/core/l10n/translation";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";
import { standardActionServiceProps } from "@web/webclient/actions/action_service";

const KPI_LABELS = {
    to_receive: _t("To Receive"),
    to_deliver: _t("To Deliver"),
    waiting: _t("Waiting"),
    late: _t("Late"),
    alerts: _t("Stock Alerts"),
    forecast: _t("Forecast Cover"),
    reorder: _t("Reorder Qty"),
};

const QUICK_LINK_LABELS = {
    products: _t("Products"),
    components: _t("Components"),
    replenishment: _t("Replenishment"),
    inventory: _t("Physical Inventory"),
};

const SMART_DOC_LABELS = {
    inbound: _t("Inbound Receipts"),
    production_pick: _t("Production Pick List"),
    component_issue: _t("Component Issues"),
};

const OPERATION_TITLES = {
    incoming: _t("Receipts"),
    outgoing: _t("Deliveries"),
    internal: _t("Internal Transfers"),
};

const BREAKDOWN_LABELS = {
    ready: _t("Ready"),
    waiting: _t("Waiting"),
    incoming: _t("Receipts"),
    outgoing: _t("Deliveries"),
    internal: _t("Internal"),
    out: _t("Out of stock"),
    low: _t("Low stock"),
    over: _t("Overstock"),
    draft: _t("Draft"),
    partial: _t("Partial"),
    open: _t("Open"),
    risk: _t("At risk"),
    days: _t("Days cover"),
    reorder: _t("Units to reorder"),
};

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

    get sectionQuickLinks() {
        return _t("Quick access");
    }

    get sectionSmartDocuments() {
        return _t("Smart documents pending");
    }

    get sectionOperations() {
        return _t("Odoo transfers by warehouse");
    }

    get labelOpen() {
        return _t("Open");
    }

    get labelReady() {
        return _t("Ready");
    }

    get labelWaiting() {
        return _t("Waiting");
    }

    get labelLate() {
        return _t("Late");
    }

    get labelTotalOpen() {
        return _t("Open transfers");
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

    onSmartDocumentClick(doc) {
        return this.openXmlAction(doc.action_xmlid, doc.action_context || {});
    }

    async onOperationClick(operationId) {
        const action = await this.orm.call(
            "stock.picking.type",
            "action_smart_overview_open",
            [[operationId]]
        );
        return this.actionService.doAction(this._prepareAction(action));
    }

    kpiLabel(kpi) {
        return KPI_LABELS[kpi.key] || kpi.key;
    }

    linkLabel(link) {
        return QUICK_LINK_LABELS[link.key] || link.key;
    }

    smartDocumentLabel(doc) {
        return SMART_DOC_LABELS[doc.key] || doc.key;
    }

    operationName(operation) {
        return OPERATION_TITLES[operation.code] || operation.name;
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

    breakdownLabel(key) {
        return BREAKDOWN_LABELS[key] || key;
    }

    formatBreakdown(breakdown) {
        if (!breakdown?.length) {
            return "";
        }
        return breakdown
            .filter((item) => item.value > 0)
            .map((item) => `${item.value} ${this.breakdownLabel(item.key)}`)
            .join(" · ");
    }

    kpiDetail(kpi) {
        return this.formatBreakdown(kpi.breakdown);
    }

    smartDocumentDetail(doc) {
        return this.formatBreakdown(doc.breakdown);
    }

    statClass(value, tone = "") {
        const classes = ["o_smart_op_stat"];
        if (tone) {
            classes.push(`o_smart_op_stat_${tone}`);
        }
        if (!value) {
            classes.push("o_smart_op_stat_zero");
        }
        return classes.join(" ");
    }
}

registry.category("actions").add("smart_inventory_overview", SmartInventoryOverview);

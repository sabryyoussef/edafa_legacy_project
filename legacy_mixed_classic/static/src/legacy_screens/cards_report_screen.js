/** @odoo-module **/

import { Component, onMounted, onWillUnmount, useState } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";
import { standardActionServiceProps } from "@web/webclient/actions/action_service";
import { ConfirmationDialog } from "@web/core/confirmation_dialog/confirmation_dialog";

const MODEL = "legacy.card.batch";

export class CardsReportScreen extends Component {
    static template = "legacy_mixed_classic.CardsReportScreen";
    static props = { ...standardActionServiceProps };

    setup() {
        this.orm = useService("orm");
        this.actionService = useService("action");
        this.notification = useService("notification");
        this.dialog = useService("dialog");

        const now = new Date();
        this.state = useState({
            currentBatch: { id: false },
            month: now.getMonth() + 1,
            year: now.getFullYear(),
            category: "",
            employee_code: "",
            employee_name: "",
            short_name: "",
            salary: "",
            overtime: "",
            to_group: "",
            contract: "",
            abs: "",
            abs_days: "",
            total: "",
            daily_hours: {},
            days_in_month: 31,
            state: "draft",
            readonly: false,
            mode: "browse",
            currentIndex: 0,
            totalRecords: 0,
            loading: false,
            dirty: false,
            error: "",
            snapshot: null,
        });

        this._keydownHandler = (ev) => this.onGlobalKeydown(ev);
        onMounted(async () => {
            this.registerKeyboardShortcuts();
            await this.loadInitialRecord();
        });
        onWillUnmount(() => this.unregisterKeyboardShortcuts());
    }

    get dayColumns() {
        const n = this.state.days_in_month || 31;
        return Array.from({ length: n }, (_, i) => String(i + 1));
    }

    get isReadonly() {
        return this.state.mode === "browse" || this.state.readonly;
    }

    get canEdit() {
        return this.state.mode === "browse" && !this.state.readonly;
    }

    get canSave() {
        return (
            !this.state.readonly &&
            this.state.dirty &&
            (this.state.mode === "add" || this.state.mode === "edit")
        );
    }

    get canDelete() {
        return this.state.currentBatch.id && !this.state.readonly && this.state.mode === "browse";
    }

    get modeLabel() {
        return { browse: "Browse", add: "Add", edit: "Edit" }[this.state.mode] || this.state.mode;
    }

    registerKeyboardShortcuts() {
        window.addEventListener("keydown", this._keydownHandler);
    }

    unregisterKeyboardShortcuts() {
        window.removeEventListener("keydown", this._keydownHandler);
    }

    onGlobalKeydown(ev) {
        const map = {
            F2: () => this.editMode(),
            F3: () => this.firstRecord(),
            F4: () => this.goAll(),
            F5: () => this.nextRecord(),
            F6: () => this.lastRecord(),
            F7: () => this.deleteRecord(),
            F8: () => this.saveRecord(),
            F9: () => this.cancelEdit(),
            F11: () => this.searchRecord(),
            F12: () => this.quitScreen(),
        };
        if (map[ev.key]) {
            ev.preventDefault();
            map[ev.key]();
        }
    }

    _setError(msg) {
        this.state.error = msg || "";
    }

    _markDirty() {
        this.state.dirty = true;
    }

    _applyBatch(data) {
        if (!data) {
            this.state.currentBatch = { id: false };
            this.state.daily_hours = {};
            this.state.currentIndex = 0;
            this.state.totalRecords = 0;
            return;
        }
        this.state.currentBatch = { id: data.id, name: data.name };
        this.state.month = data.month || this.state.month;
        this.state.year = data.year || this.state.year;
        this.state.category = data.category || "";
        this.state.employee_code = data.employee_code || "";
        this.state.employee_name = data.employee_name || "";
        this.state.short_name = data.short_name || "";
        this.state.salary = data.salary ?? "";
        this.state.overtime = data.overtime ?? "";
        this.state.to_group = data.to_group || "";
        this.state.contract = data.contract || "";
        this.state.abs = data.abs ?? "";
        this.state.abs_days = data.abs_days ?? "";
        this.state.total = data.total ?? "";
        this.state.daily_hours = data.daily_hours || {};
        this.state.days_in_month = data.days_in_month || 31;
        this.state.state = data.state || "draft";
        this.state.readonly = !!data.readonly;
        this.state.currentIndex = data.current_index || 0;
        this.state.totalRecords = data.total_records || 0;
    }

    _snapshotState() {
        this.state.snapshot = JSON.stringify({
            month: this.state.month,
            year: this.state.year,
            employee_code: this.state.employee_code,
            salary: this.state.salary,
            daily_hours: this.state.daily_hours,
        });
    }

    _restoreSnapshot() {
        if (!this.state.snapshot) return;
        Object.assign(this.state, JSON.parse(this.state.snapshot));
    }

    async loadInitialRecord() {
        this.state.loading = true;
        try {
            const data = await this.orm.call(MODEL, "get_last_card_batch", []);
            if (data) {
                this._applyBatch(data);
                this.state.mode = "browse";
            } else {
                this.state.mode = "add";
                this._markDirty();
            }
            this.state.dirty = false;
            this._snapshotState();
        } catch (e) {
            this._setError(e.message || String(e));
        } finally {
            this.state.loading = false;
        }
    }

    async loadRecord(method, args = []) {
        // Pass args array directly (not ...args) to avoid nesting [[]] on Odoo 19 call_kw.
        this.state.loading = true;
        try {
            const data = await this.orm.call(MODEL, method, args);
            if (!data) {
                this.notification.add("No record found.", { type: "warning" });
                return;
            }
            this._applyBatch(data);
            this.state.mode = "browse";
            this.state.dirty = false;
            this._snapshotState();
        } catch (e) {
            this._setError(e.message || String(e));
        } finally {
            this.state.loading = false;
        }
    }

    async loadEmployeeMonth() {
        if (!this.state.employee_code.trim()) {
            this._setError("Employee code is required to load month grid.");
            return;
        }
        this.state.loading = true;
        try {
            const data = await this.orm.call(MODEL, "get_cards_classic_for_employee_month", [
                {
                    year: this.state.year,
                    month: this.state.month,
                    employee_code: this.state.employee_code,
                },
            ]);
            this._applyBatch(data);
            this.state.mode = "browse";
            this.state.dirty = false;
            this._snapshotState();
            this.notification.add("Card month loaded.", { type: "success" });
        } catch (e) {
            this._setError(e.message || String(e));
        } finally {
            this.state.loading = false;
        }
    }

    editMode() {
        if (!this.canEdit) return;
        this.state.mode = "edit";
        this._snapshotState();
        this._markDirty();
    }

    firstRecord() {
        return this.loadRecord("get_first_card_batch", []);
    }

    previousRecord() {
        if (!this.state.currentBatch.id) return this.firstRecord();
        return this.loadRecord("get_previous_card_batch", [this.state.currentBatch.id]);
    }

    nextRecord() {
        if (!this.state.currentBatch.id) return this.lastRecord();
        return this.loadRecord("get_next_card_batch", [this.state.currentBatch.id]);
    }

    lastRecord() {
        return this.loadRecord("get_last_card_batch", []);
    }

    deleteRecord() {
        if (!this.canDelete) return;
        this.dialog.add(ConfirmationDialog, {
            title: "Delete Card Batch",
            body: "Delete this card batch?",
            confirm: async () => {
                await this.orm.call(MODEL, "delete_card_batch_classic", [
                    this.state.currentBatch.id,
                ]);
                this.notification.add("Deleted.", { type: "success" });
                await this.loadInitialRecord();
            },
            cancel: () => {},
        });
    }

    async saveRecord() {
        if (!this.canSave) return;
        this.state.loading = true;
        try {
            const result = await this.orm.call(MODEL, "save_cards_classic", [
                {
                    id: this.state.currentBatch.id || false,
                    year: this.state.year,
                    month: this.state.month,
                    employee_code: this.state.employee_code,
                    salary: this.state.salary,
                    total: this.state.total,
                },
            ]);
            if (result.ok) {
                this._applyBatch(result.batch);
                this.state.mode = "browse";
                this.state.dirty = false;
                this._snapshotState();
                this.notification.add("Cards saved.", { type: "success" });
            }
        } catch (e) {
            this._setError(e.message || String(e));
        } finally {
            this.state.loading = false;
        }
    }

    cancelEdit() {
        if (this.state.mode === "browse") return;
        this._restoreSnapshot();
        this.state.mode = "browse";
        this.state.dirty = false;
    }

    async searchRecord() {
        const month = window.prompt("Month (1-12):", String(this.state.month));
        const year = window.prompt("Year:", String(this.state.year));
        if (!month || !year) return;
        this.state.loading = true;
        try {
            const result = await this.orm.call(MODEL, "search_cards_classic", [
                { month: parseInt(month, 10), year: parseInt(year, 10) },
            ]);
            if (result.count) {
                this._applyBatch(result.results[0]);
                this.state.mode = "browse";
            } else {
                this.notification.add("No batch for that period.", { type: "warning" });
            }
        } catch (e) {
            this._setError(e.message || String(e));
        } finally {
            this.state.loading = false;
        }
    }

    async goAll() {
        if (!this.state.currentBatch.id) return;
        this.state.loading = true;
        try {
            const result = await this.orm.call(MODEL, "classic_cards_go_all", [
                this.state.currentBatch.id,
            ]);
            if (result.ok) {
                this._applyBatch(result.batch);
                this.notification.add("Go All completed.", { type: "success" });
            }
        } catch (e) {
            this._setError(e.message || String(e));
        } finally {
            this.state.loading = false;
        }
    }

    async printAll() {
        if (!this.state.currentBatch.id) return;
        try {
            const action = await this.orm.call(MODEL, "classic_get_print_all_action", [
                this.state.currentBatch.id,
            ]);
            await this.actionService.doAction(action);
        } catch (e) {
            this._setError(e.message || String(e));
        }
    }

    quitScreen() {
        this.actionService.doAction({ type: "ir.actions.act_window_close" });
    }

    onMonthChange(ev) {
        if (this.isReadonly) return;
        this.state.month = parseInt(ev.target.value, 10) || 1;
        this._markDirty();
    }

    onYearChange(ev) {
        if (this.isReadonly) return;
        this.state.year = parseInt(ev.target.value, 10) || 2000;
        this._markDirty();
    }

    onFieldChange(field, ev) {
        if (this.isReadonly) {
            return;
        }
        this.state[field] = ev.target.value;
        this._markDirty();
    }

    async onEmployeeCodeChange(ev) {
        if (this.isReadonly) return;
        this.state.employee_code = ev.target.value;
        this._markDirty();
        if (!this.state.employee_code.trim()) {
            this.state.employee_name = "";
            this.state.short_name = "";
            return;
        }
        const res = await this.orm.call("legacy.daywork", "resolve_employee_by_code", [
            this.state.employee_code,
        ]);
        if (res.ok) {
            this.state.employee_name = res.name;
            this.state.short_name = (res.name || "").slice(0, 20);
        }
    }
}

registry.category("actions").add("legacy_mixed_classic_cards_reports", CardsReportScreen);

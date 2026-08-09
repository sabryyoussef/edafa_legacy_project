/** @odoo-module **/

import { Component, onMounted, onWillUnmount, useState } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";
import { standardActionServiceProps } from "@web/webclient/actions/action_service";
import { ConfirmationDialog } from "@web/core/confirmation_dialog/confirmation_dialog";

const MODEL = "legacy.group.account";

export class GroupsAccountsScreen extends Component {
    static template = "legacy_mixed_classic.GroupsAccountsScreen";
    static props = { ...standardActionServiceProps };

    setup() {
        this.orm = useService("orm");
        this.actionService = useService("action");
        this.notification = useService("notification");
        this.dialog = useService("dialog");

        this.state = useState({
            currentPosting: { id: false },
            record_id: "",
            serial: "",
            group_name: "",
            short_name: "",
            group_code: "",
            start_date: "",
            end_date: "",
            period_id: false,
            period: "",
            periods: [],
            avg: "",
            works_start_date: "",
            works_end_date: "",
            contract: "",
            add: "",
            subt: "",
            total: "",
            lines: [],
            line_count: 0,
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
            this.state.periods = await this.orm.call(
                MODEL,
                "resolve_group_account_period_list",
                []
            );
            await this.loadInitialRecord();
        });
        onWillUnmount(() => this.unregisterKeyboardShortcuts());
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
        return (
            this.state.currentPosting.id &&
            !this.state.readonly &&
            this.state.mode === "browse"
        );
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

    _applyPosting(data) {
        if (!data) {
            this.state.currentPosting = { id: false };
            this.state.lines = [];
            this.state.line_count = 0;
            return;
        }
        this.state.currentPosting = { id: data.id, name: data.name };
        this.state.record_id = String(data.id || "");
        this.state.serial = data.serial || data.name || "";
        this.state.group_name = data.group_name || "";
        this.state.short_name = data.short_name || "";
        this.state.group_code = data.group_code || "";
        this.state.start_date = data.start_date || "";
        this.state.end_date = data.end_date || "";
        this.state.period_id = data.period_id || false;
        this.state.period = data.period || "";
        this.state.avg = data.avg ?? "";
        this.state.works_start_date = data.works_start_date || data.start_date || "";
        this.state.works_end_date = data.works_end_date || data.end_date || "";
        this.state.contract = data.contract || "";
        this.state.add = data.add ?? "";
        this.state.subt = data.subt ?? "";
        this.state.total = data.total ?? "";
        this.state.lines = data.lines || [];
        this.state.line_count = data.line_count || 0;
        this.state.state = data.state || "draft";
        this.state.readonly = !!data.readonly;
        this.state.currentIndex = data.current_index || 0;
        this.state.totalRecords = data.total_records || 0;
    }

    _snapshotState() {
        this.state.snapshot = JSON.stringify({
            short_name: this.state.short_name,
            group_code: this.state.group_code,
            start_date: this.state.start_date,
            end_date: this.state.end_date,
            period_id: this.state.period_id,
        });
    }

    _restoreSnapshot() {
        if (!this.state.snapshot) return;
        Object.assign(this.state, JSON.parse(this.state.snapshot));
    }

    async loadInitialRecord() {
        this.state.loading = true;
        try {
            const data = await this.orm.call(MODEL, "get_last_group_account", []);
            if (data) {
                this._applyPosting(data);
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
            this._applyPosting(data);
            this.state.mode = "browse";
            this.state.dirty = false;
            this._snapshotState();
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
        return this.loadRecord("get_first_group_account", []);
    }

    previousRecord() {
        if (!this.state.currentPosting.id) return this.firstRecord();
        return this.loadRecord("get_previous_group_account", [this.state.currentPosting.id]);
    }

    nextRecord() {
        if (!this.state.currentPosting.id) return this.lastRecord();
        return this.loadRecord("get_next_group_account", [this.state.currentPosting.id]);
    }

    lastRecord() {
        return this.loadRecord("get_last_group_account", []);
    }

    deleteRecord() {
        if (!this.canDelete) return;
        this.dialog.add(ConfirmationDialog, {
            title: "Delete Groups Account",
            body: "Delete this posting?",
            confirm: async () => {
                await this.orm.call(MODEL, "delete_group_account_classic", [
                    this.state.currentPosting.id,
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
            const result = await this.orm.call(MODEL, "save_group_account_classic", [
                {
                    id: this.state.currentPosting.id || false,
                    group_code: this.state.group_code || this.state.short_name,
                    start_date: this.state.start_date,
                    end_date: this.state.end_date,
                    period_id: this.state.period_id,
                    reload_lines: false,
                },
            ]);
            if (result.ok) {
                this._applyPosting(result.posting);
                this.state.mode = "browse";
                this.state.dirty = false;
                this._snapshotState();
                this.notification.add("Groups account saved.", { type: "success" });
            }
        } catch (e) {
            this._setError(e.message || String(e));
        } finally {
            this.state.loading = false;
        }
    }

    async loadLines() {
        if (!this.state.currentPosting.id) return;
        this.state.loading = true;
        try {
            const result = await this.orm.call(MODEL, "load_group_account_lines_classic", [
                this.state.currentPosting.id,
            ]);
            if (result.ok) {
                this._applyPosting(result.posting);
                this.notification.add("Lines loaded from day works.", { type: "success" });
            }
        } catch (e) {
            this._setError(e.message || String(e));
        } finally {
            this.state.loading = false;
        }
    }

    async postRecord() {
        if (!this.state.currentPosting.id || this.state.readonly) return;
        this.state.loading = true;
        try {
            const result = await this.orm.call(MODEL, "post_group_account_classic", [
                this.state.currentPosting.id,
            ]);
            if (result.ok) {
                this._applyPosting(result.posting);
                this.notification.add("Posted.", { type: "success" });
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
        const code = window.prompt("Group code:", this.state.group_code || "");
        if (!code) return;
        this.state.loading = true;
        try {
            const result = await this.orm.call(MODEL, "search_group_account_classic", [
                { group_code: code },
            ]);
            if (result.count) {
                this._applyPosting(result.results[0]);
                this.state.mode = "browse";
            } else {
                this.notification.add("No posting found.", { type: "warning" });
            }
        } catch (e) {
            this._setError(e.message || String(e));
        } finally {
            this.state.loading = false;
        }
    }

    quitScreen() {
        this.actionService.doAction({ type: "ir.actions.act_window_close" });
    }

    onFieldChange(field, ev) {
        if (this.isReadonly) return;
        this.state[field] = ev.target.value;
        if (field === "start_date") {
            this.state.works_start_date = ev.target.value;
        }
        if (field === "end_date") {
            this.state.works_end_date = ev.target.value;
        }
        this._markDirty();
    }

    onPeriodChange(ev) {
        if (this.isReadonly) return;
        const val = parseInt(ev.target.value, 10);
        this.state.period_id = val || false;
        const period = this.state.periods.find((p) => p.id === val);
        this.state.period = period ? period.name : "";
        this._markDirty();
    }

    async onGroupCodeChange(ev) {
        if (this.isReadonly) return;
        const code = ev.target.value;
        this.state.short_name = code;
        this.state.group_code = code;
        this._markDirty();
        if (!code.trim()) {
            this.state.group_name = "";
            return;
        }
        const res = await this.orm.call("legacy.daywork", "resolve_group_by_code", [code]);
        if (res.ok) {
            this.state.group_name = res.name;
            this.state.group_code = res.code;
        }
    }
}

registry.category("actions").add("legacy_mixed_classic_groups_accounts", GroupsAccountsScreen);

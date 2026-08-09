/** @odoo-module **/

import { Component, onMounted, onWillUnmount, useState } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";
import { standardActionServiceProps } from "@web/webclient/actions/action_service";
import { ConfirmationDialog } from "@web/core/confirmation_dialog/confirmation_dialog";

const MODEL = "legacy.daywork";

function emptyLine() {
    return {
        key: `line_${Date.now()}_${Math.random().toString(36).slice(2, 8)}`,
        employee_code: "",
        employee_name: "",
        emp_status: "",
        group_code: "",
        group_name: "",
        project_1_code: "",
        project_1_name: "",
        project_1_hours: "",
        flag_pro_1: "",
        project_2_code: "",
        project_2_name: "",
        project_2_hours: "",
        flag_pro_2: "",
        overtime_code: "",
        overtime_name: "",
        overtime_hours: "",
        flag_pro_ov: "",
        notes: "",
    };
}

function mapLineFromServer(line) {
    return {
        key: `line_${line.id || Date.now()}_${Math.random().toString(36).slice(2, 6)}`,
        employee_code: line.employee_code || "",
        employee_name: line.employee_name || "",
        emp_status: line.emp_status || "",
        group_code: line.group_code || "",
        group_name: line.group_name || "",
        project_1_code: line.project_1_code || "",
        project_1_name: line.project_1_name || "",
        project_1_hours: line.project_1_hours ?? "",
        flag_pro_1: line.flag_pro_1 || "",
        project_2_code: line.project_2_code || "",
        project_2_name: line.project_2_name || "",
        project_2_hours: line.project_2_hours ?? "",
        flag_pro_2: line.flag_pro_2 || "",
        overtime_code: line.overtime_code || "",
        overtime_name: line.overtime_name || "",
        overtime_hours: line.overtime_hours ?? "",
        flag_pro_ov: line.flag_pro_ov || "",
        notes: line.notes || "",
    };
}

export class DayWorksScreen extends Component {
    static template = "legacy_mixed_classic.DayWorksScreen";
    static props = { ...standardActionServiceProps };

    setup() {
        this.orm = useService("orm");
        this.actionService = useService("action");
        this.notification = useService("notification");
        this.dialog = useService("dialog");

        this.state = useState({
            currentDaywork: { id: false },
            work_date: "",
            day_name: "",
            day_name_ar: "",
            status: true,
            hours: "",
            note: "",
            state: "draft",
            readonly: false,
            lines: [emptyLine()],
            mode: "browse",
            currentIndex: 0,
            totalRecords: 0,
            employeeCount: 0,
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

        onWillUnmount(() => {
            this.unregisterKeyboardShortcuts();
        });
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
        return this.state.currentDaywork.id && !this.state.readonly && this.state.mode === "browse";
    }

    get modeLabel() {
        const labels = { browse: "Browse", add: "Add", edit: "Edit" };
        return labels[this.state.mode] || this.state.mode;
    }

    get dayNameDisplay() {
        if (this.state.day_name_ar) {
            return `${this.state.day_name_ar} / ${this.state.day_name || ""}`;
        }
        return this.state.day_name || "";
    }

    registerKeyboardShortcuts() {
        window.addEventListener("keydown", this._keydownHandler);
    }

    unregisterKeyboardShortcuts() {
        window.removeEventListener("keydown", this._keydownHandler);
    }

    onGlobalKeydown(ev) {
        if (ev.target && ["INPUT", "TEXTAREA", "SELECT"].includes(ev.target.tagName)) {
            if (ev.key === "F11") {
                ev.preventDefault();
                this.searchRecord();
            }
            return;
        }
        const map = {
            F1: () => this.addLine(),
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

    _setError(message) {
        this.state.error = message || "";
    }

    _markDirty() {
        this.state.dirty = true;
    }

    _countEmployees() {
        const codes = new Set(
            this.state.lines
                .map((l) => (l.employee_code || "").trim())
                .filter((c) => c)
        );
        this.state.employeeCount = codes.size;
    }

    _applyDaywork(data) {
        if (!data) {
            this.state.currentDaywork = { id: false };
            this.state.work_date = "";
            this.state.day_name = "";
            this.state.day_name_ar = "";
            this.state.status = true;
            this.state.hours = "";
            this.state.note = "";
            this.state.state = "draft";
            this.state.readonly = false;
            this.state.lines = [emptyLine()];
            this.state.currentIndex = 0;
            this.state.totalRecords = 0;
            this._countEmployees();
            return;
        }
        this.state.currentDaywork = { id: data.id, name: data.name };
        this.state.work_date = data.work_date || "";
        this.state.day_name = data.day_name || "";
        this.state.day_name_ar = data.day_name_ar || "";
        this.state.status = !!data.status;
        this.state.hours = data.hours ?? "";
        this.state.note = data.note || "";
        this.state.state = data.state || "draft";
        this.state.readonly = !!data.readonly;
        this.state.lines =
            data.lines && data.lines.length
                ? data.lines.map(mapLineFromServer)
                : [emptyLine()];
        this.state.currentIndex = data.current_index || 0;
        this.state.totalRecords = data.total_records || 0;
        this._countEmployees();
    }

    _snapshotState() {
        this.state.snapshot = JSON.stringify({
            work_date: this.state.work_date,
            status: this.state.status,
            hours: this.state.hours,
            note: this.state.note,
            lines: this.state.lines,
        });
    }

    _restoreSnapshot() {
        if (!this.state.snapshot) {
            return;
        }
        const snap = JSON.parse(this.state.snapshot);
        this.state.work_date = snap.work_date;
        this.state.status = snap.status;
        this.state.hours = snap.hours;
        this.state.note = snap.note;
        this.state.lines = snap.lines;
        this._countEmployees();
    }

    async loadInitialRecord() {
        this.state.loading = true;
        this._setError("");
        try {
            const data = await this.orm.call(MODEL, "get_last_daywork", []);
            if (data) {
                this._applyDaywork(data);
                this.state.mode = "browse";
            } else {
                this._applyDaywork(false);
                this.state.mode = "add";
                this.state.work_date = new Date().toISOString().slice(0, 10);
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
        // NOTE: must pass a real args array. Using (...args) with loadRecord(m, [])
        // nests to [[]] and breaks Odoo 19 call_kw arity.
        this.state.loading = true;
        this._setError("");
        try {
            const data = await this.orm.call(MODEL, method, args);
            if (!data) {
                this.notification.add("No record found.", { type: "warning" });
                return;
            }
            this._applyDaywork(data);
            this.state.mode = "browse";
            this.state.dirty = false;
            this._snapshotState();
        } catch (e) {
            this._setError(e.message || String(e));
        } finally {
            this.state.loading = false;
        }
    }

    addLine() {
        if (this.isReadonly) {
            return;
        }
        if (this.state.mode === "browse") {
            this.state.mode = "edit";
        }
        this.state.lines.push(emptyLine());
        this._markDirty();
    }

    editMode() {
        if (!this.canEdit) {
            return;
        }
        this.state.mode = "edit";
        this._snapshotState();
        this._markDirty();
    }

    async firstRecord() {
        await this.loadRecord("get_first_daywork", []);
    }

    async previousRecord() {
        if (!this.state.work_date) {
            await this.firstRecord();
            return;
        }
        await this.loadRecord("get_previous_daywork", [this.state.work_date]);
    }

    async nextRecord() {
        if (!this.state.work_date) {
            await this.lastRecord();
            return;
        }
        await this.loadRecord("get_next_daywork", [this.state.work_date]);
    }

    async lastRecord() {
        await this.loadRecord("get_last_daywork", []);
    }

    async deleteRecord() {
        if (!this.canDelete) {
            return;
        }
        this.dialog.add(ConfirmationDialog, {
            title: "Delete Day Work",
            body: "Delete this day work record?",
            confirm: async () => {
                this.state.loading = true;
                try {
                    await this.orm.call(MODEL, "delete_daywork_classic", [
                        this.state.currentDaywork.id,
                    ]);
                    this.notification.add("Record deleted.", { type: "success" });
                    await this.loadInitialRecord();
                } catch (e) {
                    this._setError(e.message || String(e));
                } finally {
                    this.state.loading = false;
                }
            },
            cancel: () => {},
        });
    }

    _buildSavePayload() {
        return {
            id: this.state.currentDaywork.id || false,
            work_date: this.state.work_date,
            status: this.state.status,
            hours: this.state.hours,
            note: this.state.note,
            lines: this.state.lines,
        };
    }

    async saveRecord() {
        if (!this.canSave) {
            return;
        }
        if (!this.state.work_date) {
            this._setError("Date is required.");
            return;
        }
        this.state.loading = true;
        this._setError("");
        try {
            const result = await this.orm.call(MODEL, "save_daywork_classic", [
                this._buildSavePayload(),
            ]);
            if (result.ok && result.daywork) {
                this._applyDaywork(result.daywork);
                this.state.mode = "browse";
                this.state.dirty = false;
                this._snapshotState();
                this.notification.add("Day work saved.", { type: "success" });
            }
        } catch (e) {
            this._setError(e.message || String(e));
        } finally {
            this.state.loading = false;
        }
    }

    cancelEdit() {
        if (this.state.mode === "browse") {
            return;
        }
        this._restoreSnapshot();
        this.state.mode = "browse";
        this.state.dirty = false;
        this._setError("");
    }

    async searchRecord() {
        const date = window.prompt("Search by work date (YYYY-MM-DD):", this.state.work_date || "");
        if (!date) {
            return;
        }
        this.state.loading = true;
        try {
            const result = await this.orm.call(MODEL, "search_daywork_classic", [
                { work_date: date },
            ]);
            if (result.count && result.results.length) {
                this._applyDaywork(result.results[0]);
                this.state.mode = "browse";
                this.state.dirty = false;
                this._snapshotState();
            } else {
                this.notification.add("No record for that date.", { type: "warning" });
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

    async printList() {
        if (!this.state.currentDaywork.id) {
            return;
        }
        try {
            const action = await this.orm.call(MODEL, "classic_get_print_list_action", [
                this.state.currentDaywork.id,
            ]);
            await this.actionService.doAction(action);
        } catch (e) {
            this._setError(e.message || String(e));
        }
    }

    async printFull() {
        if (!this.state.currentDaywork.id) {
            return;
        }
        try {
            const action = await this.orm.call(MODEL, "classic_get_print_full_action", [
                this.state.currentDaywork.id,
            ]);
            await this.actionService.doAction(action);
        } catch (e) {
            this._setError(e.message || String(e));
        }
    }

    onWorkDateChange(ev) {
        if (this.isReadonly) {
            return;
        }
        this.state.work_date = ev.target.value;
        this._markDirty();
    }

    onStatusChange(ev) {
        if (this.isReadonly) {
            return;
        }
        this.state.status = ev.target.checked;
        this._markDirty();
    }

    onHoursChange(ev) {
        if (this.isReadonly) {
            return;
        }
        this.state.hours = ev.target.value;
        this._markDirty();
    }

    onNoteChange(ev) {
        if (this.isReadonly) {
            return;
        }
        this.state.note = ev.target.value;
        this._markDirty();
    }

    onLineFieldChange(lineKey, field, ev) {
        if (this.isReadonly) {
            return;
        }
        const line = this.state.lines.find((l) => l.key === lineKey);
        if (line) {
            line[field] = ev.target.value;
            this._markDirty();
        }
    }

    async onEmployeeCodeChange(lineKey, ev) {
        if (this.isReadonly) {
            return;
        }
        const code = ev.target.value;
        const line = this.state.lines.find((l) => l.key === lineKey);
        if (!line) {
            return;
        }
        line.employee_code = code;
        this._markDirty();
        if (!code.trim()) {
            line.employee_name = "";
            line.emp_status = "";
            this._countEmployees();
            return;
        }
        try {
            const res = await this.orm.call(MODEL, "resolve_employee_by_code", [code]);
            if (res.ok) {
                line.employee_name = res.name;
                line.emp_status = res.emp_status || "";
                this._setError("");
            } else {
                line.employee_name = "";
                this._setError(res.error);
            }
        } catch (e) {
            this._setError(e.message || String(e));
        }
        this._countEmployees();
    }

    async onProjectCodeChange(lineKey, fieldCode, fieldName, ev) {
        if (this.isReadonly) {
            return;
        }
        const code = ev.target.value;
        const line = this.state.lines.find((l) => l.key === lineKey);
        if (!line) {
            return;
        }
        line[fieldCode] = code;
        this._markDirty();
        if (!code.trim() || code.trim().toUpperCase() === "X") {
            line[fieldName] = "";
            return;
        }
        try {
            const res = await this.orm.call(MODEL, "resolve_project_by_code", [code]);
            if (res.ok) {
                line[fieldName] = res.name || "";
                this._setError("");
            } else {
                line[fieldName] = "";
                this._setError(res.error);
            }
        } catch (e) {
            this._setError(e.message || String(e));
        }
    }

    onProject1CodeChange(lineKey, ev) {
        return this.onProjectCodeChange(lineKey, "project_1_code", "project_1_name", ev);
    }

    onProject2CodeChange(lineKey, ev) {
        return this.onProjectCodeChange(lineKey, "project_2_code", "project_2_name", ev);
    }

    onOvertimeCodeChange(lineKey, ev) {
        return this.onProjectCodeChange(lineKey, "overtime_code", "overtime_name", ev);
    }
}

registry.category("actions").add("legacy_mixed_classic_dayworks", DayWorksScreen);

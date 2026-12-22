// SPDX-License-Identifier: GPL-2.0-or-later
const { Plugin, Modal, Notice, Setting } = require("obsidian");

class Review extends Modal {
    constructor(app, file) {
        super(app);
        this.file = file;
        this.root = app.vault.adapter.getBasePath();
        this.name = file.path;
    }

    checkFile() {
        if (this.file.path !== this.name || this.name.includes("/") ||
            !this.name.endsWith(".md") || !present(this.root, this.name)) {
            throw Error("Open a Markdown feedback note at the vault root.");
        }
    }

    async loadRecord() {
        try {
            this.checkFile();
            const text = await this.app.vault.read(this.file);
            const record = parse(text);
            if (this.record && ["ID", "Project", "Scene", "Object"].some(
                key => this.record.fields[key] !== record.fields[key])) {
                throw Error("Identity changed. Open the replacement separately.");
            }
            this.render(record);
        } catch (error) {
            new Notice(error.message);
        }
    }

    render(record) {
        const available = record.images.map(link => present(this.root, link));
        const { fields } = record;
        const view = this.contentEl;
        view.empty();
        this.setTitle(fields.Label);
        view.createEl("p", { text: [fields.Project, fields.Scene, fields.Object].join(" · ") });
        for (const [index, link] of record.images.entries()) {
            const caption = view.createEl("p", { text: "Missing view — " + link });
            if (!available[index]) continue;
            const img = view.createEl("img", { attr: { alt: link } });
            img.style.maxWidth = "100%";
            img.style.maxHeight = "200px";
            img.onload = () => caption.setText(link);
            img.src = this.app.vault.adapter.getResourcePath(link);
        }
        if (this.record) {
            view.createEl("p", { text: "Latest remark — " + fields.Remark });
            view.createEl("p", { text: "Latest decision — " + (fields.Decision || "Undecided") });
            view.createEl("p", { text: "Review your draft below before saving." });
        } else {
            this.remark = fields.Remark;
            this.decision = fields.Decision || "";
        }
        this.record = record;
        new Setting(view).setName("Remark").addText(input =>
            input.setValue(this.remark).onChange(value => this.remark = value));
        new Setting(view).setName("Decision").addText(input =>
            input.setValue(this.decision).onChange(value => this.decision = value));
        new Setting(view)
            .addButton(b => b.setButtonText("Refresh").onClick(() => this.loadRecord()))
            .addButton(b => b.setButtonText("Save").setCta().onClick(() => this.saveRecord()));
    }

    async saveRecord() {
        try {
            this.checkFile();
            const { record, remark, decision } = this;
            for (const link of record.images) present(this.root, link);
            await this.app.vault.process(this.file, current => record.update(current, remark, decision));
            this.close();
            new Notice("Feedback saved.");
        } catch (error) {
            new Notice(error.message);
            new Setting(this.contentEl).setName("Keep draft without saving")
                .addButton(button => button.setButtonText("Cancel").onClick(() => button.buttonEl.closest(".setting-item").remove()));
        }
    }

    onOpen() {
        this.loadRecord();
    }
}

module.exports = class StudioVault extends Plugin {
    onload() {
        this.addCommand({
            id: "review",
            name: "Review active feedback",
            callback: () => {
                const file = this.app.workspace.getActiveFile();
                if (!file) return new Notice("Open a Studio Vault feedback note first.");
                new Review(this.app, file).open();
            },
        });
    }
};

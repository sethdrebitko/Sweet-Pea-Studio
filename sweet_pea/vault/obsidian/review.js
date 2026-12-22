// SPDX-License-Identifier: GPL-2.0-or-later
const fs = require("fs");
const path = require("path");

function parts(relative) {
    const components = relative.split("/");
    if (components.some(part => !/^[a-zA-Z0-9_-][a-zA-Z0-9_.-]*$/.test(part) || part.endsWith("."))) {
        throw Error("Invalid vault path.");
    }
    return components;
}

function present(root, relative) {
    let file = root;
    for (const component of parts(relative)) {
        file = path.join(file, component);
        const info = fs.lstatSync(file, { throwIfNoEntry: false });
        if (!info) return false;
        if (info.isSymbolicLink()) throw Error("Symlinks are unsupported.");
    }
    return fs.statSync(file).isFile();
}

function parse(source) {
    const lines = source.split(/(?<=\n)/);
    const start = "<!-- studio-vault:1 -->";
    const end = "<!-- /studio-vault -->";
    const plain = lines.map(line => line.replace(/\r?\n$/, ""));
    const first = plain.indexOf(start);
    const last = plain.indexOf(end);
    if (first < 0 || last <= first || plain.lastIndexOf(end) !== last ||
        plain.filter(line => line.startsWith("<!-- studio-vault:")).length !== 1) {
        throw Error("Unsupported or incomplete Studio Vault record.");
    }
    const fields = {};
    const positions = {};
    const images = [];
    for (let i = first + 1; i < last; i++) {
        const match = /^(ID|Project|Scene|Object|Label|Remark|Decision): (.*)$/.exec(plain[i]);
        if (match) {
            const [, key, value] = match;
            if (!value.trim() || key in fields) throw Error("Invalid " + key);
            fields[key] = value;
            positions[key] = i;
        } else if (plain[i].startsWith("![")) {
            const image = /^!\[[^\]]*\]\(([^)]+)\)$/.exec(plain[i]);
            if (!image) throw Error("Invalid image link.");
            parts(image[1]);
            images.push(image[1]);
        }
    }
    for (const key of ["ID", "Project", "Scene", "Object", "Label", "Remark"]) {
        if (!fields[key]) throw Error("Missing " + key);
    }
    function update(current, remark, decision) {
        if (current !== source) throw Error("Note changed externally. Refresh or cancel.");
        if (!remark.trim() || (decision && !decision.trim()) || /[\r\n\v\f\x1c-\x1e\x85\u2028\u2029]/.test(remark + decision)) {
            throw Error("Enter a single line for each field.");
        }
        const next = lines.slice();
        const i = positions.Remark;
        const ending = index => lines[index].slice(plain[index].length);
        next[i] = "Remark: " + remark + ending(i);
        const j = positions.Decision;
        if (decision && j === undefined) next.splice(i + 1, 0, "Decision: " + decision + ending(i));
        else if (decision) next[j] = "Decision: " + decision + ending(j);
        else if (j !== undefined) next.splice(j, 1);
        return next.join("");
    }
    return { fields, images, update };
}
module.exports = { parse, present };

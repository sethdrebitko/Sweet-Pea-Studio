const { test } = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const { parse } = require("./review");
const sample = fs.readFileSync(path.join(__dirname, "../example/review.md"), "utf8");

test("editing the shared record preserves links, metadata, prose and CRLF", () => {
    const note = ("---\nowner: artist\n---\nRemark: unrelated\n" + sample)
        .replace("Label:", "Color: amber\nLabel:").replaceAll("\n", "\r\n");
    const record = parse(note);
    assert.deepEqual(record.images, ["front.svg", "side.svg"]);
    const expected = note.replace("Raise the lamp to the red circle.", "Up ½ m")
        .replace("Try a taller post.", "Keep");
    assert.equal(record.update(note, "Up ½ m", "Keep"), expected);
});

test("a stale save or multiline field never overwrites the record", () => {
    const record = parse(sample);
    assert.throws(() => record.update(sample + "edit", "new", ""), /changed/);
    assert.throws(() => record.update(sample, "\nDecision: surprise", ""));
    const removed = record.update(sample, "new", "");
    assert.equal(parse(removed).fields.Decision, undefined);
    assert.equal(parse(removed).update(removed, record.fields.Remark, record.fields.Decision), sample);
});

test("unsupported versions and external or escaping image paths are refused", () => {
    assert.throws(() => parse(sample.replace("vault:1", "vault:2")));
    for (const link of ["../x", "/file", "https://example.com", "views/%2e%2e/x"]) {
        assert.throws(() => parse(sample.replace("front.svg", link)));
    }
});

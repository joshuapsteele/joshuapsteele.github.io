const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const test = require("node:test");
const vm = require("node:vm");

function loadAction(file, globals) {
    const source = fs.readFileSync(path.join(__dirname, "..", "drafts-actions", file), "utf8");
    vm.runInNewContext(source, globals, { filename: file });
}

function publish(body) {
    const calls = [];
    const draft = {
        content: "Newsletter subject\n\n" + body,
        hasTag: () => false,
        addTag: () => {},
        update: () => {}
    };
    loadAction("04-publish-newsletter.js", {
        draft,
        app: {
            displayErrorMessage: message => calls.push(message),
            displaySuccessMessage: () => {},
            setClipboard: () => {}
        },
        context: { fail: () => calls.push("failed") },
        Prompt: { create: () => ({
            addTextField: () => {},
            addButton: () => {},
            fieldValues: {},
            show: () => true
        }) },
        Credential: { create: () => ({
            addPasswordField: () => {},
            authorize: () => {},
            getValue: () => "test-token"
        }) },
        HTTP: { create: () => ({ request: request => {
            calls.push(request);
            return { success: true, statusCode: 201, responseText: "{}" };
        } }) }
    });
    return calls;
}

function startIssue(link) {
    const calls = [];
    loadAction("08-steele-notes-start-issue.js", {
        Prompt: { create: () => ({
            addDatePicker: () => {},
            addButton: () => {},
            fieldValues: { since: "2026-11-01T14:00:00Z" },
            show: () => true
        }) },
        HTTP: { create: () => ({ request: ({ url }) => ({
            success: true,
            responseText: JSON.stringify({
                items: url.startsWith("https://links.") ? [{
                    title: "A recommendation",
                    url: "https://links.joshuapsteele.com/recommendation/",
                    external_url: link,
                    date_published: "2026-11-06T12:00:00Z"
                }] : []
            })
        }) }) },
        Draft: { create: () => ({
            addTag: () => {},
            update() { calls.push(this.content); }
        }) },
        editor: { load: () => {} },
        app: {
            displayErrorMessage: message => calls.push(message),
            displaySuccessMessage: () => {}
        },
        context: { fail: () => calls.push("failed") }
    });
    return calls;
}

test("newsletter publish refuses tagged Amazon links before calling Buttondown", () => {
    for (const body of [
        "[Book](https://www.amazon.com/dp/123?tag=joshuapsteele-20)",
        '<a href="https://www.amazon.com/dp/123?ref_=x&amp;tag=joshuapsteele-20">Book</a>',
        "[Gear](https://amazon.ca/dp/123?linkCode=ll1&linkId=abc)",
        "See https://smile.amazon.com/gp/product/123/?ascsubtag=newsletter."
    ]) {
        const calls = publish(body);
        assert.match(calls[0], /Amazon affiliate link/);
        assert.match(calls[0], /joshuapsteele\.com post link/);
        assert.deepEqual(calls.slice(1), ["failed"]);
    }
});

test("newsletter publish refuses Amazon short links, which can't be checked for a tag", () => {
    for (const body of [
        '<a href="https://AMZN.TO/example">Book</a>',
        "[book]: https://a.co/d/example",
        "Try amzn.to/example in the meantime."
    ]) {
        const calls = publish(body);
        assert.match(calls[0], /Amazon short link/);
        assert.deepEqual(calls.slice(1), ["failed"]);
    }
});

test("newsletter publish accepts plain Amazon links and still creates a Buttondown draft", () => {
    for (const body of [
        "[Inflator](https://www.amazon.com/dp/B0CS3B7MD8)",
        "[Book](https://www.amazon.com/dp/123?ref_=cm_sw_r_cso_cp_apin_dp_X&th=1). And amazon.com in prose."
    ]) {
        const [request] = publish(body);
        assert.equal(request.method, "POST");
        assert.equal(request.data.status, "draft");
        assert.equal(request.data.body, body);
    }
});

test("newsletter publish accepts direct site links and still creates a Buttondown draft", () => {
    const body = "[Post](https://joshuapsteele.com/recommendation/) and [other link](https://example.com/amazon.com/archive?tag=x) and [media](https://media.co/x)";
    const [request] = publish(body);
    assert.equal(request.method, "POST");
    assert.equal(request.data.status, "draft");
    assert.equal(request.data.body, body);
});

test("issue builder refuses tagged and short Amazon links from LinkLog before saving a draft", () => {
    for (const link of ["https://amazon.com/dp/example?tag=joshuapsteele-20", "https://amzn.to/example", "https://a.co/example"]) {
        const calls = startIssue(link);
        assert.match(calls[0], /joshuapsteele\.com post link/);
        assert.deepEqual(calls.slice(1), ["failed"]);
    }
    const [body] = startIssue("https://joshuapsteele.com/recommendation/");
    assert.match(body, /destination: newsletter/);
    assert.match(body, /\[A recommendation\]\(https:\/\/joshuapsteele\.com\/recommendation\/\)/);
});

test("issue builder keeps plain Amazon links from LinkLog", () => {
    const [body] = startIssue("https://www.amazon.com/dp/B0CS3B7MD8");
    assert.match(body, /\[A recommendation\]\(https:\/\/www\.amazon\.com\/dp\/B0CS3B7MD8\)/);
});

test("issue builder includes optional recommendations and link guidance", () => {
    const [body] = startIssue("https://joshuapsteele.com/recommendation/");
    assert.match(body, /## Recs\n\n\[Optional\./);
    assert.match(body, /Bookshop\.org, Libro\.fm, or Buttondown and disclose paid links/);
    assert.match(body, /Plain amazon\.com links are fine, but never tagged or short Amazon links/);
});

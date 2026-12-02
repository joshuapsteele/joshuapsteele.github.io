// Steele Notes: Start Issue — builds a new Steele Notes newsletter draft from
// everything published since a chosen date.
//
// Reads three public JSON Feeds:
//   • joshuapsteele.com/blog/feed.json   → "New on the blog"
//   • joshuapsteele.com/notes/feed.json  → "Short notes"
//   • links.joshuapsteele.com/feed.json  → "Worth your time"
//
// Creates a new draft tagged `newsletter` + `drafting` with
// `destination: newsletter` front matter, so the `Publish` router sends it to
// `Publish: Newsletter` (a Buttondown DRAFT; nothing is emailed) when ready.
//
// Replace every [bracketed] placeholder before running Publish.
// Sections with nothing new are left out. Publishes nothing on its own.

const FEEDS = {
    blog:  "https://joshuapsteele.com/blog/feed.json",
    notes: "https://joshuapsteele.com/notes/feed.json",
    links: "https://links.joshuapsteele.com/feed.json"
};
const DEFAULT_DAYS = 14;
const EXCERPT_MAX  = 200;

// Keep in sync with 04-publish-newsletter.js. Drafts installs these as standalone scripts.
// Plain Amazon links are fine in email. Affiliate-tagged links are not (Amazon
// Associates policy), and short links hide whether they carry a tag, so both are blocked.
// Returns { url, kind: "tagged" | "short" } for the first blocked link, or null.
function findBlockedAmazonLink(body) {
    const pattern = /(?:^|[\s(<[="'\x60])((?:https?:\/\/|\/\/)?(?:[a-z0-9-]+\.)*(?:(?:amazon\.[a-z]{2,3}(?:\.[a-z]{2})?|amzn\.(?:to|eu|asia|com))(?=$|[/:?#\s)\]>"',;!]|\.(?![a-z0-9-]))|a\.co\/)[^\s)\]>"'\x60]*)/gi;
    let match;
    while ((match = pattern.exec(body)) !== null) {
        const url = match[1].replace(/[.,;:!?]+$/, "");
        if (/^(?:https?:\/\/|\/\/)?(?:[a-z0-9-]+\.)*(?:amzn\.[a-z]+|a\.co)(?:[/:?#]|$)/i.test(url)) {
            return { url: url, kind: "short" };
        }
        if (/[?&;#](?:tag|ascsubtag|linkcode|linkid)=/i.test(url)) {
            return { url: url, kind: "tagged" };
        }
    }
    return null;
}

function amazonLinkMessage(found, prefix) {
    if (found.kind === "short") {
        return prefix + " an Amazon short link (" + found.url + "), which can't be checked for an affiliate tag. Use the full amazon.com link without a tag, or the related joshuapsteele.com post link.";
    }
    return prefix + " an Amazon affiliate link (" + found.url + "). Amazon doesn't allow affiliate links in email. Remove the tag, or use the related joshuapsteele.com post link.";
}

function fetchItems(url) {
    const http = HTTP.create();
    http.timeout = 30;
    const resp = http.request({
        url: url,
        method: "GET",
        headers: { "Accept": "application/feed+json, application/json" }
    });
    if (!resp.success) return { error: url + " returned " + resp.statusCode, items: [] };
    try {
        return { items: JSON.parse(resp.responseText).items || [] };
    } catch (e) {
        return { error: url + " returned invalid JSON", items: [] };
    }
}

function htmlToText(html) {
    const entities = {
        "&amp;": "&", "&lt;": "<", "&gt;": ">", "&quot;": "\"", "&#39;": "'",
        "&rsquo;": "'", "&lsquo;": "'", "&rdquo;": "\"", "&ldquo;": "\"",
        "&hellip;": "...", "&ndash;": "-", "&mdash;": "-", "&nbsp;": " "
    };
    return String(html || "")
        .replace(/<br\s*\/?>/gi, " ")
        .replace(/<\/p>\s*<p[^>]*>/gi, " ")
        .replace(/<[^>]+>/g, "")
        .replace(/&[a-z]+;|&#\d+;/gi, function (m) { return entities[m] !== undefined ? entities[m] : m; })
        .replace(/\s+/g, " ")
        .trim();
}

function excerpt(text, max) {
    if (text.length <= max) return text;
    const cut = text.substring(0, max);
    const lastSpace = cut.lastIndexOf(" ");
    return (lastSpace > max * 0.6 ? cut.substring(0, lastSpace) : cut).replace(/[\s.,;:]+$/, "") + "...";
}

function stripHashtags(text) {
    return text.replace(/(^|\s)#[\w-]+/g, "").replace(/\s+/g, " ").trim();
}

function newerThan(items, since) {
    return items
        .filter(function (it) { return it.date_published && new Date(it.date_published) >= since; })
        .sort(function (a, b) { return new Date(a.date_published) - new Date(b.date_published); });
}

function prettyDate(d) {
    const months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
    return months[d.getMonth()] + " " + d.getDate();
}

function buildIssue(feeds, since) {
    const blog  = newerThan(feeds.blog.items, since);
    const notes = newerThan(feeds.notes.items, since);
    const links = newerThan(feeds.links.items, since);

    let out = "";
    out += "---\n";
    out += "destination: newsletter\n";
    out += "subject: \"Steele Notes: [subject]\"\n";
    out += "---\n\n";
    out += "Hi friends,\n\n";
    out += "[What's on my mind: one to three short paragraphs. A thought, a question, something from home or the garage.]\n\n";

    if (blog.length) {
        out += "## New on the Blog\n\n";
        blog.forEach(function (it) {
            const summary = excerpt(htmlToText(it.summary || it.content_html), EXCERPT_MAX);
            out += "- [" + (it.title || it.url) + "](" + it.url + ")" + (summary ? ": " + summary : "") + "\n";
        });
        out += "\n";
    }

    if (notes.length) {
        out += "## Short Notes\n\n";
        notes.forEach(function (it) {
            const plain = htmlToText(it.content_html || it.content_text)
                .replace(/\s*Originally published on joshuapsteele\.com\.?\s*$/i, "");
            const text = excerpt(plain, EXCERPT_MAX);
            out += "- " + text + " ([" + prettyDate(new Date(it.date_published)) + "](" + it.url + "))\n";
        });
        out += "\n";
    }

    if (links.length) {
        out += "## Worth Your Time\n\n";
        links.forEach(function (it) {
            const target = it.external_url || it.url;
            const note = excerpt(stripHashtags(htmlToText(it.content_html || it.content_text)), EXCERPT_MAX);
            out += "- [" + (it.title || target) + "](" + target + ")" + (note ? ": " + note : "") + "\n";
        });
        out += "\n";
    }

    if (!blog.length && !notes.length && !links.length) {
        out += "[Nothing new was published since " + prettyDate(since) + ". That's fine. Lead with what's on your mind and keep it short.]\n\n";
    }

    out += "## Recs\n\n";
    out += "[Optional. Share a book, tool, habit, or recipe and why it's worth trying, or delete this section. Link directly to Bookshop.org, Libro.fm, or Buttondown and disclose paid links. Plain amazon.com links are fine, but never tagged or short Amazon links. To earn on an Amazon item, link to the related joshuapsteele.com post.]\n\n";
    out += "## A Question for You\n\n";
    out += "[One question readers can answer by hitting reply.]\n\n";
    out += "Thanks for reading,\n";
    out += "Josh\n";
    return out;
}

// ---------------------------------------------------------------------------
// Drafts entry point (skipped when this file is loaded by a test harness).
function startIssue() {
    const defaultSince = new Date();
    defaultSince.setDate(defaultSince.getDate() - DEFAULT_DAYS);
    defaultSince.setHours(0, 0, 0, 0);

    const p = Prompt.create();
    p.title = "Steele Notes: Start Issue";
    p.message = "Collect posts, notes, and links published on or after this date. (Usually the day after the last issue went out.)";
    p.addDatePicker("since", "Since", defaultSince, { mode: "date" });
    p.addButton("Build draft");
    p.addButton("Cancel", "cancel", true);

    if (!p.show() || p.buttonPressed === "cancel") {
        context.cancel();
    } else {
        const since = new Date(p.fieldValues.since);
        since.setHours(0, 0, 0, 0);

        const feeds = {
            blog:  fetchItems(FEEDS.blog),
            notes: fetchItems(FEEDS.notes),
            links: fetchItems(FEEDS.links)
        };
        const errors = [feeds.blog.error, feeds.notes.error, feeds.links.error].filter(Boolean);

        const body = buildIssue(feeds, since);
        const blockedAmazon = findBlockedAmazonLink(body);
        if (blockedAmazon) {
            app.displayErrorMessage(amazonLinkMessage(blockedAmazon, "The collected issue contains"));
            context.fail();
            return;
        }

        const d = Draft.create();
        d.content = body;
        d.addTag("newsletter");
        d.addTag("drafting");
        d.update();
        editor.load(d);

        if (errors.length) {
            app.displayWarningMessage("Draft created, but some feeds failed:\n" + errors.join("\n"));
        } else {
            app.displaySuccessMessage("Steele Notes draft ready. Fill in the [bracketed] parts.");
        }
    }
}

if (typeof Prompt !== "undefined") startIssue();

// Idea: Save to Obsidian — appends the current draft to the Idea Bank note in
// the Obsidian vault as a dated one-line idea, then tags the draft `idea` and
// archives it.
//
// Draft format:
//   The idea in one line
//   Optional extra lines become indented sub-bullets under it.
//
// Long captures (over LONG_LIMIT characters after line 1) are not copied in
// full. The Idea Bank entry gets a link back to the archived draft instead.
//
// Uses Obsidian's built-in URI scheme (obsidian://new … append=true), so no
// Obsidian plugin is needed. Works on Mac, iPhone, and iPad. On iOS, Drafts
// briefly hands off to Obsidian to write the line.
//
// If your vault has a different name on a device, change VAULT below.

const VAULT      = "joshuapsteele";
const IDEA_FILE  = "2. AREAS/WRITE/Idea Bank"; // vault-relative, no .md
const LONG_LIMIT = 400;

function ymd(d) {
    return d.getFullYear() + "-" +
        String(d.getMonth() + 1).padStart(2, "0") + "-" +
        String(d.getDate()).padStart(2, "0");
}

function buildEntry(content, uuid, now) {
    const lines = content.split("\n");
    const idea  = lines[0].replace(/^#+\s*/, "").replace(/^[-*]\s+/, "").trim();
    const rest  = lines.slice(1)
        .map(function (l) { return l.trim().replace(/^[-*]\s+/, ""); })
        .filter(function (l) { return l.length > 0; });

    let entry = "- " + ymd(now) + ": " + idea + "\n";
    const restLength = rest.join(" ").length;
    if (restLength > LONG_LIMIT) {
        entry += "    - Full capture in Drafts: [open](drafts://open?uuid=" + uuid + ")\n";
    } else {
        rest.forEach(function (l) { entry += "    - " + l + "\n"; });
    }
    return entry;
}

function buildURL(entry) {
    return "obsidian://new" +
        "?vault="   + encodeURIComponent(VAULT) +
        "&file="    + encodeURIComponent(IDEA_FILE) +
        "&content=" + encodeURIComponent(entry) +
        "&append=true&silent=true";
}

const raw = draft.content.trim();
if (!raw) {
    app.displayErrorMessage("Draft is empty.");
    context.cancel();
} else {
    const entry = buildEntry(raw, draft.uuid, new Date());
    const ok = app.openURL(buildURL(entry), false);
    if (ok) {
        if (!draft.hasTag("idea")) draft.addTag("idea");
        draft.isArchived = true;
        draft.update();
        app.displaySuccessMessage("Saved to Idea Bank.");
    } else {
        app.displayErrorMessage("Couldn't open Obsidian. Is the vault named \"" + VAULT + "\" on this device?");
        context.fail();
    }
}

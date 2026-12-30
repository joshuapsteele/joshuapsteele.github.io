// Photo: Add to Post — picks photos, uploads them to static/images/blog/ in
// joshuapsteele/joshuapsteele.github.io, and inserts the Markdown at the cursor.
//
// Drafts scripts can't read image files, so a small Apple Shortcut named
// "Blog Photos" picks, shrinks, and converts the photos, then puts them on the
// clipboard as Base64 text, one photo per line. README.md has the setup steps.
//
// Uploading makes a photo public right away, even if the post is never published.
// Photos that still contain GPS location data are refused.
//
// Run it again if Drafts stops waiting: photos already on the clipboard are used
// without opening the Shortcut a second time.

const SHORTCUT_NAME = "Blog Photos";
const REPO = "joshuapsteele/joshuapsteele.github.io";
const FOLDER = "images/blog/";
const MAX_BASE64 = 2800000; // about 2 MB per photo

// ---------- Inline helpers (kept in sync with 00-shared-helpers.js) ----------
function getCred(name, fieldKey, fieldLabel, isPassword) {
    const c = Credential.create(name, "Enter your " + fieldLabel);
    if (isPassword) c.addPasswordField(fieldKey, fieldLabel);
    else c.addTextField(fieldKey, fieldLabel);
    c.authorize();
    const v = c.getValue(fieldKey);
    if (!v) { app.displayErrorMessage("Credential '" + name + "' missing."); context.fail(); return null; }
    return v;
}
function slugify(s, maxLen) {
    if (!maxLen) maxLen = 60;
    let slug = String(s).toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-+|-+$/g, "");
    if (slug.length <= maxLen) return slug;
    const truncated = slug.substring(0, maxLen);
    const lastHyphen = truncated.lastIndexOf("-");
    if (lastHyphen > maxLen * 0.5) return truncated.substring(0, lastHyphen);
    return truncated.replace(/-+$/g, "");
}
// -----------------------------------------------------------------------------

function photosFrom(text) {
    const lines = String(text || "").split(/\s+/).filter(Boolean);
    // Every JPEG starts with FF D8 FF, which is "/9j/" in Base64.
    return lines.length && lines.every(function (l) { return l.indexOf("/9j/") === 0; }) ? lines : [];
}

// Decode only the start of the file; JPEG metadata comes before the picture.
function decodeStart(b64, maxChars) {
    const abc = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
    const out = [];
    let bits = 0, count = 0;
    for (let i = 0; i < Math.min(b64.length, maxChars); i++) {
        const v = abc.indexOf(b64[i]);
        if (v < 0) break;
        bits = ((bits << 6) | v) & 0xffffff;
        count += 6;
        if (count >= 8) { count -= 8; out.push((bits >> count) & 255); }
    }
    return out;
}

// True when the Exif block has a GPS section (tag 0x8825).
function hasLocation(b64) {
    const d = decodeStart(b64, 400000);
    let p = 2;
    while (p + 4 < d.length && d[p] === 0xff && d[p + 1] !== 0xda) {
        const size = d[p + 2] * 256 + d[p + 3];
        const isExif = d[p + 1] === 0xe1 &&
            String.fromCharCode.apply(null, d.slice(p + 4, p + 8)) === "Exif";
        if (isExif) {
            const t = p + 10;
            const little = d[t] === 0x49;
            const u16 = function (o) { return little ? d[o] + d[o + 1] * 256 : d[o] * 256 + d[o + 1]; };
            const u32 = function (o) {
                return little ? u16(o) + u16(o + 2) * 65536 : u16(o) * 65536 + u16(o + 2);
            };
            const ifd = t + u32(t + 4);
            for (let i = 0; i < u16(ifd); i++) {
                if (u16(ifd + 2 + i * 12) === 0x8825) return true;
            }
        }
        p += 2 + size;
    }
    return false;
}

function pickPhotos() {
    const waiting = photosFrom(app.getClipboard());
    if (waiting.length) return waiting;
    const cb = CallbackURL.create();
    cb.baseURL = "shortcuts://x-callback-url/run-shortcut";
    cb.addParameter("name", SHORTCUT_NAME);
    cb.open();
    if (cb.status === "cancelled") return [];
    return photosFrom(app.getClipboard());
}

function askAbout(index, total) {
    const p = Prompt.create();
    p.title = total > 1 ? "Photo " + (index + 1) + " of " + total : "Add photo";
    p.message = "Describe the photo for someone who can't see it. The filename comes from this too.\n\nUploading makes the photo public right away.";
    p.addTextField("alt", "Description", "", { placeholder: "Knipex Cobra XS gripping a drain nut" });
    p.addButton("Upload");
    p.addButton("Skip", "skip");
    if (!p.show() || p.buttonPressed === "skip") return null;
    return (p.fieldValues.alt || "").replace(/[\[\]\s]+/g, " ").trim();
}

// Uploads without a sha, so GitHub refuses (422) instead of replacing a photo.
function upload(b64, alt, token) {
    const base = slugify(alt, 50) || "photo";
    let resp = null;
    for (let n = 1; n <= 20; n++) {
        const file = FOLDER + base + (n > 1 ? "-" + n : "") + ".jpg";
        const http = HTTP.create();
        http.timeout = 90;
        resp = http.request({
            url: "https://api.github.com/repos/" + REPO + "/contents/static/" + file,
            method: "PUT",
            headers: {
                "Authorization": "Bearer " + token,
                "Accept": "application/vnd.github.v3+json",
                "Content-Type": "application/json"
            },
            data: { message: "Add photo: " + alt, content: b64, branch: "main" }
        });
        if (resp.statusCode === 201) return { url: "https://joshuapsteele.com/" + file };
        if (resp.statusCode !== 422) break;
    }
    return { error: "GitHub " + resp.statusCode + ":\n" + (resp.responseText || "").substring(0, 300) };
}

function insertAt(text, position, block) {
    const before = text.substring(0, position).replace(/\s+$/, "");
    const after = text.substring(position).replace(/^\s+/, "");
    return (before ? before + "\n\n" : "") + block + "\n\n" + after;
}

function main() {
    // Remember the cursor before leaving Drafts.
    const inEditor = editor.draft && editor.draft.uuid === draft.uuid;
    const range = inEditor ? editor.getSelectedRange() : null;
    const position = range ? range[0] + range[1] : draft.content.length;

    const photos = pickPhotos();
    if (!photos.length) {
        app.displayWarningMessage("No photos found. Check that the \"" + SHORTCUT_NAME + "\" Shortcut finished, then try again.");
        context.cancel();
        return;
    }
    if (photos.some(hasLocation)) {
        app.setClipboard("");
        app.displayErrorMessage("Stopped: a photo still contains its location. Turn off Preserve Metadata in the \"" + SHORTCUT_NAME + "\" Shortcut.");
        context.fail();
        return;
    }
    if (photos.some(function (b) { return b.length > MAX_BASE64; })) {
        app.setClipboard("");
        app.displayErrorMessage("Stopped: a photo is over 2 MB. Check the resize step in the \"" + SHORTCUT_NAME + "\" Shortcut.");
        context.fail();
        return;
    }

    const token = getCred("GitHub Blog Token", "token", "GitHub Personal Access Token", true);
    if (!token) return;

    const added = [];
    let error = null;
    for (let i = 0; i < photos.length && !error; i++) {
        const alt = askAbout(i, photos.length);
        if (alt === null) continue;
        if (!alt) { error = "Photo " + (i + 1) + " needs a description."; break; }
        const result = upload(photos[i], alt, token);
        if (result.error) error = result.error;
        else added.push("![" + alt + "](" + result.url + ")");
    }

    // Save what did upload, even if a later photo failed.
    if (added.length) {
        draft.content = insertAt(draft.content, position, added.join("\n\n"));
        draft.update();
    }
    app.setClipboard("");
    if (error) {
        app.displayErrorMessage(added.length + " added, then stopped.\n" + error);
        context.fail();
    } else if (added.length) {
        app.displaySuccessMessage(added.length + (added.length === 1 ? " photo added." : " photos added."));
    }
}

main();

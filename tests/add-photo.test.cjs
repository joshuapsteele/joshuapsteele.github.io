const {test} = require('node:test');
const assert = require('node:assert/strict');
const vm = require('node:vm');
const fs = require('node:fs');

const script = fs.readFileSync('drafts-actions/09-add-photo.js', 'utf8');

// Minimal JPEG start: SOI, optional Exif block with one tag, start of scan.
function jpeg(tag, little = false) {
  const u16 = n => little ? [n & 255, n >> 8] : [n >> 8, n & 255];
  const u32 = n => little ? [...u16(n), 0, 0] : [0, 0, ...u16(n)];
  const exif = tag ? [...Buffer.from('Exif\0\0'), ...Buffer.from(little ? 'II' : 'MM'), ...u16(42), ...u32(8), ...u16(1), ...u16(tag), ...u16(4), ...u32(1), ...u32(26), ...u32(0)] : [];
  const block = tag ? [0xff, 0xe1, 0, exif.length + 2, ...exif] : [0xff, 0xe0, 0, 4, 1, 1];
  return Buffer.from([0xff, 0xd8, ...block, 0xff, 0xda, 0, 2, 1, 2, 3, 4]).toString('base64');
}

function run({photos, clipboard = '', content = 'Title\n\nBefore.\n\nAfter.', cursor, alts = ['A red wrench'], statuses = [], inEditor = true}) {
  const state = {clipboard, requests: [], errors: [], opened: 0, outcome: 'ok'};
  const draft = {uuid: '1', content, update() {state.saved = this.content;}};
  vm.runInNewContext(script, {
    draft, console,
    editor: {draft: {uuid: inEditor ? '1' : '2'}, getSelectedRange: () => [cursor ?? content.length, 0]},
    app: {
      getClipboard: () => state.clipboard, setClipboard: text => {state.clipboard = text;},
      displayErrorMessage: m => state.errors.push(m), displayWarningMessage: m => state.errors.push(m), displaySuccessMessage() {},
    },
    context: {fail() {state.outcome = 'fail';}, cancel() {state.outcome = 'cancel';}},
    CallbackURL: {create: () => ({addParameter() {}, open() {state.opened++; state.clipboard = (photos || []).join('\n'); this.status = 'success';}})},
    Credential: {create: () => ({addPasswordField() {}, addTextField() {}, authorize() {}, getValue: () => 'test-token'})},
    Prompt: {create: () => ({addTextField() {}, addButton() {}, show() {const alt = alts.shift(); this.buttonPressed = alt === null ? 'skip' : 'Upload'; this.fieldValues = {alt}; return true;}})},
    HTTP: {create: () => ({request(r) {state.requests.push(r); return {statusCode: statuses.shift() || 201, responseText: 'details'};}})},
  });
  return state;
}

test('uploads a photo and inserts it at the cursor', () => {
  const s = run({photos: [jpeg()], cursor: 'Title\n\nBefore.'.length});
  assert.equal(s.requests.length, 1);
  assert.match(s.requests[0].url, /contents\/static\/images\/blog\/a-red-wrench\.jpg$/);
  assert.equal(s.requests[0].data.content, jpeg());
  assert.equal(s.saved, 'Title\n\nBefore.\n\n![A red wrench](https://joshuapsteele.com/images/blog/a-red-wrench.jpg)\n\nAfter.');
  assert.equal(s.clipboard, '');
});

test('refuses photos with location data before uploading anything', () => {
  for (const little of [false, true]) {
    const s = run({photos: [jpeg(), jpeg(0x8825, little)]});
    assert.equal(s.requests.length, 0);
    assert.equal(s.outcome, 'fail');
    assert.match(s.errors[0], /location/);
  }
  assert.equal(run({photos: [jpeg(0x0112)]}).requests.length, 1);
});

test('never replaces an existing photo', () => {
  const s = run({photos: [jpeg()], statuses: [422, 201]});
  assert.match(s.requests[1].url, /a-red-wrench-2\.jpg$/);
  assert.ok(s.requests.every(r => !('sha' in r.data)));
  assert.match(s.saved, /a-red-wrench-2\.jpg/);
});

test('keeps uploaded photos when a later one fails', () => {
  const s = run({photos: [jpeg(), jpeg()], alts: ['One', 'Two'], statuses: [201, 500]});
  assert.match(s.saved, /one\.jpg/);
  assert.doesNotMatch(s.saved, /two\.jpg/);
  assert.equal(s.outcome, 'fail');
});

test('reuses waiting photos, supports skipping, and ignores other clipboard text', () => {
  const waiting = run({clipboard: jpeg() + '\n' + jpeg(), alts: [null, 'Two']});
  assert.equal(waiting.opened, 0);
  assert.equal(waiting.requests.length, 1);
  const none = run({photos: [], clipboard: 'some copied text'});
  assert.equal(none.opened, 1);
  assert.equal(none.outcome, 'cancel');
  assert.equal(none.saved, undefined);
});

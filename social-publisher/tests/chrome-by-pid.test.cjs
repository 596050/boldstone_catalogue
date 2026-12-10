const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');
const vm = require('node:vm');

const source = fs.readFileSync(path.join(__dirname, '..', 'chrome-by-pid.js'), 'utf8');

function browserFixture(mode = 'normal', confirmedWindows = [2]) {
    const executed = [];
    const tab = {id: () => '3', url: () => 'about:blank', loading: () => false, title: () => '',
        execute: request => { executed.push(request.javascript); return 'readback'; }};
    const win = {id: () => '2', mode: () => mode, activeTab: () => tab,
        tabs: {id: () => ['3'], byId: () => tab}};
    const windows = Object.assign(() => [win], {0: win, id: () => ['2'], byId: () => win});
    const browser = {windows, version: () => 'test'};
    const context = {
        ObjC: {import() {}, unwrap: x => x},
        $: {NSRunningApplication: {runningApplicationWithProcessIdentifier: pid =>
                pid === 42 ? {bundleIdentifier: 'com.google.Chrome'} : null},
            NSWorkspace: {sharedWorkspace: {frontmostApplication: {bundleIdentifier: 'com.google.Chrome'}}},
            NSString: {stringWithContentsOfFileEncodingError: () => 'payload'}},
        Application(pid) { assert.equal(pid, 42); return browser; }
    };
    const run = vm.runInNewContext(source + '\nrun', context);
    context.processWindowIds = () => confirmedWindows;
    return {run, executed, context};
}

test('an empty or different process cannot borrow a sibling browser window', () => {
    const empty = browserFixture('normal', []);
    empty.context.Application = () => assert.fail('JXA must not open a sibling browser');
    assert.deepEqual(JSON.parse(empty.run(['42', 'inventory'])).windows, []);
    assert.throws(() => empty.run(['42', 'fast', '2', '3', 'about:blank', 'file']), /CHROME_WINDOW_NOT_FOUND/);
    const sibling = browserFixture('normal', [99]);
    assert.throws(() => sibling.run(['42', 'fast', '2', '3', 'about:blank', 'file']), /CHROME_PROCESS_MISMATCH/);
    assert.deepEqual(sibling.executed, []);
});

test('a closed tab is reported as absent and a stopped process stays stopped', () => {
    const {run, executed} = browserFixture();
    assert.equal(JSON.parse(run(['42', 'tab-state', '2', '99'])).windows[0].tabs.length, 0);
    assert.equal(JSON.parse(run(['43', 'inventory'])).chrome_running, false);
    assert.deepEqual(executed, []);
});

test('the PID transport checks foreground, normal mode and URL before executing', () => {
    const {run, executed} = browserFixture();
    for (const op of ['execute', 'fast']) {
        assert.throws(() => run(['42', op, '2', '3', 'about:blank', 'file']), /FOREGROUND_TAB_PAUSED/);
    }
    assert.throws(() => run(['42', 'inspect', '2', '3', 'https://example.com/', 'file']), /TAB_NAVIGATED_EXTERNALLY/);
    assert.throws(() => browserFixture('incognito').run(['42', 'inspect', '2', '3', 'about:blank', 'file']), /NORMAL_PROFILE_REQUIRED/);
    assert.deepEqual(executed, []);
});

test('an exact background operation returns the native result with both focus stamps', () => {
    const {run, executed, context} = browserFixture();
    context.$.NSWorkspace.sharedWorkspace.frontmostApplication.bundleIdentifier = 'com.apple.finder';
    const result = JSON.parse(run(['42', 'fast', '2', '3', 'about:blank', 'file']));
    assert.deepEqual(executed, ['payload']);
    assert.equal(result.result_json, 'readback');
    assert.equal(result.before.active_tabs['2'], 3);
    assert.deepEqual(result.before, result.after);
});

// JXA adapter for the same public Chrome scripting commands as chrome.applescript.
// A process ID distinguishes the signed-in browser from other running Chrome instances.
ObjC.import("AppKit");
ObjC.import("Foundation");

function foregroundBundle() {
    return ObjC.unwrap($.NSWorkspace.sharedWorkspace.frontmostApplication.bundleIdentifier);
}

function fourCharCode(text) {
    return [...text].reduce((code, char) => code * 256 + char.charCodeAt(0), 0);
}

function objectSpecifier(wantedClass, keyForm, selector, container) {
    const Descriptor = $.NSAppleEventDescriptor;
    const spec = Descriptor.recordDescriptor;
    spec.setDescriptorForKeyword(Descriptor.descriptorWithTypeCode(fourCharCode(wantedClass)), fourCharCode("want"));
    spec.setDescriptorForKeyword(Descriptor.descriptorWithEnumCode(fourCharCode(keyForm)), fourCharCode("form"));
    spec.setDescriptorForKeyword(selector, fourCharCode("seld"));
    spec.setDescriptorForKeyword(container, fourCharCode("from"));
    return spec.coerceToDescriptorType(fourCharCode("obj "));
}

// Application(pid) can resolve a sibling Chrome instance. Ask the actual PID for
// "id of every window" with a process-addressed, read-only Apple event first.
function processWindowIds(pid) {
    const Descriptor = $.NSAppleEventDescriptor;
    const all = Descriptor.descriptorWithDescriptorTypeData(fourCharCode("abso"),
        Descriptor.descriptorWithTypeCode(fourCharCode("all ")).data);
    const windows = objectSpecifier("cwin", "indx", all, Descriptor.nullDescriptor);
    const ids = objectSpecifier("prop", "prop", Descriptor.descriptorWithTypeCode(fourCharCode("ID  ")), windows);
    const request = Descriptor.appleEventWithEventClassEventIDTargetDescriptorReturnIDTransactionID(
        fourCharCode("core"), fourCharCode("getd"), Descriptor.descriptorWithProcessIdentifier(pid), -1, 0);
    request.setParamDescriptorForKeyword(ids, fourCharCode("----"));
    const reply = request.sendEventWithOptionsTimeoutError(0x13, 5, null); // Wait for reply, never interact.
    if (!reply || reply.isNil()) throw Error("CHROME_PROCESS_UNVERIFIED");
    const result = reply.paramDescriptorForKeyword(fourCharCode("----"));
    if (Number(result.descriptorType) !== fourCharCode("list")) throw Error("CHROME_PROCESS_UNVERIFIED");
    const windowIds = Array.from({length: Number(result.numberOfItems)}, (_, index) =>
        Number(ObjC.unwrap(result.descriptorAtIndex(index + 1).stringValue)));
    if (windowIds.some(id => !Number.isSafeInteger(id) || id <= 0)) throw Error("CHROME_PROCESS_UNVERIFIED");
    return windowIds;
}

function inventory(browser, windowId, tabId) {
    const windows = browser.windows().map(win => {
        const ids = windowId === undefined || String(win.id()) === windowId ? win.tabs.id() : [];
        const tabs = ids.filter(id => tabId === undefined || String(id) === tabId).map(id => {
            const tab = win.tabs.byId(String(id));
            const row = {tab_id: Number(id), url: tab.url(), loading: tab.loading()};
            if (tabId === undefined) row.title = tab.title();
            return row;
        });
        return {window_id: Number(win.id()), active_tab_id: Number(win.activeTab().id()), mode: win.mode(), tabs};
    });
    return {chrome_running: true, chrome_version: browser.version(), frontmost: foregroundBundle(), windows};
}

function targetStamp(browser, win, tab) {
    return {frontmost: foregroundBundle(), front_window_id: Number(browser.windows[0].id()),
            active_tabs: {[String(win.id())]: Number(win.activeTab().id())}, tab_url: tab.url()};
}

function run(argv) {
    const [pidText, operation, windowId, tabId, expectedURL, payloadPath] = argv;
    const pid = Number(pidText);
    if (!Number.isSafeInteger(pid) || pid <= 0) throw Error("INVALID_CHROME_PID");
    const process = $.NSRunningApplication.runningApplicationWithProcessIdentifier(pid);
    if (!process || ObjC.unwrap(process.bundleIdentifier) !== "com.google.Chrome") {
        if (operation === "inventory") {
            return JSON.stringify({chrome_running: false, windows: [], frontmost: foregroundBundle()});
        }
        throw Error("CHROME_NOT_RUNNING");
    }
    const confirmed = processWindowIds(pid);
    if (!confirmed.length) {
        if (operation === "inventory" || operation === "tab-state") {
            return JSON.stringify({chrome_running: true, windows: [], frontmost: foregroundBundle()});
        }
        throw Error("CHROME_WINDOW_NOT_FOUND");
    }
    const browser = Application(pid);
    const observed = browser.windows.id().map(Number);
    if (observed.length !== confirmed.length || confirmed.some(id => !observed.includes(id))) {
        throw Error("CHROME_PROCESS_MISMATCH");
    }
    if (operation === "inventory") return JSON.stringify(inventory(browser));
    if (operation === "tab-state") return JSON.stringify(inventory(browser, windowId, tabId));
    if (!["inspect", "execute", "fast"].includes(operation)) throw Error("UNSUPPORTED_OPERATION");
    if (!confirmed.includes(Number(windowId))) throw Error("CHROME_WINDOW_NOT_FOUND");

    const win = browser.windows.byId(windowId);
    if (win.mode() !== "normal") throw Error("NORMAL_PROFILE_REQUIRED");
    const tab = win.tabs.byId(tabId);
    const before = targetStamp(browser, win, tab);
    if (before.tab_url !== expectedURL) throw Error("TAB_NAVIGATED_EXTERNALLY");
    if (operation !== "inspect" && before.frontmost === "com.google.Chrome" &&
        before.front_window_id === Number(windowId) && before.active_tabs[windowId] === Number(tabId)) {
        throw Error("FOREGROUND_TAB_PAUSED");
    }
    const source = ObjC.unwrap($.NSString.stringWithContentsOfFileEncodingError(payloadPath, $.NSUTF8StringEncoding, null));
    if (typeof source !== "string" || !source.length) throw Error("PAYLOAD_UNAVAILABLE");
    const result = tab.execute({javascript: source});
    if (operation === "fast") {
        return JSON.stringify({result_json: result, before, after: targetStamp(browser, win, tab)});
    }
    return result;
}

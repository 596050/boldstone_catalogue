"""Reserve blank tabs in the user's spare window once it is behind another Chrome window.

Uses only reserve-background-tabs.applescript, which never activates Chrome, never
creates windows and pauses if the user's foreground changes. Retries with a new receipt.
"""
import json
import subprocess
import sys
import time

from batch_chrome import CONFIG, OUT, ROOT, BatchChrome, PUBDIR
from settings import Settings

SPARE, WANTED = int(sys.argv[1]), int(sys.argv[2])
SCRIPT = ROOT / 'social-publisher' / 'reserve-background-tabs.applescript'
chrome = BatchChrome(Settings(CONFIG), PUBDIR)


def confirmed_open():
    inventory = chrome.inventory()
    window = next((w for w in inventory['windows'] if w['window_id'] == SPARE), None)
    if window is None:
        return None, inventory
    open_blank = {t['tab_id'] for t in window['tabs'] if t['url'] == 'about:blank' and t['tab_id'] != window['active_tab_id']}
    mine = set()
    for path in OUT.glob('reservation-spare-*.json'):
        for tab in json.loads(path.read_text()).get('created_tabs', []):
            if tab.get('target_remained_background') is True and tab.get('url') == 'about:blank' and int(tab['window_id']) == SPARE:
                mine.add(int(tab['tab_id']))
    return mine & open_blank, inventory


deadline = time.monotonic() + 1800
attempt = len(list(OUT.glob('reservation-spare-*.json')))
while time.monotonic() < deadline:
    have, inventory = confirmed_open()
    if have is None:
        print(json.dumps({'status': 'SPARE_WINDOW_CLOSED'}))
        sys.exit(2)
    if len(have) >= WANTED:
        print(json.dumps({'status': 'RESERVED', 'tabs': sorted(have)}))
        sys.exit(0)
    if inventory['windows'][0]['window_id'] == SPARE:
        time.sleep(4)  # the spare window is still Chrome's front window
        continue
    attempt += 1
    receipt = OUT / ('reservation-spare-%d.json' % attempt)
    run = subprocess.run(['/usr/bin/osascript', str(SCRIPT), str(SPARE), str(WANTED - len(have)), str(receipt)],
                         capture_output=True, text=True, timeout=180)
    print(json.dumps({'attempt': attempt, 'requested': WANTED - len(have), 'exit': run.returncode,
                      'error': run.stderr.strip()[-200:]}), flush=True)
    time.sleep(4)
print(json.dumps({'status': 'TIMED_OUT', 'confirmed': len(confirmed_open()[0] or [])}))
sys.exit(3)

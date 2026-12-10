"""Shared setup for this batch: batch-local bindings/evidence, shared outbox and upload helper."""
import json
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
STATE = ROOT / 'social-publisher' / 'state'      # shared outbox, intent ledger and upload helper
PUBDIR = OUT / 'publisher'                         # this batch's tab bindings, evidence and focus audit
CONFIG = OUT / 'config' / 'profiles.json'          # the calibrated 8 December workflows
sys.path.insert(0, str(ROOT / 'social-publisher'))

from google_fast import GoogleFastChrome  # noqa: E402
from upload_bridge import UploadClient     # noqa: E402

ORDER = ['boldstone_google_business_profile', 'sally_linkedin', 'boldstone_threads', 'boldstone_facebook', 'boldstone_instagram']
BINDINGS = ORDER + ['verification']


class BatchChrome(GoogleFastChrome):
    """The helper's pairing token and request queue live in the shared state directory."""

    def upload(self, *args, **kwargs):
        if self.upload_client is None:
            self.upload_client = UploadClient(STATE)
        return super().upload(*args, **kwargs)


def reserved_blanks():
    """Every confirmed background blank from this batch's reservation receipts, in creation order."""
    tabs = []
    for path in sorted(OUT.glob('reservation*.json')):
        receipt = json.loads(path.read_text())
        for tab in receipt.get('created_tabs', []):
            if tab.get('url') == 'about:blank' and tab.get('target_remained_background') is True:
                tabs.append({'window_id': int(tab['window_id']), 'tab_id': int(tab['tab_id']), 'receipt': path.name})
    return tabs

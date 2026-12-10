import tempfile
import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from chrome import Chrome
from common import Hold
from settings import Settings


class ReservedTabs(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.directory = Path(temp.name)
        self.chrome = Chrome(Settings(), self.directory)
        self.previous = {'window_id': 8, 'tab_id': 10, 'step': 0, 'dirty': False}
        self.chrome.bindings['verification'] = self.previous.copy()
        self.chrome.bindings['sally_linkedin'] = {'window_id': 8, 'tab_id': 11}
        self.window = {'window_id': 8, 'active_tab_id': 12, 'mode': 'normal', 'tabs': [
            {'tab_id': 11, 'url': 'about:blank'}, {'tab_id': 12, 'url': 'about:blank'},
            {'tab_id': 14, 'url': 'https://www.google.com/'}, {'tab_id': 15, 'url': 'about:blank'}]}
        state = {'chrome_running': True, 'frontmost': 'com.apple.finder', 'windows': [self.window]}
        self.chrome.inventory = lambda: state
        self.chrome.state_for = lambda binding: state
        self.receipt = {'state': 'RESERVED', 'created_tabs': [
            {'window_id': 8, 'tab_id': tab_id, 'url': 'about:blank', 'target_remained_background': True}
            for tab_id in (11, 12, 13, 14, 15)]}

    def test_replacement_skips_bound_selected_missing_and_navigated_tabs(self):
        replacement = self.chrome.replace_closed_tab('verification', self.receipt)
        self.assertEqual(replacement['tab_id'], 15)
        saved = Chrome(Settings(), self.directory).bindings
        self.assertEqual(saved['verification'], replacement)
        self.assertEqual(saved['sally_linkedin']['tab_id'], 11)

    def test_existing_tab_is_preserved_even_if_the_user_moved_it(self):
        self.window['tabs'].append({'tab_id': 10, 'url': 'about:blank'})
        self.chrome.bindings['verification']['window_id'] = 7
        with self.assertRaises(Hold) as caught:
            self.chrome.replace_closed_tab('verification', self.receipt)
        self.assertEqual(caught.exception.code, 'RESERVED_TAB_STILL_OPEN')
        self.assertEqual(self.chrome.bindings['verification']['tab_id'], 10)

    def test_closed_dirty_composer_requires_inspection(self):
        self.chrome.bindings['boldstone_instagram'] = dict(self.previous, dirty=True)
        with self.assertRaises(Hold) as caught:
            self.chrome.replace_closed_tab('boldstone_instagram', self.receipt)
        self.assertEqual(caught.exception.code, 'DRAFT_NEEDS_INSPECTION')
        self.assertEqual(self.chrome.bindings['boldstone_instagram']['tab_id'], 10)

    def test_incomplete_reservation_and_exhausted_spares_preserve_the_binding(self):
        for receipt, code in [(dict(self.receipt, state='CREATING'), 'TAB_RESERVATION_INCOMPLETE'),
                              (dict(self.receipt, created_tabs=self.receipt['created_tabs'][:-1]), 'NO_RESERVED_BLANK_AVAILABLE')]:
            with self.subTest(code=code), self.assertRaises(Hold) as caught:
                self.chrome.replace_closed_tab('verification', receipt)
            self.assertEqual(caught.exception.code, code)
            self.assertEqual(self.chrome.bindings['verification'], self.previous)

    def test_process_selection_routes_read_and_audited_commands_to_the_same_pid(self):
        pid_chrome = Chrome(Settings(), self.directory, chrome_pid=1234)
        normal = pid_chrome.script_command('chrome.applescript', ['tab-state', 8, 15])
        fast = pid_chrome.script_command('google-fast.applescript', [8, 15, 'about:blank', '/tmp/payload'])
        self.assertEqual(normal[1:3], ['-l', 'JavaScript'])
        self.assertEqual(normal[3:5], fast[3:5])
        self.assertEqual(normal[4:], ['1234', 'tab-state', '8', '15'])
        self.assertEqual(fast[5:], ['fast', '8', '15', 'about:blank', '/tmp/payload'])
        self.assertTrue(self.chrome.script_command('chrome.applescript', ['inventory'])[1].endswith('chrome.applescript'))

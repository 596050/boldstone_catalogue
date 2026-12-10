# Boldstone background social publisher

AppleScript entry point and a Python 3.9+ standard-library supervisor for the
**existing normal Google Chrome application**, using its signed-in sessions.
Facebook and Instagram post separately through Meta Business Suite; LinkedIn
posts through Sally Price’s normal composer. Threads uses the signed-in
`boldstonesculpture` account at threads.com. Accounts, routes, exact controls
and recovery workflows are editable JSON. There are no browser-profile copies,
social API tokens, browser debugging ports or Python dependencies to install.

`reserve-background-tabs.applescript` can reserve blank tabs when the browser
connector is unavailable. It uses an existing normal Chrome window that is
currently behind the user's window. It never creates or shows a window and
never calls Chrome's native URL setter. Only the selection caused by inserting
its own new tab is restored inside that still-background window; a changed
foreground window, application or user-selected tab pauses the operation.
The JSON receipt records every created tab and verifies that all window
selections were preserved. Existing receipt files are refused so an interrupted
reservation must be inspected before retrying. The publisher then navigates
these exact tab IDs in place and retains its usual ownership and focus checks.

Google Business Profile Updates are supported by
`workflows/google_business_profile.json` and `google_business.py`. Their original
image uploads use the background AppleScript file-input path. A Google target
supplies its full description and an exact HTTPS `purchase_url`. The optional
`button_label` is **Buy** by default or **Learn more** for an older commission,
installation or project without an individual shop page. Its profile config contains the verified numeric `location_id`, native
manager URLs, allowed purchase hosts, a 1,500-character limit and a 5 MB media
limit. SVG photo previews must decode successfully and match the job and source
hash before Post is enabled by the supervisor.

The Google manager check requires the exact description in its published
inventory, a **Published** status and one stable location/post ID. A separate
inspection then checks the saved description, loaded photograph and exact action button
destination. Google receipts link to that unique Business Profile post record;
these are managed-record links rather than customer-facing share links.
Every inventory readback refreshes the independent reader, including when its
URL is unchanged. Repeated menu attributes for the same post ID are accepted;
different native IDs or multiple matching cards remain ambiguous.
Pending or rejected posts retain their original intent for read-only
reconciliation and are never reported as published or submitted again.
An intact original composer can finish its first Post after an interrupted
pre-click check. `resume_unattempted` requires the committed original upload,
unchanged original blob URL, job, profile, caption and native submission marker
to prove that this script has not clicked Post in that same document. It checks
the independently loaded native inventory for an existing record and records
that check's limited scope. The absent atomic marker in the unchanged
original document is the basis for this first click. The original publish
intent remains; a separate proof-bound resume event precedes the first click.
A clicked marker, reloaded document or changed upload blocks this recovery.
Its first actual click receives a new bounded window of read-only checks;
verification counters remain cumulative and the original intent is retained.
The catch-up can release an exact retained create form only after inspecting
the saved server record's full description, loaded media and action destination.
Its hash-bound hold receipt lets unrelated posts continue. A held record still
needs a later Published readback and is excluded from completion totals.
For video processing, the catch-up can instead preserve Google's exact inspected
processing-placeholder image, native Pending record, saved description and
destination, and the original committed video upload proof. This explicitly
records `loaded_saved_video_verified: false`; it never satisfies publication
verification. Original video files remain intact for subsequent readback.

`google_public.py` also verifies individual Google post views when the manager
cannot reopen a saved video or load older pages. Calibration binds the visible
business feature and native post IDs to the configured location and profile
hash. It checks the exact rendered article, author, full caption and action.
It fetches only the native media URL shown on that article; ffprobe and ffmpeg
verify video metadata and decode the complete film without browser focus or
audio. A stale article under a changed URL, missing post, rejected post, changed
profile or mismatched media cannot pass. `reconcile-google-public` exposes this
read-only path with an explicit context file and existing native post ID.

A caption revision of a concretely rejected existing Google post uses a
separate `GOOGLE_REJECTED_REVISION_INTENT`. Its proof binds the original rejected
card, caption, photo hash, profile and exact native post ID. It never changes the
frozen job payload or creates a replacement post. Readback uses the recorded
revised caption and exact same post ID; an unconfirmed edit remains unconfirmed.

The sculpture-history catch-up also uses a frozen Google video workflow. MP4
jobs require that workflow, verified metadata of up to 30 seconds and at least
720p, and the same 5 MB delivery limit. A loaded native video must match its
duration, aspect ratio and input hash before Post; a photograph cannot satisfy
that guard. Verification then reopens the saved Google record and checks its
loaded video, full caption, Published status and exact action destination.
Video receipts use `video_verified`, separately from photo receipts.

The [history review](../outputs/google-social-catchup-20261120/history-review.html)
tracks the current catch-up. Original short films are preserved. Longer films
are delivered as complete, numbered sequences of clips, with original masters,
conversion commands, hashes and frame counts retained. One public reel exposes
only its Instagram watch page; its counterpart is explicitly labelled as an
archive still with the original reel link. The video batch uses its own frozen
account configuration and two separately reserved existing background tabs,
while retaining the shared durable outbox and never replaying Post.

Google's Buy-link field needs its focus/input/blur sequence before its native
controller accepts the URL. A visible value alone is insufficient: the ready
guard also checks the browser's URL validity and rejects Google's error flag.
New valid forms may omit that flag; a corrected form can explicitly set it false.
For a saved, specific **A link is required for this button** client-side rejection, the
explicit `repair-google-link-validation` command checks the exact rejected
form evidence, the same live rejection, the unchanged owned job and the fresh
inventory's absence of that post before permitting a correction. It preserves the original publish
intent and records a separate correction intent and page marker for that exact
rejection. The same rejection cannot be retried, and each delivery allows at
most two proven corrections. A timeout or missing inventory row alone never
permits this action. Native URL editing uses Chrome's `insertText` editing path.

Use canonical Google manager URLs without embedded-frame query parameters.
Full navigation to the saved editor is deliberate: its internal SPA links can
otherwise expect a surrounding Google Search parent frame. The verified post
record is checked before a completed standalone composer is released.

Google preparation uses `google_fast.py` and `google-fast.applescript` to check
the exact normal Chrome tab and record its background state within one native
operation. Read-only inspections retain the standard URL and window-mode
checks. The final Post action and explicit validation corrections always use the
standard publishing bridge and durable intent guard. Facebook and LinkedIn
continue through their existing bridge. This reduces repeated state queries
during large Google catch-ups without adding browser permissions or a new
signed-in browser instance.

The latest regular batch across all four platforms started on 19 November and completed on 20 November 2026:
**five posts each on Facebook, Instagram, LinkedIn and Google Business Profile,
20 in total**. All twenty native records were independently verified, including
Google's Published statuses, saved descriptions, decoded photographs and exact
Buy URLs. All ten Meta Commerce associations were also verified. The
[latest batch review](../outputs/social-script-20261119-2/review.html) links to
each native record; its [execution checks](../outputs/social-script-20261119-2/execution-checks.json)
reconcile twenty original publish intents, twenty terminal receipts, five source
photo hashes and 145 passing automated tests. The first Google post required
two corrections of explicit client-side link validation rejections during
calibration; those failed attempts remain separately recorded. The final
workflow published the following four Google updates with one Post attempt each.
No posting-window foregrounding was recorded in this batch.

The earlier batch on 19 November 2026 published and independently read back
**five new posts on each of Facebook, Instagram and LinkedIn: 15 in total**.
Each receipt verifies the native permalink, full caption, author and loaded
photograph. Authored purchase links were checked on Facebook and LinkedIn,
and saved Commerce product associations were verified on all ten Meta posts.
The [batch review](../outputs/social-script-20261119/review.html) links to every
post; [execution checks](../outputs/social-script-20261119/execution-checks.json)
confirm one publish intent per delivery, matching original media hashes and
all 15 submission operations in the background. One foreground transition
during an image-buffer transfer triggered a guard pause before publication.
The empty draft was preserved and the remaining LinkedIn posts completed from
a fresh background tab. The transition's cause is not determined. The completed
17 and 18 November batches are retained separately. The earlier 16 November
Meta batch has no Commerce tag verification.

The optional Chrome upload helper is installed in the existing signed-in
profile. It supplies reviewed original files through Chrome's public scripting
API, including detached inputs, without opening a native picker. Account,
document, job and media-hash checks precede every upload. The supervisor then
requires a matching receipt and a loaded image preview.

LinkedIn's current Editor accepts original image files in its visible media
drop area. That route checks the image hash, account and audience, loads the
preview, adds and reads back the exact alt text, then returns to the main
composer before pasting the caption. It needs no native picker or helper reload.
The older 16 November LinkedIn deliveries remain separate retained jobs; a new
batch does not release that backlog automatically.

Facebook and Instagram were checked separately in Meta Business Suite, with
Story sharing, ad-post mode, scheduling and boosting disabled. Meta's Story
confirmation uses **Don't share this post**, preserving account-wide settings.
Photo alt text was entered and read back. Rich-text captions use the site's
paste handler, with every line checked before submission.

The current default enables **Share to Facebook story** in the Facebook
workflow and requires it to read back as on before upload and before Publish.
The Instagram workflow keeps **Post to** set to `boldstonesculpture` and enables
Facebook Story sharing wherever Meta exposes that switch. The inspected
Instagram-only composer does not show it, so the Facebook workflow handles the
Facebook Story for a batch containing both destinations.

Both workflows inspect the current destination before opening its menu. An
already-correct selection is left alone. Account checkboxes and Story switches
are read before any click and are pressed only when their state differs from
the requested value; an unreadable state holds the draft. Scheduling and boost
remain off. This applies equally to publishing and `--prepare-only`.

Commerce product tags are mandatory for new Meta deliveries. The script checks
the exact product name and price in the catalogue picker, saves the tag, reopens
the photo editor to verify that selection, and checks that the composer shows
one association. The ready guard binds this evidence to the job and photo hash.
After publication, it independently verifies the native caption, author,
photograph and authored links, then checks the persisted tag count in Meta's
published editor for that exact caption and account. Meta disables editing the
photo after publication; receipts identify this persisted-count check and retain
the earlier exact-product readback. They do not claim to test every customer
shopping interface or complete a checkout.

Instagram's native crop editor can return to a product-only picker labelled
**Which product would you like to tag?** in a separate popover. The script
recognises this exact alternate combobox for Instagram while retaining the
same selected-product, price, photo-hash and account checks. The latest batch
retains the native 4:5 crop and alt-text readbacks for Frozen Deco Wave II;
the original source file is unchanged. The picker change passed 76 Python and
41 JavaScript guard tests before publication resumed.

Meta's inactive windows can retain closed confirmation nodes and leave active
menus without a completed visual transition. Story sharing is checked against
the actual switch and the exact **Don't share this post** radio choice. Product
typeahead uses DOM focus events and its option's mouse selection events, while
the Chrome window remains in the background. Instagram permalink recovery uses
the exact published Meta row and its **View Post on Instagram** link, avoiding
stale profile-grid caches.

Meta can replace a Published table row while its search is updating. Native
readback reuses the owned inventory page and matching search value when possible,
then captures the exact full-caption row in one read with bounded retries.
An ambiguous row or changed account still holds the delivery; this never retries
the Publish action.

LinkedIn's current success notification places **View post** outside alert and
status roles. Verification reads that exact native link, accepts the inspected
`/feed/foryou/` canonical feed route, and retries only reads during a publication
redirect. A redirect error never repeats the Post action.

Some LinkedIn post views use different image wrappers. Native readback also
recognises the exact authored alt text on a loaded `media.licdn.com` feedshare
image inside the matched post. This route requires an HTTPS native activity
page and the same caption and author checks. Profile pictures, other image
hosts, unloaded images and multiple post photographs still hold verification.
The native evidence records which image identification method succeeded.

Chrome's native AppleScript URL setter activates its window on this Mac. The
bridge uses an owned page's `location.assign` instead, checks focus, and retains
an exact pending URL for recovery. Runtime publishing does not activate an app,
change the user's active tab, use the system clipboard or open a file picker.
A user switching between other windows is allowed; using the reserved tab holds
that delivery. Stable window and tab IDs avoid index shifts during tab changes.
Native Apple events have a 15-second deadline and their supervising process has
a 30-second deadline to allow for slow startup under memory pressure. Timeouts
retain the current draft or submission intent; they never repeat a Post action.
Google readback accepts its configured same-profile post-submission redirect
before inspecting the independently loaded saved record.

## Prepare drafts without publishing

The script directory is `/Users/tprice/Documents/boldstone/social-publisher`.
Use either command from that directory:

```sh
/usr/bin/python3 publisher.py prepare /path/to/manifest.json --tabs /path/to/tab-plan.json
/usr/bin/osascript Run.applescript run --prepare-only --manifest /path/to/manifest.json --tabs /path/to/tab-plan.json
```

Both commands accept `publish_authorized: false`. They validate captions, media
hashes, destination accounts and Commerce tags, then fill the native composers
and leave them open. They never enqueue jobs, write a publish intent, schedule a
post or click Post/Publish. Their browser transport also rejects submission
operations. A later `run` or `watch` cannot pick up these drafts because they
are separate from the outbox. Publishing still requires an explicitly authorized
manifest and the normal enqueue/run path.

Reserve a separate background Chrome tab for **each platform and sculpture**.
Preparation never creates or activates tabs. `--tabs` names a JSON file such as:

```json
{
  "schema_version": 1,
  "verification": {"window_id": 123, "tab_id": 456},
  "bindings": [
    {"profile_id": "boldstone_threads", "post_key": "BSI-EXAMPLE", "window_id": 123, "tab_id": 457}
  ]
}
```

Use real IDs from `doctor --probe`. Each draft tab must be distinct from every
other draft and the verification tab. An `about:blank` reserved tab is accepted.
`prepare --profile boldstone_threads` and `--post-key BSI-...` can select a subset
of the same frozen manifest. Results and checkpoints are in `state/drafts/`;
rerunning the same preparation checks the retained drafts and does not discard
an edited or unfinished composer. A changed manifest under the same batch ID
is refused. Existing outbox deliveries are retained and cannot be reprepared by
this command.

Threads captions have a 500-character limit in this adapter. The workflow loads
one original photograph through the existing public file input, saves and reads
back its alt text, and checks the exact account and complete caption. It needs
no additional extension permissions. A native post is only confirmed after its
exact caption identifies a time/permalink link on the configured profile and
that native post independently shows the author, caption, loaded image and
authored links. A lost result never repeats Post. Profile details, native routes
and selectors are editable in `profiles.json` and `workflows/threads.json`.

On 23 November 2026, Threads preparation and read-only inspection of an existing
photo post were checked live. The new batch was prepared without publishing;
this does not claim a live test of a new Threads publication.

## Diagnostics

From this directory:

```sh
/usr/bin/osascript Run.applescript doctor --probe
/usr/bin/osascript Run.applescript status
```

The entry point defaults to `doctor`. Its two editable path properties point to
this directory and `/usr/bin/python3`. The launcher does not activate Terminal,
Chrome or Script Editor. The equivalent command is:

```sh
/usr/bin/python3 publisher.py doctor --probe
```

`state/health.json` records the live diagnostic. `state/status.html` and
`state/status.json` show each delivery separately. The 30 verified deliveries
from **14 and 15 November 2026** have been imported as `HISTORICAL_VERIFIED`
duplicate guards. They are historical receipts, not new publications or fresh
live verifications.

## Install the background photo helper once

Prepare the local, reviewable bundle without installing anything:

```sh
/usr/bin/python3 publisher.py helper-build
```

The bundle is `state/chrome-uploader-extension/`. Its manifest and source hashes
are listed in `state/upload-helper-review.json`. It asks for `scripting`,
`alarms` and `storage`, with access to exactly these origins:

- `https://business.facebook.com/*` for both Meta destinations.
- `https://www.linkedin.com/*` for the LinkedIn composer.
- `http://127.0.0.1/*` for the local bridge, fixed to port 8768 by default.

After explicit approval for this new extension access and the one-time Chrome
setup, open `chrome://extensions`, enable Developer mode if necessary, choose
**Load unpacked**, and select the bundle. Use the existing signed-in Chrome
profile. The stable extension ID is recorded in the review file. Return to the
user's own application before testing any upload. Runtime posting does not
activate a window or open a file picker.

The helper cannot enqueue a new file or invoke a publish action. Its authenticated
loopback server exposes only existing requests, exact hashed media, leases and
receipts. HTTP callers cannot supply arbitrary file paths or URLs. Each request
checks its normal background tab, URL, tab owner, current job, selected account
and media hash. A lost file event/result remains uncertain and is never replayed.
An unclaimed request is cancelled when its supervising client closes. A later
preparation can requeue an expired unclaimed request or a retained failure that
proves no file event started. Running or uncertain file events are never replayed.

The local connection token is generated per installation and kept under private
`state/`; it is not a social account credential. Keep the bundle and its config
private. No service is installed. `run` starts and closes its own loopback server
when needed. For a connection check without publishing:

```sh
/usr/bin/python3 publisher.py helper-serve
# In another terminal, or from the helper popup:
/usr/bin/python3 publisher.py helper-status
```

Stop a manually started server with Ctrl-C. `helper-status` reports the last
helper contact; a running server or a heartbeat alone does not prove upload or
publication. Chrome may suspend the helper between its 30-second alarm checks.
The supervisor allows time for it to wake without bringing Chrome forward.
During the one-time setup, start `helper-serve`, open the extension popup and
click **Connect local uploader**. If Chrome requests local companion/loopback
access, approve it as part of that setup. The worker stays idle until this
authenticated connection succeeds. This follows Chrome's
[local connection permission guidance](https://developer.chrome.com/docs/modern-web-guidance/guides/security/local-network-access).

## Reserve tabs once

Chrome’s AppleScript `make new tab` selects the new tab. Opening a new window also
shows it. To preserve the user’s focus, this runner **never creates tabs or
windows**. In the existing signed-in browser profile, set aside one normal Chrome
tab per publishing profile and one `about:blank` tab for shared verification.
Open each profile's `compose_url` from `profiles.json` in its own tab. Return to
your own tab before binding the reserved tabs.
They can live in a separate existing Chrome window. No window needs to be
frontmost for posting.

When several Chrome processes are running, pass the signed-in browser's process
ID before the command, for example `publisher.py --chrome-pid PID doctor --probe`.
If a verification tab or an idle composer closes, use a receipt from
`reserve-background-tabs.applescript` to bind an unused, unselected blank tab.

```sh
/usr/bin/python3 publisher.py replace-closed-tab --profile verification --tabs reservation.json
```

The replacement keeps existing outbox entries and publication receipts. A
composer with unfinished work requires inspection. The publisher checks that
the verification tab is available again after the photo and caption are ready.

`doctor --probe` lists social tab IDs and their window IDs. Bind only the tabs
that were deliberately set aside, using the current IDs from that output:

```sh
/usr/bin/python3 publisher.py bind --profile boldstone_facebook --window WINDOW_ID --tab FACEBOOK_TAB_ID
/usr/bin/python3 publisher.py bind --profile boldstone_instagram --window WINDOW_ID --tab INSTAGRAM_TAB_ID
/usr/bin/python3 publisher.py bind --profile boldstone_threads --window WINDOW_ID --tab THREADS_TAB_ID
/usr/bin/python3 publisher.py bind --profile sally_linkedin --window WINDOW_ID --tab LINKEDIN_TAB_ID
/usr/bin/python3 publisher.py bind --profile boldstone_google_business_profile --window WINDOW_ID --tab GOOGLE_TAB_ID
/usr/bin/python3 publisher.py bind --profile verification --window WINDOW_ID --tab VERIFICATION_TAB_ID
```

Run each `inspect` command to save the current public controls, label text,
file-input attributes and useful selector hints. Adjust the matching workflow
file when the site’s current labels or markup differ:

```sh
/usr/bin/python3 publisher.py inspect --profile boldstone_facebook
/usr/bin/python3 publisher.py inspect --profile boldstone_instagram
/usr/bin/python3 publisher.py inspect --profile sally_linkedin
/usr/bin/python3 publisher.py inspect --profile boldstone_google_business_profile
```

The shared verification tab opens native post links and Published inventories
without leaving an unfinished composer. A browser-wide unsaved-changes dialog
can otherwise interrupt the user even when its source tab is in the background.
After verification, the composer is reused only when its own fields and uploaded
preview read back as empty or absent. A stale form is retained for inspection.

Tab IDs are stable for a browser session. If a tab closes, Chrome exits, the user
navigates a reserved tab elsewhere or starts using it, the runner holds rather
than taking over. Bind a deliberately reserved replacement to resume. After an
uncertain submission, rebinding enables **reconciliation only** for that job.

Chrome must already allow JavaScript from Apple Events and macOS must permit
this runner to send Apple events to Chrome. Both transport capabilities worked
in the development read-only check. The tool does not change these permissions,
read passwords or handle authentication challenges. It does not need macOS
Accessibility access or System Events.

## Prepare and publish a new batch

Use `examples/batch.example.json` as the schema. Each sculpture has independent
target captions and a hash of its reviewed original photograph. A five-sculpture,
four-profile manifest creates 20 independently tracked deliveries. There is no
automatic extra feed crosspost. The destination must read back as the intended
feed platform alone. Facebook Story sharing is enabled as described above.
Ad-post mode, Story sharing, scheduling and boost controls are checked before
upload and again before publication when exposed by the composer.
Google's target uses the `boldstone_google_business_profile` profile, a full
description within 1,500 characters and an exact HTTPS `purchase_url` on the
configured website. Its original PNG or JPEG must fit Google's 5 MB profile
limit. Prepared-post sources include a `google_business_profile` caption and
matching `tracked_urls.google_business_profile`; the builder carries both into
the fourth target.

The 20 November catalogue catch-up copied 59 missing Meta sculpture posts to
Google and independently verified all 64 catalogue sculptures, including the
five already present. Original photographs and any proportional size copies
have separate hash receipts. The wider historical sculpture audit and its
additional Google batches are tracked in
[`outputs/google-social-catchup-20261120/history-review.html`](../outputs/google-social-catchup-20261120/history-review.html).
Older captions identify the sculpture archive and use a checked **Learn more**
destination. Matching Facebook and Instagram copies share one stable source
key. A frozen manifest is resumed, never rebuilt after publication starts.

The 17 November Commerce audit found that the 16 November batch omitted shopping
tags. Its native publication receipts prove captions, authors and photographs;
they do not prove Commerce tags. `policy.require_meta_product_tags` is now true:
Facebook and Instagram need an explicit `product_tag` regardless of caption
wording. Website and bio links cannot satisfy that requirement. The builder
carries the native Commerce name and price onto both Meta targets. Preparation
also checks existing queued jobs and refuses adapters without selected-tag and
native-tag checks. Both Meta workflows now include the calibrated selection,
save/reopen and published-association checks described above.

The existing-post desktop editors inspected in this account disabled media
editing; Instagram's own web editor exposed people tags but no product tags.
Commerce Manager showed both channels active and all five matching White items
eligible. No Commerce edits, replacement publications or deletions were applied
by this audit. Evidence and the review are in
`../outputs/commerce-tag-repair-20261117/`.

The existing Boldstone prepared-post format can be converted:

```sh
/usr/bin/python3 build_manifest.py /path/to/NEW/prepared-posts.json --output /path/to/new-batch.json --batch-id component-sculptures-YYYYMMDD
```

The builder refuses rows containing existing publication receipts. Every new
Facebook or Instagram target needs
`native_commerce_title` and `native_commerce_price_text` from the actual Commerce
picker. It does not invent the product’s native name. The generated manifest
defaults to `publish_authorized: false`; set it to true for a batch whose exact
publication is authorized, or pass `--authorize` to the builder when that
authorization is already in place. No per-post confirmation dialog is used.

```sh
/usr/bin/python3 publisher.py validate /path/to/new-batch.json
/usr/bin/python3 publisher.py enqueue /path/to/new-batch.json
/usr/bin/osascript Run.applescript run
```

`run` processes due jobs once. `watch` resumes due work with bounded backoff:

```sh
/usr/bin/osascript Run.applescript watch
```

No scheduler or login item is installed. `Ctrl-C` or process termination retains
the journal. Runtime success requires a verified native permalink, complete
caption, expected author and one loaded post photograph. Caption URLs must
also appear in the native links or have a verified LinkedIn shortlink landing
destination. The original image is SHA-256 checked both locally and in Chrome
before the file input receives it. Alternate text is entered and read back in
the composer; the native receipt does not claim a separate accessibility audit.
Promised product tags require an additional native tag readback.

Meta and LinkedIn change their interface. Rich text or synthetic file-input
events may be rejected by a particular site revision. An input value or a
success toast alone cannot mark the delivery as published. The native post
readback is mandatory.

## Recovery behavior

| Situation | Behavior |
|---|---|
| Slow page or temporarily missing control before submission | Resume the saved preparation step, with exponential backoff; at most four automatic preparation attempts. |
| Known selector changed | Try the next exact, unique locator in the workflow; ambiguous matches hold immediately. |
| Account, destination, caption or original changed | Hold before submission. |
| User is using the reserved tab | Pause; no global keyboard, mouse or clipboard operation is attempted. |
| Crash or timeout during submission | Keep `OUTCOME_UNKNOWN`; search for the native post and verify it. Never automatically click Publish again. |
| Published caption missing, wrong author, absent photo or bad link | Keep the delivery unconfirmed. Other independent jobs retain their own status. |
| Restart during reversible preparation | Resume from its checkpoint in the same owned job. Unclaimed uploads may be prepared again; a running/lost upload lease is reconciliation-only. |
| Helper returns file events but no loaded photo appears | Retain the draft and input receipt; do not publish or upload the file again automatically. |
| SQLite restored to an older backup | Replay the independent intent ledger before considering any queued work. |
| Corrupt or torn intent ledger | Hold; preserve the evidence. Do not erase the ambiguous record. |
| Login, checkpoint, permission prompt or removed browser tab | Hold for that account/tab to be restored; no attempt to bypass it. |

After eight automatic native reconciliation attempts, the record remains
`OUTCOME_UNKNOWN` and is available for explicit reconciliation. The precise
error and its delivery ID appear in `status`:

```sh
/usr/bin/python3 publisher.py reconcile --job DELIVERY_ID --url 'EXACT_NATIVE_POST_URL'
```

This command verifies the actual post and writes a receipt. It cannot submit a
post. If publication never happened after an intent was written, the record
still cannot be reset automatically: that tradeoff prevents a duplicate after
a lost response. Inspect the native platform before deliberately creating any
replacement delivery.

Fix a pre-submission issue, then resume that job:

```sh
/usr/bin/python3 publisher.py resume --job DELIVERY_ID
```

If a profile name, handle, URL or workflow is edited, queued jobs hold on their
old fingerprint. For the same stable destination account, inspect the corrected
reserved composer, then explicitly adopt the change:

```sh
/usr/bin/python3 publisher.py adopt-profile-change --job DELIVERY_ID
```

This also updates an existing reserved binding's workflow fingerprint and
restarts its preparation checks while preserving its owner and retained draft.
Reserve and bind a replacement only if the original tab is unavailable.

Changing the actual account requires a new profile with a new `channel_key`.
After submission, the original profile/workflow configuration must remain
available for reconciliation; do not replace it with a different destination.
Queued manifests retain the profile/workflow snapshots for review.

## Keep the recovery directory

`state/` is private, ignored by Git and contains no copied browser credentials:

| File | Purpose |
|---|---|
| `outbox.sqlite3` | Per-account product/content uniqueness, retries and delivery states. |
| `intent-ledger.jsonl` | Fsynced hash-chained intents written before every possible publish click, plus verified outcomes and imported history. |
| `outbox-backup.sqlite3` | Independently integrity-checked SQLite backup. |
| `bindings.json` | Explicitly reserved window/tab IDs, ownership token and preparation checkpoint. |
| `evidence/` | Ready-state and complete native post readbacks with hashes. |
| `focus-audit.jsonl` | Focus and active-tab IDs sampled before and after DOM mutations. Concurrent user changes pause work; their focus is never restored by the runner. |
| `upload-helper.json`, `chrome-uploader-extension/` | Private helper pairing token, public extension key and generated bundle. |
| `upload-requests/` | Durable upload states, single leases and document receipts. Unknown file events are never requeued. |
| `status.json`, `status.html`, `health.json` | Reviewable status, receipt links and current diagnostics. |

Retain the **whole state directory**, especially the independent ledger and
evidence, with backups. Losing both the database and the ledger cannot be
automatically distinguished from a new installation. Imported history covers
the recorded batches; it is not a complete scan of every manually created post.

Explicit recovery from a good backup:

```sh
/usr/bin/python3 publisher.py recover-db --backup /absolute/path/to/good-outbox.sqlite3
```

The existing database is preserved before restoration. The intent ledger stays
in place and is replayed. Never delete a journal or change a delivery ID as a
way to retry an uncertain submission.

## Add platforms and change account details

Edit `profiles.json` for public account names, handles, stable channel IDs,
approved HTTPS origins, composer/inventory URLs and workflow paths. Keep a
profile’s stable `channel_key` through display-name changes so its duplicate
history stays attached to the same account. Profile metadata is configuration;
this tool does not edit the live account’s bio or other public details.

Add a new profile and a workflow JSON to support another ordinary web composer.
If it needs the photo helper, its new origin also requires a reviewed manifest
change and approval of the additional Chrome site access.
The generic driver supports exact unique CSS/accessible-label locators, waits,
text entry, checkbox selection, direct file inputs, alt text, guarded submission,
native permalink discovery and readback. Every workflow must have account,
complete-caption and photograph guards. A native permalink pattern, author
selector and scoped post-photo selector are also required. Optional recovery
steps can search that account’s native Published inventory. All jobs share the
same durable state machine and duplicate guards.

Do not loosen selectors to a whole page, remove readiness guards, add a native
file-picker click or retry a guarded submission to accommodate a UI change.
Use `inspect` and update the smallest exact locator instead. If a new platform
cannot accept a DOM file upload in a background tab, it needs a separate
background-capable adapter before unattended publishing is supported.

## Verification

```sh
/usr/bin/python3 verify.py
/usr/bin/python3 verify.py --live-probe
```

Node is used only for the DOM-driver tests. Python recovery tests use temporary
databases and a fake remote publisher; DOM tests use an isolated Node fixture.
AppleScripts are compiled into temporary files. The optional live test performs
read-only Apple events against the existing default Chrome, without reserving,
navigating or posting in any tab. Results and source hashes go to
`verification.json`. This separates offline recovery coverage, live transport
checks and the still-required first live publication validation.

Chrome’s tab-creation and isolated-world behavior was checked against its
[window scripting implementation](https://raw.githubusercontent.com/chromium/chromium/main/chrome/browser/ui/cocoa/applescript/window_applescript.mm)
and [tab scripting implementation](https://raw.githubusercontent.com/chromium/chromium/main/chrome/browser/ui/cocoa/applescript/tab_applescript.mm).
Chrome’s treatment of unsaved-page dialogs is documented in its
[dialog manager implementation](https://raw.githubusercontent.com/chromium/chromium/main/components/javascript_dialogs/tab_modal_dialog_manager.cc).
The native file-input mechanism is defined by the
[HTML file input specification](https://html.spec.whatwg.org/multipage/input.html#dom-input-files).


# Iteration archive

> The narrative record of iterations **1–101**, moved out of
> [`handoff.md`](../../handoff.md) so that orienting on this project costs a few hundred
> lines rather than four thousand.
>
> **Nothing here is current state.** `handoff.md` is: its *Status*, *Next best action*,
> *Completed* and *In progress* sections are the truth about what works today, and it keeps
> the six most recent iterations in full. This file is why things are the way they are —
> read it when you want the reasoning behind a decision, when `git log` points you at an
> iteration number, or when you are about to redo something and want to know whether it was
> already tried and rejected.
>
> Newest first, as in `handoff.md`. When an iteration drops out of `handoff.md`'s recent
> window, append it to the top of this file rather than deleting it — and its *Verification
> performed* entry with it, into that section below. Iteration 103 had to do six at once
> because nothing had been moved since 95 and `handoff.md` was back to 3,000 lines.

---

## Iteration 101

### 101 — a download page people can trust: releases, checksums, provenance, pinned versions

Asked to make CurveVision "easy for others to download and try, and safe". Until now a
version tag built installers into workflow artifacts that expired in 14 days; nothing made
a release, and nothing published the images.

* **`release.yml`**, on a `v*` tag: checks every declared version matches the tag
  (`scripts/release_check.py`, eleven places); builds the installers by calling
  `desktop.yml` (now `workflow_call`, its tag trigger removed so nothing builds twice; its
  concurrency group renamed, since a called workflow takes the caller's name); pushes the
  server and web images to GHCR with provenance; scans every file with ClamAV (a detection
  stops it), writes `SHA256SUMS`, attests every file, builds the update feed when the
  updater key exists, and leaves a **draft** release a maintainer publishes.
* **Pinned versions.** `server/constraints.txt` (104 packages, `scripts/update_constraints.sh`)
  is used by the Dockerfile, CI, the browser job and the desktop builds;
  `scripts/check_constraints.py` (in `check.sh` and CI) fails when a declared dependency
  has no pin. This closes iteration 100's open cause.
* **Version 1.0.0** across every manifest, and the Helm chart now pulls the published
  images by default.
* **README**: a *Download* section with the file for each platform, how to verify it, and
  what the unsigned-installer warnings look like; stale rows corrected (the mask brush and
  click-to-segment said *Planned*). `docs/RELEASING.md` for maintainers; SECURITY.md says
  what a download is and is not (not code-signed).

**Not run:** `release.yml` itself. It runs on a tag, and tagging is the maintainers' call.
It is linted (actionlint, clean) and its parts are each exercised elsewhere (installers in
`desktop.yml`, images in `ci.yml`), but the first tag is its first run: watch it, and expect
to fix something small. The installer names in the notes follow Tauri's conventions and are
not yet confirmed against a real run.

Verified: see *Verification performed*.

## Iteration 100

### 100 — review the model's least confident guesses first; a fresh install that did not start

The first step on the roadmap's *active learning*: where a model was least sure is where a
person's decision corrects it most. The suggestions panel's *Next suggestion* can now walk
the job's waiting suggestions **least confident first** (`ReviewOrder`, a checkbox shown
when more than one is waiting) instead of by frame, and the selected suggestion says how
sure the model was ("30% sure"). Ranking frames no model has been run on is still to come;
the roadmap says so.

The harness check was first written so that frame order would have passed it too — the
reviewer stood on the frame just before the least-sure one. Rearranged so the two orders
disagree, and sabotaging the order fails it.

**A fresh install did not start.** This session began in a new container, and installing
the server as CI does resolved `fastapi>=0.115` to 0.162, whose `FastAPI()` no longer takes
`openapi_version`: the server failed at import, so every install made since that release —
a new contributor's, the Docker image's, CI's next run — was broken while `main` looked
green from its last run weeks earlier. Fixed by dropping the argument (3.1.0 is the default
throughout the allowed range). **Not fixed: the cause.** Nothing pins what an install
resolves to, so the next breaking release of any dependency does this again. A lock or
constraints file for the server, used by CI, the Dockerfile and the desktop sidecar build,
is the first item under *Next best action*.

Verified: see *Verification performed*.

## Iteration 99

### 99 — model suggestions, one at a time

Suggestions could be accepted or rejected only all at once; one was "accepted" by editing
it and "rejected" by deleting it, which a reviewer had to know, and *Reject all* to drop one
bad box was not an option. The suggestions panel now decides the suggestions among the
selected objects on their own (*Accept* / *Reject*, `selectedForReview`), and *Next
suggestion* walks the job's waiting ones by frame — a track at its first frame — selecting
each and changing frame to it, round to the start after the last (`nextSuggestion`). The
endpoint always took ids; nothing sent a subset.

The browser harness found the one thing the unit tests could not: a suggestion dragged and
then decided before autosave ran **lost the drag** — the decision's refetch replaced what
the editor held. The panel now saves first (`beforeDeciding = autosave.flush`), for the bulk
buttons too. Removing that flush fails the check that covers it.

Verified: see *Verification performed*.

## Iteration 98

### 98 — click an object, a model outlines it

The roadmap's *Future* named interactive segmentation, and everything below the editor was
there: the inference contract carried `prompts` for `interactor` models, the route took
them, `persist: false` returned predictions without storing them. Nothing sent a click; the
auto-annotate panel listed interactor models only to say it could not run them.

The *Outline* tool (`I`, `canvas/interactor.ts`), after CVAT's interactors: left-click the
object, right-click (or Alt-click) what is not it; after each click the model's outline is
redrawn, and Enter keeps it as a polygon with `source = "model"` and no confidence — the
pair an accepted suggestion carries. Model answers arrive after the click that asked, and a
later one can arrive first, so requests are numbered and only the newest answer is shown;
an answer for clicks taken back (Backspace), for a cancelled outline, or for another frame
is dropped. The engine gained `setInteractor` and a `deliver` callback for results that come
later than the event that caused them, applied only while the asking tool is still active.
The editor asks the workspace's active interactor (a picker when there are several) for the
frame on screen. Prompt shape documented in `docs/API.md`: `{"positive": [[x, y]],
"negative": [[x, y]]}`, answered with a polygon.

Also: `IMPLEMENTATION_PLAN.md` still listed hosted vendors as *Planned* (iteration 63 built
them) — corrected.

Verified: see *Verification performed*.

## Iteration 97

### 97 — webhooks on the Workspace page

The last feature with an API and no way in through the application. `WebhooksPanel`, shown
to maintainers and above (the server's floor): add a webhook — its address, what it is
for, and the events, grouped as a person thinks of them (`webhooks.ts`); the signing secret
shown once beside a few lines of Python that check it; *Send a test* (the ping), answered
in place with what the receiver said and what that means; pause and resume; delete, in two
steps; and the recent deliveries, each with its outcome. The wording follows the retry
policy: a 4xx is the receiver refusing, which retrying will not change; a 5xx or no answer
is the receiver struggling. Shaped after CVAT's webhook settings.

`scripts/verify_webhooks.py` drives it in Chromium against the real server and a receiver
of its own that checks every signature: 9 checks, from the secret shown once to deletion,
and an annotator not offered the panel. Sabotaged in one build — the form sending the
default events instead of the ones ticked, and the panel shown to everyone — and the three
checks those break failed. Added to `browser.yml`.

Also: **the desktop WebDriver job failed on GitHub at `efc528f`** (iteration 96, which did
not touch the desktop). The driver dropped a long-held asynchronous script during check 9;
see *Known issues* for the cause and the harness change, verified by 6 clean runs of 6.

Verified: see *Verification performed*.

## Iteration 96

### 96 — webhooks deliver, for the first time; and only their own workspace's

Planning a webhooks screen — the last API feature with no way in through the app — began
with what the screen would show of a webhook's deliveries, and the answer was: none, ever.
`services/webhooks.py` could sign, send, retry with backoff and give up correctly, and the
`webhook.dispatch` job existed; nothing queued it. The roadmap said *Done*.

`webhooks.emit()` now queues the event once the change is committed, and only when an
active webhook wants it — a workspace without webhooks pays one query per change, not one
job. The twelve events of `WebhookEvent` are emitted where the changes happen (projects,
tasks, jobs and reviews, editor saves, issues, releases), each carrying the resource as the
API returns it; `task.completed` fires when a task's last job is accepted or it is marked
completed. Reading the creation route on the way found the second bug: `project_id` was
never checked against the workspace. Refused now (422, the same answer whether the project
is elsewhere or nowhere), and matching requires the workspace as well, for rows already
stored.

For whoever builds a receiver: `POST /webhooks/{id}/ping` sends a signed `ping` now and
answers with what the receiver said, and `GET /webhooks/{id}/deliveries` lists the recent
ones — status, error, attempts, whether it will be retried, never the body or the secret.
Shaped after CVAT's webhook ping and deliveries list.

`tests/api/test_webhooks.py`, 13 tests through the real routes against a receiver
(`webhooks.transport`, a test seam for `httpx.MockTransport`). The screen is next.

Verified: see *Verification performed*.

## Iteration 95

### 95 — folders and files chosen in the system's own dialogs, in the real application

The desktop's reason to exist — annotating files where they are — had never been driven
through the dialog a person actually uses: the IPC bridge was (iteration 85), the GTK
dialog was not. `verify_desktop_shell.py` check 11 now does it on a task's page: *File ▸
Open Folder…* by its accelerator (Ctrl+O) opens GTK's folder dialog, which is focused (there
is no window manager under Xvfb), sent home with Alt+Home — it opens on *Recent*, where a
typed location goes nowhere — given the path with Ctrl+L, and chosen with Return twice (the
first only completes the path); the task gains three frames, read in place, and the page
says so. *Choose files…* does the same for one file through the multi-file dialog, the
filter included. The page's two buttons and its import summary gained `data-` hooks for it.

Sabotaged — the shell dropping whatever each dialog returned — and both checks failed, the
sixteen others passing. One earlier sabotaged run ended in a traceback whose log was not
kept, most likely the check-3 flake under *Known issues*; the rerun was clean.

Verified: see *Verification performed*.

## Iteration 94

### 94 — the native menu, chosen at the keyboard

The one part of the shell no test reached: its menu, which is GTK's, outside the webview,
where WebDriver cannot go. `verify_desktop_shell.py` check 10 now chooses from it as a
person at the keyboard would — `xdotool` under the harness's Xvfb: focus the window, F10
opens the menu bar on *File* with nothing selected, the arrow keys move, Return chooses.
*File ▸ Connect to a Team Server…* brings up the page that asks for the address (the menu
event crossing into the page), and *File ▸ Use This Computer*, in a launch that opened the
team server, goes back to this computer's window and writes the choice away. That replaces
the line that wrote `connection.json` by hand before check 8, which is what had stood in
for the menu. When a menu check fails, the harness falls back to the old way so the checks
after it still run.

Sabotaged in one build — the team-server event renamed, the forgetting removed — and both
checks failed, the other fourteen passing.

Verified: see *Verification performed*.

## Iteration 93

### 93 — the Helm chart makes its bucket, as Compose does, and can be told not to

A `pre-install,pre-upgrade` hook (`templates/storage-init.yaml`, weight -1, so before the
migrations) runs `curvevision-server storage-init`: a fresh install now fails on a clear
setup step when the store is unusable, instead of on somebody's first upload. It is on by
default and turned off with `storage.s3.createBucket=false`, for a bucket made elsewhere by
credentials that may not list it — S3 answers that `HeadBucket` with 403, and the hook, so
the install, would stop. Like the migration hook, it runs before the release's ConfigMap
and Secret exist, so it carries its own settings, its credentials from `existingSecret`
when there is one.

CI's `kind` install no longer makes the bucket for the chart: `deploy/helm/ci/dependencies.yaml`
starts S3 empty, so the smoke test's upload passes only if the hook made it, and `helm
upgrade` runs it again against a bucket that exists. A render check proves the opt-out
leaves the hook out.

Verified: see *Verification performed*.

## Iteration 92

### 92 — the desktop app updates itself, from a signed feed only

The last desktop item with nothing outside the repository in its way: Tauri's updater
(`tauri-plugin-updater`), behind *Help ▸ Check for Updates…* and a notice the page shows
when a newer version is offered (`features/updates/UpdateNotice.tsx`; *Install and
restart*). `desktop/shell/src-tauri/src/updates.rs` decides where updates come from: the
public key and the feed are compiled in (`CURVEVISION_UPDATER_PUBKEY`,
`CURVEVISION_UPDATE_URL`); a build without them — every build from a checkout — says updates
are not configured; only a **debug** build reads either from the environment, so a release
build's feed cannot be redirected by whoever controls its environment.

`desktop.yml` passes both, and Tauri's signing key, from repository secrets, and signs the
updater's downloads only when the key is there. `scripts/updater_manifest.py` makes a
release's `latest.json` from the signed files. **Not done, and not ours**: generating the
key pair and publishing a release — the steps are in `desktop/README.md`, *Releasing an
update*.

Tested without the maintainers' key: `scripts/minisign.py` writes minisign keys and
signatures from the published format (a Rust test pins its output against the
`minisign-verify` crate the updater uses), and check 9 of `verify_desktop_shell.py` serves a
feed of its own to the real application: the newer version is found and offered, a tampered
download is refused ("The signature verification failed"), and one signed with another key
is refused. Installing a *good* update is not driven — it would replace the binary under
test with whatever the feed served; Tauri's install step is theirs, and tested by them.

Also: the harness now restarts WebKitWebDriver when a session's DELETE goes unanswered,
which had left the driver counting a dead session and refusing the next.

Verified: see *Verification performed*.

## Iteration 91

### 91 — SAML single sign-on, each sign-in tied to the tab that began it; a demo video

The last 1.0 item that needed no one else. `services/saml.py`: SP-initiated Web SSO — the
HTTP-Redirect AuthnRequest and the HTTP-POST Response — with OneLogin's python3-saml (MIT)
doing what must not be written twice: parsing safely and checking the assertion's XML
signature, issuer, audience, destination, recipient and validity window. The provider is
configured by its metadata URL or by entity ID, sign-in URL and certificate; this service
provider's metadata is served at `/api/v1/auth/saml/metadata`.

What this project adds is how a sign-in stays stateless and cookie-free yet belongs to the
tab that began it. The tab keeps a random verifier and sends its SHA-256; the server mints
the AuthnRequest's ID as an HMAC over that hash and a timestamp. The ACS refuses a response
that answers no request it minted in the last ten minutes (so unsolicited, provider-initiated
ones too), and sends the browser back with a two-minute login code; only the tab holding the
verifier can exchange it. A captured response, or a login code leaking through history or a
referrer, signs nobody in. RelayState carries only the return path, inside SAML's 80 bytes.

Account linking moved out of `oidc.py` into `services/external_identity.py`, so OIDC and SAML
follow one set of rules (`saml_create_users`, `saml_allowed_domains`,
`saml_default_workspace`, and `saml_trust_email` — a SAML provider is the operator's own).
`tests/api/test_saml.py` signs real assertions with xmlsec against a test provider: 23 tests,
including forged, tampered, wrapped (a second assertion smuggled beside the signed one),
misdirected, expired and unsolicited answers and a stolen login code; three sabotages caught
(9, 1 and 1 failures). `scripts/verify_saml.py` drives it in Chromium against a provider that
posts back as a real one does. Single logout is not implemented.

Also this session: **a one-minute demo video**, `docs/demo/curvevision-demo.mp4`, recorded
from the running application by `scripts/record_demo.py` (sign-in, a project, boxes and a
polygon on the README's photographs, a real COCO export, which the script checks holds all
six annotations); and the desktop WebDriver harness now takes a session that ends by
dropping its connection as ended (see *Known issues*).

Verified: see *Verification performed*.

## Iteration 90

### 90 — the Datumaro bridge, its formats measured rather than declared

The 1.0 list's Datumaro bridge, as ADR 0004 planned it ([ADR 0011](./docs/adr/0011-datumaro-bridge.md)).
With the optional `datumaro` extra, `formats/datumaro_bridge.py` offers fourteen more formats
as `datumaro-<name>`: ImageNet (folders and text), CIFAR, MNIST, LFW, VGGFace2, WIDER FACE,
DOTA, CamVid, Pascal VOC segmentation and instance segmentation, COCO panoptic, LabelMe 3.0
XML and Datumaro's own. Without the extra nothing is registered or imported — found with
`find_spec`, so a server without Datumaro does not pay for importing it.

**What each carries is measured.** `scripts/datumaro_bridge_probe.py` round-trips one shape
of every type, a tag and an attribute through each candidate and the bridge, keeps what
comes back with its label and its box within a pixel and a half, and writes
`datumaro_formats.json` — which the export API's warnings come from. Eight candidates carry
nothing and are not offered: Datumaro cannot read back its own MNIST-CSV or MVTec exports,
and its Segment Anything and ICDAR readers give annotations no class. The first run also
found the bridge's own bug: Datumaro names ImageNet items `label:name`, so they matched no
frame until the image's file name was tried too. CI re-measures with `--check`
(`.github/workflows/datumaro.yml`).

Datumaro holds a dataset in memory — ADR 0004's reason for not building on it — so the bridge
keeps only the annotations there: images go to temporary files as they stream past and masks
are drawn when Datumaro asks. Bridged ids use `datumaro-`, not a colon, because an export's
download is named after its format and Windows refuses a colon in a file name. The server
image adds the extra with `--build-arg SERVER_EXTRAS=...,datumaro` (docs/OPERATIONS.md).

Verified: see *Verification performed*.

## Iteration 89

### 89 — TFRecord, written without TensorFlow and read by it

The last of the 1.0 list's additional formats, so that row is **Done**: the TensorFlow
Object Detection API's `tf.train.Example` records with `label_map.pbtxt`, both ways. Nothing
here depends on TensorFlow or protobuf: TFRecord's framing (a length and its masked CRC-32C,
the record and its masked CRC-32C), the CRC-32C itself (slicing-by-8, 12 MB/s in pure
Python; `google-crc32c` is used when installed) and the protocol buffer are written by hand.
Because a hand-written encoding could be wrong everywhere at once, each layer is pinned on
its own — the CRC to its published check value, the encoding byte for byte to what protobuf
serialises — and then the real readers check the whole: `scripts/verify_tfrecord.py`
(`.github/workflows/tfrecord.yml`) has TensorFlow read every record, verifying each
checksum, and parse it with the Object Detection API's own feature specification, decoding
the image and every mask; Datumaro reads the export; and we read what Datumaro writes
through TensorFlow's own writer. It passed first time against TensorFlow; four sabotages
(the CRC mask, big-endian floats, a coordinate normalised by the wrong side, label ids from
0) each caught.

Masks are written only on an image where every object has one, because the API reads a mask
for every object or for none. The import route test found that a normalised float32 reads
back as 64.00000095 of 640, so imported pixel coordinates are rounded to a thousandth. Open
Images and TFRecord now share one rasteriser (`formats/raster.py`) rather than two.

Verified: see *Verification performed*.

## Iteration 88

### 88 — Open Images (CSV), both ways, against Datumaro in both directions

The third of the 1.0 list's additional formats: the annotation files Google's Open Images
ships — class descriptions (V5 without a header, V6 and V7 with one, MIDs such as `/m/0k4j`
mapped to their display names), boxes normalised to the image with `IsOccluded` as the
shape's occlusion and the other four flags as checkbox attributes under Datumaro's names,
human-verified image labels as tags, and masks as one binary PNG each. Two of the dataset's
conventions matter more than they look: an image label with confidence 0 says the class was
verified **absent**, so it is not a tag; and the dataset's masks are not at the image's
resolution, so they are scaled to it, to the nearest pixel, as Datumaro does. Polygons and
ellipses are written as the masks they cover; every mask is also its box, as in the dataset,
and a box that a mask names arrives once — as the mask, with the box's flags. `images.meta`
carries each image's size, so the export reads without its images.

Held to Datumaro both ways: `scripts/verify_open_images.py`
(`.github/workflows/open_images.yml`) has it read an export with and without the images, and
imports what its own exporter writes. Passed first time; four sabotages (box coordinates,
the mask/box merge, the flags, a mirrored mask) each caught. The dataset conventions Datumaro
does not write — MIDs, absent labels, low-resolution masks — are unit tests, each failing
under its own sabotage.

Verified: see *Verification performed*.

## Iteration 87

### 87 — Cityscapes, both ways, drawn exactly as the dataset's own tools draw it

The second of the 1.0 list's additional formats: the `gtFine` layout — per image the
polygons file and the label-id, instance-id, training-id and colour images drawn from it,
the image under `leftImg8bit/`. A project whose labels are all Cityscapes classes keeps
Cityscapes' ids, colours and training ids (crowds such as `cargroup` drawn with the class id
and no instance number, `license plate` listed and never drawn, as cityscapesScripts does);
any other project is numbered after a background in `label_colors.txt`. Import reads the
polygons file when there is one and otherwise makes each instance — or each class of a
label-id image — the mask of exactly its pixels. Boxes and ellipses are written as the
polygons they are; masks are painted into the images only, since the polygons file has no
place for them.

Held to the dataset's own tools: `scripts/verify_cityscapes.py`
(`.github/workflows/cityscapes.yml`) has cityscapesScripts draw every exported polygons file
and requires each of the four images to equal its drawing pixel for pixel; imports instance
images cityscapesScripts drew; and has Datumaro read both kinds of export. It passed first
time on the drawing. What it found was elsewhere: **Pillow 13 (due 2026-10-15) stops writing
32-bit PNGs** and deprecates `getdata`, so the instance image is written 16-bit, as the
dataset's own are, and read from raw bytes; and **Datumaro 1.x reads Cityscapes differently
from the dataset** (see *Known issues*). One rule the cross-check cannot see — which shape
wins a pixel, since the polygons file and the images come from one loop — is pinned by a unit
test, and that test fails when the order is reversed.

Verified: see *Verification performed*.

## Iteration 86

### 86 — LabelMe (JSON), both ways; labels an import creates keep their attributes

The first of the 1.0 list's additional formats, and the one most individual annotators
already have on disk: the `labelme` tool's JSON beside each image. Import and export of
boxes, rotated boxes (`oriented_rectangle`), polygons, polylines, points, circles and masks
(a PNG of the shape's own box), checkbox attributes as shape flags, a `description`, groups,
and tags as the image's flags. labelme is GPL-3.0, so it was written from the format —
labelme's loader read for its rules, nothing copied — and is held to labelme itself:
`scripts/verify_labelme.py` (`.github/workflows/labelme.yml`) opens an export with labelme's
`LabelFile`, draws every shape with its rasteriser and compares the pixels with the source
geometry, then imports a file written by labelme's own writer. Not LabelMe 3.0 (MIT XML).

The API-level test found a bug older than the format: **labels an import created were
created without the attributes the file declared**, and since an import keeps only declared
attributes, every value on them was dropped — for the "lossless" native format too, into
any project that lacked its labels. The import route now creates them with their attributes.

Verified: see *Verification performed*.

## Iteration 85

### 85 — the desktop app on a team server; the shell's commands granted at last

The last desktop item that needed nobody's certificates. *File ▸ Connect to a Team
Server…* (and a *Team server* link in the desktop build): this computer's server checks the
address — `POST /local/team-server-check`, local mode only, fetching the health check with
nothing of this installation's, through the OS trust store (`truststore`) — and the shell
opens the team server in a window of its own. That window (`team`) is named by no
capability, so its pages cannot use the shell, and has no initialization script, so none of
this computer's credentials reach it; the local window's script now checks the origin
before handing the connection over. The choice is remembered (origin only); *Use This
Computer* switches back. The check is server-side because the page's CSP is `connect-src
'self'`, and loosening it for one feature was the wrong trade — the first design (a CORS
grant on the team server's health check) was dropped for that reason.

Driving the **real** application found a much older bug. Over WebDriver (`tauri-driver`
and WebKitGTK's driver, under Xvfb — `scripts/verify_desktop_shell.py`), the first
`invoke()` was refused: the page is served from `http://127.0.0.1`, a remote origin to
Tauri, and no capability granted the app's own commands. **The folder and file pickers have
never worked in a built application**, and ADR 0008 said IPC was "verified by hand". Now
`build.rs` declares the commands, the capability grants them to the local window only, a
Rust test pins both, and the harness runs in the installers workflow.

**Deployments that had never started.** Neither Docker Compose nor the Helm chart had ever
been brought up in CI before this PR. Doing it found, in order, each hiding the next:

1. **Every API and worker process crashed at start**: list settings set as text
   (`CURVEVISION_CORS_ORIGINS=http://localhost:8080`, as compose and the chart set them)
   were JSON-decoded by pydantic-settings before any validator saw them. Now `NoDecode`.
2. **No image could reach a browser**: frames redirected to a presigned URL for
   `http://s3:9000`, which only the server can resolve. Media is now streamed by the API
   unless `s3_public_endpoint_url` names an address browsers can reach.
3. **No background job was ever enqueued or consumed**: `@dramatiq.actor` bound the actor
   to Dramatiq's default broker, localhost:6379, in both processes.
4. **A worker failed every job as unknown**: it never imported the job handlers.
5. **`curvevision-server backup` failed in every real process** (`KeyError: 'media_blobs'`):
   it read table metadata only the test process had filled. And compose's `./backups`
   bind mount was not writable by the server's non-root user — now a named volume.

Each has a regression test written first and seen failing; the smoke script now also
waits for a worker to finish a queued job. On Ubuntu 22.04 the WebDriver harness lost its connection
in two runs of three, a moment after the shell closed a window: tauri-driver reported its
upstream — WebKitGTK 2.50's own driver — resetting the connection, and the shell printed
no panic. It never happened on WebKitGTK 2.52 (24.04, and here). The harness now runs in a
job of its own on 24.04; whether a 22.04 *user* could meet anything like it is not
established — see *Known issues*.

Verified: see *Verification performed*.

## Iteration 84

### 84 — desktop installers on every platform, and what building them found

`.github/workflows/desktop.yml` builds the installers on each platform's runner (PyInstaller
does not cross-compile): `.deb`, `.rpm`, `.AppImage`; `.dmg`; NSIS `.exe` — unsigned, kept as
artifacts. On Linux the `.deb` is installed and the server inside it started and used. The
first run failed on all three platforms, which is what it was for:

* **`aiosqlite` was a development dependency** while the default database — and every
  desktop installation's — needs it. Tests install `dev`, so they passed; every installer
  shipped a server that could not open its database. Now a core dependency, pinned by a test.
* **On Windows, stopping the server orphaned it.** A one-file PyInstaller executable is a
  bootloader with the server as its child; killing the bootloader leaves the server holding
  the database. The smoke test now stops it the way the shell does — end-of-file on its
  input — and the shell itself closes the input first and kills only after a grace period.
* **MinIO's images are gone** from Docker Hub, and Quay no longer serves them anonymously
  (September 2026), so `docker compose up` failed on a fresh machine and the kind job never
  got past its dependencies. The bundled object store is now Versity Gateway (Apache-2.0), a
  directory served as S3; `curvevision-server storage-init` makes the bucket; and for the
  first time CI tests the S3 backend against an S3 server, and brings the compose stack up
  and uses it. OPERATIONS.md says how an installation with MinIO's data moves across.

Verified: see *Verification performed*.

## Iteration 83

### 83 — the Helm chart installed into a live cluster in CI

The proof iteration 80 lacked. CI's `helm-install` job builds both images, loads them into a
`kind` cluster with PostgreSQL, Redis and an S3 service in it (`deploy/helm/ci/`), runs
`helm install --wait`, and uses the release through its web service
(`scripts/helm_smoke.py`: register, workspace, project, task, an image uploaded and read
back, an annotation exported as COCO), takes a backup with `kubectl exec`, and runs `helm
upgrade` so the migration hook runs twice.

Verified: see *Verification performed*.

## Iteration 82

### 82 — a TypeScript client package

The last code item on the 1.0 list. `sdk/typescript` is `@curvevision/client`: a thin
wrapper over `openapi-fetch` (its only runtime dependency) with every path, body and
response typed from the server's schema, a bearer token (or a function returning one), and
problem documents thrown as a typed error. Its types come from the generator the web
application uses, checked against the server in CI, and its tests run against a real
server. Not published: that is an outward act under the maintainers' npm account, and a
manual workflow waits for their token.

Verified: see *Verification performed*.

## Iteration 81

### 81 — single sign-on through OpenID Connect

The largest item left on the 1.0 list, and the third false claim found this session: the
docs said an `AuthBackend` seam existed; nothing by that name did. `services/oidc.py`
implements the authorization-code flow with PKCE, the server a confidential client that
keeps no login state (the signed `state` carries nonce, verifier and destination), and the
web application checks `state` against what its own tab kept — login CSRF, without a
cookie. Accounts link by issuer and `sub` (`external_identities`, a migration); a first
sign-in uses an existing account only through a verified email. The sign-in page asks the
server what to offer.

Verified: see *Verification performed*.

## Iteration 80

### 80 — a Helm chart

The next 1.0 item. `deploy/helm/curvevision`: the API, workers and web application, a
migration Job as a pre-install/pre-upgrade hook (migrating in every replica at start would
race), probes on the health check, non-root pods, an optional ingress; PostgreSQL, Redis and
S3 are the operator's. The web image hard-coded its API as `api:8000`, which only Compose
can provide; its nginx config is a template now, filled from the environment. The API trusts
forwarded client addresses in the chart, without which every anonymous visitor would share
the proxy's rate limit.

Verified: see *Verification performed*.

---

## Iteration 79

### 79 — backup and restore, either shape, across databases

The next 1.0 item. Backups were two hand-run commands against two systems, for the server
only, and nothing had ever restored one. `curvevision-server backup` / `restore`
(`services/backup.py`) write one archive: every row as JSON, in foreign-key order, and every
stored object a row names, with its SHA-256. Rows as JSON rather than a database dump is
the design decision: it makes an archive portable between databases, so a desktop user's
SQLite moves to a team server's PostgreSQL with the same two commands — tested. A restore
refuses anything but an empty installation at the backup's schema revision.

Verified: see *Verification performed*.

## Iteration 78

### 78 — OpenTelemetry tracing

The next 1.0 item. `core/tracing.py`: requests (FastAPI), SQL (SQLAlchemy), outbound HTTP
(httpx: model servers, hosted models, webhooks) and background jobs (a span around
`run_task`), to an OTLP/HTTP collector, with the trace id in every JSON log line written
inside a span. Optional twice — off by default, and its packages are the `tracing` extra,
which the server image includes so an operator turns it on with an environment variable.

Verified: see *Verification performed*.

## Iteration 77

### 77 — uploads scanned by ClamAV

The next item on the 1.0 list, and another false claim: `SECURITY.md` and
`ARCHITECTURE.md` described a `ContentScanner` hook that did not exist. It does now
(`media/scanning.py`), with ClamAV behind it through clamd's `INSTREAM` command — no client
library — called in the one path direct and resumable uploads share. Off by default; when
on, it fails closed, because a scanner an attacker can switch off by overloading it is not a
control. Docker Compose gets an opt-in `scanning` profile, and its `api` replicas now share
iteration 76's Redis rate limit by default.

Verified: see *Verification performed*.

---

## Iteration 76

### 76 — a rate limit every instance shares; Phase 12's markers made true

Asked to finish the project quickly: the 1.0 list in `docs/ROADMAP.md` is what is left,
and its first line was distributed rate limiting. The limiter that existed counted in each
process and had no test at all. Added a Redis backend behind `rate_limit_backend`, keeping
the in-process one as the default (one instance, and the desktop build, need no Redis): the
same sliding window, done atomically in one Lua script on Redis' clock, failing open. The
plan's CSRF line described a cookie flow that does not exist; it now says why CSRF does not
apply.

Verified: see *Verification performed*.

## Iteration 75

### 75 — a default the server fills in is stored typed

The next best action, and small: the server wrote a default as the string a label stores
it as, and a default nobody overrode is in most annotations made outside the editor. It
now goes through the same coercion a submitted value does; a default from before defaults
were checked, that its attribute would refuse, is written as before rather than failing the
save.

Verified: see *Verification performed*.

## Iteration 74

### 74 — Submit checks what its own save achieved

The next best action. Submit's guard read what was refused *before* the press; nothing
read what the save Submit runs first achieved — and that save returned at once whenever
the periodic autosave was already running. Reproduced in a browser both ways (a failing
save, and a refused one held in flight), then: `flush` waits for a flush in progress and
returns what it left (refused, still queued), and Submit refuses with the reason unless
both are zero.

Verified: see *Verification performed*.

## Iteration 73

### 73 — no edit made during a save is lost

The next best action, found by reading in iteration 55 and made the common case by
iteration 70, which kept a new box's attributes panel up through its first save: an edit
to a drawn object was dropped unless the object was queued to be created, which it is not
while its creation is on the wire. Reproduced in a browser by holding that request open,
then fixed with one rule (`savedForm`): such an edit is queued under the local id, and
resolved when sent, shown or copied — under the server id once the first save has
answered, as the creation itself until then. Its neighbour in *Known issues*, the same
loss on a save that fails, was one line in the same function and is fixed and driven too.

A third defect turned up while verifying: `verify_attribute_editor.py` failed one run in
four locally, its diagnostics saying the box was never selected, and its screenshot showing
why — the frame never fitted, because its image arrived before the canvas had a size. That
is very likely iteration 70's CI failure of the same step too (it predates the diagnostics).
The engine now fits on the first resize instead.

Verified: see *Verification performed*.

## Iteration 72

### 72 — a backup that restores what it holds; tracks that keep their keyframes

Asked for a larger piece of work, so two items from *Known issues* that are one subject:
what survives a round trip. The native format calls itself lossless, and its import
dropped three things it wrote — provenance (so pending suggestions came back as finished
work), tag attributes, and which frames were keyframes; CVAT XML lost the keyframes too,
which was the next best action. Formats now say which frames were authored, and the import
keeps a frame marked as interpolated only where its own interpolation disagrees — so it is
lossless whatever tool wrote the file, not only when the tools agree. Provenance is kept
only from the one format that wrote it from this server's annotations.

Verified: see *Verification performed*.

## Iteration 71

### 71 — a CVAT XML track read the way CVAT reads it

The oldest item in *Next best action* with no dependency on the user, found during 68. The
import read a frame a CVAT track did not list as the object being gone — iteration 62's
rule, right for MOTChallenge and wrong for CVAT, which interpolates between keyframes. Read
CVAT's `load_anno` and `_slice_track` first, and followed both: only keyframes are kept,
gaps interpolate, `outside` keyframes are departures, and a track crossing into another
job carries its interpolated position across the boundary. The rule is now the format's to
state (`ImportResult.track_gaps`). Writing the tests turned up the mirror-image defect in
the export — a gap in a track was never marked `outside`, so CVAT would draw the object
through it — fixed alongside. A third, smaller one is the next best action.

Verified: see *Verification performed*.

## Iteration 70

### 70 — the nightly browser run green again, and the defect it was hiding

Orienting after #34 merged found its Ultralytics workflow green on GitHub — and
`browser.yml` red on `main`, as it had been on every run since 10-08. A red build outranks
everything, and this one had also made the harnesses' claim in this file untrue. The
runner's logs (through the GitHub connector; the built-in `gh` cannot follow a log
redirect) named the failing harnesses; locally all of them passed, so the difference was
timing, and a harness that waits past one autosave flush reproduced the one failure that
was not a timeout, deterministically. That one was the app's.

The first dispatch on GitHub's runners left one harness red, with a message that blamed a
refused save; the history said no save had been sent, and the step had dragged before the
box was drawn. With it waiting for the box, **all 32 harnesses pass on GitHub** — the claim
this file makes about them is true again, checked where it is made.

Verified: see *Verification performed*.

## Iteration 69

### 69 — old skeleton joints repaired, and every joint typed

The handoff's next action with no dependency on the user. One decision the handoff left
open — what to do with a skeleton whose label has no joints — was settled by the import's
own behaviour since iteration 60: the label gains the joints its skeletons named. Deleting
or emptying them would lose annotation to fix a schema. PostgreSQL 16 turned out to be
installed in this container, so the migration was run against it rather than left to CI,
and it failed there first.

Verified: see *Verification performed*.

## Iteration 68

### 68 — skeletons that move, and tracked skeletons that work

Chosen over the joints migration because it was live: CVAT tracks skeletons and the CVAT
XML import keeps tracks, so a tracked skeleton could reach the editor and be broken there.
Reading the select tool to see how a tracked skeleton would be edited found the larger
defect — no skeleton, tracked or not, could be moved after it was placed — and reading the
track serialiser found the data loss. CVAT was read for the rule (`dataset_manager/
annotation.py`: each joint a sub-track, interpolated linearly); no code adapted. Two things
left as found: the CVAT gap divergence above, and the old joints migration below it.

Verified: see *Verification performed*.

## Iteration 67

### 67 — Ultralytics itself reads and trains on every YOLO export

The next best action from 66, which had expected to find little. PyTorch's own index is
blocked from this container, so PyTorch came from PyPI (its CUDA build, 4 GB, run on CPU)
into a scratch environment — the workflow uses the CPU index, which a runner can reach.
The script was written to compare Ultralytics' loaded labels against values computed from
the source geometry, not with the exporter's helpers, and its first run failed on
`path: .`: the restated rules in the unit suite had made the same assumption as the
exporter. Reading the variants before Ultralytics could run found the missing `flip_idx`
and the OBB/pose split; orienting found iteration 66's harness missing from CI.

Verified: see *Verification performed*.

## Iteration 66

### 66 — every export held to its reader; a workspace run from the application

Asked for directly: "finish everything in this iteration", with the export bar from 65. One
iteration of five parts, said up front, with three things excluded and said so: the
YOLO-World server (a separate, GPL repository this session cannot create), signed
installers (certificates the project does not have) and a real-key AI trial (the user's
keys).

Exports first, against readers rather than round trips: Datumaro 1.13 for VOC, KITTI, MOT,
segmentation and CVAT XML; then CVAT's own XML reader (`dataset_manager/formats/cvat.py`,
run against CVAT's Datumaro fork with its Django imports stubbed) once Datumaro was found
not to read skeletons at all. Ultralytics would not install, so its loader was read and its
rules restated (`img2label_paths`, `verify_image_label`, `YOLODataset.get_labels`).
Reading `verify_image_label` is what found the mixed-row corruption; no reader that was
installed would have.

Then the application. Reading the member service before building its page found the
escalation; reading the version service before building its panel found that "immutable"
releases froze nothing; tracing what a task delete leaves behind found the collector nothing
called. Each was fixed with a failing test first, and each is the server work a panel would
otherwise have shipped to more people. CVAT was read for the member rule
(`organizations/rules/memberships.rego`) and its XML dumper's conventions; neither is
adapted code, and both are in the notices.

Verified: see *Verification performed*.

## Iteration 65

### 65 — COCO exports held to pycocotools

Asked for directly: export quality "top notch, industry grade". The useful question was not
"does it round-trip" — it did — but "does the reader everyone else uses agree", so the
iteration started by installing pycocotools and writing tests against it, and reading how
Datumaro (CVAT's exporter) writes COCO and VOC before changing any convention. Two of its
conventions were followed (VOC coordinates; uncompressed RLE) and one deliberately not
(`iscrowd: 1` for masks) — see *Decisions*. The other formats are the next best action.

Verified: see *Verification performed*.

## Iteration 64

### 64 — annotations made elsewhere can be imported from the task page

The next best action since iteration 62, with the real-service trial of iteration 63 left
waiting for the user's keys. Small by design: the server work was done in 62, and the panel
follows the ground-truth panel's pattern — pure rules in their own module, the component
only wiring. The one thing the harness taught: frame matching differs by format, and the
copy had to say so rather than promise file names.

Verified: see *Verification performed*.

## Iteration 63

### 63 — AI-assisted annotation with an API key: Claude, OpenAI, Gemini, xAI, OpenRouter…

Asked for directly: "add the API key and it will work", for every standard service. That
reversed part of a recorded decision — ADR 0005's "a new user cannot click auto-annotate
without standing something up first" — so it got its own ADR (0010) rather than a quiet
rewrite. The design follows the request shapes, not the vendors: Anthropic's Messages API
through Anthropic's official SDK (the supported way to call it), and one OpenAI Chat
Completions provider that eight services and a local Ollama all accept, with base URLs as
presets in the web client and model names always from the service's own list.

The honest part is in the ADR and on the form: a general vision-language model draws
approximate boxes, which is acceptable only because they arrive as suggestions; and frames
go to the service. Boxes are asked for in 0–1000 coordinates because every service resizes
images by rules the caller cannot see.

Verified: see *Verification performed* — against fakes only.

## Iteration 62

### 62 — an import keeps attributes and tracks

Started on "make import reachable from the application", found by sweeping the server's
routes for any with no client method. Reading the route first, to see what a panel would
expose, found the larger problem: what the import stored was not what the file held. Every
reader filled `ShapeRecord.attributes` and `track_id`, and the route discarded both — a
false claim in the README three times over, and silent loss for anyone importing through
the SDK or CLI. `AGENTS.md` ranks a false claim above a missing panel, and a panel over a
lossy import would have shipped the loss to more people, so the panel waits.

CVAT was read for the rules (`dataset_manager/bindings.py`, `_import_shape`,
`_import_track`): by default it keeps only the attributes a label declares
(`soft_attribute_import` is the opt-in that keeps the rest), and a track is imported as a
track with its shapes as keyframes. Convention only; no code
adapted. CVAT's XML marks the end of a run with an `outside` shape, which the reader here
skips; the import puts the `outside` keyframe back from the gap instead, so a file without
them (MOTChallenge) gets the same result. The writing moved from the route into
`services/datasets.write_import`, which is where `ARCHITECTURE.md` §2 puts it.

Verified: see *Verification performed*.

## Iteration 61

### 61 — a model is added from the application, with an endpoint and a key

Asked for directly: the user wanted to know whether AI annotation is "just add the API key
and it works". Orienting answered it — there was no screen to put a key into. Two things
had been documented and never wired: the panel's "register an inference endpoint", and the
contract's discovery route. CVAT was read for the page (`cvat-ui/src/components/models-page`):
a card per model with its kind and labels, which this follows. CVAT's open-source build has
no add form — its models are Nuclio functions it deploys — so the form is this project's.
Convention only; no code adapted.

Discovery's failures had all been swallowed as "not implemented". That was fine while
nothing called it, and wrong for a form whose job is to tell somebody the key they pasted is
wrong. The route sits in `services/` per the layering rules, and the key is now sent on each
request as well as on the client, because the tests' injected client had never carried it.

Verified: see *Verification performed*.

## Iteration 60

### 60 — a skeleton from outside is stored with joints the editor can read

The next best action, found by iteration 59's contract check and not yet reproduced; it
reproduced as tests at once, in three ways rather than one (COCO by name, native by another
project's ids, an import-created label with no joints). The fix is one service both paths
use, matching by name. CVAT was read for it (`dataset_manager/bindings.py`,
`_import_shape`): it resolves each element with `_get_label_id(name, parent_label_id)`, by
name under the skeleton's label, so the design is CVAT's; no code adapted. One difference,
chosen: CVAT fails the import on a joint the label does not declare, and this drops the
joint and says so in the import's warnings, as it already did for an unknown label. Exporting names was needed for the native format: its
archives carried only ids, which mean nothing in another project. Joints with no names at
all — native archives from before this — are matched by position, the order every format
writes them in.

Writing the inference test found an unrelated 500 on the label routes, which nothing had
exercised with joints; and reading the provider for it found the unscaled joints. The
historical rows are left, deliberately: repairing them is a data migration with its own
decisions and its own tests, and it is the next best action.

Verified: see *Verification performed*.

## Iteration 59

### 59 — the hand-written API types are checked against the server

The candidate this file had carried longest. The hand-written `types.ts` stays — it holds
the comments and the narrower unions the editor relies on — and is held to a generated
`schema.ts` by a compile-time contract, rather than replaced by it. `openapi-typescript`
generates; writing a generator was not considered (`AGENTS.md`: reuse first). It is dev-only
and joins the notices gate's exempt list beside `vite` and `typescript`.

**The contract's first run named 22 mismatches; 20 were optionality** (a field with a default
is optional in the schema and always serialised), handled once in the contract rather than
by loosening `types.ts`. **The other two were real**: `ShapeOut.elements` is `list[dict]` on
the server while the client relies on `label_id` in each joint. Typing it on the server made
everything pass — and would have turned every job holding an imported COCO skeleton into a
500 on read, because the import stores joints by name. Reverted; the gap is held open by name
in the contract, and fixing the import is the next best action.

Verified: see *Verification performed*.

## Iteration 58

### 58 — a resent create is answered, not a 500

The next best action, found by reading in iteration 56. Reproduced as a test first. The fix
treats the job's one-object-per-client-id rule as what it is for: idempotent retries. The
same object again — label, frame, type and points for a shape, label and type for a track —
gets the id it already has; anything else under a reused id is refused through `_entry`,
so it is named, rather than silently dropped. A retry still bumps `annotation_version`,
like any accepted batch.

Verified: see *Verification performed*.

## Iteration 57

### 57 — the label form offers `required`

The next best action, and small: iterations 54 and 55 removed the two reasons it was held
back (no way to set a value; one refused object failing every later save), and the server
rule was already there — `_refuse_stranding_values` refuses a newly required attribute
while an annotation of the label has no value and there is no default. One checkbox per
attribute row, never shown fixed, because whether it is allowed depends on data the form
cannot see; the refusal arrives through the panel's existing error line. The harness's first
draft of the new step died on a Playwright timeout against the old build (no checkbox to
tick); it now reports a missing control as the two FAILs it should be.

Verified: see *Verification performed*.

## Iteration 56

### 56 — unsaved work survives a crash, in both shapes

The next best action from iteration 55, which had found that crash recovery was a false
Done: the copy was written on every edit and never read. Orienting turned up the reason it
could not have worked on the desktop even if it had been read. The window loads the page
from `http://127.0.0.1:<port>`, the local server took a new port every launch, and a
browser keeps IndexedDB per origin — port included — so every launch started with an empty
one. Nothing in an ADR fixes the port; `_free_port`'s objection is to a *fixed* one
colliding, which a remembered port with a fallback avoids. A stable origin was checked for
side effects first: `index.html` is served `no-cache`, assets are content-hashed, and
nothing in `localStorage` depends on starting empty.

**CVAT was looked at for the recovery itself and has none to port** — its client keeps
unsaved changes in memory and warns on leaving — so the design is this project's own: offer
rather than restore, check the offer against the server by client id, and never overwrite
what the session has changed since.

**Reproduced first, as a harness against the build from before the change**: a box drawn
while saves fail and the page closed is not offered back, and a killed-and-relaunched
server comes back on another port. The first run against the new code then failed twice —
the restored box was not drawn while saves still failed, and the relaunch took a new port.
The first was a real gap (`unsavedOn` ignored the batch in flight); the second was the
harness killing only the packaged binary's bootloader. Both are written up above, the
second in `docs/CONTRIBUTING.md`.

**Found, not fixed:** a resent create whose `client_id` the job already has was a 500 (fixed in iteration 58) —
the editor cannot reach it, a script can. See *Next best action*.

Verified: see *Verification performed*.

## Iteration 55

### 55 — one refused object no longer fails every save after it

The next best action since iteration 54, and it was a defect before it was a feature: the
handoff inferred from the retry path that a `required` attribute would poison autosave and
said to reproduce it first. It did, in a browser, on the first try — the `car` refused, the
`sign` after it refused with it, nothing on the server. `AGENTS.md` ranks broken first.

**The fix is the server's to start.** The client could not set the bad object aside because
nothing said which one it was: `"Attribute 'plate' is required"` names an attribute, and the
same batch can hold ten boxes of that label. `write_annotations` now names the entry, in the
`errors[].location` shape request validation already used, so one client reader handles
both. CVAT was read first (`cvat-core`'s `annotations-saver.ts` and
`annotation-common.ts`): its saver fails a whole save too, and it avoids *this* trigger by
giving every attribute a default (`appendDefaultAttributes`) and having no `required` —
which is where starting a new object from its defaults came from. Convention only; no code
adapted.

**The hard part was the display, not the queue.** Setting an object aside and saving the
rest is a few lines. But a save reloads the frame from the server, and a refused new box is
on no server, so the reload that followed a partial save **wiped it off the canvas** — held,
named in a banner, and impossible to select. `withUnsaved` lays what autosave holds back
over the frame, read only when the frame is (re)loaded: on every edit, it would reload the
scene and clear the undo stack under the pointer.

**The harness found one more road to the same place.** `verify_track_canvas_edit.py` failed
once in about fourteen runs, with a 422 on every save after a certain point. It would not
repeat; holding the editor's reads back with `page.route` made it repeat every time: a box
deleted between its save and the reload is still known by its local id, and the deletion
went out under it — unparseable, so the whole request was a 422 naming nothing. Fixed with
the `id_map` every save already returns. Two harness lessons from it are in
`docs/CONTRIBUTING.md`, including a check that could not fail because it counted boxes.

**Found and not fixed: crash recovery does not exist**, though the roadmap said Done. The
draft is written on every edit and nothing reads it. Corrected in `docs/ROADMAP.md` and the
plan; it is the next best action.

Verified: see *Verification performed*.

## Iteration 54

### 54 — an annotator can set an object's attribute values

The next best action since iteration 52, unblocked by 53. Mostly assembly: the engine
already had the undoable-edit pattern (`toggleOccluded`), autosave already routed tracked
objects, and CVAT's split of per-frame versus per-track values is the server's own rule
(`interpolate_track`: values "hold until the next keyframe changes them"), so the web side
copies that rule rather than inventing one.

**Two defects found on the way**, both in the track half: the editor displayed a tracked
object with the track's attributes only, so a per-frame value was invisible; and every
keyframe added in the browser started with no attributes, silently resetting mutable values
from that frame on. See *Bugs fixed*.

**Deliberately not done:** offering `required` on the label form. A required attribute
with no default still makes a newly drawn shape's first save fail and — worse — poison
autosave; that is the new next best action.

Verified: see *Verification performed*.

## Iteration 53

### 53 — a tracked object can be moved on the canvas without breaking every save after it

Started on the handoff's next best action, the attribute value panel, and stopped before
writing any of it: reading `useAutosave` to see how a panel's edit would be saved showed that
a tracked object — drawn under its track's id — would be sent as a shape. A browser run
confirmed it was already broken without any panel: one drag of a tracked box and **every
later save in the session failed**, the rectangle drawn afterwards included. `AGENTS.md`
ranks broken above everything, and a panel built on top would have inherited the defect for
its tracked half, so this iteration fixes the ground first.

**CVAT read for the behaviour.** `cvat-core/src/annotations-objects/track.ts`,
`savePoints`: editing a tracked object's points at a frame stores a shape there, copied from
the interpolated one. `placeKeyframe` is that rule; convention only, no code adapted.

**One design choice worth knowing.** The obvious route was the timeline's existing
`editTrack` mutation. It is the wrong one for the canvas: a drag emits an update on every
mouse move, and `editTrack` writes per call and re-reads the version first, which skips
conflict detection. Autosave already coalesces per object and writes once under the version
it last read, so the tracked edits went there, into a second buffer keyed by track and frame.

**The sweep found a second defect in the same function.** Delete, then Ctrl+Z before the
autosave: the editor showed the object and the server deleted it. Confirmed in a browser,
fixed, including the never-saved case, which failed differently (the undo was ignored).

**The harness caught its author three times**, recorded in `docs/CONTRIBUTING.md`: a
companion check that passed on the bug because the step before it never saved; an "undo"
check that pressed Ctrl+Z after a save — where the stack is already empty — and was really
testing a keypress, found with a request log; and a sabotage that did not compile, so the
sidecar packaged the previous bundle and everything passed. The unchanged bundle hash gave it
away.

**What was still not done:** the attribute value panel itself — built in iteration 54.

Verified, every command run in that session:


* `./scripts/check.sh` on arrival (after restarting the branch from `origin/main`): **all
  twelve pass**. After this iteration: **all twelve pass** — 582 server, 15 SDK, 637 web
  (9 new in `keyframes.test.ts`). `main`'s CI and browser workflows were green on the merge
  of #23.
* Both defects reproduced in a real browser against the packaged app **before** any fix:
  dragging a tracked box → `PATCH` 404, "Save failed", and a rectangle drawn afterwards
  also 404 with 0 shapes on the server; Delete then Ctrl+Z → editor shows 1 object, server
  holds 0 after the save.
* `scripts/verify_track_canvas_edit.py` against the **unfixed** build: 5 of its first 8
  checks failed, one more exposed as vacuous and gated. Against the fixed build: all pass.
  Against the build with the track fix but not the undo fix: exactly the three undo checks
  failed. Sabotage C (`placeKeyframe` never reports a no-op): exactly "gives the track
  nobody moved no keyframe" failed. Sabotage D (the `discarded` bookkeeping removed):
  exactly "a shape drawn, deleted and undone before it was ever saved" failed. A harness-side
  sabotage (no Ctrl+Z) failed "undoing a drag … leaves the moved car where it was", proving
  the drag lands. **One sabotage build failed to compile** (`vite build` exit 1) and
  silently re-packaged the previous bundle; caught by the unchanged bundle hash, redone.
  Final bundle `index-C8cNIcBb.js`, the same hash as the first fixed build.
* On that final build: `verify_track_canvas_edit` (12/12), `verify_mask_brush`,
  `verify_shape_frame`, `verify_keyframe_editing`, `verify_track_timeline`,
  `verify_tool_sync`, `verify_skeleton_tool`, `verify_cuboid`, `verify_attribute_editor` —
  every check in all nine passes.

## Iteration 52

### 52 — a label's attributes can be edited, without stranding what is recorded

Named by this file as next, with the one product question it said should be decided in the
open: what happens to values recorded under an attribute being removed or renamed. Reading
the code first turned the question into a defect. The `PUT` already accepted exactly those
edits — nobody had a form to send one, but the SDK and curl did — and because values are
keyed by name and undeclared keys are refused on save, the failure surfaced one step later,
in somebody else's hands: the annotator's autosave of a box they had only moved. Reproduced
that before changing anything.

**CVAT read first, as `AGENTS.md` now asks.** Its label form and
`LabelSerializer._update_attribute` fix an existing attribute's type and `mutable` flag and
let a select's options grow but not shrink — enforced on the server, not only in the UI. It
allows rename and delete because its values hang off the attribute's id. Here they hang off
the name, so those two are refused while anything is recorded under it and allowed when
nothing is. Convention only; no code was adapted, so ADR 0007's audit does not apply.

**The tests found three more 500s and a silent write** on the way (see *Bugs fixed*), and
the harness found two of its own checks unable to fail under sabotage — one depending on an
earlier step having worked, one meaningful only when the step before it succeeded. Both are
recorded in `docs/CONTRIBUTING.md` beside the earlier variants.

**What the form does not do, deliberately:** offer `required`, and set a value on a shape.
The second is the next piece of work, and the first waits for it.

Verified, every command run in that session:


* `./scripts/check.sh` on arrival: **eleven of twelve** — `mypy (server)` failed on an
  untouched tree (`"Base" has no attribute "confidence"`, `services/annotations.py`, mypy
  2.3.1). After the fix and all of this iteration: **all twelve pass** — 582 server tests,
  15 SDK, 628 web, ruff/format/mypy/eslint/tsc clean, notices ok.
* `pytest server/tests/api/test_label_schema.py`: 35 pass. 18 of the 20 in
  `TestEditingAttributes` were written before the service change and 16 of those failed
  against it (one only because of a bug in the test's own helper, fixed); the defect was
  also reproduced end to end first (a `PUT` removing `colour` → 200, then the
  editor-shaped save of the untouched shape → `422 Unknown attribute(s) for this label:
  colour`).
* The same two test classes (`TestEditingAttributes`, `TestEditingALabel`), 27 tests, run
  against a **real PostgreSQL 16** with JSONB columns via a throwaway fixture override
  (not committed; CI's Postgres job only runs migrations). Confirmed the rows landed in
  PostgreSQL.
* Sabotage, server: removing the temporary-name step makes the name-trade test fail with
  `IntegrityError`. Restored.
* `npm --prefix web run build` (exit 0) → `python desktop/sidecar/build.py --skip-tests`
  (exit 0) → `scripts/verify_attribute_editor.py`: 16 checks pass. Two sabotage rebuilds:
  **UI** (save ignores the drafts, type picker enabled) failed 6 checks; **server** (the
  refusal disabled) failed 8, including the editor's save of the box being refused.
  Restored; final bundle `index-B7-P7J9E.js`, identical to the server-sabotage build whose
  web source was already the restored one.
* `scripts/verify_label_schema.py`, which drives the same edit form: all 17 checks pass.

## Iteration 51

### 51 — every timestamp is UTC, and says so

The defect iteration 50 found and deliberately left for its own diff. `DateTime(timezone=
True)` is honoured by PostgreSQL's `timestamptz` and cannot be honoured by SQLite, which has
no time-zone type: the same column handed back an aware `datetime` from one backend and a
naive one from the other.

**Two ways that escaped, and the quiet one is the one that mattered.** In Python it is loud
— comparing a naive value read from SQLite against an aware `utcnow()` raises `TypeError`,
so it announces itself. Over the wire it said nothing: the same instant came back as
`...Z` from an instance that had just been written and with **no suffix at all** once the
row had been read back, and `new Date('2026-09-21T08:29:23')` in a browser is *local* time.
The desktop shape is the SQLite one, so every time it displayed was shifted by the viewer's
own UTC offset — silently, and correctly-looking for anybody sitting in UTC.
`ProjectsPage` renders `new Date(project.created_at).toLocaleDateString()` and `issues.ts`
orders threads by comparing these as strings, which two formats break.

**`core/types.py` is where this belongs, by that file's own rule.** Its docstring already
says the decorators there "are the only place that difference [between PostgreSQL and
SQLite] is allowed to exist", and `EnumString` exists for an exactly analogous reason — a
value read back being an ordinary `str` so that `is SomeEnum.MEMBER` is silently false.
`UTCDateTime` joins them: aware UTC on the way in and on the way out, a naive value assumed
to be UTC because `utcnow` is the only thing that writes one, and an offset value converted
rather than relabelled. All fifteen `DateTime(timezone=True)` columns now use it.

**No migration, deliberately.** `load_dialect_impl` returns `DateTime(timezone=True)`, so
the DDL emitted is the DDL that was already there; nothing about the stored data changes,
only how it is read. A migration would have been a no-op with a version number.

**Confirmed both tests bite** by making `process_result_value` return the value untouched:
the two new ones in `test_timestamps.py` fail, and so do all three of iteration 50's
whole-body comparisons, which is the point — that property is now strict rather than
excluding two fields with an apology.

**No browser harness for this, and not because it is hard.** This container runs in UTC, so
a harness that rendered a date and compared it against the API would pass whether or not the
bug is present: local and UTC are the same thing here. A check that cannot fail is the trap
the last four iterations have each recorded a version of, and adding one here would have
been the most literal case of it yet. The API-level assertion — that both spellings of the
same instant carry an offset — is the one that actually distinguishes the two states.

Verified: `./scripts/check.sh` green, all twelve steps — 562 server tests (2 new in
`test_timestamps.py`), 15 SDK and 610 web unchanged. `TestAWriteAgreesWithTheNextRead` now
compares whole bodies, with nothing excluded.

## Iteration 50

### 50 — the fourth and fifth instances of a bug found by looking, not by tripping

Three iterations in a row had each turned up the same pair of defects while building a
screen: a nullable field an `is not None` test could set but never clear, and a response
carrying an eagerly-loaded relationship from before the write. Job assignment in 46, label
attributes in 49. At three, it is a pattern rather than a coincidence, and the honest next
move is to go and find the rest rather than wait for the sixth to be reported by somebody
using the product.

**The audit is small, because the surface is small.** Five relationships in the whole domain
are `lazy="selectin"` (`Project.owner`, `Task.owner`, `Task.assignee`, `Job.assignee`,
`Job.reviewer`), and every route that writes one of them and returns it is a candidate.
`PATCH /tasks/{id}` and `PATCH /projects/{id}` had both defects, on `assignee_id` and
`owner_id` — and `description` had the clearing half on each, which is the same bug wearing
plainer clothes: a task description could be written and never removed.

**And a third kind of staleness in the same sweep.** `PATCH /tasks/{id}` returns
`TaskDetail`, the same model `GET` returns, with `progress` left null — `read_task` computed
it and the update route did not. One response model with two shapes is a trap for exactly
the caller these fixes are for: a screen rendering what a write answered would blank the
progress bar it was showing a moment earlier. Both routes now build the response through one
`_task_detail`.

**The test that states the property, rather than ten tests that state instances.**
`TestAWriteAgreesWithTheNextRead` asserts that a `PATCH`'s body equals the next `GET`'s,
over the whole body rather than field by field, for a task, a project and a job. That is the
property all three defects violate, and it is the one a future route will violate too.

**It found a fourth thing, which is deliberately not fixed here.** The whole-body comparison
fails on `created_at`/`updated_at` — not because the instants differ, but because the same
instant serialises as `...Z` from a freshly-written instance and with no suffix once read
back from SQLite. That is a real defect and a nastier one than it looks (a browser reads a
suffix-less timestamp as *local* time, so the desktop shape shows every time shifted by the
viewer's offset), but it is a cross-cutting change to a column type and belongs in its own
diff rather than folded into this one. The test excludes exactly those two fields, says why
in a comment, and *Next best action* carries it as the next piece of work.

Verified: `./scripts/check.sh` green, all twelve steps — 560 server tests (10 new in
`test_partial_updates.py`), 15 SDK and 610 web (both unchanged; no client code touched).
No browser harness: nothing on any screen changed, and the three routes are API-level.

## Iteration 49

### 49 — a label can be renamed, without losing what is attached to it

The other half of iteration 48, and the half that had a stated reason for waiting. It turned
out the reason was overstated: I wrote here that a rename "is not a name box; it is an
attribute editor, and the two ship together or not at all". Not so. `PUT` is a replace, but
a payload rebuilt from the label **as the server reported it** carries the attributes
through untouched — `update_label` reuses an attribute row whose id comes back — so renaming
is safe without touching attribute editing at all. Correcting that here because the previous
entry would have sent the next session after a much larger piece of work than this needed.

**Two server defects, both found by writing the tests before the panel.**

* **A rename walked straight around the duplicate-name rule.** `create_label` has always
  refused a second label of the same name; `update_label` did not check at all, so
  `pedestrian` could simply be renamed to `car`. That does not stay cosmetic: exports key
  classes *by name* — COCO categories, a YOLO class list, this project's own class
  distribution, which is a `Record<string, number>` — so two labels called `car` merge or
  collide the moment the dataset leaves.
* **The response reported attributes it had just deleted.** `_label_out` re-reads the label
  with `selectinload` after the commit, but SQLAlchemy skips loader options for an instance
  already in the session, and `expire_on_commit=False` leaves the old collection in place.
  A `PUT` that emptied a label's attributes came back still listing them. This is the third
  appearance of this exact bug shape in four iterations (the job's `assignee`, then
  `reviewer`, now this), and the third different fix for it — `session.refresh` there,
  `populate_existing=True` here, because the read is a fresh query rather than the written
  instance.

**`LabelOut` cannot be sent back to `PUT`, which is worth knowing before writing a client.**
`LabelIn` is a `StrictModel`, so the `project_id` and `parent_id` every read carries are
rejected outright with a 422. The natural safe pattern — read it, change a field, send it
back — does not work without stripping them first, and that knowledge now lives in one
function (`labelToPayload`) with a test, rather than being rediscovered. The alternative
would have been to let the input schema ignore those fields; rejected, because this codebase
deliberately rejects unknown keys rather than dropping them, and the same reasoning applies
here.

**A fixture that made a check unable to fail, again, and caught the same way.** Sabotaging
the rename to post a partial payload correctly failed "keeps its attribute definitions" —
and left "stays where it was in the schema" **passing**, because the label under test was
`car` at position 0 and the sabotage sets position 0. The seed now puts `pedestrian` first
so the renamed label sits at position 1, and the check asserts that too, so a fixture
change that quietly reintroduces the hole fails rather than passes. That is the same lesson
as iteration 47's summary line, in a different disguise.

**And the build trap caught something real, for the first time since it was written down.**
`npm run build` failed on a `tsc -b` error in the new unit test file — which `npm run
typecheck` had not reported, since the two use different project configurations. Because
`vite build` never ran, the sidecar packaged the *previous* bundle, and the harness ran
happily against code that did not include this iteration's changes at all. Caught by
checking the build's exit status rather than trusting the command, exactly as iterations 36,
39 and 45 say to. Worth noting that the harness's failure was a Playwright timeout on a
missing element, which looks nothing like "you tested the wrong bundle".

Verified: `./scripts/check.sh` green, all twelve steps — 550 server tests (7 new in
`TestEditingALabel`), 15 SDK (unchanged), 610 web (5 new for `labelToPayload`).
`scripts/verify_label_schema.py` grew from twelve checks to seventeen and all pass against a
rebuilt sidecar; the partial-payload sabotage was confirmed to fail exactly the two rename
checks and was then restored, with the bundle hash back to `index-BaAzC0sN.js`.

## Iteration 48

### 48 — a project's label schema can be changed after the project exists

Named by this file as next, and found the same way the last four were: `api.createLabel` sat
in the web client with no caller. The consequence is about as ordinary as this product gets
— a project created with `car` and `pedestrian`, and then a van in the third photograph.
`POST`, `PUT` and `DELETE /projects/{id}/labels` have all existed since the initial schema,
the policy engine gates them at `MAINTAINER`, and the only way to reach any of them was the
SDK, the CLI or curl.

**A defect the tests found before the panel existed: a label added later sorted into the
middle.** The listing orders by `(position, name)` and every label sent without a position
took 0, so `aardvark` added to a `car`/`pedestrian` schema came back *first*. That is not
cosmetic: the schema's order is the order the editor's label picker shows and the order its
number-key shortcuts run in, so adding a class silently renumbered the shortcuts an
annotator had learned. The route now counts the project's existing top-level labels and
passes that as the default position — `create_label` already took a `default_position`
parameter for exactly this, used when a project is created and by nothing else. An explicit
position is still honoured, which a test pins.

**Delete is offered because the server already made it safe.** `delete_label` counts the
shapes, tracks and tags referencing the label and refuses with a 409 rather than cascading,
which its own docstring has always said. That is what turns "delete a label" from a
destructive button into an ordinary one: the panel shows the server's own refusal, and the
harness checks that both the label and the annotation are still there afterwards. A
courtesy count beside each label comes from the class distribution the statistics panel
already fetched, so the usual case is not "press delete, read an error".

**What is deliberately not built, and why.** Editing a label in place. `PUT` replaces a
label's attributes wholesale — `update_label` reuses an existing attribute row only when the
client sends its id back — so a rename box posting `{name, color}` would delete every
attribute definition on that label and the schema validating the values already stored on
annotations with it. That needs an attribute editor, which is its own piece of work, and it
is now *Next best action* rather than a quiet gap.

**No duplicate check in the browser, on purpose.** The server's comparison is a
case-sensitive string match in one place; a second copy here would be a second thing to keep
true, and it would be the one that was wrong. The panel sends the name and renders "A label
named 'car' already exists in this project". What the pure module *does* do is trim the name
and collapse its internal whitespace, because "school  bus" and "school bus" are the same
class to everybody except a string comparison — and a string comparison is what decides
whether it is a duplicate.

**A third variant of the same harness mistake, in one iteration's own draft.** Iteration 46
learned that a check has to be made to fail; 47 added that the fixture is part of the check;
this one adds **do not wait for the thing you are about to assert**. The first draft waited
for the new label's name to appear in the editor and then checked that it had — which can
time out, but can never print a FAIL. Rewritten to wait for the label list as a whole and
assert on that label's own id. The delete sabotage found a second, related one: reading
`[data-label-error]` with `inner_text` on a page where nothing rendered it killed the run
with a Playwright timeout instead of reporting the two failures, so a `text_of` helper now
returns `""` for an element that is not there. A check looking for something *missing* has
to read defensively.

**Both sabotages confirmed to bite.** Reverting the position default put `van` back in the
middle and failed exactly that check; deleting the error banner failed exactly the two
checks about the server's refusal reaching the screen, and nothing else. Restored, rebuilt,
and the bundle hash came back byte-identical (`index-Cg6bXkv6.js`).

Verified: `./scripts/check.sh` green, all twelve steps — 543 server tests (8 new in
`test_label_schema.py`), 15 SDK (unchanged), 605 web (12 new in `labelSchema.test.ts`).
`scripts/verify_label_schema.py`'s twelve checks pass against a rebuilt sidecar, and it is
registered in `.github/workflows/browser.yml` and `docs/CONTRIBUTING.md`. No other harness
drives the project page, so there was nothing adjacent to re-run for this one.

## Iteration 47

### 47 — a reviewer can ask what is waiting for them

Straight on from iteration 46, and named by this file as next: the assignment existed, the
decision existed, and between them there was no way in. `GET /jobs?mine=true` has filtered
on `assignee_id` alone since early in the project, so a reviewer with four jobs named to
them could not ask for them — they opened each task in turn and read its job list, which
works for a demo and not for a person with a day's worth of review.

**Two questions, not one filter with two spellings.** `reviewing=true` sits beside
`mine=true` and narrows independently, so asking both gives the jobs where the caller is on
*both* ends of the loop rather than either. That is the reading somebody will expect from
two filters, and it makes `reviewing=true&state=submitted` — which is what a queue actually
is — fall out of the existing `state` parameter instead of needing a special case. A
`reviewer_id` parameter mirrors the `assignee_id` the listing has always accepted, for the
manager asking what one person is holding.

**The endpoint had no test at all — not one.** Not for `mine`, which the My work page in the
navigation bar has always run on every visit, and not for the membership subquery that
decides whose work a caller can see. Five tests now cover it, and writing them turned up the
trap this file keeps recording: **two of the five passed before the feature existed.**
FastAPI ignores an unknown query parameter, so `reviewing=true` was silently dropped and the
assertions happened to hold anyway — one fixture had a single job, so "the list is exactly
this job" was true of the unfiltered listing too. Both were rewritten with a control job
that makes the unfiltered answer different from the filtered one. A test that passes before
its feature exists is not a weak test; it is not a test.

**The queue names the task, which the listing had loaded and never returned.** `GET /jobs`
has had `selectinload(Job.task)` since it was written, for a field nothing read. Across
every project, "Job #2 · frames 0–1" identifies a job to the server and to nobody else. A
new `JobListing` schema carries `task_name` and `project_id` on the cross-project listing
only: `Job.task` is an ordinary lazy relationship, so putting those on `JobOut` itself would
oblige every other job route to start loading it for a field they have no use for.

**Split on what can be acted on, not on everything named to you.** Only a `submitted` job
can be reviewed — the server's rule, and `review.ts`'s `isReviewable`, imported rather than
restated so the two cannot drift. `myWork.ts` partitions on it, and the summary line counts
only the actionable half: a reviewer holding four half-drawn jobs has nothing to do today,
and "4 waiting" would send them looking for work that does not exist. The other half is
still listed, because "nothing is named to you" and "nothing is ready yet" are different
things to tell somebody, and an empty panel says the first when it means the second.

**A migration, and the first one in this repository ever run backwards.**
`ix_job_reviewer_state` is `ix_job_assignee_state` with one column changed, since the queue
is the same query shape as the annotator's landing page and deserves the same index.
`docs/CONTRIBUTING.md` has always asked for migrations "tested in both directions" and
nothing in the suite had ever moved one down — the whole suite only migrated a fresh
database up to head. `test_the_newest_migration_runs_in_both_directions` drives the head
revision down and up again on a real SQLite file, and confirmed it bites by stubbing the
`downgrade` body and watching it fail. That needed `desktop.migrate` split into
`alembic_config` plus a one-line upgrade, so a test can drive the same configuration the
application uses rather than a copy of it.

**The harness sabotage is the one worth remembering.** Pointing the page's review query at
`mine` instead of `reviewing` failed four checks — and left the summary check *passing*,
reading "1 job waiting on you" exactly as expected, because the fixture happened to contain
exactly one submitted job either way. A second control job fixes it: under the sabotage the
page now says "2" and the check fails. Iteration 46's lesson was that a check has to be made
to fail before it can be believed; this one adds that the **fixture** is part of the check,
not scenery around it. The sabotage also crashed the harness on a missing click target,
burying four real failures under a Playwright traceback, so the run now bails out cleanly
with its failure list when the queue is already wrong.

Verified: `./scripts/check.sh` green, all twelve steps — 535 server tests (6 new: five for
the listing, one for the migration), 15 SDK (unchanged), 593 web (9 new in `myWork.test.ts`).
`scripts/verify_review_queue.py`'s twelve checks pass against a rebuilt sidecar, and it is
registered in `.github/workflows/browser.yml` and `docs/CONTRIBUTING.md`. The sabotage above
was restored and the rebuilt bundle hash came back byte-identical (`index-CrOWMP8i.js`).
`verify_job_assignment.py` and `verify_job_review.py` re-run and pass.

## Iteration 46

### 46 — a job can be handed to a person, and taken back

The item this file named as next, and the other half of the loop iteration 45 opened: a
reviewer could rule on a job, and nothing in the product could say whose job it was.
`Job.assignee_id` and `Job.reviewer_id` have been in the domain model, enforced by the policy
engine (`(JOB, ASSIGN)` floors at `Role.REVIEWER`) and settable through `PATCH /jobs/{id}`
since the first iterations. No screen set either, and `web/src/api/client.ts` had no
`members` method at all — so there was not even a way to ask who the candidates *were*.
Dividing a task between three annotators meant three API calls from a terminal.

**Two server bugs, both found by writing the tests first, and both invisible to a test that
asserts against the database.** Four went into `TestJobAssignment` before `update_job` was
touched; three of them failed:

* **A job could be assigned and never unassigned.** `update_job` read an omitted field and an
  explicit `null` identically — `if payload.assignee_id is not None` — so a nullable column
  had no route back to null, and nothing else in the product could put it there either.
  Fixed with `payload.model_fields_set`, which is the only thing that distinguishes "leave it
  alone" from "clear it" in a partial update, and the reason those schema fields are optional
  in the first place.
* **The response named the previous holder.** `assignee` and `reviewer` are `lazy="selectin"`
  relationships and the sessionmaker is `expire_on_commit=False`, so writing the *id* left
  the already-loaded relationship object untouched: a job gaining its first assignee came
  back with `assignee: null`. A picker that renders what the server just returned would have
  reset itself to Unassigned in front of the person who had that moment assigned it. Fixed by
  refreshing exactly the fields the request wrote.

Both are about what the API *says* rather than what it stores, which is why they survived
this long under a suite that reads rows back.

**Who is offered differs by field, and that rule is pure.** `assignment.ts` owns it —
anyone who can hold work for the annotator, `reviewer` and above for the reviewer, sorted by
the label each is shown under, with `describePerson` preferring a full name where there is
one. Nine unit tests pin it, including the one that pairs with the server fix: the empty
option produces `{"assignee_id": null}`, an explicit null, never a dropped key.

**No client-side permission check, on purpose, for the third panel running.** Whether this
caller may assign is the policy engine's answer
([ADR 0002](./docs/adr/0002-in-process-policy-engine.md)): the pickers render, and a caller
without the rank gets the server's own 403 shown beside the row. A copy of `ROLE_FLOOR` in
the browser would be a second thing to keep true, and it would be the one that is wrong.

**A harness check that could not fail, caught by trying to make it fail.** The claim that
using a picker does not navigate is the entire reason they are *siblings* of the row's
`<Link>` rather than children — the trap the timeline's keyframe markers already hit once.
Nesting them inside the link deliberately, to watch the check go red, did nothing: it still
passed, because Playwright's `select_option` dispatches a change event without a click, so
nothing ever bubbled to the anchor. Clicking first, as a person does, makes it fail exactly
as it should. Worth stating plainly, because the check had been written, read and run green
before that: it was asserting nothing, and looked identical from the outside to one that was.

**A false claim removed while here.** `web/src/api/types.ts`'s header said these types "are
checked against the live OpenAPI schema in CI (`scripts/check-api-types.mjs`)". That script
has never existed and nothing in the repository references it — a reader trusting the header
would believe a hand-maintained file was machine-verified against the server. Replaced with
what is true (nothing checks them) and with the thing that would make it true, now a
candidate under *Next best action*.

Verified: `./scripts/check.sh` green, all twelve steps — 529 server tests (4 new in
`TestJobAssignment`), 15 SDK (unchanged), 584 web (9 new in `assignment.test.ts`).
`scripts/verify_job_assignment.py`'s twelve checks pass against a rebuilt sidecar, and it is
registered in `.github/workflows/browser.yml` and `docs/CONTRIBUTING.md`. The nesting
sabotage above was restored and the rebuilt bundle hash came back byte-identical
(`index-BIxfswFW.js`) before the green run was trusted. Also re-ran `verify_job_review.py`,
`verify_ground_truth_setup.py` and `verify_frame_count_warning.py` — the other three
harnesses that drive this page or this job's state — and all pass.

## Iteration 45

### 45 — a reviewer can rule on a job, from the application

Found by the habit now recorded under *Next best action* rather than by working down a list:
with the tree green and nothing named as unblocked, I listed every method on
`web/src/api/client.ts` and grepped each for a caller. `reviewJob` had none. Neither the
editor nor any other screen could accept a job or send one back — an annotator could press
Submit, and from there the only way onward was the SDK, the CLI or curl. `docs/ROADMAP.md`
said "Job assignment and the review state machine | **Done**", which was true of the API and
false of the product, in a file whose own header defines Done as "implemented and tested".
This is the fourth time this exact shape has turned up here (issues, auto-annotate,
suggestion review, now this), which is why the tell is written down this time rather than
just used.

**The panel is the reviewer's, and renders only when there is a decision to make.**
`ReviewPanel.tsx` follows `SuggestionsPanel`'s rule — nothing at all unless the job is
`submitted` or this session has just decided one — so a job being annotated pays no rail
space for it. It sits last, after the issues and the quality report, because that is the
order the decision is actually made in: read the objects, read what was raised, check the
score, then rule.

**Sending work back requires a reason; accepting does not.** The endpoint takes an optional
comment and files it as an issue on the job. The UI makes it mandatory for a rejection —
disabled button, whitespace does not count — because a job that comes back with nothing
attached tells the annotator only that it was refused, which is the exact failure the
endpoint's comment support exists to prevent. The API is deliberately left permissive: a
script that has already said why elsewhere keeps the option, a person clicking a button does
not. Accepting needs no explanation, so it has no such gate.

**No client-side permission check, on purpose.** Whether this caller may review is the
policy engine's answer ([ADR 0002](./docs/adr/0002-in-process-policy-engine.md)), so the
panel shows the controls and renders the server's own 403 if it comes — the same choice
`QualityPanel` and `GroundTruthPanel` already document. A second copy of the role table in
the browser would be a second thing to keep true.

**A real defect found in the header while building beside it.** Submit was disabled only for
a job already `submitted`, so on an `accepted` job it was enabled and sent the
`accepted → submitted` transition the server refuses with a 409 — and the mutation had no
error handler and nothing rendered its failure, so pressing it did nothing, visibly or
otherwise. `canSubmit` now mirrors the server's own `ALLOWED_TRANSITIONS` for the one
transition that button performs (`new`, `in_progress`, `rejected`), and a failed submit now
renders in the same banner the autosave error already used — a submit can still fail for a
reason no predicate can anticipate, and silence was the wrong answer to that too.

**Two of the seven harness checks are about the gates, because the rest would pass without
them.** `scripts/verify_job_review.py` drives the whole loop against the packaged
application — submit, send back with a reason, read that reason back **as an issue over the
API** rather than trusting the panel that just claimed to have filed it, find it in the
issues panel on reload, resubmit, accept — and then checks the two things a working-looking
implementation could still get wrong: that send-back is refused with an empty or
whitespace-only box, and that Submit is disabled on the accepted job at the end. Confirmed
both bite by sabotaging `canReject` and reverting `canSubmit` to the old predicate: exactly
those three checks failed and the other thirteen passed. Restored, and confirmed the rebuilt
bundle hash came back byte-identical (`index-lvuBOtZC.js`) before trusting the green run.

**The sabotage did not compile the first time, which is the trap this file has warned about
twice.** Stubbing `canReject` to `return true` left its parameter unused, `tsc` failed, and
`vite build` therefore never ran — so the sidecar would have been packaged with the *fixed*
bundle and the harness would have "passed" against code it was not testing. Caught by
checking the build's exit status rather than assuming it, exactly as iterations 36 and 39
say to.

Also re-ran `verify_issues_panel.py` and `verify_quality_panel.py`, which drive the same
editor page and could have been disturbed by a new panel in the rail. Both pass.

**Pruned while here:** the header note had grown into a seventeen-line changelog of which PR
carried which iteration, which helps nobody — replaced with the two facts that do (PRs here
merge fast, sometimes mid-session; a merged branch gets restarted from `origin/main`, which
is what this session did to start).

Verified: `./scripts/check.sh` green, all twelve steps — 525 server tests and 15 SDK
(unchanged; no Python touched), 575 web (11 new in `review.test.ts`). The new harness's
sixteen checks pass against a rebuilt sidecar, and it is registered in
`.github/workflows/browser.yml` and `docs/CONTRIBUTING.md`.

## Iteration 44

### 44 — `scripts/` gets a real ruff config, and its 42 pre-existing issues

The item this file itself named as next: iteration 43 found that `ruff check scripts/`
reports real, pre-existing violations, and that neither `check.sh` nor either CI workflow
lints the directory at all — `ci.yml`'s two `ruff check .` calls are scoped to `server/` and
`sdk/python` by their own `working-directory`. Small, self-contained, unblocked, exactly the
kind of task this session's own SDK-linting fix (iteration 42) already established a pattern
for: find a coverage gap, close it, fix what it finds.

**The config had to come before the fixes, not after, because the two interact.** Running
`ruff check` with no config at all uses ruff's own bundled defaults, which is a different
rule set than this project uses anywhere else — that is what made several of the existing
`# noqa: E402`/`# noqa: ANN001`/`# noqa: N802` comments look "unused" in the first pass.
Blindly accepting `RUF100`'s fix-it suggestion and deleting all of them would have been
wrong: once a real config selecting `E` (which includes E402) is in place, ruff's own
analysis says the E402 ones are still genuinely unused — this codebase's particular
`sys.path.insert` + import pattern does not trip E402 either way — but only *after* checking
under the real config, not before. `scripts/ruff.toml` (a bare ruff config, not a
`pyproject.toml` — this directory is a bag of scripts, not an installable package) mirrors
`server/pyproject.toml`'s and `sdk/python/pyproject.toml`'s `[tool.ruff]` sections:
`select = ["E", "F", "I", "UP", "B", "C4", "SIM", "RUF"]`, no `ASYNC` since nothing here is
async.

**`ruff format` was deliberately not added, only `ruff check`.** `ruff format --check
scripts/` reports 21 of 21 files would be reformatted — it would rewrite the hand-aligned
`check(condition, "passed", "failed")` multi-line call style used throughout every harness
into ruff's own one-argument-per-line convention. That style is clearly deliberate, not
sloppy, and consistent across the whole directory; enforcing the formatter here would mean
either living with a wholesale, unrelated reformatting of eighteen files or fighting the
formatter with `# fmt: off` everywhere. Lint catches real issues without opinion on layout;
format has an opinion this codebase has already, deliberately, chosen not to share.

**The 42 issues, once the real config was in place, were 9 categories of a much smaller
set than they first looked**: `RUF100` (16, unused `noqa` — safe once E402 was confirmed
still inapplicable), `E501` (9, lines a few characters over 100 — wrapped by hand, in two
cases by extracting a named variable that also removed real duplication:
`verify_mask_brush.py` computed the identical RLE-area expression three times across
`first_area`/`grown_area`/`shrunk_area`, now one `mask_area()` helper), `RUF012` (1, a
`BaseHTTPRequestHandler` subclass's shared class-level list -- `ClassVar[list[dict]]`, not a
behaviour change, since the docstring already said the sharing was intentional), `F541` (1,
a stray `f` prefix on a string with no placeholders), `E741` (1, a comprehension variable
named `l`, renamed `row`), `I001` (1, `tomllib` sorted into the wrong import group),
`RUF001` (1, an intentional `×` in a generated Markdown table, silenced with a comment
saying why rather than replaced with `x`).

**Every touched harness was re-run against a real packaged server**, not trusted from the
diff alone, because two of the fixes were genuine (if tiny) refactors rather than pure
formatting: `verify_mask_brush.py` (`mask_area` extraction), `verify_shape_frame.py`,
`verify_skeleton_tool.py`, `verify_view_settings.py`, `verify_auto_annotate.py` (the
`ClassVar` annotation and the `do_POST` naming-convention comment removal), plus
`check_notices.py` and `verify_local_import.py` (already re-run in iteration 43 for an
unrelated reason). All still pass. `extract_sample_images.py` is the one exception: it is a
one-time extraction that overwrites the committed sample photographs and their credits file
on every run, so it was reviewed by reading the diff rather than executed — the edit is a
two-variable extraction with no changed output, and running it risks a real side effect
(rewriting checked-in images) for a check that reading the diff already settles.

**Wired into both `check.sh` and CI, matching how the SDK gap was closed last iteration.**
A new `ruff (scripts)` step in `check.sh`, and a new `Ruff (scripts/)` step in `ci.yml`'s
`server` job (already has `ruff` installed via `server[dev]`; the step just runs without
`working-directory: server` so it resolves from the repo root instead).

Verified: `./scripts/check.sh` green, all twelve steps now (`ruff (scripts)` is the twelfth)
— 525 server tests, 15 SDK, 564 web, all unchanged; this iteration touched only `scripts/`,
`scripts/check.sh` and `.github/workflows/ci.yml`. `ruff check scripts/` and
`ruff check sdk/python`/`server` all clean; `verify_local_import.py`,
`verify_mask_brush.py`, `verify_shape_frame.py`, `verify_skeleton_tool.py`,
`verify_view_settings.py` and `verify_auto_annotate.py` all pass against a rebuilt sidecar
after their edits.

## Iteration 43

### 43 — a browser user can now add media to a task after creating it, and a large file survives a dropped connection

Continued straight from iteration 42 in the same session: the SDK and CLI could resume an
upload, but the protocol still had no way to reach it from the actual product. Looking for
where it should plug in turned up something bigger than "wire it into the existing panel" —
**there was no existing panel**. `TaskPage.tsx`'s only upload control, "Add media from this
computer," is desktop-only local-import; the only place a browser session could ever attach
a file to a task was the create-task form on the project page, which is a one-time step.
After that, a server user had no UI path to add another photograph to an existing task —
only the SDK's `upload()` could. That is a real gap in the manual-first workflow this file's
own Status paragraph calls "complete end to end," not only a missing wire-up of the
resumable protocol, and it is fixed by the same change: a new "Upload media" panel, visible
in both shapes, not gated behind `isDesktop()`.

**Small and large files take different paths, on purpose.** `partitionBySize` (new,
`resumableUpload.ts`) routes anything at or over 20 MB through the resumable protocol and
everything else through the existing single-request `uploadAssets` batch call. Sending every
file through a chunked session regardless of size was the first instinct and the wrong one:
the SDK's own `upload()` batches for the identical reason stated in its own docstring — a
handful of ordinary photos is cheaper as one request than as several sessions each paying
for their own create/complete round trip. Only a file large enough that restarting it from
zero would actually cost something goes through the more expensive protocol.

**Resuming across a page reload needs somewhere to keep the session id that survives the
reload, and the in-memory `File` object does not.** `localStorage`, keyed by the file's name
and size — there is nothing more stable to key it by before the first byte has landed — is
what lets a person who re-selects the same file (the natural way to retry a failed upload)
be recognised as continuing rather than starting over. `recallUploadId`/`rememberUploadId`/
`forgetUploadId` wrap it in the same try/catch-and-degrade pattern `client.ts`'s `tokenStore`
already uses, for the same reason: losing the pointer in private-mode Safari costs a restart
from zero, never correctness, so every access degrades to "nothing remembered" rather than
throwing.

**The file input is reset after every attempt, deliberately**, because a browser does not
fire `change` for selecting the exact same file twice in a row unless the input's value was
cleared first — and selecting the same file again is exactly how a person retries a failed
upload here. Missing this would have made the whole resumption story invisible: the id would
be remembered correctly, but nothing would ever call `uploadResumable` again to use it.

**The harness's own first version proved nothing about resuming, the same trap this
session's SDK test fell into first.** Interrupting an upload and calling it again with the
right `uploadId` produces a correct final asset even from a client that silently starts a
fresh session and ignores the one it was given — a full re-upload succeeds too. Learned once
already this session (the SDK's resume test), so this time the harness was written to check
the *mechanism*, not just the outcome, from the start: `scripts/verify_resumable_upload.py`
intercepts every `PATCH` to the uploads endpoint, records each one's `Upload-Offset` header,
lets the first through, and aborts the second with `connectionreset` — standing in for a
dropped connection rather than a server-side rejection. It then asserts the retry's first
recorded offset is the chunk size, not zero, and that the retry sends only the three
remaining chunks of four, not the whole file again. Confirmed both new checks actually bite:
disabled the `recallUploadId` lookup, rebuilt (confirmed the bundle hash changed), watched
the retry restart from offset 0 and send all four chunks, restored it, rebuilt again
(confirmed the bundle hash came back byte-identical), and reran green.

The large test file is 3000×3000 pixels of `os.urandom` saved as PNG — true random noise
rather than a photograph, because PNG's lossless compression cannot shrink it, which is what
makes the resulting byte count (and therefore the exact chunk boundaries the harness asserts
against) predictable rather than "however well a real photo happened to compress."

**Also proved in the same harness**, since it was already driving a plain browser session:
the new panel is present for a browser session and the desktop-only local-import panel is
correctly absent from it (the actual gap this iteration closes); an ordinary small image
triggers zero `PATCH` calls, confirming the size-based routing does not chunk something that
should not be; exactly one asset lands from the interrupted-then-resumed large upload, not
two; and the task's frame count and job list are correct afterward.

**A real regression this iteration introduced, caught by running someone else's harness
rather than only its own.** The new button was first labelled "Choose files to upload…";
`scripts/verify_local_import.py` — unrelated to this change, on the same page — started
failing with a Playwright strict-mode violation, because `get_by_role(name="Choose files")`
does substring matching by default and both that harness's own desktop-only button and the
new one now contained the phrase "Choose files". Fixed by renaming the new button to "Upload
files…", which shares no substring with the existing one, rather than patching the
unrelated harness's locator — the two buttons do different things and should not read as
almost the same label regardless of whether a test happens to notice. Reran every harness
that touches this page (`verify_local_import.py`, `verify_frame_count_warning.py`,
`verify_ground_truth_setup.py`, and this iteration's own) to confirm nothing else on
`TaskPage.tsx` was disturbed.

**Found, not fixed: `scripts/*.py` has no lint coverage anywhere**, not in `check.sh`, not
in either CI workflow (`ci.yml`'s two `ruff check .` calls are both scoped to `server/` and
`sdk/python` by their own `working-directory`). Running `ruff check` against a script in
that directory directly turns up real, pre-existing violations in at least one other
harness (`verify_auto_annotate.py`: an unused `noqa`, a missing executable bit, a mutable
class default). This iteration's own new script was made clean by hand rather than by a
check that would have caught it. Left alone rather than folded into this change — fixing
every existing script's lint debt is a separate, larger cleanup with its own blast radius,
not something this diff's stated goal covers — but recorded here so it is not lost, and
worth its own small iteration.

Verified: `./scripts/check.sh` green, all eleven steps — 525 server tests (unchanged; no
server code touched), 15 SDK (unchanged), 564 web (10 new: `resumableUpload.test.ts`'s pure
`partitionBySize`/`summariseUpload` tests — the localStorage- and network-touching functions
are verified by the harness instead, matching how `chooseFiles`/`localImport` are already
handled in this codebase). `scripts/verify_resumable_upload.py` added to
`.github/workflows/browser.yml`'s list; its nine checks pass locally against a rebuilt
sidecar, both before and after the sabotage-and-restore above, and `verify_local_import.py`,
`verify_frame_count_warning.py` and `verify_ground_truth_setup.py` all still pass against
the same rebuilt sidecar after the button rename.

## Iteration 42

### 42 — a large upload can now be resumed instead of restarted

Chosen after orienting fresh on a new branch (`claude/start-work-v84c3b`, built off `main`
after PR #20 merged iteration 41): `./scripts/check.sh` was already green, so the search was
for a false claim or a nearly-finished thing rather than a break. `grep` for `UploadSession`
found it had a full domain model, a migration, and two schemas (`UploadInit`,
`UploadSessionOut`) — and `Storage.append`, implemented in both the local and S3 backends,
whose own docstring says "Used by the resumable-upload protocol." None of it was called from
anywhere. Worse, `upload_assets`'s docstring in `api/v1/tasks.py` already asserted "files
larger than the request-size limit use the resumable upload endpoints instead" — a claim
about an existing capability that did not exist, which is the "claimed but false" category
`AGENTS.md` ranks above ordinary new work.

**Four endpoints close the gap**, all under `/tasks/{id}/uploads`: `POST` declares a
filename and size, validated against the same extension/size rules a direct upload uses
(split into `validate_declared_upload`, since those are the only two things knowable before
any bytes exist); `PATCH` appends one chunk, requiring the caller to state the offset it
believes it is resuming from — a mismatch is a 409 that reports the real offset in the
response body, rather than either silently duplicating bytes or corrupting the object, which
is what makes a resend after a dropped connection safe; `GET` reports the current offset for
a client that lost track of its own progress after a restart; `POST .../complete` reads the
assembled bytes back with `storage.get` and hands them to the exact dedupe/probe path a
direct upload uses. `DELETE` cancels a partial upload and reclaims its storage key.

**The finished bytes go through the same code a direct upload already uses, not a second
implementation of it.** `ingest_upload`'s body was extracted into `_ingest_bytes` (hash,
dedupe by SHA-256, probe, thumbnail, attach as the next asset); both the direct-upload route
and `complete_upload` call it with the whole file's bytes in hand. A resumable upload of the
same bytes a direct upload already stored dedupes to the same blob —
`test_identical_bytes_resumed_and_sent_directly_dedupe_to_one_blob` asserts exactly that.

**A third copy of "recount, rebuild jobs, mark ready, maybe enqueue a probe job" was the
signal to stop copying it.** `upload_assets` and `local_import` each already had their own
copy of that exact sequence; adding a third for `complete_upload` is the precise situation
`AGENTS.md` names as worth pulling out ("called from three places... the next feature needs
a fourth"). Both existing routes now call the new `finish_ingestion`, which preserved each
one's own edge case: `upload_assets` always ran the sequence unconditionally, `local_import`
skipped it when nothing was actually imported (an empty folder, every file unreadable) —
kept as a `created: bool = True` parameter rather than silently unifying two routes that
disagree on purpose.

**Verified with a real dropped-connection scenario, not just a happy path.** A new test file,
`server/tests/api/test_resumable_uploads.py`: a file split across two chunks and reassembled
correctly, the offset readable mid-upload, a resent chunk at a stale offset rejected with a
409 naming the real one, completion refused while bytes are still missing, a declared size
over `max_upload_bytes` refused before any bytes move, an abort freeing both the storage key
and the session row, and the dedupe test above. Confirmed the offset-mismatch check bites by
deleting it and watching that one test fail with `200` where `409` was expected, then
restored it.

**Also this iteration:** three known-issues entries in this file had been overtaken by later
work and never removed — "a keyframe cannot be dragged along its lane" (it can, since the
keyframe-editing iteration), "a quality report has no UI" (it does, since the quality-panel
iteration), and "the browser harnesses are not in CI" (`.github/workflows/browser.yml` runs
all seventeen nightly and on every push to `main`). Removed rather than left to mislead the
next reader. The *Next best action* section had drifted further: it still named the
auto-annotate editor surface and the mask brush as upcoming work several iterations after
both shipped, alongside a `*Superseded: ...*` note that only caught some of the drift and a
"Then, in rough order" list repeating two items *Completed* already had. Rewritten to state
what is actually next. `docs/ROADMAP.md` and `docs/IMPLEMENTATION_PLAN.md` are updated in
the same change for the same reason `AGENTS.md` requires it: a plan that has drifted from
the code is the failure mode this file exists to prevent, and `docs/ROADMAP.md` had two
matching gaps of its own — the desktop table still called the open-folder/choose-files flow
*In Progress* after both shipped, and the Beta table never gained a row for the cuboid tool
that iteration 41 shipped without a docs pass over that particular file.

**Self-review turned up one real gap: a declared size of 0.** A session with `size=0` is
"complete" the instant it is created — `received_bytes` starts at 0, which already equals
`declared_size` — with no chunk ever appended and so no storage key ever written.
`complete_upload` would have called `storage.get` on a key that does not exist, and
`ObjectNotFoundError` is a `StorageError`, not a `CurveVisionError`, so it would have escaped
as an unhandled 500 rather than the 422 a direct upload of an empty file already gets.
Confirmed by temporarily removing the guard and watching the traceback, then fixed by
catching that one exception and falling through with empty bytes, which reuses
`_ingest_bytes`'s own rejection of empty content instead of adding a second one.

**Continued in the same iteration: the SDK and CLI can now use the protocol.** This file's
own *Next best action*, written earlier in this same iteration, named the SDK as the
smaller, better-scoped half of reaching the new API from somewhere that could actually use
it — no progress UI to build, just a script reading a file in fixed-size pieces and being
able to retry. `CurveVision.upload_resumable(task_id, path, *, upload_id=None,
chunk_size=8MiB)` does that: create a session (or `GET` an existing one by
`upload_id` to learn where it really left off, rather than trusting a caller's own memory
of how far it got), seek the file to that offset, `PATCH` chunk by chunk, then complete. The
CLI gained `curvevision task upload-resumable <task_id> <path> [--chunk-size] [--resume
<id>]` as a thin shell over it, matching every other CLI command's shape.

**The resume test's first draft did not actually test resuming.** It called
`upload_resumable(..., upload_id=session_id)` after hand-driving half an upload against that
session, and asserted the final asset came out right — which passed even after deliberately
breaking the `upload_id is not None` branch, because a version that ignores `upload_id` and
starts a brand-new session still produces a correct asset (a full re-upload succeeds too).
The meaningful assertion is that the *original* session is the one left `completed`, which a
version that silently abandons it for a fresh one fails. Confirmed both ways: broke the
branch, watched the strengthened assertion fail (`False is True`) where the weak one had
passed; restored it.

**The web upload panel is not touched.** Chunking a browser `File`, a progress bar, and
resuming across a page reload are a meaningfully bigger unit of work than the SDK path was,
and are exactly what is left in *Next best action* below.

**Also: `./scripts/check.sh` was not actually "everything CI runs."** While adding SDK code,
`.github/workflows/ci.yml`'s `sdk` job turned out to run `ruff check` and `mypy
curvevision_sdk` scoped to `sdk/python` — neither of which `check.sh` ran locally, despite
its own header comment and `AGENTS.md`'s table both claiming it covers everything CI does.
The new SDK code happened to pass both already, but the gap meant a future change could
break CI's SDK job while `check.sh` stayed green. Added both steps (`ruff (sdk)`, `mypy
(sdk)`) to `scripts/check.sh`, mirroring the server's own two steps.

Verified: `./scripts/check.sh` green, all eleven steps now including the two just added —
525 server tests (8 new), 15 SDK (2 new), 554 web (unchanged; no TypeScript touched this
iteration). The full suite, not a subset, including the notices gate (no new dependency)
and both linters for both Python packages.

## Iteration 41

### 41 — a cuboid can be drawn, not only carried

Prompted by a direct question: *"we have all the features cvat has right... if not we must
have."* Answering it honestly meant actually checking, not assuming: `WebSearch`/`WebFetch`
against CVAT's real README and its own `cvat-canvas`/`dataset_manager` source (`docs.cvat.ai`
itself is blocked by this environment's egress proxy, so GitHub's raw source was the primary
route), cross-referenced against what CurveVision's code *actually* does rather than what
`docs/ROADMAP.md` claims. Most of the gap that turned up is not a gap at all: 3D/point-cloud
annotation, LDAP/SSO and honeypot QA are all already, honestly documented as deliberately out
of scope (`docs/ROADMAP.md`'s own *Future* and *Limitations* sections say so in plain words,
and 3D point-cloud annotation is a large enough body of work that revisiting the decision
without being asked would be the wrong call). The one real, well-scoped, **not**
already-declined gap: `ShapeType.CUBOID`.

**It was already wired everywhere except where a human could reach it.** `grep` across the
codebase found it in `domain/enums.py` (`SHAPE_MIN_POINTS[CUBOID] = 8`), `services/comparison.py`
(compared as an area shape for quality scoring), `services/merge.py` (mergeable at job seams
by the same IoU rule), `services/interpolation.py` (a fixed-length geometry, so no arc-length
resampling needed) and the identical set on the TypeScript side. Nothing in any of those files
needed to change. What was missing was a tool to draw one, a renderer to paint it, and a
format that could carry it — the platform could store and score a cuboid it had no way to
produce.

**The point order is CVAT's own, not invented here.** A 2D-image cuboid is 8 corners: a front
face and a back face. Rather than pick an arbitrary order, `raw.githubusercontent.com` was
fetched for CVAT's actual `dataset_manager/formats/cvat.py`, which dumps a `<cuboid>` element
as 16 named attributes — `xtl1,ytl1,xbl1,ybl1,xtr1,ytr1,xbr1,ybr1,xtl2,ytl2,xbl2,ybl2,xtr2,
ytr2,xbr2,ybr2` — straight from `shape.points[0..15]`. That is now CurveVision's own internal
point order too: front top-left, front bottom-left, front top-right, front bottom-right, then
the same four corners of the back face. The payoff is real interop, not a coincidence of
having 8 points each: a cuboid drawn in CurveVision and exported through `cvat_xml` reads back
as the identical box in real CVAT, and `geometry.ts`'s `cuboidFromFrontFace` says so in its own
docstring rather than leaving the convention to be rediscovered later. This is the same
"independent implementation from the published format, no code copied" stance the rest of
`cvat_xml.py` already takes, and the same category as ADR 0009's live-wire scissors — CVAT's
own vanishing-point perspective math was read about, not adapted, because it needs a second
reference edge this project's gesture does not collect (see below).

**Drawing one is two gestures, because one drag cannot give both faces.** `CuboidTool` (new
in `tools.ts`) drags out the front face exactly like `RectangleTool` does, then a second
stage — move to preview, click to commit, matching how `PathTool` and `SkeletonTool` already
commit a step on `onPointerDown` rather than a release — sets a uniform depth offset. The
back face is the front face translated by `(dx, dy)`, a parallel projection rather than
CVAT's true vanishing-point perspective: real perspective needs a second reference edge to
compute a vanishing point from, which is a lot of machinery for a shape most annotators reach
for as "a box with a depth," not a photogrammetry aid. Every corner is an ordinary,
independently-draggable vertex afterward — `handlePoints`' and `dragHandle`'s existing generic
fallbacks already treat any 8-point shape this way, so a cuboid needing true perspective can
still be hand-corrected with no new code. `Escape` abandons either stage; a degenerate front
face (a click, not a drag) is discarded the same way `RectangleTool` discards one.

**The renderer draws 12 disjoint edges, and must never fill them.** `Renderer.tracePath` gets
a `cuboid` branch that walks `CUBOID_EDGES` (front face, back face, four connectors) as
separate `moveTo`/`lineTo` pairs sharing one path — fine to `stroke()`, but filling it would
implicitly close and shade each pair, painting the gaps between edges. `isFillable`
deliberately leaves `cuboid` out for exactly that reason, mirroring how `points` and
`skeleton` are drawn but never filled either.

**Two things broke in this iteration's own verification, both found the way this project asks
for — measuring rather than assuming, including about a harness five minutes old.** First: a
480×320 sample image on a 1280×1000 viewport is not shown at 1:1 — `fitToImage` (`viewport.ts`)
scaled it to roughly 1.888× and centred it, which the harness's first draft did not account
for (it copied the brush and skeleton harnesses' raw-pixel-offset style, whose own coordinate
choices happen not to expose the assumption: a fraction-based click always lands on the image
centre regardless of scale, and the brush harness's claims are relative, not absolute-pixel).
The result: a 120×80-pixel drag landed as a few image-pixels wide, read as a degenerate front
face, and was silently discarded — reported as "0 pixels lit" and an idle hint that never
changed. Fixed by replicating `fitToImage`'s actual formula in the harness (`image_to_screen`)
rather than assuming any particular scale. Second, worse, and only caught because the first
fix was verified by deliberately breaking the renderer rather than trusted on sight: a coarse
"how many pixels are lit in total" check passed at **5,279 lit pixels** with the cuboid's own
wireframic rendering entirely disabled (`if (shapeType === 'cuboid' && false)`), because
`Renderer.paintLabel`'s name chip is unconditional once `showLabels` is on and lights far more
of the shapes layer than a 1.75px wireframe does — and because the renderer's generic
point-by-point fallback for an unhandled shape type draws *something* (the wrong something: a
zigzag connecting consecutive indices) rather than nothing. A check that cannot fail is worse
than no check, so it was replaced with two probes at specific mid-edge pixels the generic
fallback provably cannot produce (`front-top` and `back-top`, worked out by hand against the
fallback's own connectivity), plus a hidden-labels step and a check that the shape's own
interior stays unlit. Re-broke the renderer to confirm both new checks fail, restored it, and
confirmed a byte-identical rebuilt bundle (same hash) before trusting the green run.

**Verified with actual numbers, not a pass/fail alone.** The harness draws a front face at
`(60,60)-(180,140)` and a depth click at `(220,110)`, expects the 8 corners by hand
(`(60,60),(60,140),(180,60),(180,140),(100,30),(100,110),(220,30),(220,110)`), and checks the
*stored* API points and the *exported* `cvat_xml` attributes both land within a pixel of that
by-hand computation — not merely that a shape of the right type exists. It genuinely does:
stored points came back accurate to five decimal places, and the exported `xtl1..ybr2`
attributes matched exactly.

Verified: `./scripts/check.sh` green — 517 server tests (2 new: writing CVAT's own 16
attributes, and round-tripping them), 13 SDK, 554 web (20 new: `cuboidTool.test.ts`'s 11,
7 in `geometry.test.ts` for `cuboidFromFrontFace`/`CUBOID_EDGES`, 2 in `cuboidHint.test.ts`);
seventeen browser harnesses, the new `verify_cuboid.py` included, all passing against the
packaged application.

**Also this iteration:** resolved a git-state contradiction from the previous session boundary
— PR #18 had merged with 5 of that session's 6 commits, leaving one (`choose_files`) genuinely
unmerged on the branch. Rebased it onto the new `origin/main` (clean, since the merge base was
content-identical), confirmed green, force-pushed, and opened **PR #19** for it. **PR #19
itself then merged** while the cuboid commit above was still being built and verified — caught
by the same `git merge-base --is-ancestor` check as the #17 and #18 cases, and fixed the same
way: rebase the one unmerged commit onto the new `origin/main`, confirm green, force-push.
Three mid-session merges of the same branch in one session is not a coincidence to shrug off:
it means whoever (or whatever) is approving these PRs is doing so faster than one iteration
takes, and every future iteration on this branch should assume the same and check before
pushing rather than after something looks wrong.


## Iteration 40

### 40 — individual files can be attached, not only a whole folder

The last unblocked item in the remaining-work list. `choose_files` — the Tauri command
that opens a native *file* dialog rather than a folder one — had been registered on the
shell's invoke handler with no menu entry and no web-side caller at all: genuinely unused,
confirmed by grep before starting rather than assumed from the name alone.

**No server change was needed.** `media_service.import_targets` already resolves a single
file path (`if resolved.is_file(): return [resolved]`), so `/tasks/{id}/local-import`
could already attach one file; only the *client* side had nothing calling it that way.
`chooseFiles()` mirrors `chooseFolder()` exactly — same dynamic import, same "no shell
means an empty result rather than an exception" contract, save that empty is a `[]` and not
`null`, since "several files" and "one folder" are naturally different shapes of nothing.

**One request per file, sequentially, not in parallel.** The endpoint computes each file's
frame position by calling `media_service.next_position` at the start of the request; two
requests for the same task running concurrently would both read the same "next" position
and collide. A folder import does not have this problem because the server walks the whole
folder inside one request. So choosing five files costs five round trips — an acceptable
cost for the case this exists for, a handful of stray images, not thousands.

**One failed file must not cost the others**, extending a principle the folder import
already lived by (one corrupt file inside a folder is reported in `skipped`, not a failed
import) to a case the folder path never had to handle: a whole *request* failing outright,
because the endpoint takes one path and rejects a nonexistent one with a 422. Caught
per-file and turned into a `skipped` entry naming the file, rather than aborting whatever
was left to try. `mergeImportResults`, new in `localImport.ts`, combines the sequence of
per-file results into the one `ImportSummary` the panel already knew how to render — a
person who chose five files sees one outcome, not five notices flashing past. Its one
subtlety: `frame_count` is the task's *running total* as of each call, not a delta, so only
the last result's is still true once everything has landed.

Extended `verify_local_import.py` rather than writing a new harness: it already proved the
browser/desktop split and the missing-shell survival story for the folder picker, and the
files picker needed exactly the same three things proved, plus the new per-file-failure
path. Three real files chosen at once, one of them nonexistent: two attached, one named in
`skipped`, the frame count reflecting only what actually landed, a job built from the two
that did. Confirmed the harness bites by stubbing `chooseFiles` to always return nothing —
the click then reads as a cancel and the harness times out waiting for a result that never
comes, exactly as it should.

Verified: `./scripts/check.sh` green — 515 server tests, 13 SDK, 534 web (5 new); the
extended local-import harness passing 20 checks against the packaged application.


## Iteration 39

### 39 — the view settings that already existed can now be turned off

`Scene.showLabels`, `Scene.showSuggestions` and `Scene.fillOpacity` are as old as the
renderer — `isVisible` and the fill colour have always read them — but were plain public
fields nothing outside `Scene` ever wrote to. Two of the three were named explicitly in this
file as a known gap; the third (`showLabels`) had the identical problem and was simply never
flagged, found while wiring the other two. Fixing two of three identical, adjacent bugs and
leaving the third would have been the kind of inconsistency a reviewer asks about on sight,
so all three were done together.

**A wrong assumption caught by the harness meant to catch wrong assumptions.** The first
version of `verify_view_settings.py` asserted that toggling `showLabels` off hid *both*
shapes on the frame — that is not what it has ever done. Reading the renderer closely
(`Renderer.drawShapes`) showed `showLabels` gates only `paintLabel`, the small name and
confidence chip drawn above a shape's corner; the shape itself is drawn unconditionally,
filtered only by each label's own per-label visibility. The harness's own first run reported
this correctly as a failure — "something is still painted with labels hidden" — which is
exactly the discipline this project asks for: measure before believing, including about your
own code from five minutes ago. Fixed by correcting the harness to probe the chip's own
15px-tall band rather than the shape's centre, and by fixing the UI control's title text
("Hide label names on shapes"), which had made the identical wrong assumption the harness did.

**The fields became a getter/setter pair**, matching how `labels` is already held rather
than the raw public fields these three used to be — a plain field write does not call
`invalidate()`, so assigning one directly would have silently changed nothing on screen, and
`setShowLabels`/`setShowSuggestions`/`setFillOpacity` are what a UI control now has to go
through, each calling `Scene`'s existing `onChange` hook that the engine already wires to a
repaint. `setFillOpacity` clamps to `[0, 1]`; all three are no-ops when the value does not
actually change, so a control that fires on every render does not force a repaint for nothing.

**Wired as controlled props on `AnnotationCanvas`**, the same shape as `activeLabelId` and
`tool` rather than a direct `engine.scene.setX()` call from a click handler — three new
`useEffect`s next to the ones `currentFrame` and `tool` already have, so the engine is
correct from the very first render rather than only after the first click. The controls
themselves sit in the Labels panel header: two small toggle buttons and a fill-opacity
slider, all reporting through the exact same `Scene` methods a future keyboard shortcut or
menu item would.

**`scene.test.ts` is `Scene`'s first dedicated unit test file** — nine tests on the
getter/setter contract: read-back, repaint-on-real-change, no repaint on a no-op, clamping,
and that `setShowSuggestions` genuinely feeds `isVisible`'s predicate. `verify_view_settings.py`
proves the wiring the unit test cannot: two shapes seeded directly over the API — one
manual, one an unreviewed suggestion — probed by reading actual canvas pixels rather than
component state, including the fill-opacity claim (18% vs. 100% alpha, 46 vs. 255).
Confirmed that harness bites the usual way this session has: removed the fill-opacity effect,
checked `tsc`'s exit status before trusting the rebuild, watched exactly that one check fail,
restored.

Verified: `./scripts/check.sh` green — 515 server tests, 13 SDK, 529 web (9 new); sixteen
browser harnesses, the new one included, all passing against the packaged application.


## Iteration 38

### 38 — a keyboard tool shortcut now updates the toolbar and its hints

Logged during the mask brush iteration as a separable finding, and confirmed with a live
browser probe before touching anything, per this session's own rule: press `r`, and the
engine genuinely switched to `RectangleTool` — a drag right after it produced a rectangle —
while the toolbar stayed highlighted on Select. Not a drawing bug; the correct tool always
ran. But real, and general: it holds for every tool's shortcut, not only the ones added
recently, because a toolbar click and a keyboard shortcut have always updated **different
sources of truth**. A click sets React's own `tool` state, which an effect in
`AnnotationCanvas` propagates down to the engine. A shortcut key calls
`AnnotationEngine.handleKey` directly, which switches the engine's tool with no path back to
React — `EngineEvents` had no event for "the active tool changed."

Fixed by adding one: `toolChanged`, fired from every real `setTool` call (the guard against
switching to the tool already active means it never fires for a no-op), wired through
`AnnotationCanvas`'s existing callback-ref pattern to a new `onToolChange` prop.
`EditorPage`'s toolbar click and the new engine event now both funnel through one
`activateTool` function — set the tool, clear the status line — so a shortcut and a click
produce the identical outcome instead of one of the two paths being the only one anybody
remembered to keep in sync.

Why this mattered beyond cosmetics: the tool-specific hint bars this session added to the
brush (iteration 37) and the one already there for the skeleton tool both gate on
`tool === 'x'` — React's state, not the engine's. Before this fix, switching to either by
keyboard would have left the hint showing nothing at all, or the *previous* tool's line,
silently undermining the exact feature those hints exist for.

`engine.test.ts` gained four tests pinning `toolChanged`'s contract directly — that it fires
for `handleKey`, that it also fires for a direct `setTool` call, that it does not fire for a
no-op, and that a sequence of shortcuts each fire exactly once — confirmed to bite by
reverting the one-line emission and watching three of the four go red.
`scripts/verify_tool_sync.py` proves the wiring the unit test cannot: that
`AnnotationCanvas` forwards the event, that `EditorPage` acts on it, and that the toolbar
highlight and the skeleton hint bar actually repaint on the packaged application. Confirmed
that harness bites too, the same way as always this session — revert, check `tsc`'s exit
status before trusting the rebuild, watch four of its eight checks fail, restore.

Verified: `./scripts/check.sh` green — 515 server tests, 13 SDK, 520 web (4 new); fifteen
browser harnesses, the new one included, all passing against the packaged application.


## Iteration 37

### 37 — a mask can be painted, not only placed vertex by vertex

Masks were the last shape type this platform could carry but not create. Storage, both
export formats and pixel-accurate rendering all existed; nothing let an annotator draw one.
The pieces were already positioned for it — `canvas/mask.ts`'s docstring for `encodeRle`
literally said "the encoder a brush will need" — so this iteration built the brush.

**A stroke paints into a buffer the size of the whole frame**, not a box that grows as the
stroke wanders: re-deriving a tight box on every pointer-move would cost more than a
frame-sized `Uint8Array` does, and a new pure function, `paintedBounds`, finds the real box
once, when the stroke ends. Only that cropped box is ever encoded or committed. `paintDisc`
and `paintStroke` (a disc at every point along a segment, so a fast drag leaves no gaps) are
the primitives; `cropFlags` and `paintMaskInto` (stamping a stored mask into the buffer at
its absolute position) are what let a stroke read from and write back to the real encoding.
All four are pure and tested in `mask.test.ts` without a DOM, next to the encoding they build
on.

**Editing an existing mask is choosing the selection, not clicking on the canvas.** A single
selected mask of the active label is what the brush paints into; anything else — nothing
selected, several things, a different label — starts a new one. Painting "whatever is under
the cursor" would let a stray stroke silently absorb an unrelated mask; requiring a
deliberate selection first does not, at the cost of one extra click to start an edit.

**The selected mask is hidden from the shapes layer for the length of the stroke.** Without
this, erasing part of it would look like it did nothing: the shapes layer would keep
painting the *original*, unedited mask underneath the shrinking overlay draft, since the
draft only paints where it now covers and does not erase what is beneath it. The hide is a
direct, unrecorded scene mutation — the same move `SelectTool`'s live drag already makes —
and `cancel()` puts it back if a stroke is aborted before it commits.

**Erasing every pixel deletes the object, on commit, never mid-stroke.** The server refuses
to store a mask shape with no payload, and there is no valid "empty mask" for a client to
hold even transiently, so a frame that has been erased to nothing mid-drag simply keeps
showing the last non-empty state rather than mutating anything; only the final state at
pointer-up decides between an update and a deletion. That decision needed a small,
previously nonexistent capability: `ToolResult` gained a `deleted` field, and
`AnnotationEngine.applyResult` gained a branch for it, mirroring the delete command
`deleteSelection` already used — the first tool ever to need to say "this stroke removed the
object outright" rather than "here is what it created or changed."

**A real, previously-invisible defect turned up before a line of brush code was written.**
Orienting for this task meant reading `AnnotationEngine` closely enough to see that it has no
concept of "current frame" at all — iteration 36, in this same session, fixed every drawing
tool silently saving new shapes to frame 0. Building the brush on top of a corrected engine
meant it inherited the fix for free; `brushTool.test.ts` pins that inheritance explicitly
(`'leaves the frame at 0, for the engine to correct'`) rather than assuming it.

**A second defect, smaller, logged rather than fixed here.** Wiring the brush's status hint
(mirroring the skeleton tool's) surfaced that a keyboard shortcut and a toolbar click update
different sources of truth: a button click sets React state, which an effect propagates to
the engine; a shortcut key calls `engine.handleKey` directly, which switches the engine's
tool with no path back to React at all. So after pressing `b`, the engine is genuinely on the
brush tool, but the toolbar's highlighted button and any `tool === 'x'` conditional hint stay
on whatever was active before. Real, but general — every tool's shortcut has always had it —
and separable from finishing the brush, so it is `handoff.md`'s next item rather than folded
into this diff.

**Testing this needed a live browser probe of its own kind**, since nothing before this
harness had ever driven a real pointer drag through a raster tool. `verify_mask_brush.py`
reads the shapes-layer canvas to prove a stroke visibly paints something (an API record
alone cannot distinguish "painted" from "the request silently never reached the canvas"),
then drives the full lifecycle over the wire: paint, grow by editing the selection, shrink by
erasing, resize with `]`, and finally erase everything and watch the object disappear.
Re-selecting between edits is a plain canvas click through the Select tool rather than a
click on the object-list row — a row click calls `focusAnnotation`, which recentres the
viewport, and would have silently invalidated every fixed screen coordinate the rest of the
harness depends on. Confirmed the harness bites by unregistering `BrushTool` from
`createTool` (checking `tsc`'s exit status before trusting the rebuild, learned the hard way
twice already this session) and watching the very first stroke fail to produce anything to
save.

Verified: `./scripts/check.sh` green — 515 server tests, 13 SDK, 516 web (60 new, including
`brushTool.test.ts`'s 17 and 20 new pixel-function tests in `mask.test.ts`); fourteen browser
harnesses, the new one included, all passing against the packaged application.


## Iteration 36

### 36 — every drawing tool silently saved a new shape to frame 0

Found while orienting for the mask brush, before writing a line of brush code: `AnnotationEngine`
has no notion of "current frame" at all. `Scene` holds whatever `setAnnotations` last loaded
— which the caller has already filtered to one frame — but every tool builds its draft
through `draftAnnotation`, which sets `frame: 0` as a placeholder, and nothing corrected it.

**Confirmed with a live browser probe before touching anything**, per the project's own
rule of measuring before building: seed a 3-frame task, navigate to frame 2, draw a
rectangle with Playwright, save, read the annotation back over the API. It came back stored
at frame 0. No error, no warning — the shape was simply not there the next time frame 2 was
opened. Every browser harness written before this one used a single-frame task, which is the
one case where frame 0 is also the *only* frame, so nothing could have caught it, and this
almost certainly means **every shape ever drawn on a non-first frame of a multi-frame job in
this product's history landed on the wrong frame.**

The fix is centralised rather than per-tool, on purpose: `AnnotationEngine.applyResult` is
the one place every tool's `created` result already passes through, so a `setFrame(frame)`
method plus one line there fixes rectangle, polygon, polyline, ellipse, points, scissors and
skeleton at once, with no tool needing to know what frame it is on. `AnnotationCanvas` calls
`setFrame` whenever `currentFrame` changes, in its own effect next to the existing
`setAnnotations` one — two different calls for two different things, which is exactly the gap
that let this happen: loading the right frame's *existing* shapes was always correct, and
telling the engine which frame a *new* one belongs to had no path at all.

**Testing this needed a first**: `AnnotationEngine` has never had a unit test, because it
schedules its repaint through `requestAnimationFrame`, which plain Node does not define, and
painting needs a 2D context this environment has no DOM to produce. Neither turns out to be
necessary: `applyResult` runs synchronously inside `pointerUp`, before any repaint is
scheduled, so `engine.test.ts` stubs `requestAnimationFrame` with a callback that is recorded
and never invoked — nothing ever reaches the fake layer contexts, which is what lets them be
empty objects. Four tests, one of which stamps two different frames across two draws and
checks the created events differ, specifically to catch a fix that stamps every new shape
with the same wrong constant instead of reading the real current frame.

Also added `scripts/verify_shape_frame.py`, since the unit test proves the logic but not the
wiring — that `AnnotationCanvas` actually calls `setFrame`, that the value survives a save and
a full page reload, and that it is not a constant that happens to match one test's number.
Draws with **two different tools** (rectangle and ellipse) on two different non-zero frames,
because the fix lives in one shared place specifically so it would not need to be added
per-tool, and a fix that only patched `RectangleTool` should not be able to pass this.

**A harness-design lesson, recorded because it wasted the most time this iteration.** The
harness's first version checked the on-screen object count immediately after drawing and
failed on a passing build. The object list is deliberately *not* optimistic — it renders
`annotations.data`, the React Query cache, which only changes once a write round-trips and
the query is invalidated; drawing alone does not touch it. The fix was not to weaken the
check but to make the harness match the product: click the existing manual "Save" button and
wait for the round trip, rather than either trusting the 4-second periodic autosave or
asserting against a value the UI was never designed to update immediately.

**And a repeat of last iteration's exact mistake, this time on purpose, to get past it
correctly.** Reverting the engine fix to confirm the harness bites left `currentFrame`
write-only, which `tsc` correctly flagged — and a failed `tsc` means `vite build` never runs,
so a stale (fixed) `dist` would have been embedded in the sidecar, and the harness would have
"passed" against code it was not actually testing, exactly as the mask-review harness did in
iteration 35. Checked the build's exit status this time before trusting the run: added a
throwaway getter that reads `currentFrame` so the revert compiles, confirmed `tsc` succeeded,
*then* ran the harness — which failed with both shapes on frame 0, as expected. Removed the
getter and restored the real fix afterward.

Verified: `./scripts/check.sh` green — 515 server tests, 13 SDK, 484 web (4 new); thirteen
browser harnesses, the new one included, all passing against the packaged application.


## Iteration 35

### 35 — accepting a suggestion used to change nothing anybody could see

Iteration 34 gave the editor a way to run a model. This is the other half, and it turned up
a defect that had been sitting quietly under the whole feature.

`POST /jobs/{id}/suggestions` and the client's `decideSuggestions` had both existed for many
iterations with nothing calling them. That was the obvious gap. The one underneath it was
worse: **the renderer could not tell an accepted suggestion from a pending one.** Accepting
clears a prediction's `confidence` and deliberately *keeps* `source = "model"`, so the
dataset still records that a machine drew the geometry and a human agreed — while the editor
dashed every `source === 'model'` annotation. Wire up the button and it would have appeared
to do nothing at all.

So the state is a **pair**, and `isUnreviewed` in `canvas/types.ts` now says so once:

| | `confidence` set | `confidence` null |
| --- | --- | --- |
| `source = "model"` | **awaiting review** | accepted as it stands |
| `source = "model_corrected"` | — | accepted, with a human's edits |

The renderer, the scene's visibility filter and the object list's flag all turn on it, so
the canvas and the list cannot disagree about what is outstanding. A prediction always
arrives carrying a confidence (`PredictedShape.confidence` defaults to `1.0`), so a null one
is never a model that simply declined to say.

**The review panel renders nothing when nothing is waiting** — an ordinary hand-annotated
job loses no space in an already-full rail — and its count is **job-wide**, because a run
covers the whole job and an "accept all" scoped to the frame on screen would leave the rest
silently pending.

**The measurement, and a false green worth recording.** "Accepting makes it look accepted"
is a claim about pixels, so the harness measures pixels: it walks the columns of a thin band
across a box's top edge and counts the ones holding an *opaque* pixel, which separates the
stroke from the 0.18-alpha fill beneath it. A `[6, 4]` dash lights 74% of them; a solid
stroke lights 100%.

Reverting the renderer to confirm the check bites reported **every check passed** — because
`tsc` had failed on the now-unused import, `npm run build` never wrote a bundle, and the
run exercised the *previous* frontend. `grep -cE "^error"` had swallowed the failure, since
a TypeScript error line starts with the file name. That is exactly the hazard
`docs/CONTRIBUTING.md` warns about, met from the other direction: not a forgotten rebuild
but a *failed* one reported as a pass. With the revert actually in the bundle the check
failed properly — 70%, "accepting changed nothing on screen". **Check a build's exit status,
never a grep of its output.**

Also widened `decideSuggestions` to tracks and tags. The endpoint has always taken all
three; the client sent only shapes, which would have silently left a tracker's or a
classifier's output unreviewable.

Verified: `./scripts/check.sh` green — 515 server tests, 13 SDK, 480 web (16 new); the
auto-annotate harness now drives the whole loop, run → review → accept → run → reject, with
21 checks against the packaged application.


## Iteration 34

### 34 — auto-annotate from the editor

Iteration 33 built the contract for asking a model to find things by name. Nothing in the
product could ask. `api.models`, `api.runInference` and `api.decideSuggestions` had been on
the web client since the **first** web iteration with nothing calling them — grep found zero
call sites — which is the same shape of gap as the issues API before iteration 22: a whole
server path with no way in.

The panel sits in the editor's right rail, under the object list. Choose a model, and for an
open-vocabulary one type what to look for; what comes back lands as ordinary annotations with
`source: "model"`, drawn dashed, editable and deletable like anything drawn by hand.

**Every decision it makes is a pure function in `autoAnnotate.ts`, tested without a DOM.**
Two of them deliberately restate rules the server already enforces, which is worth naming
rather than leaving as accidental duplication:

- `blockedReason` mirrors `services/inference.resolve_classes`. The server's 422 is still the
  authority; this exists so a dead end is visible **before** a round trip.
- `labelMapping` anticipates what `persist_predictions` will drop. The server reports unmapped
  labels *after* the run, by which point the model has already spent the time. A class with no
  matching project label is now called out before the button is pressed, with the fix ("add
  the label first") rather than just the loss.

Both are phrased on screen as what *will* happen, never as what did.

**The bug the harness found, which is the reason it exists.** The class box is only shown for
an open-vocabulary model. Type `forklift`, then pick a fixed-head model out of the same list:
the box unmounts with the text still in component state, `blockedReason` still saw it, and the
run button went **disabled over text the annotator could no longer see or clear**. A dead end
with no way out, and the first version of the harness passed straight over it — the check read
`run.is_disabled() or classes.count() == 0`, and the second disjunct is *always* true for a
fixed-head model, so it asserted nothing. A check that cannot fail is worse than no check: it
reads like coverage.

The fix is not to block harder. The run goes ahead over the model's own labels, and
`ignoredClassesNote` says plainly that the typed classes are ignored and which kind of model
would use them. The rewritten harness asserts the button is live, the note names `forklift`,
and — the part that mirrors the server rule — that the request on the wire carries **no**
class prompt, which is what the server would 422 for.

**The model server in the harness is real**, not a stub inside the app: an `HTTPServer` on
localhost speaking the documented contract in about thirty lines, which is itself the
demonstration of ADR 0005 — attaching a model is a URL, not a deployment project. The packaged
sidecar reaches it exactly as it would reach anybody's Triton box, so the run exercises
browser → API → provider → HTTP → annotation tables rather than a mock of the middle. It
records every request, which is what lets the harness assert the claim a silent drop would look
identical to: **the classes typed are the classes the model was asked for.**

Verified: `./scripts/check.sh` green — 515 server tests, 13 SDK, 464 web (40 new); twelve
browser harnesses, the new one included, all checks passing against the packaged application.
The two new checks were confirmed to bite by running them against the unfixed panel and
watching Playwright time out on a disabled button.


## Iteration 33

### 33 — a model can be asked to find things by name

Prompted by a direct question: *"if we wanna detect whatever is there in a given image we
need to use yolo world internally and google cv models right?"* The category was right, and
looking for the blocker found one in the contract rather than in the model choice.

`ml/base.py` documented `ModelDescriptor.labels` as *"the model's own label space"* — a
closed-vocabulary assumption — and `InferenceRequest.prompts` was specified for interactive
geometry: *"click points, a box, a previous mask."* So **there was no way to say "detect:
forklift, pallet, hi-vis vest"**. Open-vocabulary detectors — YOLO-World, Grounding DINO,
OWL-ViT — take the class names as text at inference time and are exactly what "detect
whatever is there" needs, and the contract could not express them.

**The two kinds fail in opposite directions, which is why the difference is declared rather
than guessed.** Sending classes to a fixed-head model does nothing: the server drops the
key, the caller gets an ordinary empty result, and nothing says why. Sending none to an
open-vocabulary model returns nothing at all, which reads as a broken model rather than an
empty prompt. So:

| | fixed head | open vocabulary |
| --- | --- | --- |
| `classes` requested | **422**, naming what the model *can* find | sent as given |
| no `classes` requested | `classes: []` | falls back to **the project's own label names** |

That fallback is the product decision worth keeping. A project that has declared `forklift`
and `pallet` has already said what it is looking for, so *auto-annotate this job* needs no
extra input at all. Skeleton joints are excluded from it: "left wrist" is part of an object,
not an object to go looking for.

`open_vocabulary` is a **first-class column** with a migration, not a key in `config` —
`config` is documented as provider *connection* settings (endpoint, headers, timeouts), and
whether a model has a fixed label space is a property of the model. It sits next to
`output_labels` because the two describe the same thing from opposite ends. It defaults to
false, which is the safe reading for every model registered before it existed.

Five tests were confirmed to bite by ignoring the flag and watching the refusals disappear.

**On Google Cloud Vision, since it was asked about in the same breath.** It can be an option
an operator opts into — the HTTP contract already allows it with zero core changes — but it
must never be a default. README line 10 is *"your images never leave your infrastructure"*
and line 66 *"no phone-home, no telemetry"*; a cloud provider that silently became the
default would make the product's headline claim false. If one is ever wired up, the UI has
to say plainly that the chosen model ships images off the machine.

**What is still missing, and it is the thing a user would notice first:** nothing ships to
point this at. ADR 0005 accepted that deliberately and planned the mitigation — reference
implementations as *separate repositories rather than bundled weights*. YOLO-World is
**GPL-v3** (AILab-CVC, built on MMDetection/MMYOLO — not Ultralytics, whose own build is
AGPL-3.0), verified from the project's own README rather than assumed. That copyleft is
precisely what ADR 0005 exists to keep out of the MIT core, and its separate-repository
answer handles it without revisiting anything.

Verified: `./scripts/check.sh` green — 515 server tests (18 new), 13 SDK, 424 web; the
migration applied, rolled back and re-applied against a real SQLite database with a
pre-existing model registration in it, which came back `open_vocabulary = 0`.


## Iteration 32

### 32 — the comparison did not need a queue; it needed a bounding box

This file carried an item for several iterations: *"run the comparison as a background job —
`QUEUE_ROUTING` already has a `quality` queue and nothing routes to it… a ground truth over
thousands of frames changes that calculus."* That was a prediction, and `AGENTS.md` says not
to invent a benchmark. So the first move was to measure it rather than to build the queue.

**The measurement refuted the premise and found a better problem.**
`tests/benchmarks/test_comparison_scale.py` varies the two dimensions independently, because
a single "shapes" number would hide which one matters:

| case | before |
| --- | --- |
| 1,000 frames × 2 objects | 0.056s |
| 10,000 frames × 2 | 0.570s |
| **100,000 frames × 2** | **5.68s** |
| 100 frames × 10 objects | 0.097s |
| 100 frames × 50 objects | 2.28s |
| **100 frames × 200 objects** | **34.0s** |
| busy street: 10,000 frames × 20 | 37.2s |

Frames are free and perfectly linear — a hundred thousand of them cost 5.7 seconds. The item
was aimed at the dimension that does not hurt. What hurts is **objects per frame**, and it is
quadratic: five times the shapes on a frame cost twenty-three times the work.

**Why.** `_compare_frame` ran a full `shape_iou` — build both polygons, two shoelace areas,
a Sutherland–Hodgman clip — for *every* (annotated, truth) pair on the frame, including the
overwhelming majority nowhere near each other. For an ellipse it built a 64-vertex outline to
discover the two shapes did not touch. On a frame of 200 objects a side that is 40,000
polygon clips to find roughly 200 real overlaps.

**The fix is an exact rejection, not an approximation.** `shape_bounds` gives each shape's
axis-aligned box once per shape rather than once per pair, and `boxes_overlap` skips the pair
when the boxes do not intersect: two shapes whose boxes are disjoint cannot share area, so
their IoU is zero and the pair was never going to be a candidate.

| case | before | after |
| --- | --- | --- |
| 100 frames × 200 objects | 34.0s | **0.715s** (48×) |
| 100 frames × 50 objects | 2.28s | 0.117s (20×) |
| busy street | 37.2s | **4.43s** (8.4×) |
| 100,000 frames × 2 | 5.68s | 4.58s |

Throughput is now roughly **flat at ~40,000 shapes/s whatever the crowding** — the quadratic
is gone in practice. The whole benchmark file went from 85s to 16s.

**So the inline path stays, and the docs now say why with a number.** A queue would have
moved a 34-second computation off the request without making it any less than 34 seconds, and
the reviewer would have swapped an answer for a task id to poll. The claim was corrected in
four places that all carried it: the endpoint docstring, `ROADMAP.md` (twice),
`IMPLEMENTATION_PLAN.md`, and this file.

**The risk in a broad phase is rejecting a pair that should have matched**, which would be a
silent scoring bug rather than a slow one. It can only happen by under-reporting a shape's
extent, so the tests cover the shape where the extent is not the coordinate list: an ellipse
stores `[cx, cy, rx, ry]`, and reading its extent straight off the coordinates would put the
box somewhere else entirely. There is a containment invariant — *every vertex `to_polygon`
produces lies inside `shape_bounds`* — checked across all five area shapes, and it was
confirmed to fail (with two others) when the ellipse case is removed.

Verified: `./scripts/check.sh` green — 480 server tests (12 new), 13 SDK, 424 web.


## Iteration 31

### 31 — a mask is drawn as its pixels

The editor drew a mask through the same branch as a rectangle: an empty box where the pixels
were. An annotator could not tell a mask covering a whole car from one covering its wing
mirror, and could not review an imported one at all. With export fixed the iteration before,
this was the other half of making masks usable before a brush is worth building — **you
cannot review a brush whose output you cannot see.**

`canvas/mask.ts` is the TypeScript half of the encoding, and its docstring says out loud that
it is *the second statement of a convention that also lives in `formats/rle.py`*. Two
implementations of one encoding is exactly the arrangement that drifts, and a drift here is
silent: the browser paints one set of pixels and the exporter writes another, with nothing
failing. So both test suites now carry **the same worked example** — an L in a 4×3 box,
encoding to `[0, 3, 1, 1]`, covering four named absolute pixels — and each file's fixture
comment points at the other. If either side changes its mind, that side goes red.

**Rendering.** The decoded bitmap is built once per shape into an offscreen canvas and cached
on the mask payload's identity, so a repaint is a `drawImage` rather than a megapixel loop on
the pointer-move path. The payload is replaced rather than mutated when a shape changes, so
identity is a sound key and needs no version counter; `forgetMasks()` clears the cache when
the frame changes, which also handles a pending shape whose client id becomes a server id.
Smoothing is off: a mask is a per-pixel yes or no, and a softened edge shows the annotator a
boundary that is not the one being stored. A mask that paints its own pixels does not also
get the translucent bounding-box fill, which would tint the empty corners exactly like the
covered ones.

**Picking follows the pixels too.** `hitTest` used to accept any click inside the bounding
box, which for a thin diagonal mask means swallowing clicks across a large empty area and
sitting on top of whatever is really there. It now consults the mask, with a tolerance ring
probed around the pointer so a click a couple of pixels off a visible edge still reaches it —
an annotator clicking a mask and selecting nothing is the worse failure. `annotationBounds`
reads the mask's own box rather than `points`, which an importer or a tool may not have set.

**The harness reads the canvas back rather than trusting a screenshot.**
`scripts/verify_mask_rendering.py` seeds a plus with unequal arms, then uses `getImageData`
to check the crossing and both arms are painted, an empty part of the frame is not, and the
pixel *only a transposed mask would cover* is not either. Then it clicks a covered pixel and
an empty corner and checks the selection each time.

**Two harness bugs on the way, both worth writing down**, because both looked exactly like
renderer bugs:

1. The first version reverse-engineered the image-to-canvas transform from the extent of what
   was painted. That extent includes the outline stroke, so every probe landed off by a few
   pixels and the harness reported the centre of the mask transparent and the corner of its
   box painted — a perfect description of the bug it was meant to catch, from a correct
   renderer.
2. Measuring the frame's rectangle off the *shapes* layer includes the label chip drawn above
   the shape's top-left corner, which stretched it 15px upwards. The fix is to measure off
   the **media** layer, which holds the frame and nothing else, so its lit extent is exactly
   the fitted frame. The aspect-ratio check went from 1.465 to 1.500 and every probe landed.

The lesson for the next harness: when an assertion about pixels fails, suspect the coordinate
conversion before the renderer, and prefer a measurement the page can give you exactly over
one derived from what you drew.

Verified: `./scripts/check.sh` green — 480 server tests, 13 SDK, 424 web (28 new); the
harness green against a freshly packaged sidecar.


## Iteration 30

### 30 — a mask now actually exports

`docs/ROADMAP.md` said *"RLE storage and export exist; the drawing tool does not"*. Storage
did. Export did not — and the claim was about to become the foundation for a mask brush,
which would have produced data only CurveVision's own JSON could carry.

Proved before it was fixed, by exporting one mask shape through every format and looking at
the bytes:

* **`cvat_xml`** listed `ShapeType.MASK` in its capabilities and its notes said masks were
  carried. Its writer fell through to the generic branch and emitted
  `<mask points="10.00,10.00;13.00,12.00">` — the two corners of the bounding box. Every
  pixel dropped, into a file that parses cleanly and looks complete.
* **`segmentation_mask`** — the *segmentation mask* format — matched no mask shape at all.
  A frame of masks exported as a PNG whose only pixel value was 0. Its declared
  `shape_types` were honest about this, but a user exporting masks to the mask format got an
  empty image.
* Only `curvevision` (native JSON) carried one, because it passes the payload through
  verbatim without understanding it.

**`formats/rle.py` states the encoding once.** There was no decoder anywhere on the server,
so the convention had never been written down and nothing could have disagreed with it
visibly. It now says: runs alternate **starting with background** (a leading `0` is normal
and load-bearing), read **row-major inside the box**, summing to `width * height`, with a
trimmed trailing background run accepted on read and emitted on write so `decode` and
`encode` are exact inverses.

**What was checked against CVAT, and what was not, is written down too.** The element —
`rle`, `left`, `top`, `width`, `height`, with the spans *inclusive* (`right - left + 1`) —
was read out of CVAT's own XML serialiser, so the attribute shape is verified rather than
assumed. The run *parity* is not stated in that file; starting with background is the
standard reading and the one that makes a leading `0` mean anything, and the docstring says
that is our convention rather than claiming CVAT byte-compatibility we did not confirm.

`cvat_xml` now writes the real element and reads it back — a mask survives the round trip
byte for byte, and `points` comes back as the inclusive box so bounds, hit-testing and the
label chip still work. `segmentation_mask` paints the pixels through `ImageDraw.point`, in
one Pillow crossing per shape and with no second copy of the mask in memory, and now declares
`ShapeType.MASK`. A shape typed `mask` with no payload is *dropped* rather than written as an
empty element, because a reader cannot tell an empty mask from one that failed to serialise.
A corrupt mask costs its own shape and not the other thousand frames of the export.

**Three more stale claims fell out of the audit and are corrected.** The README's format
table said **"Four formats"** and listed four; eleven ship. `IMPLEMENTATION_PLAN` still
listed KITTI as *Planned* — it shipped some iterations ago, along with MOT, CVAT XML,
segmentation masks and the four YOLO variants. And the README had **two** rows for masks,
one of them a leftover from last iteration's edit, both now replaced by one that says
exactly what is true: stored and exported, drawn as a bounding box rather than its pixels,
and no brush creates one.

The two regressions are pinned by tests that were **confirmed to fail against the old code**
— four for `cvat_xml` and four for `segmentation_mask`, checked by putting the old behaviour
back and watching them go red.

Verified: `./scripts/check.sh` green — 480 server tests (34 new), 13 SDK, 396 web.


## Iteration 29

### 29 — a skeleton can be drawn

The platform has exported `yolo_pose` since the YOLO-variants iteration. Nothing in it could
*draw* a skeleton: the shape type, the parent/child label schema, `skeleton_edges`, the
`elements` write path and four exporters all existed, and the one missing piece was the tool.
It exported a dataset shape it could not produce.

**Joint order is the whole design.** `yolo_pose` writes `px py v` positionally — the third
triple *is* the third declared joint, and there is no name in the file to correct a
mis-ordering. So the tool walks a label's children strictly in order and never lets the
annotator choose which joint to place next, and a joint nobody can see is **skipped, not
omitted**: `X` records it as a zero-visibility element in its own slot. Omitting it would
shorten the row and move every later joint one place left — a dataset that looks correct and
teaches a model to put elbows where wrists are.

Two endings, because the common case should not need a keystroke: placing the last joint
commits by itself, and `Enter` finishes early with the rest padded as skipped. `Backspace`
takes back the last decision, placed or skipped; `Alt`-click marks a joint occluded
(Ultralytics visibility 1 rather than 2); `Escape` throws the skeleton away. A skeleton whose
joints were *all* skipped is discarded rather than written — it is a claim with no content.

**`canvas/skeleton.ts` is pure and holds every rule**, so the ordering can be tested without a
canvas, and the renderer and the tool read the same joint order from one place
(`Scene.skeletonFor`) rather than each deriving it. The draft on screen is built by the same
`buildElements` that produces the commit, so a preview cannot drift from what lands.

**A bone with a skipped endpoint is not drawn.** A line to where a hidden joint "would have
been" is indistinguishable on screen from one somebody annotated, which is the one thing a
keypoint tool must never produce.

**One real bug in the exporter, surfaced by the harness.** `yolo_pose` derives each object's
box from its located keypoints, and that box collapses whenever they are collinear — an arm
seen straight on, or a pose with a single visible joint. The harness's three clicks along one
canvas row exported `h=0.000000` for both poses, and every trainer that reads these files
drops a zero-area box: the annotation vanishes silently. A degenerate side is now given one
pixel, which is the smallest thing that is not nothing. Two tests cover it and both were
confirmed to fail without the guard.

**One UI regression caught on the way.** Joint labels have to be in the canvas' style list —
otherwise a joint has no name or colour — but they are not labels anybody draws *with*. The
first version listed all seventeen of them in the Labels panel alongside their parent, eating
the 1–9 number shortcuts. `LabelStyle.parentId` and `drawableLabels()` separate the two
audiences; the harness asserts the panel offers `['arm', 'car']` and not the joints.

New engine surface, kept small: `ToolResult.status` and an `EngineEvents.toolStatusChanged`,
because the joint order is nowhere on the canvas and without a line of text the annotator is
clicking blind through a seventeen-joint pose. `skeletonHint.ts` turns that into copy,
including the two dead ends — no label has joints, or the chosen one does not — where saying
*which* labels would work is the difference between a next step and a tool that ignores
clicks.

`scripts/verify_skeleton_tool.py` draws two skeletons in a real Chromium, one complete and one
with its middle joint skipped, and follows the second all the way into the exported label
file: same row width for both, visibility 0 in the middle slot, and the joints either side
still visible. That last assertion is the one that would catch a regression in any of the six
layers between the click and the file.

Verified: `./scripts/check.sh` green — 446 server tests, 13 SDK, 396 web (68 of them new for
the skeleton rules, the state machine and the hint copy); the harness green against a freshly
packaged sidecar.


## Iterations 27–28

Two iterations on one branch, both small, both closing something that was quietly wrong.

### 27 — CI was running on a deprecated Node

GitHub now forces every action declaring `using: node20` onto Node 24 and warns on each run.
Four actions were in that set across both workflows. Each moved to the lowest major that
actually declares `node24`, which keeps the breaking-change surface as small as the fix
allows — and the target versions were read out of each action's own `action.yml` rather than
from release notes, because one of them is not what you would guess: **`upload-artifact@v5`
still declares `node20`** and would have fixed nothing. v6 is the minimum there.

Separately, the Node the project is *built with* was pinned to 20, which reached end of life
in April 2026 — a different thing from the action runtime, and not covered by that bump. It
is now 22, the version this repository is actually developed and tested against. The web
image, the README badge and the two docs that state the requirement moved with it, and
`web/package.json` declares `engines.node` so the claim lives in the file the badge links to
instead of only in prose.

`browser.yml` does not run on pull requests by design, so the `upload-artifact@v6` bump is
not covered by PR CI. It was exercised by running the harnesses locally; a
`workflow_dispatch` run is the way to confirm it in CI.

### 28 — a frame count that is a guess now says so

This was the oldest open item in this file: *"the job reports 'this task already has
annotation work'; nothing shows it to anyone."*

A video task is created with an estimated frame count, because counting means decoding the
whole file. `media.probe_task` normally replaces the estimate within seconds. It can also
**decline** — the task already carries annotations, so its frame ranges are not the job's to
move — or **fail**, on a file that is truncated, moved, or undecodable. In both cases the task
kept a number that may offer frames the media does not contain, and an annotator who reaches
one meets what looks like missing media. The outcome was reported into a background-task row
nobody reads.

**The model now records it.** `Asset.frame_count_exact` says whether a count was established
by decoding. It is set where the asset is created (an image is exact by construction; a video
is not), and set again by `correct_frame_counts` for every asset it manages to count —
**including the ones whose number did not move**, because the flag records *the decode*, not
the change. Marking only the assets that changed would leave every correctly-estimated video
warning forever.

`GET /tasks/{id}/media` reports `frame_count_exact`, names up to five estimated files and
gives the true total; `AssetOut` carries the same flag per asset. The task page turns that
into a warning that **names the file**, with a **Recount frames** button
(`POST /tasks/{id}/media/recount`, which needs `update` on the task — a corrected count
repartitions jobs — while *reading* the warning needs only read access, since the annotator
who meets the missing frame is the one who needs to see it).

**A performance bug fell out of it.** `needs_exact_count` used to mean only "this task holds
video", so adding three photographs to a task holding a counted two-hour clip scheduled a job
that decoded the whole clip again to arrive at a number already on the row. It now means "…
whose count has not been established", and `correct_frame_counts` skips an asset already
marked exact. Blobs are content-addressed and immutable, so there is nothing to re-check.

**And a real bug, found by the browser harness rather than by any unit test.**
`scripts/verify_frame_count_warning.py` deletes the uncountable clip and expects the frames it
invented to go with it. They did not. `delete_asset` marked the row deleted; `recount_frames`
then queried the assets — and the sessionmaker is built with **`autoflush=False`**, so the
DELETE had not reached the database and the recount summed the very asset it was dropping.
The task kept a frame count, and job ranges, for media that was gone. One `await
session.flush()` fixes it. It reproduces on a plain three-image task with no video anywhere
near it, which is now a test.

**On the migration's backfill.** Image assets are set exact — an image contributes exactly one
frame by definition. Video assets are left False, which understates what is known for the
ones already counted before the column existed. That is the safe direction: the consequence is
a warning on a task that turns out to be fine, cleared by one idempotent re-probe. The
opposite default would silence the warning on exactly the tasks it exists for.

**On the harness, which is the part worth copying.** The state is manufactured *the way a user
reaches it*, entirely through the public API, with nothing reaching into the database to fake
a flag: the second upload is a clip truncated mid-stream — what an interrupted transfer
produces — whose header still probes (2.333s at 3 fps, so the task takes the estimate of six)
and which decodes to none of them. Six frames, none of which exist. The truncation offset is
**searched for rather than hardcoded**, and the harness asserts that premise before it
asserts anything else, so a future PyAV that decodes the file differently fails on the premise
and says so instead of passing while testing nothing.

Verified: `./scripts/check.sh` green — nine steps, **444 server tests, 13 SDK, 339 web**; the migration
applied, rolled back and re-applied against a real SQLite database **with rows in it**, with
the backfill checked per asset kind; the harness green against a freshly packaged sidecar.


## Iteration 26

**The browser harnesses run automatically.** Eight of them existed and had found every defect
the unit suites missed; none ran without somebody remembering to. `.github/workflows/browser.yml`
runs them **nightly and on every push to `main`**.

**Not on pull requests, deliberately.** A PyInstaller build plus eight end-to-end runs is
roughly twenty minutes. Per-PR that is a tax on every push, and CI that slow stops being run
at all. Running at merge catches a regression minutes after it lands rather than up to a day
later, which is the useful half of the tradeoff at a fraction of the cost.

**The step order is the whole point, and the workflow says so in a comment.** The packaged
sidecar *embeds* `web/dist`, so building the frontend after the sidecar — or not at all —
leaves the harnesses driving whichever frontend was bundled last. Nothing fails; the run just
exercises code that is not the code under review. That has already cost one confusing session
locally, which is why it is written down in the workflow, in `CONTRIBUTING.md`, and here.

**One failure does not stop the rest.** The loop collects failures and reports them together,
because a run that stops at the first one reports a single broken thing per night — the
slowest possible way to fix several. The shell was tested against stub scripts rather than
assumed: all-pass exits 0, a mid-list failure still runs everything after it and exits 1, and
single-harness selection works.

Screenshots are uploaded as an artifact on failure. On a red run they are the fastest way to
see what the page actually looked like, which no assertion message conveys.

`scripts/screenshot.py` is excluded: it is the README screenshot generator rather than a
check, and it writes into `docs/images/`.

---

## Iteration 25

**Webhook delivery survives a failing receiver — the last item Beta named.**
Delivery was signed and recorded; nothing retried it, so a receiver that was restarting when
an event fired lost it permanently. `webhook.retry` now re-attempts with capped exponential
backoff (10s, 20s, 40s, 80s, capped at 10 minutes) and ±20% jitter.

**The policy decision worth knowing: who is wrong decides whether to retry.** A 5xx, a
timeout or a refused connection says the receiver is struggling and the same request may work
later. A 4xx says the receiver understood and rejected it — a rotated secret, a decommissioned
path — and repeating it cannot change the answer. Retrying those is not resilience; it is a
slow burst of identical failing requests against somebody's endpoint, which looks like an
attack and fills their logs. Two exceptions, because both mean *later* rather than *never*:
**408** and **429**.

**A pre-existing bug this uncovered, and it was load-bearing.** `dispatch` stamped
`delivered_at` for **any** response, a 500 included — so a failed delivery was
indistinguishable from a good one in the table, and would have made every retry a no-op, since
a delivery that looks delivered is never re-attempted. `delivered_at` is now set only by a
2xx. Restoring the old line fails four tests, which is how it was confirmed rather than
assumed.

**A retry is the same event again**: identical bytes, identical `delivery_id`, freshly signed.
A receiver that processed an attempt and then failed to reply can deduplicate on that id
rather than doing the work twice. Delivery is **at-least-once**, and `docs/API.md` now says so.

**No new column.** "Gave up" is derivable — no success, and `should_retry` says no — so
`exhausted()` computes it rather than a column duplicating what `attempts`, `status_code` and
`delivered_at` already say and eventually disagreeing with them.

The queue grew `delay_seconds`: Dramatiq takes it as `delay` in milliseconds, the inline queue
sleeps before running, and the test queue ignores it deliberately so the suite does not sleep
out an 80-second backoff for real.

**Webhooks had no tests at all** before this. There are 35 now.

---

## Iteration 24

**A video's chunks are built at upload, not by the first person to open it.**
`media.build_chunks` had existed with nothing enqueueing it, so a chunk was only ever built
by the request that first asked for one — which is a request somebody is waiting on.
`media.probe_task` now chains it.

**Why it is chained rather than fused into the count, which is what this file previously
proposed.** Counting and building both walk the video, so one pass looks like the obvious
saving. It is not available in general: a chunk is addressed by the *task's* frame numbering,
and that numbering is only final once **every** asset has been counted — an earlier asset
gaining a frame shifts every later asset's offset, which is exactly why `discard_chunks`
throws them all away wholesale. A fused pass is therefore correct only for a single-asset
task and would need a second implementation for every other shape, to save one decode that is
already off the request path.

**Two corrections to what this file used to say:**

* *"The desktop queue is inline, so a job that takes a minute blocks the request that queued
  it."* **Not true.** `InlineJobQueue` defaults to `wait=False` and schedules through
  `asyncio.create_task`; only the test configuration uses `wait=True`. Nothing blocks.
* The single-pass proposal above, which the ordering constraint rules out.

**A bug I introduced and the tests caught.** The build was first enqueued with an idempotency
key of task + frame count, to stop repeated probes stacking decodes. That key is wrong in the
direction that loses data: a probe which *discards* the chunks and re-enqueues dedupes against
the earlier, already-succeeded job for the same numbering — so the build never runs and the
task is left with **no chunks at all**, while every job row reads "succeeded". A key cannot
express "the chunks from that build still exist". The key is gone; the cost of not
deduplicating is one job row and a no-op pass over chunk indices, because `build_chunk`
returns an existing chunk rather than rebuilding it.

**Two existing tests changed meaning and were rewritten rather than relaxed.**
`test_serving_a_frame_builds_its_chunk_and_the_next_frames_reuse_it` asserted "nothing is
decoded until a frame is asked for", which is precisely what this iteration changes; it now
discards the pre-built chunks first, so it still tests the lazy fallback — the path that
guarantees a frame is never *unavailable*, only slower. The race test counted every chunk on
the task to prove no duplicate; it now counts chunk 0 specifically, which is what the race was
actually over.

---

## Iteration 23

**An issue can be pinned to a point on the image.** `Issue.position` had been stored and
accepted by the API with nothing placing one, so an issue said "frame 40, this object" rather
than "here". *Pin* arms the canvas, one click places the point, and the pin draws on the
overlay — amber while open, dimmed once resolved, brighter for the thread being read.

**A pin is overlay state, not a scene object.** Keeping it out of the scene is what
guarantees it cannot be selected, dragged, deleted by a marquee, or exported — four
properties that would otherwise each need remembering as a special case. It is drawn at a
**fixed screen size**: a marker that shrinks with the image stops doing the one job it has.

**Picking is armed and spent in one click.** The engine disarms itself on the click, so the
canvas never sits in a mode the annotator has to find their way out of. Panning still works
while armed, because a reviewer needs to reach the part of the frame they mean first.

**`hasPin` is stricter than "the field exists".** `position` is free-form JSON server-side
and defaults to `[]`, so a partial pair or a `null` that survived a round trip would place a
marker at `NaN` — which paints nothing and leaves the annotator hunting for a pin that was
never drawn. Only two finite numbers count.

*A note on the harness, because it was wrong first.* The pin check originally asserted the
stored point was near the centre of the **image**, on the reasoning that clicking the centre
of the canvas hits the centre of the frame. It does not: an earlier step in the same harness
focuses the selected object, so the viewport is centred on that box at 479%. The assertion
now expects the focused box's centre — `[20, 40, 90, 110]` → `(55, 75)` — which the
implementation hits **exactly, off by 0.0 px**. That is a stronger check than the tolerance it
replaced, and it fails for either mistake worth catching: a screen coordinate passed straight
through, and a conversion that ignores pan or scale.

---

## Iteration 22

**Issues are reachable from the editor — and building the panel found a bug that had
disconnected seven controls.**

Issues are how a reviewer sends work back. The model, the API and the permissions have
existed since the first iteration and the roadmap said **Done**; nothing called them, so
receiving review feedback meant reading it out of the database. That row was a false Done and
is now a true one: the editor lists issues, opens one on the current frame, replies on a
thread, and resolves or reopens.

**The bug the harness found is much larger than the panel.** `AnnotationCanvas` exposed its
engine with

```ts
useImperativeHandle(ref, () => ({ engine: engineRef.current }), []);
```

`useImperativeHandle` runs as a layout effect and is declared *above* the effect that
constructs the engine, so it captured `null` — and with an empty dependency list it stayed
null for the life of the component. **Every control the editor drives through that handle did
nothing**: undo, redo, delete selection, fit to frame, the label visibility and lock toggles,
and focusing an object from the object list. No error, no console warning, just seven buttons
wired to nothing. The handle is now a getter that reads the live ref, and the harness asserts
it by clicking an object row and watching the zoom move (335% → 479%).

**The anchoring rule worth keeping in mind.** A track materialised onto a frame is not a
shape: it has no row in the shapes table, and the editor gives it the *track's* id. Sending
that as `shape_id` sets a foreign key to nothing — the issue saves, lists, and silently stops
pointing at the object it was about. `anchorFor` picks the column from `annotation.trackId`,
and the harness asserts against the API which column was actually filled in.

Only a single selection anchors: "these three boxes are wrong" is a different comment from
"this one is", and an issue points at one object.

**Not built, and stated rather than implied:** issues carry a frame and an object, not a
**point**. `position` is stored and the API accepts it, but placing a pin needs a
click-to-place interaction on the canvas that does not exist.

*Note for whoever adds the next React component:* the test environment is `node` with no
jsdom, so a ref-timing bug like this one is invisible to `vitest` by construction. The
browser harnesses are the layer that catches it, and they did. Adding jsdom plus a React
testing library would catch this class earlier at the cost of two dependencies — a real
option, not taken here.

---

## Iteration 21

**The quality feature is complete end to end, and has been driven that way in a browser.**
Creating a ground-truth job was the last part only the API and the CLI could reach — and it
is the decision that gives every score on the task its meaning. The task page now creates it,
with both frame bounds optional.

**The claim that carries the most weight: a blank frame field means the whole task, not frame
0.** Both bounds default to the full range server-side. A form reading an empty field as `0`
would produce a **one-frame answer key** while looking like it had done what was asked, and
every score afterwards would be a real-looking number computed from one frame.
`planRange` returns `null` for a blank bound and the request omits the key entirely;
`verify_ground_truth_setup.py` submits the form untouched and asserts the job covers every
frame. Two unit tests pin it from both ends — blank is not 0, and a typed `0` is still 0.

**The answer key is no longer listed as ordinary work.** It was "Job #5" among the others, so
the one job nobody should be handed for ordinary annotation looked exactly like the ones they
should. It now has its own panel, marked, with a warning when nothing has been annotated in
it — scoring against an empty ground truth marks every object the annotator drew as invented,
which produces a precision of 0 that says nothing about their work.

The job list also shows each job's latest F1 beside its state, flagged **stale** when the job
has changed since it was scored. The two answer different questions — "has it been reviewed"
and "was it right" — and a job can be accepted with a poor score.

`scripts/verify_ground_truth_setup.py` is the eighth harness and the first to drive **both
halves as one workflow**: declare the answer key on the task page, annotate it, then score a
job from the editor and get P=1.00 R=0.50 over six frames — a number that follows from the
ground truth just declared, so a panel showing a hardcoded score would fail.

---

## Iteration 20

**A keyframe can be dragged along its lane.** `moveKeyframe` had been written and tested for
two iterations with nothing calling it; grabbing a marker and dropping it on another frame
now moves it, keeping its geometry. A drop onto an occupied frame is refused rather than
merged — the API rejects two shapes on one frame, and merging would silently discard one of
the annotator's positions.

The arithmetic that turns a pointer x into a frame is now `frameAtPosition` in `timeline.ts`,
the inverse of the existing `framePosition`, tested against it across four frame ranges.
Click-to-seek and drag-to-move both go through it, so they cannot drift a frame apart — a
marker that lands next to where you dropped it is the kind of thing an annotator stops
trusting and works around.

**Two bugs were caught by reviewing the implementation, before any verification ran.** Both
are recorded under [Next best action](#next-best-action) because they generalise to the next
pointer interaction somebody wires: a drag ends with a `click` on whatever is underneath, and
the flag that suppresses it gets stuck set whenever the click does not arrive. The markers
are siblings of the seek button now, so there is nothing to suppress; press-versus-drag is
decided in `pointerup` from the pointer positions themselves.

`verify_keyframe_editing.py` was extended rather than joined by an eighth harness — same
feature, same seeded clip. It drags the marker 30px off the 18px lane mid-gesture, which is
what a drag without `setPointerCapture` cannot survive.

---

## Iteration 19

**A reviewer can read a quality report in the editor — and building the panel exposed two
defects in the data behind it.**

The comparison engine has been correct and tested since it landed. The only way to see a
report was `curvevision job score`, which means the reviewer who needs it was the one person
not looking at a terminal. It is now a panel in the editor's right sidebar: precision,
recall and F1; a per-label breakdown ordered **worst first**, because a schema of twelve
labels sorted alphabetically buries the thing you opened the report to find; and the
conflicts as a list where **clicking one seeks to its frame**.

That last part is the design. **A conflict is a place, not a statistic.** The comparison
already addresses every conflict by frame and by shape, so a reviewer reads "missed a car on
frame 214", clicks, and is looking at frame 214. A report that only totals things tells you
a job is bad without telling you where.

Pure logic lives in `features/editor/quality.ts` and is tested without a DOM; `QualityPanel`
renders it. Truncation is stated rather than silent — a capped list says "200 of 3,412"
instead of implying the job has 200 problems — and a label the project schema no longer has
still gets a row, because dropping it would quietly subtract its conflicts from what the
reviewer sees.

**Defect 1, found by reading the model: a report did not record what it measured.** A
`QualityReport` stored a score and a timestamp and nothing about the annotations it scored.
So a report read as current however much work had landed since — and it failed in the worst
direction: the annotator fixes everything, the old F1 of 0.4 is still on screen, and a
reviewer rejects the job on a measurement of work that no longer exists.
`QualityReport.annotation_version` (migration `4b1c7de9a20f`) records the job's version at
the moment of comparison, and the panel marks a report stale when the job has moved on.
Nullable, because reports written before the column genuinely cannot say — and presenting
*that* as "current" is the failure the column exists to prevent.

**Defect 2, found by the browser harness, not the unit suite: a conflict's two label fields
swapped meaning depending on the kind.** `label_id` carried the ground truth's label on
`missing` and `poor_overlap` and the annotator's on `extra` and `wrong_label`; nothing said
so, and `expected_label_id` was populated on `wrong_label` alone. The screenshot showed
`Missed: unlabelled` where the ground truth plainly said *car* — the unit test had happened
to construct its fixture the way the client read it, so both agreed and both were wrong.

Worse than the miss: because candidates are paired by **geometry, not by label**, a
`poor_overlap` conflict reported `reference.label_id` while `shape_id` named the annotator's
shape. A reviewer shown "Loose geometry: car" clicked through to a box labelled *person*,
having been told something false about their own work, authoritatively.

Each field now means one thing on every kind: `label_id` is the annotated shape's label
(null on a miss, where nothing was annotated), `expected_label_id` is the ground truth's
(null on an extra, where the ground truth has nothing). Four server tests pin it,
`docs/API.md` states it, and the panel shows the second label only where it differs — "car →
car" is noise.

**`scripts/verify_quality_panel.py`** is the seventh browser harness and the seventh to find
something the unit suites could not. It seeds a job wrong in four different ways so all four
conflict kinds are exercised, then checks the reviewer's actual path: the panel offers to
score an unscored job, the score renders, **a conflict row moves the editor** (frame 1 → 5,
the seeded target), and annotating afterwards marks the report stale.

One trap worth recording: the packaged sidecar **embeds `web/dist`**, so a harness run needs
`npm --prefix web run build` *and* a sidecar rebuild. Without both it silently exercises the
previous frontend — which is what the first run of this harness did, timing out on a panel
that existed in the source and not in the binary.

---

## Iteration 18

**Keyframes can be edited from the timeline — and the browser check found a second bug.**

The timeline showed a track's keyframes; now `K` adds or removes one and `O` marks where the
object leaves, on whichever track is selected. The pure logic is `keyframes.ts`; the editor
is the state machine around it.

**The rule everything rests on: adding a keyframe must move the object on no other frame.**
A track interpolates between stored positions, so a keyframe carrying the wrong geometry
shifts every frame between it and its neighbours — the annotator sees a box they did not
draw, on frames they were not looking at. `toggleKeyframe` inserts the *interpolated*
position, which is by construction what was already on screen, and `framesThatMoved` checks
that frame by frame rather than trusting the argument. Replacing it with the obvious wrong
implementation (copy the previous keyframe's points) fails four tests.

**`markDeparture` turned out to need more than it looks.** `interpolateTrack` deliberately
*holds* the previous position when the next keyframe is a departure, rather than animating
towards coordinates that are usually a stale copy. So dropping a departure at frame 6 onto a
track with keyframes at 0 and 10 froze frames 1–5 at the frame-0 position — five frames
nobody touched, silently stopped moving. A test caught it. The fix pins the already-displayed
shape at frame 5 first, which changes nothing by itself and leaves every earlier frame exactly
where it was.

**`scripts/verify_keyframe_editing.py` then found a real defect the unit tests could not.**
Scrubbing frames quickly made the editor throw: `AnnotationCanvas` called `image.decode()`,
caught the rejection with `.catch(() => undefined)` — and then **carried on into the success
path anyway**, handing a *broken* `HTMLImageElement` to the renderer, where `drawImage`
threw. Now a failed decode clears the media instead. Clearing rather than keeping the previous
frame is deliberate: a frame number identifies one picture, so leaving the old image under a
new frame number would let somebody draw a box on the wrong one.

**A claim in this file was wrong and is corrected.** It said keyframe editing would be "an
annotation write through the existing autosave path — `useAutosave` already batches and
handles the 409". `useAutosave` builds only `created_shapes`/`updated_shapes`; it has no track
surface at all. Track edits go through a mutation that flushes the shape buffer first, re-reads
`annotation_version`, then writes `updated_tracks`.

### Iteration 17

**The other three Ultralytics YOLO tasks — and a shipped format that was quietly wrong.**

Orienting for "we have YOLO export too, I hope all the types industry wants" turned up
something better than a feature request: **plain YOLO was silently discarding rotation**.

A rotated rectangle is stored as its *unrotated* box plus an angle. The exporter took
`points[:4]` and normalised them, so a 100×20 bar turned 90° — which occupies 20×100 on
screen — was written as **100×20**. A box that does not contain the object it names. Worse,
`capabilities.shape_types` did *not* list `ROTATED_RECTANGLE`, so the pre-export warning told
the user rotated shapes had been **dropped** while they were being written wrong. Silently
bad data plus a warning saying the opposite.

Fixed by taking the axis-aligned bounds of the *rotated corners*, which is the honest
detection answer, and by declaring the shape type so the capability report stops lying.
`rotated_corners()` is now a shared helper in `formats/base.py`, since three formats need it.

**Three new formats**, each a task Ultralytics trains and somebody's industry depends on:

* **YOLO OBB** — four corners per object, so a rotated box **keeps its angle**. The only
  format here besides CVAT XML that does. Aerial imagery, industrial inspection, document
  layout: wrap any of those in a straight box and most of the box is background. Imports too,
  and a quadrilateral that is *not* rectangular comes back as a **polygon** rather than being
  squared off into a box it does not fit.
* **YOLO Pose** — skeletons as keypoints with 0/1/2 visibility. A missing joint is **padded**
  rather than omitted, because a short line shifts every later value into the wrong joint.
  `data.yaml` carries `kpt_shape`, which Ultralytics needs to size the pose head.
* **YOLO Classification** — the odd one out: no label files, because the **directory tree is
  the annotation**. That is also its limit, so a frame with two tags is reported rather than
  filed under whichever came first.

**An existing test had to be widened, carefully.** `test_every_format_declares_its_
capabilities_honestly` asserted every format declares at least one shape type — true until a
whole-image classification format, which legitimately carries none. Widened to "shapes **or**
tags" rather than deleted, with a companion test proving the guard can still fail, because a
guard that cannot fail is worse than no guard.

### Iteration 16

**Four new dataset formats, and a red CI check on main fixed.**

The ask was CVAT parity on export, plus something for robotics. The measured gap: their 33
exporters against our 4. Most of the remainder are single-dataset conventions (LFW,
VGGFace2, Market-1501, ICDAR, WiderFace) that matter enormously to whoever needs them and
not at all to anyone else. Four were worth having now, and they are the four that cover
*shapes of annotation* the existing formats could not carry:

* **KITTI** — what robotics and driving work reaches for first. Boxes with truncation
  computed from the frame edge and occlusion carried through. **The 3D columns are written
  as the devkit's "unknown" values rather than invented**: zeros and a rotation of −10,
  outside the valid range, so a reader can tell. Plausible numbers there would be fiction
  somebody trains on.
* **MOTChallenge** — the first format here that carries **object identity across frames**.
  A detection format says a car is in frame 40; a tracking format says it is the *same* car
  as frame 39. Frames are 1-based where we are 0-based, and untracked shapes get ids above
  1,000,000 so a consumer can tell they were synthesised.
* **CVAT XML** — the migration bridge, both directions. The most expressive format here:
  boxes, polygons, polylines, points, ellipses, masks, tags, attributes **and** tracks with
  keyframes. A tool that can only be entered is a trap; this is what makes leaving possible.
* **Segmentation masks** — indexed PNG, one class per pixel, VOC palette. Overlaps resolved
  by z-order, so the shape in front wins. **Export only, deliberately**: a mask does not
  record the polygons it was painted from, and tracing contours back would replace someone's
  work with a machine's approximation of it.

**The Docker CI check had been failing on main**, and it was a real bug rather than the
environment. `npm run build` runs `tsc -b --noEmit`, which typechecks `vite.config.ts`. That
file carried a `test:` block — vitest's, not vite's — and Vite's own `defineConfig` does not
declare that key. It *appeared* to work because test files import vitest and pull in its type
augmentation, and `.dockerignore` excludes every `__tests__` directory. So the config
typechecked on every developer machine and failed in every container.

Reproduced by copying the web tree without its test directories and running the same command,
then fixed by importing `defineConfig` from `vitest/config`, which declares the key on its own
terms. `src/__tests__/buildConfig.test.ts` guards it, because the import looks redundant and
is exactly the kind of thing a tidy-up would "fix" straight back into a broken build.

### Iteration 15

**Intelligent scissors: click once, and the boundary snaps to the edge under your cursor.**
The most-requested tool in this space, and the one that makes tracing a curved object — a
leaf, a sign, a coat — take three clicks instead of forty.

**The reference implementation is a 196-line wrapper around a 9,991,739-byte OpenCV.js
asset.** All of its algorithm lives in OpenCV's C++, so "reuse their code" would have bought
the state machine and none of the substance. The decision, recorded in
[ADR 0009](./docs/adr/0009-intelligent-scissors.md), was to implement the published live-wire
algorithm (Mortensen & Barrett, SIGGRAPH 1995) directly: ~300 lines, no dependency, and
`web/src/canvas/` keeps its rule of importing nothing.

* **`canvas/scissors.ts`** — Sobel gradients, Laplacian zero-crossings and edge orientation
  feed a three-term cost; Dijkstra from the anchor gives a tree, and the path to any cursor
  position is a walk back up it. Dropping the direction term is tempting and is the
  difference between a wire that hugs a curve and one that shortcuts across it.
* **`ScissorsTool`** shares `PathTool`'s bindings exactly — click commits, Enter finishes,
  Backspace unwinds one anchor, Escape abandons — because switching tools should not mean
  relearning your hands.
* **Ramer–Douglas–Peucker on the way out.** The wire arrives one vertex per pixel; a
  400-pixel boundary as 400 vertices is unusable as a polygon. The disc in the browser check
  comes back as 36.

**Two measured departures from a literal reading of the paper:**

* **Dial's algorithm, not a binary heap.** Link costs are bounded small integers.
* **The search is lazy** — this one mattered most. Building the whole tree per click measured
  **200 ms** on a 1024×576 grid, a visible hitch, and nearly all of it wasted: an annotator's
  next click is tens of pixels along a boundary, not across the image. Expanding only as far
  as the cursor asks took `setAnchor` to **2.8 ms**, and a 40 px drag to **5.9 ms** settling
  1,149 pixels instead of 590,000. Correctness survives because Dijkstra settles in
  non-decreasing cost order; `resuming the search cannot change an answer it already gave`
  asserts that against cold recomputation rather than leaving it as an argument.

An `acos` lookup table took another 70 ms off before the laziness landed — the direction term
was making ~4.7 million `Math.acos` calls per click.

**A bug found by a test rather than argued about:** an exactly-zero Laplacian is *not* an
edge. Flat regions are full of exact zeros, and marking them made empty space cheap to cross,
so the wire wandered instead of tracking boundaries. Only a sign change is a crossing.

**Verified in a real browser**, which is where this project's defects have always actually
lived. `scripts/verify_scissors.py` seeds a disc, drives the editor in Chromium with real
pointer events, and measures the polygon that comes back: 36 vertices, every one within
**1.5 px** of the rim (radius 149.6–151.5 against a true 150), and the nearest vertex to the
chord's midpoint 45 px away — so it followed the arc rather than cutting across. The
screenshot was looked at, not just written.

*The harness's own first run failed, and it was the harness: it never clicked a label, and
every drawing tool declines silently without one. Worth knowing before debugging the next
tool.*

### Iteration 14

**Overlapping jobs are reconciled on export instead of concatenated, and two silent
data-corruption bugs went with it.** This came from a direct question — *use more of the
upstream project's code, many people contributed to it* — and the right answer turned out
not to be "port more lines" but "go find where their accumulated experience covers a hole we
have". There was one, and it was serious.

**The bug.** A task with `overlap > 0` hands the same frames to two annotators on purpose:
it is how a track stays continuous across a job seam. Export walked the jobs and *appended*
every job's shapes, so every object in the seam shipped **twice**. Nothing complained — the
archive is well-formed, the frame count is right, and a model trains on doubled boxes with
no error anywhere. `overlap` is a first-class, API-settable task field and had **zero test
coverage**.

**The second bug, found while fixing the first.** `track_id` fell back to a job-local
`enumerate` index, so job 1's first car and job 2's first pedestrian were both `track_id: 0`.
Any consumer grouping by track id welds two unrelated objects into one. This needed no
overlap at all — a plain segmented task was enough — and it is arguably the worse of the
two, because a duplicate is visible and a weld is not. Track ids are now allocated per task,
with an explicit `object_id` still honoured and generated ids stepping around those values.

* **`services/merge.py`** follows the upstream `ObjectManager`/`ShapeManager`/`TagManager`
  design: only objects inside the overlap are candidates, one cost matrix per frame, an
  optimal one-to-one assignment, a similarity floor, and "the earlier job wins". Their
  threshold of 0.25 is a tuned constant and was inherited rather than re-guessed.
* **`services/matching.py`** is the Hungarian algorithm, ~90 lines, no dependency. The
  upstream uses `scipy.optimize.linear_sum_assignment`; SciPy is tens of megabytes inside a
  single-executable desktop build, for one function on matrices smaller than 10×10.
* **Their similarity function was not taken** — it returns 0 for points, polylines, ellipses
  and 2D cuboids with a `FIXME` saying so. `comparison.py`'s exact IoU (shoelace +
  Sutherland–Hodgman, built last iteration for quality scoring) is strictly better and now
  serves both engines.
* **Track identity is unified across the seam** by a union-find over the ids discovered to
  be one object. Without it the merge would remove the duplicate and still leave the car
  appearing to vanish and be replaced — which is the exact discontinuity the overlap was
  bought to prevent, so this is the point of the feature rather than a nicety.

**A measurement I got wrong before, corrected.** An earlier iteration reported that only
**2.4%** of the upstream Python is "free of Django/DRF/Datumaro" and treated that as the
ceiling on reuse. That measured the wrong thing. Counting *import lines* rather than
*importability*: `dataset_manager/annotation.py` is 1,237 lines with **4** framework
imports; `media_extractors.py` is 1,649 with 4; `annotation_matching.py` is 1,287 with 3.
The coupling is shallow and sits at the edges. The honest figure is that the framework-bound
*surface* is large and the framework-bound *domain logic* is small — so the reusable
fraction is far higher than 2.4%, and the real constraint is finding holes worth filling,
not licence or portability.

**Still available and shallow-coupled**, in rough order of value:
`consensus/intersect_merge.py` (551 lines, 3 framework imports) — merging N annotators'
work on the same frames by agreement, the natural extension of what landed here;
`dataset_manager/annotation.py`'s `TrackManager.get_interpolated_shapes` (~420 lines) for
mask and skeleton interpolation, which ours holds rather than interpolates. The second is
**deliberately not taken yet**: our interpolation is implemented identically in TypeScript
and Python against shared test vectors, and that parity is load-bearing for client-side
scrubbing. Swapping one half for a different algorithm would break it, and the shapes it
would improve (masks, skeletons) have no drawing tool yet.

### Iteration 13

**Made the quality report real.** `QualityReport` declared `iou_threshold`, `precision`,
`recall`, `f1` and `details`, and **nothing computed any of it** — no service, no handler,
no endpoint. A table with metric columns that nothing writes to is the most flattering kind
of unfinished: it reads as a shipped feature in every schema diagram.

* **`services/comparison.py`** is the arithmetic, and it imports no ORM — `ComparableShape`
  is a `Protocol`, so the module is pure and testable without a database. Greedy matching on
  descending IoU (COCO's rule), exact polygon geometry (Sutherland–Hodgman clipping, shoelace
  area), and four named conflict kinds. It follows the comparison strategy of another
  project's MIT-licensed source; credited in THIRD_PARTY_NOTICES.
* **`services/quality.py`** decides *what* to measure, which is where the judgement is:
  only frames the ground truth covers, and tracks flattened to their interpolated position
  on every frame so a track and a shape describing the same object score as a match.
* **`POST /tasks/{id}/ground-truth`** was the missing link. Without it the feature was
  unreachable — the tests had to insert a `Job` row directly, which is exactly the signal
  that a feature is not finished. One per task, refusing a second: `find_ground_truth_job`
  takes the lowest-indexed one, so two would silently decide every score on the task.
* **The answer key is now protected.** Any org member at viewer rank could read any job's
  annotations, ground-truth jobs included — so an annotator being scored could read the
  answers. `ResourceContext` gained `job_kind`, and reading a ground-truth job's annotations
  now takes reviewer rank or assignment to that job. A score an annotator could have copied
  measures nothing, which is worse than no score because it looks like evidence.
* **SDK and CLI** reach all of it: `create_ground_truth_job`, `score_job`,
  `quality_report`, `task_quality`; `curvevision task ground-truth` and
  `curvevision job score --iou`. Both CLI commands were driven against a live server.

**A flattering-failure bug, found by looking at a real report rather than at the tests.**
Dumping an actual response to check the API doc's example showed `missing: 2` against only
one `missing` conflict — and the arithmetic behind it counted a below-threshold box as a
false negative but **not** as a false positive. So an annotator who drew every box too
loosely scored precision 1.0: "everything you drew was right", when by the threshold's own
definition none of it was. It was also inconsistent with the wrong-label branch four lines
up, which correctly counts one mistake on both sides. Fixed, with two tests written to fail
first; the conflict is still *reported* once, because a reviewer wants one row saying "you
were close", not two.

**Parked and deleted rather than committed:** a honeypot-frame selector adapted from the
same upstream source. Our `Job` model has only contiguous `start_frame`/`stop_frame` with no
per-job frame list, so sprinkling ground-truth frames through ordinary jobs has no caller
without a schema change. It was written, then deleted — committing it would have been dead
code wearing the appearance of a feature, which is the thing this iteration set out to
remove.

### Iteration 12

**A doc-drift audit, prompted by a good question: had the fast pace cost quality?** It had,
in four places. None of them was code — the tree stayed green throughout — and all four were
documentation claiming something that had stopped being true.

* **`ARCHITECTURE.md` §6 still said chunked delivery was unbuilt** and that "the client
  currently fetches one frame per request", two iterations after it shipped. §9's performance
  table said the same. Both corrected, with the measured numbers.
* **The *In progress* table here was entirely stale** — it listed the open-folder flow and
  chunked media delivery as unbuilt, several iterations after both shipped. The narrative
  sections above it were being updated every iteration and this table was not. Rewritten,
  with a note on the table saying it has gone stale before.
* ***Remaining high-priority work* had a duplicated item 6** and a stale item 1, both from my
  own edits colliding.
* **Deleting `ARCHITECTURE_COMPARISON.md` took an honest limitations list with it.** Most of
  that document was comparison and no loss, but its §6 listed what the platform *does not do*
  — and one item, that only S3-compatible object storage is supported and Azure Blob and GCS
  are not, was recorded nowhere else afterwards. Restored to `ROADMAP.md` as **What it does
  not do**, stated as our own limitations, which needs no comparison to anyone.

Checked and found *not* lost: the job-as-unit-of-work rationale, the attributes-as-JSON
rationale ("a side table would triple row counts for no query benefit"), the arc-length
resampling reasoning, and the `Segment`-collapse rationale — all still in `ARCHITECTURE.md`
or the plan.

The lesson worth carrying: **narrative prose gets updated because you are writing it; tables
and status markers elsewhere in the same file do not.** After finishing a feature, grep for
its name across the docs rather than editing the section you happen to be in.

### Iteration 11

**The editor shows where every track lives.** Until now a track was invisible unless you
happened to scrub onto a frame it occupied: the canvas draws this frame and nothing told you
an object exists two hundred frames away, or that the one in front of you vanishes in six.

The subtlety this is really about: **a track's presence is not one span.** A keyframe marked
`outside` is the object *leaving* — behind a wall, out of shot — and it can come back. A bar
drawn from first keyframe to last claims the object is on screen throughout its absences,
and an annotator who trusts it goes looking for something that is not there.

* **`timeline.ts`** derives presence from the keyframes in one pass: `trackSegments`,
  `trackRows`, `framePosition`, `adjacentKeyframe`. Pure, and separate from the component
  because the rules are the part worth testing.
* **`TrackTimeline.tsx`** draws a lane per track under the frame slider — presence as bars,
  keyframes as ticks, departures drawn hollow because they mark where the object *goes*, not
  where it is. Clicking a lane seeks to that frame. Hidden entirely when a job has no tracks,
  so an image task loses no canvas height.
* **`,` and `.` step between keyframes** rather than frames, which is how you move through a
  track annotated every thirtieth frame without pressing an arrow thirty times.

The load-bearing test is `agrees with the interpolator on every frame`: for eight fixtures
covering every lifetime shape that occurs — leaves and returns, leaves twice, outside from
the very first keyframe, a departure adjacent to a return — it asserts frame by frame that
"the timeline says present" equals "`interpolateTrack` returns a shape". Two implementations
of presence *will* drift, and the drift is invisible in the worst way: the bar says the
object is there and the canvas draws nothing.

Replacing `trackSegments` with the naive "first keyframe to last" fails 6 of the 19 tests,
that property first.

`scripts/verify_track_timeline.py` seeds a 48-frame clip with three tracks — one present
throughout, one that leaves at frame 8 and returns at 26, one starting late — and checks in
Chromium that the lanes render, that the returning track is drawn as **two** runs rather than
one, and that `,`/`.` move between keyframes.

### Iteration 10

**Corrected a benchmark the README invites readers to check.** The reconcile pass that opens
every iteration found it: the README said *"picking from 100,000 shapes takes ~1 µs; a linear
scan of 10,000 takes ~550 µs"* and called it a ~500× gap. Two problems, and the second is the
one that mattered.

* **The number had drifted.** `npm run bench` now reports the scan at ~410–500 µs, not 550.
* **The comparison was not like for like.** Picking from *100,000* against a scan of
  *10,000* is two different datasets. `scan` was only benched at 1k and 10k, so the honest
  comparison could not be made at all.

`scan` now runs at every scale the index is measured at, and the figures are:

| Shapes | Pick, with the R-tree | Pick, by linear scan | Gap |
| --- | --- | --- | --- |
| 10,000 | ~0.3 µs | ~450 µs | ~1,500× |
| 100,000 | ~0.7 µs | ~5,000 µs | ~7,000× |

Three runs, one machine; the scan at 100k varies between 4.6 ms and 6.4 ms, so the
multiplier is rounded down rather than up. Corrected in the README, ADR 0003,
`ARCHITECTURE.md`, ADR 0007 and here.

The honest number is **larger** than the one it replaces, which is worth saying plainly: the
old figure understated the result while being methodologically wrong. ADR 0003 carries a
dated note recording the correction rather than quietly restating it — the decision it
records is unchanged.

### Iteration 9

**Removed the upstream project's name from everywhere it was not legally required.** It
appeared roughly 100 times across 20 files; it now appears four times across three, and
every one of those is the attribution MIT obliges.

What went: `docs/ARCHITECTURE_COMPARISON.md` (deleted outright), the named comparisons in
ADRs 0001–0005, the §8.0 reuse table in `ARCHITECTURE.md`, the README's acknowledgement and
its "use the mature tool instead" pointer, the discretionary row in THIRD_PARTY_NOTICES, and
the prose in the plan, the roadmap, AGENTS, `docker-compose.yml` and two source comments.
ADR 0007 was rewritten from a project-specific reuse policy into a general one —
`0007-reusing-third-party-code.md` — which is more useful anyway, since it now governs any
future adaptation rather than one project's.

What stayed, and why it had to:

| Where | What |
| --- | --- |
| `server/curvevision/media/video.py`, lines 1–5 | The upstream copyright line and SPDX identifier |
| `docs/THIRD_PARTY_NOTICES.md`, the Adapted source row | Names the file, the upstream path, the commit and the copyright holders |
| `licenses/MIT-video-decoding.txt` | The full licence text (renamed from `MIT-cvat.txt`) |

The README keeps **one short named acknowledgement** — the upstream project, the one file,
and a link to the notices. A repository that names a project in its licence file while
refusing to name it in prose reads as evasive, and the mention costs a sentence.

**MIT's single condition is that the copyright notice travels with the code.** Retaining it
*is* the licence; removing it while keeping the code is the one thing the permission does
not extend to. ADR 0007 now says so explicitly, including the only clean route to removing
the attribution entirely: re-derive the file independently and delete the adapted one in the
same change. That was offered and declined — the code stays, so the notice stays.

Where a passage's value depended on naming the project — "their production compose file runs
eighteen services" — it was **deleted rather than anonymised**, because "a mature platform
runs eighteen services" is an unverifiable claim and this repository does not make those.

Verified with a link checker over all 127 relative links in the docs, since deleting a
document and renaming an ADR is exactly how a docs tree quietly rots.

### Iteration 8

**A video task's frame count is now counted, not guessed.** It was estimated at upload from
container metadata, because an exact count means decoding the whole file and that cannot
happen inside an HTTP request. Where the container declares a count the estimate is exact;
where it does not — **Matroska, the everyday case** — it falls back to `int(duration × rate)`
and truncation loses a frame:

    7 frames at 3 fps → duration 2.333s → int(2.333 × 3) = 6

A task that says 6 when there are 7 does not look broken. The last frame is simply never
offered, never labelled and never exported.

* **`media.probe_task` was extended rather than a new handler added.** Its stated job was
  already "recompute a task's frame index after media changed"; it just never counted. It
  now corrects every video asset by decoding (off-thread), recounts the task, rebuilds the
  jobs, and discards the chunks — which are addressed by frame range, so a renumbering
  invalidates them wholesale.
* **It is enqueued after an upload and after a local import**, and only when the task
  actually holds video, so a folder of 50,000 photographs schedules nothing.
* **It will not trample existing work.** `rebuild_jobs` refuses once a job carries
  annotations; the correction declines *entirely* rather than applying half of itself, and
  reports why. A task wrong in a known, reported way beats one quietly inconsistent.

The bug is demonstrated rather than described: `test_the_estimate_this_corrects_is_genuinely
_wrong` asserts the estimate really is 6 and the truth really is 7, so the other seven tests
cannot pass while correcting nothing.

### Iteration 7

**The editor fetches a chunk instead of 36 frames.** The server half landed last iteration;
this is the client half, and the request count is the claim it makes.

* **`web/src/media/storedZip.ts`** reads the archive. No dependency: the server writes
  `ZIP_STORED`, so every entry's bytes sit verbatim in the file and there is nothing to
  inflate — this is container parsing, and `fflate` would have been shipped for the half we
  do not need. It **refuses** what it does not understand (a compressed entry, a missing
  central directory, an entry running past the end) rather than guessing, because handing
  the editor the wrong pixels for a frame number is worse than being slow.
* **`ChunkCache`** keeps a three-archive LRU, shares one in-flight request between frames of
  the same chunk, prefetches the neighbouring chunks, and remembers a chunk that came back
  unreadable so one bad archive does not become a failed request per keystroke.
* **Every path can decline.** An image task, chunking off, an unreadable archive, a failed
  request, a frame the archive does not contain — each returns `null`, and
  `useFrameObjectUrl` falls through to the single-frame endpoint. A frame must never fail to
  appear because an optimisation did not work out.

**Measured in Chromium against the packaged server**, stepping through 36 frames:

| | Chunk requests | Per-frame requests | Distinct pictures rendered |
| --- | --- | --- | --- |
| Chunked | 2 | 1 | 36 / 36 |
| `frames_per_chunk = 0` | 0 | 36 | 36 / 36 |

The single per-frame request is the first frame, asked for before `/tasks/{id}/media` has
answered. Kept deliberately: the first picture appears without waiting for a whole chunk,
and it costs a round trip rather than a decode, because the server builds the chunk to
answer it.

### Iteration 6

**Video frames are served from pre-decoded chunks.** Reaching frame *n* means decoding *n*
frames — a frame number has to identify the same picture every time, so seeking is out — and
stepping through frames one at a time paid that cost again on every frame.

* **`build_chunk`** decodes a chunk's frames in **one** pass (`VideoReader.frames_jpeg`, new,
  sharing the rotation and encode path with `frame_jpeg` rather than duplicating it) and
  stores them as one uncompressed ZIP of JPEGs named by task-global frame number. Recorded as
  the `MediaChunk` row the model has had since the first migration.
* **The frame endpoint builds the chunk it needs**, rather than a background job doing it or
  a client asking for one. That is the decision worth understanding: reaching frame *n* costs
  *n* decodes either way, so finishing the pass to the end of the chunk is nearly free and
  makes the next 35 frames constant-time. An earlier scoping had the endpoint only *read*
  chunks, which delivered nothing at all, because nothing built any.
* **Per-frame decoding stays**, as the fallback for chunking switched off, an image asset in
  the range, or a row whose archive storage lost. Each of those has a test. A video is never
  *unservable*, only slower.
* **`GET /tasks/{id}/chunks/{n}`** serves the archive, for the client work that comes next.
* **`media.build_chunks`** now builds rather than only planning, committing each chunk as it
  goes so an interrupted run is useful. Nothing enqueues it yet — see *Next best action* for
  why that needs care in desktop mode.

**Measured**, not asserted, on a 600-frame 640×480 clip, counting every picture the decoder
produced (`iterate_frames` instrumented, since counting yielded frames would have missed the
frames walked past to reach them — the first attempt did exactly that and reported nonsense):

| Access pattern | Frames decoded before | after | Wall clock |
| --- | --- | --- | --- |
| Step through frames 0–35 | 666 | **36** | 0.84s → **0.53s** |
| Step through frames 400–435 | 15,066 | **900** | 3.62s → **0.78s** |
| Scrub: every 100th frame | 1,506 | 1,620 | 0.40s → **0.99s** |

The third row is a real regression and is recorded as one: a sparse scrub builds chunks it
mostly does not use, and each build JPEG-encodes 36 frames instead of one. It is the right
trade — annotation is overwhelmingly sequential, and those chunks make whatever follows the
scrub free — but it is a trade, not a free win.

### Iteration 5

**Connected the open-folder flow — the last unwired piece of the desktop application.**
Deferred twice before this, both times because it could not be verified; a browser harness
existed by this iteration, so it went first.

* **How the page calls the shell is now decided and recorded**: `@tauri-apps/api`, imported
  dynamically behind `isDesktop()`, with `withGlobalTauri` left `false`. The build confirms
  the split — `core-*.js` (0.24 kB) and `event-*.js` (1.45 kB) are separate chunks a browser
  never requests. Reasoning, and the two rejected alternatives, in
  [ADR 0008](./docs/adr/0008-calling-the-desktop-shell.md).
* **The whole shell surface is three functions** in `web/src/desktop.ts` — `chooseFolder`,
  `onOpenFolder`, `OPEN_FOLDER_EVENT` — because that is the part with no automated coverage
  anywhere, and it should be as small as it can be. Their browser contract (`null` from the
  picker, a no-op subscription) is itself tested, so the browser build cannot start throwing
  from a menu subscription at mount.
* **The task page offers *Add media from this computer*** in the desktop build only, and the
  shell's File ▸ Open Folder… menu event does the same thing through the same function.
* **The result is reported honestly.** `summariseImport` is a pure function with its own
  tests, and the case it exists for is the partial one: the server attaches what it can and
  lists what it could not, so a folder with one corrupt file must never be reported as a
  clean success. It also distinguishes "no media found" from "nothing could be read", which
  are different problems with different fixes.
* **`scripts/verify_local_import.py`** drives all of it in Chromium against the packaged
  server — eleven checks: the browser build is not offered the picker, the desktop build is,
  mounting with no shell raises nothing, and a missing shell shows an error rather than
  white-screening.

  Then it **clicks the whole thing through**. `invoke` bottoms out at
  `window.__TAURI_INTERNALS__.invoke`; standing in for *that*, and only that, leaves
  everything above it real — the click, the dynamic import, the HTTP call, the cache
  invalidation, and the sentence the user reads. On a folder of four photographs plus one
  corrupt image the page says *"Imported 4 files; skipped 1 file. This task now has 4
  frames."* and names `truncated.jpg` with the server's own reason. This is not a claim that
  IPC works; it is how much can be checked without it.

  The browser-build check was confirmed to fail when the `isDesktop()` guard is removed.

### Iteration 4

**Replaced the screenshots' synthetic frames with real photographs, and fixed what that
exposed.** The complaint was that the imagery did not look real, and it was right: the old
frames were vector shapes drawn in PIL.

* **Four real photographs are now committed** under `docs/images/samples/` — an espresso cup
  (CC0), a cat (CC0), an astronaut portrait (NASA, public domain) and a rocket on the pad
  (SpaceX, public domain). `scripts/extract_sample_images.py` is how they were produced, and
  `docs/images/samples/CREDITS.md` carries licence and attribution per file. scikit-image was
  a one-time extraction tool, **not** a new dependency; the JPEGs are the artefact.
* **The label schema now matches the imagery** (`cup`, `saucer`, `spoon`, `cat`, `person`,
  `rocket`) and covers the whole set rather than only the frame being photographed.
* **Boxes are measured in image pixels, not viewport fractions.** `canvas_point()` in the
  screenshot script mirrors `fitToImage` from `web/src/canvas/viewport.ts`, so a box measured
  once off the photograph lands on the object at any window size. The old fractions were
  tuned to one layout and would have slid off it silently.
* **The project page is photographed last**, after the annotations are drawn, so its
  statistics (`Shapes 3`, `Unannotated frames 3`, class distribution) describe work that
  actually happened. Captured before, it showed an empty project next to a full editor.
* **The trim height is measured, not hard-coded** — a magic `770` had already stopped
  matching the page and cut a card in half once the statistics grew a row.

Two defects came out of looking at the result:

* **The editor's label list clipped through the middle of a row** at six labels — a fixed
  `max-h-52` (13rem) cap. Now proportional (`max-h-[30vh]`), so a normal window shows the
  whole schema and a short one still scrolls.
* **Two licensing claims were false.** Two documents still asserted that no third-party
  source was present in this repository while the notices file listed `media/video.py` as
  adapted, three sections earlier. Iteration 3 corrected that sentence in the README and
  missed its two copies. Both now point at the adaptation table as the authoritative list.

### Iteration 3 (for context)

**Drove the application in a real browser for the first time, and fixed the two defects
that found.** Also rewrote the README as a landing page.

Both bugs hid behind a 200, which is why 300 tests missed them:

* **The page never loaded.** `Content-Security-Policy: default-src 'none'` is exactly right
  for a JSON API and was written when that is all this process was. Once the same process
  began serving the web bundle, it blocked every script and stylesheet. The desktop window
  had been opening blank. The API keeps the strict policy; only responses that *are* the
  application get one that lets it run, and an API-only deployment is untouched.
* **No image ever rendered.** The editor set `<img>.src` to the frame endpoint with
  `crossOrigin = 'use-credentials'`, which sends cookies — but the API authenticates with
  bearer tokens, so every frame was a 401 and the canvas drew a broken image. Frames are now
  fetched through the API client and handed over as object URLs, revoked when replaced.

`scripts/screenshot.py` is the harness that found both, kept deliberately. It seeds a
project from synthetic frames, drives the real packaged app in Chromium, draws with real
pointer events, and photographs the result.

**README rewritten as a landing page**: hero screenshot of the working editor, the problem
in the reader's words, three columns on why it exists, then the fastest path to running it.
Badges limited to verifiable facts — CI, licence, language versions — with no download
counts, star counts or coverage number there is no gate for.

**Two claims in it had gone false**, which matters more than the layout: it still said the
desktop application was Planned with no working build, and that no adapted source code was
present. Both corrected; the second is a licensing claim and was the more urgent.

## Verification performed

Iteration 101:

* `./scripts/check.sh`, sixteen steps green (the pin check is new): 940 server tests, 809
  web, 16 SDK, at version 1.0.0.
* `scripts/check_constraints.py` fails when a pin is removed (`fastapi` deleted: "pins no
  version for: fastapi"); `scripts/release_check.py` passes at v1.0.0 and names all eleven
  places at v0.9.0.
* The constraints resolve, in a dry run, for the Docker image's extras and for the desktop
  set with the SDK.
* `actionlint` on `release.yml`, `desktop.yml`, `ci.yml` and `browser.yml`: clean.

Iteration 100:

* `suggestions.test.ts`, 23 tests (3 new): least sure first wherever it is in the job, then
  ascending and round again; the confidence as a person reads it.
* `scripts/verify_suggestion_review.py`, now 7 checks with five frames of differing
  confidence, all passing; the new one fails when the panel ignores the order (it went to
  the 60% one on the next frame instead of the 30% one after it). The seeding run needed
  `confidence_threshold: 0.1` — the default 0.5 drops a 30% guess before anyone sees it.
* On a fresh install (FastAPI 0.162, Starlette 1.10, Pydantic 2.14): the server failed at
  import before the fix; after it, `./scripts/check.sh` all fifteen steps green — 940
  server tests, 809 web, 16 SDK — with the generated API types unchanged.

Iteration 99:

* `suggestions.test.ts`, 20 tests (6 new): only the selected suggestions still waiting, never
  tags; the next one on or after the frame on screen, moving on from the one selected,
  wrapping round, nothing when nothing waits.
* `./scripts/check.sh` all fifteen steps green: 940 server tests, 806 web, 16 SDK.
* `scripts/verify_suggestion_review.py` in Chromium against the real server, with
  suggestions written by a real model run through the inference route: 6 checks, all
  passing — Next selects the first; Accept keeps only it, still `source="model"`; Next moves
  frame; Reject deletes only it; an unsaved drag is kept through Accept; no page errors.
  Sabotaged (the flush removed): the drag check failed, the edit lost.

Iteration 98:

* `interactorTool.test.ts`, 11 tests: clicks on and off the object become prompts in image
  pixels; the answer is drawn and Enter keeps it as a model-drawn polygon; a late answer to
  older clicks does not replace a newer one; Enter while waiting refuses; Backspace re-asks,
  and the last one clears; a failing model is reported with the clicks kept; another frame
  starts again; no model says where to add one; Escape drops an answer in flight.
  `interactorModels.test.ts`, 4: which models qualify, and the outline chosen from an answer.
* `./scripts/check.sh` all fifteen steps green: 940 server tests, 802 web, 16 SDK.
* `scripts/verify_interactor.py` in Chromium against the real server and a click-answering
  model server: 6 checks, all passing. Sabotaged in one build (every click sent as on the
  object; the kept shape marked manual): the two checks that cover those failed, recorded
  as failures rather than a crash after making the harness's waits non-fatal.

Iteration 97:

* `scripts/verify_webhooks.py` in Chromium against the real server: 9 checks, every one
  passing — the secret shown once; *Send a test* reaching the receiver signed with it; a
  task created through the API arriving as `task.created`, signed; a refusing receiver (401)
  reported as refusing and sent exactly one attempt; the deliveries listed newest first; a
  paused webhook sent nothing; an annotator not offered the panel; deletion. Sabotaged (see
  above): 3 failures, exactly the checks the sabotage breaks. The build was checked before
  the sabotaged run.
* `webhooks.test.ts`, 10 tests: the twelve events offered once each, who may manage them,
  receiver addresses, what each kind of delivery outcome says; the contract check covers
  the three new types.

Iteration 96:

* `tests/api/test_webhooks.py`, 13 tests. Written first, and failing for the right reasons:
  a subscriber received `[]` where `['task.created']` was due, and an outsider's webhook
  naming another workspace's project was created (201). Now: every one of the twelve
  events reaches a subscriber with a valid signature and its resource; only subscribed
  events, only the project's own for a project webhook, nothing for a paused one, no job
  queued when nobody listens, a failing receiver not failing the change; another
  workspace's project refused, a row stored before the check inert (sabotaged — the
  workspace condition removed — and it failed), deliveries and ping hidden from outsiders
  and annotators; a ping answered with the receiver's reply; deliveries newest first.
* mypy clean; the generated API types regenerated. `./scripts/check.sh` all fifteen steps
  green: 940 server tests, 777 web, 16 SDK.

Iteration 95:

* `verify_desktop_shell.py`, all 18 checks passing locally; sabotaged (`choose_folder` and
  `choose_files` returning nothing whatever was chosen) and exactly the two new ones failed.
  A first attempt at that sabotage did not compile and so tested the unchanged binary —
  caught because it passed, and redone in a form that compiled. Check a sabotage's build
  before believing its run.
* Web lint, types and build; the sidecar rebuilt with the new page.

Iteration 94:

* `verify_desktop_shell.py`, all 16 checks passing locally (Ubuntu 24.04, xdotool 3.20160805,
  WebKitWebDriver 2.52.6), the two new ones included. Sabotaged — the shell's team-server
  menu event renamed and *Use This Computer*'s forgetting removed — and exactly those two
  failed.
* On GitHub at `2ed6a57`: the WebDriver job, with `xdotool` installed, passed — the
  menu checks included.

Iteration 93:

* `helm lint` and `helm template` (Helm 3.16.2, built from source here): the hook renders
  with the S3 settings inline; with `existingSecret`, the credentials come from that Secret;
  with `createBucket=false`, it is not rendered.
* The hook's command with exactly the hook's environment — no database, no secret key —
  against Versity Gateway: "Created bucket curvevision.", exit 0; again, "already exists",
  exit 0; with credentials the store refuses, the 403 named and exit 1.
* On GitHub at `2ed6a57`: *Helm chart installs and serves, in kind* passed with S3
  starting empty — the bucket the upload used was the hook's.

Iteration 92:

* `cargo test` in the shell: 18 tests, including `resolve` each way it can go (built, absent,
  blank, a release build ignoring the environment, a debug build preferring it) and
  `a_python_made_signature_verifies`; `cargo clippy --all-targets -D warnings` and `cargo
  fmt --check` clean.
* `verify_desktop_shell.py` check 9, in its own launch against a local feed announcing
  9.9.9: found, offered, a tampered download refused, another key's signature refused —
  passing every time it was reached; each refusal's message is the one minisign gives for
  that fault, so neither is a download or parse error passing for a refusal. The whole harness, four local runs: two passed all 14 checks, two hit the
  check-3 window-swap flake described under *Known issues*, which predates this iteration.
* `UpdateNotice.test.tsx`: no notice when unconfigured or current, the version and notes
  when one is offered.
* `scripts/updater_manifest.py` on a fake release (the three platforms' names as Tauri
  writes them): the feed names each with its signature; a folder of unsigned files is
  refused.
* `./scripts/check.sh`: all fifteen steps green; 927 server tests (16 skip), 16 SDK, 777 web.

Iteration 91:

* `tests/api/test_saml.py`, 23 tests, against assertions signed with xmlsec by a test
  provider's key: a first sign-in makes an account, the next finds it by NameID though the
  email changed, an existing account is linked by email, the sign-in page offers it, the
  metadata names the ACS; refused — unsigned, signed by another key, changed after signing,
  a second unsigned assertion beside the signed one, the wrong audience, recipient, issuer
  or destination, expired, unsolicited, answering a request older than ten minutes, a login
  code without the tab's verifier, a code not made here, garbage; the policy settings; off
  in the desktop shape. Three sabotages (validation ignored, any verifier accepted,
  unsolicited accepted) caught by 9, 1 and 1 failures.
* `tests/api/test_sso.py`, 17 tests, unchanged in substance after the account-linking move
  (one expectation gained the two new sign-in options).
* Web: `sso.test.ts` adds the SAML callback and the verifier's hash, recomputed in the test;
  the generated API types regenerated and the contract check passing.
* `scripts/verify_saml.py` in Chromium: 5 checks, every one passing. Sabotaged (the tab
  keeps the wrong verifier) and the sign-in check failed — after a first attempt that
  proved nothing: a sabotage that broke the build left the previous build in place, and
  the harness passed against it.
* `scripts/record_demo.py`: the video recorded; the COCO export it shows holds the six
  annotations drawn in it.
* `./scripts/check.sh`: all fifteen steps green; 927 server tests (16 skip: PostgreSQL, S3 and the
  Datumaro round trips), 16 SDK, 775 web.

Iteration 90:

* `tests/unit/test_formats_datumaro_bridge.py`, 10 tests. Without Datumaro (the core suite):
  the measured table names real shape types, nothing registers without Datumaro, a bridged
  format declares what was measured, archive paths outside the archive are refused. With
  Datumaro 1.13.11 (`datumaro.yml`): every measured format is offered; Datumaro's own format
  keeps every shape it can hold, with occlusion, z-order, attributes and a mask pixel for
  pixel; ImageNet folders as image labels; DOTA keeping a rotated box turned the right way;
  items not in the task reported once; an unreadable dataset a warning. Two sabotages (the
  rotation's sign, an ellipse built from the wrong corners) each caught.
* `scripts/datumaro_bridge_probe.py --check`: the table matches a fresh measurement, 14
  formats bridged.
* `./scripts/check.sh`: all fifteen steps green; 904 server tests (16 skip: PostgreSQL, S3, and the
  Datumaro round trips, which run in `datumaro.yml`), 16 SDK, 771 web.

Iteration 89:

* `tests/unit/test_formats_tfrecord.py`, 19 tests: CRC-32C against its published check value
  and a bitwise reference at every alignment; the framing, and a damaged or cut record
  refused; the encoding byte for byte against protobuf's own serialisation, every kind round
  trip (negative and empty included), unpacked repeated values read, a cut message refused;
  the label map in either quoting, `display_name`; the export's files, image, boxes, flags,
  masks all-or-none; the import of an export, classes from the label map, sharded file names,
  and everything unreadable reported while the rest imports.
* `tests/api/test_import_fidelity.py`: TFRecord through the real import route — which found
  the float32 noise now rounded away.
* `scripts/verify_tfrecord.py` with TensorFlow 2.21.0 and Datumaro 1.13.11: 14 checks, every
  one passing; four sabotages each caught (a broken checksum stops TensorFlow outright).
  `verify_open_images.py` and the Open Images tests rerun after the shared rasteriser.
* `./scripts/check.sh`: all fifteen steps green; 894 server tests (10 skip without PostgreSQL or
  S3), 16 SDK, 771 web.

Iteration 88:

* `tests/unit/test_formats_open_images.py`, 15 tests: the files and the class list without a
  header, a box normalised to six places with its flags (``-1`` for one never recorded), a
  model's confidence kept, tags as human and machine image labels, a polygon as the mask it
  covers and the box around it, a mask round-tripping pixel for pixel and arriving once with
  its box's flags, safe mask names from names that are not file names; and on import the
  dataset's own files (MIDs, a header, masks at half resolution naming their box), a label
  verified absent, machine labels, images not in the task as one warning, and what cannot be
  read reported while the rest imports.
* `tests/api/test_import_fidelity.py`: an Open Images archive through the real import route,
  at the size the task knows each image to be.
* `scripts/verify_open_images.py` with Datumaro 1.13.11: 16 checks, every one passing; four
  sabotages each caught, and three more against the unit tests (absent labels read as tags,
  MIDs left as names, masks not scaled), each caught.
* `./scripts/check.sh`: all fifteen steps green; 874 server tests (10 skip without PostgreSQL or
  S3), 16 SDK, 771 web.

Iteration 87:

* `tests/unit/test_formats_cityscapes.py`, 20 tests: the layout and where the image goes,
  Cityscapes' ids, colours and training ids, which shape wins a pixel, instances numbered per
  class from 0, a crowd with no number, a licence plate listed and never drawn, boxes and
  ellipses as their polygons, a mask pixel for pixel, a project's own labels after a
  background; and on import an export's polygons in their order, the dataset's own names,
  instance and label-id images as masks of exactly their pixels, `label_colors.txt` names,
  and everything unreadable reported while the rest imports.
* `tests/api/test_import_fidelity.py`: a Cityscapes archive through the real import route,
  one frame from its polygons file and one from its instance image alone.
* `scripts/verify_cityscapes.py` with cityscapesScripts 2.3.0 and Datumaro 1.13.11: 14
  checks, every one passing, the module raising no deprecation warning. Sabotaged three
  ways — instances numbered from 1, the drawing order reversed, a crowd given an instance
  number — and each caught; the reversed order only on the frame with a mask, which is why a
  unit test pins it too (and fails under the same sabotage).
* `./scripts/check.sh`: all fifteen steps green; 858 server tests (10 skip without PostgreSQL or
  S3), 16 SDK, 771 web.

Iteration 86:

* `tests/unit/test_formats_labelme.py`, 18 tests: each geometry in labelme's terms both
  ways, a rotated box as its real corners and back, an ellipse that is not a circle as the
  polygon tracing it, several points as one group, flags, description and tags, masks pixel
  for pixel, and what cannot be read reported while the rest imports.
* `scripts/verify_labelme.py` with labelme 6.3.1, 14 checks — every one passing. Sabotaged
  (the circle written at twice its radius; the mask PNG reversed): each caught, the second
  only after the test mask was made asymmetric — the first one was symmetric under a 180°
  turn, so a reversed mask passed for it.
* `tests/api/test_import_fidelity.py`: a labelme archive through the real import route, and
  a native archive into a project with none of its labels. Both failed before the route
  fix and pass after it.
* `./scripts/check.sh`: all fifteen steps green; 837 server tests.
* PR #37 on GitHub, `de4bab3`: the LabelMe and Ultralytics workflows green. The WebDriver
  job on 24.04 failed for the first time — not on anything this iteration touched: check 3
  asks each window for its address while the shell is closing the local one, and
  WebKitWebDriver dropped the connection for the dying window. `_shows` took an HTTP error
  as "not this window" but let a dropped connection end the run; it now takes both.

Iteration 85:

* PR #37 on GitHub, `50bba3d`: CI green — including the compose stack brought up and used
  end to end (the first time), the `helm-install` kind job, and the server suite with
  PostgreSQL and S3; the installers built on macOS, Windows and Linux. The WebDriver
  harness, then still a step of the 22.04 installer job, failed there as described under
  iteration 85; its own 24.04 job's result is recorded in the next session's notes if not
  here.
* `tests/unit/test_settings_from_environment.py`, `tests/unit/test_s3_presigning.py`,
  `tests/api/test_dramatiq_broker.py` (fresh interpreters, as the worker and the API
  start; the enqueue test against real Redis) and the fresh-process backup test in
  `tests/api/test_backup.py`: each failed before its fix, as the deployment had.
* `scripts/helm_smoke.py` against a server with a real Dramatiq worker on Redis here: the
  queued job finished, nothing in the worker's log.
* `tests/api/test_team_server_check.py`, 26 tests: addresses as a person types them become
  origins, and what is not a web address (or carries a password) is refused before anything
  is fetched; a team server is recognised with its version, a redirect to https is followed
  and remembered, another desktop installation, a server whose database is down, something
  that is not CurveVision, nothing answering and an untrusted certificate each get their
  own sentence; the route is 404 on a shared server and needs the installation's
  credential.
* Rust (`cargo test`, 13): the address rules, the choice surviving a restart and a damaged
  file meaning this computer, the credential script guarded by origin, the capability
  granting every command to the local window and only to it, and the server stopped by
  end-of-file rather than killed. `cargo clippy -D warnings` and `cargo fmt --check` clean.
* `scripts/verify_team_server.py`, 11 checks, against the packaged server and a team server.
  Sabotaged (the desktop installation accepted; the typed address handed to the shell):
  3 checks failed, then green again after restoring and rebuilding.
* `scripts/verify_desktop_shell.py`, 10 checks, the **built shell** over WebDriver under
  Xvfb. First run: `invoke('connection')` refused, "not allowed" — the bug this iteration
  fixed. After the fix, all nine pass. Sabotaged (the capability granted to the team window
  too; a payload injected into it): the two isolation checks failed, and the output showed
  the team server's page reading this computer's token through the shell.
* Check 8, added after: IndexedDB written in the first launch and read back in the third,
  on this computer's origin. Sabotaged (the webview's data folder removed between
  launches): that check failed, and only that one.

Iteration 84:

* The installers workflow on GitHub, on `dad342d`: `.deb`/`.rpm`/`.AppImage`, `.dmg` and
  the NSIS `.exe` all built; the `.deb` installed, its server started, the health check in
  local mode and the editor's HTML read from it. The two runs before were red on all three
  platforms (`aiosqlite` missing) and then on Windows (the orphaned server) — both fixed.
* `tests/unit/test_packaging.py` pins the default database's driver to the required
  dependencies.
* Versity Gateway v1.8.0 built from source here (`go install`): `tests/api/test_s3_storage.py`
  (storage-init creating the bucket and saying so again; put, get, stream, a presigned URL
  fetched as is, append, delete) passes against it, and `scripts/helm_smoke.py`'s whole
  flow passes against a server on S3 through it, with the gateway's metadata in a sidecar
  directory.

Iteration 83:

* `scripts/helm_smoke.py` against a real server here. On GitHub, on `50bba3d`: the
  `helm-install` job green — every pod ready, the release used through its web service
  (sign-up, an image uploaded and read back, an annotation exported as COCO, a background
  job run by a worker), a backup from inside the cluster, `helm upgrade`. It took five
  runs and found five bugs to get there; see iteration 85's *Deployments that had never
  started*.

Iteration 82:

* `sdk/typescript/test/client.test.ts` (the client against a recording `fetch`: bearer
  token, path built from the schema, a token function asked per request, a problem
  document thrown as `CurveVisionError`) and `test/live.test.ts` **against a real server**
  started by `scripts/with_server.py` (a project created with a label and read back; a 404
  with the server's reason): 5 passing. `npm pack --dry-run`: 5 files, 19 kB.
* `scripts/api_types.py` writes both copies from one OpenAPI document and `--check`s both;
  the client's is generated with `--default-non-nullable false`, because otherwise a
  request had to send every field the server defaults (found by the live test's
  `labels: [{ name: 'car' }]` failing to typecheck).
* `check_notices.py` now reads the client's `package.json`; it caught `openapi-fetch`.
* `./scripts/check.sh` runs the client's typecheck and its tests against a real server;
  green. CI's SDK job does the same.
* Iteration 81 on GitHub: CI and all 33 browser harnesses green, `verify_sso.py` included.

Iteration 81:

* `tests/api/test_sso.py`, 17 tests against a provider in the same process that checks
  PKCE and the client secret and signs RS256 ID tokens: a first sign-in creates the
  account and a second finds it; a verified email signs into the existing account and an
  unverified one never does; a new account joins the default workspace; `return_to` stays
  on this site; refused — a wrong nonce, audience, issuer, an expired token, a token signed
  with a key the provider does not publish, a forged `state`, a code spent twice, a domain
  not allowed, a new person when accounts are not created; `/auth/options` tells the page
  what to offer, and `oidc_only` turns passwords off.
* `scripts/verify_sso.py`, in Chromium against the real server and a provider the script
  runs: the button is offered, the round trip lands signed in on the projects page as the
  account the provider's email made, a callback this tab did not start is refused in the
  browser, and a cancelled sign-in says so. Added to `browser.yml`.
* `sso.test.ts`: the callback check, six cases. Full server suite green; the migration
  checked against the models by the suite.
* The Helm chart gains the SSO settings; lint and kubeconform still clean.
* Iteration 80 on GitHub: every job green, including the new `helm` job and the web
  image's `nginx -T` check.
* Full `./scripts/check.sh` green.

Iteration 80:

* `helm lint`, and `helm template` piped through `kubeconform -strict` against the
  Kubernetes 1.30 schemas: 9 resources valid with an ingress and the chart's own Secret, 7
  with `existingSecret`. Without its required values the chart refuses with the value to
  set. Helm built from source here (`get.helm.sh` is blocked from this container); CI uses
  `azure/setup-helm` and the same commands, in a new `helm` job.
* The web image's nginx config became a template (`deploy/nginx.conf.template`); CI's
  Docker job now loads the built image and checks `nginx -T` proxies to `api:8000` by
  default and to a release's own API service when told. Not run here: no Docker daemon.
* **Not verified: an install into a running cluster.** Said so in `OPERATIONS.md` and the
  roadmap.
* Iteration 79 on GitHub: CI green, including the new SQLite→PostgreSQL restore step.
* Full `./scripts/check.sh` green.

Iteration 79:

* `tests/api/test_backup.py`: a migrated desktop installation seeded through the API (a
  skeleton label with its joints, images, a model's pending suggestion, a track, a tagged
  frame, a released version) is backed up, restored into a fresh installation, provisioned,
  and read back through the API — projects, labels, annotations, both frames' bytes, and an
  export of the release — **equal to before**. Into SQLite and into **PostgreSQL 16**
  (installed and started in this container; `ci.yml`'s PostgreSQL job runs it too). Refused:
  an installation with rows in it, one at another schema revision, an archive with a
  damaged object, a tar that is not a backup. And the commands themselves, `backup
  --desktop` and `restore --desktop`, round-trip a desktop data directory and refuse a
  second restore.
* Iteration 78 on GitHub: CI green.
* `docker compose config` valid with the new `/backups` volume.
* Full `./scripts/check.sh` green.

Iteration 78:

* `tests/api/test_tracing.py`, against OpenTelemetry's in-memory exporter: a request is
  a trace named by its route template, with its SQL statements as spans in the same trace;
  `/metrics` and the health check make none; a background job is a span in the trace of
  the request that queued it; a JSON log line written in a span carries that span's
  `trace_id` and `span_id`; off, nothing is configured. Full server suite green with it.
* **Found writing them:** the SQLAlchemy instrumentation declares `sqlalchemy < 2.1`, and
  against the 2.1.1 installed here it instrumented *nothing*, saying so in one log line.
  `skip_dep_check=True`, and the SQL-span test is what would catch a release where its
  hooks stopped working.
* `scripts/check_notices.py` caught the five new packages missing from
  `THIRD_PARTY_NOTICES.md` (and the dev extra naming its own package); both fixed.
* Iteration 77 on GitHub: every CI job green, and the `clamav` job's clamd — the official
  image, real signatures — logged `Eicar-Test-Signature FOUND` for the test's stream.
* Full `./scripts/check.sh` green.

Iteration 77:

* `tests/api/test_content_scanning.py`, 13 tests. **Against a real clamd** (ClamAV 1.4,
  installed here with `apt`; `freshclam` cannot reach `database.clamav.net` from this
  container, so clamd ran one custom hash signature for the EICAR test file — a real
  clamd, a real `INSTREAM`, one signature): a clean PNG is clean, EICAR is found and
  named, a file of several chunks is scanned. Against an in-process stand-in that records
  the framing: the whole file arrives in length-prefixed chunks after `zINSTREAM\0`, a
  `FOUND` reply names the signature, an `ERROR` reply is not clean. Through the API with
  the scanner replaced: infected is a 422 naming the signature and stores nothing,
  unscannable is a 503 and stores nothing, clean is stored; `fail_open` accepts the
  unscannable. A clamd that is not there is an error, never a pass.
* `ci.yml` gains a `clamav` job against the official `clamav/clamav:stable` image with its
  real signatures — the first run on GitHub is the check that the official EICAR signature
  is matched too.
* Iteration 76 on GitHub: CI green, its new *Rate limit shared through Redis* step
  included.
* `docker compose config` valid with and without `--profile scanning`.
* Full `./scripts/check.sh` green.

Iteration 76:

* `tests/api/test_rate_limit.py`, the limiter's first tests: in memory, the request past
  the limit is a 429 problem with `Retry-After`, each token has its own limit, and two app
  instances each allow the whole limit (the defect, pinned); **through a real Redis**
  (`redis-server` 7 in this container; a `redis` service in `ci.yml`, as PostgreSQL has),
  two app instances enforce one limit between them and each token keeps its own; and with
  Redis unreachable, requests are let through (fail open).
* The CSRF marker checked against the code before rewriting it: the server sets and reads
  no cookie (`grep` for `set_cookie`, `request.cookies`: none), and the web client sends a
  bearer header.
* Full `./scripts/check.sh` green.

Iteration 75:

* `test_label_schema.py::TestEditingAttributes::test_a_default_the_server_fills_in_is_stored_as_its_type`:
  a checkbox, number, select and text default filled in by the server come back as
  `False`, `3.0`, `"led"`, `"none"`; it failed first with `'false'`. Full server suite:
  725 passed, 1 skipped (the PostgreSQL variant without its URL).

Iteration 74:

* `verify_save_refusals.py` claims 9 and 10: Submit pressed while its save fails (a 500
  injected with `page.route`), and pressed while a save the server refuses is held on the
  wire. **Against the iteration-73 editor both submitted the job** (`new → submitted`,
  `in_progress → submitted`; claim 10 puts the job back first so it is checked on its own);
  both pass now, the job's state read from the API.
* `review.test.ts`: `submitBlocker`, the rule Submit applies, three tests.
* Rebuilt sidecar: `verify_save_refusals`, `verify_job_review`, `verify_attribute_values`,
  `verify_crash_recovery` pass. Full `./scripts/check.sh` green.

Iteration 73:

* **Reproduced in a browser first.** `verify_attribute_values.py` claim 2b holds the new
  box's first save open (`page.route`), types into its panel, then lets the save through:
  against the editor before this iteration (fix stashed, web and sidecar rebuilt) the box
  saved as `{}`. Claim 2c holds a save of an existing box open, types again, fails the held
  request with a 500, and lets the retry through: against the editor with only the first
  fix it fails, the retry sending the older value. Both pass with the fixes.
* **An intermittent harness failure was the app's.** `verify_attribute_editor.py`'s last
  step failed once in four local runs, saying (thanks to iteration 70's diagnostics) that
  the box was never selected; its screenshot showed the frame unfitted, at 100% in the
  corner. `engine.test.ts` pins the cause — a fit asked of a canvas with no size yet — and
  fails without the fix (`fitWhenSized`); with it, eight runs out of eight pass.
* `drafts.test.ts`: four tests of `savedForm`, the one rule both fixes share — an edit to
  a drawn object goes under the server id once its first save has answered, and is the
  creation itself until then — including the crash copy, which keeps it either way.
* Against the rebuilt sidecar, every harness that saves from the editor:
  `verify_attribute_values`, `verify_crash_recovery`, `verify_save_refusals`,
  `verify_attribute_editor`, `verify_tool_sync`, `verify_mask_brush`,
  `verify_track_canvas_edit`, `verify_keyframe_editing`, `verify_cuboid`,
  `verify_scissors`, `verify_skeleton_tool`, `verify_tracked_skeleton`,
  `verify_auto_annotate`, `verify_shape_frame` all pass; then **all 32 harnesses in
  `browser.yml`, against the final build: 32 passing.**
* Iteration 72's commit on GitHub: `ci.yml`, `ultralytics.yml` and all 32 browser
  harnesses green (dispatched).
* Full `./scripts/check.sh`: green (725 server collected, 762 web).

Iteration 72:

* `tests/api/test_lossless_round_trip.py`, eight tests through the API — draw, export,
  import into a second project, read back: a manual shape, a pending suggestion
  (`model`, 0.7) and an accepted one (`model`, none) each come back as they were; a tag
  with its attributes and provenance; a rectangle track with keyframes on 0 and 3 and a
  departure on 5, and a polygon that gains a vertex between keyframes on 0 and 4, each
  with exactly those keyframes, through the native format and through CVAT XML (whose two
  decimals the reproduction tolerance absorbs); a `keyframe="0"` frame interpolation does
  not reproduce kept as a keyframe; an import from CVAT XML still claiming no provenance.
  **Seven fail against the code before this iteration**; the eighth is a guard, and held
  before too.
* `test_export_conformance.py` pins CVAT XML's `keyframe="0"` on a frame between keyframes.
* `test_import_fidelity.py`: three expectations changed, each because the old one encoded
  the loss — keyframes on every frame of a round trip (now the drawn ones), and the CVAT
  file's `keyframe="0"` frame that says `occluded="1"` (now kept, where CVAT drops it: see
  the test's docstring). Writing the job-split test's new path found a real defect, fixed:
  a departure right after a part's entering shape was stripped as a leading one.
* `merge._with_track_id` rebuilt a record field by field and would have reset `keyframe`;
  it is `dataclasses.replace` now.
* `ci.yml` and `ultralytics.yml` dispatched on iteration 71's commit: both green on GitHub.
* Rebuilt sidecar: `verify_annotation_import`, `verify_cuboid`, `verify_tracked_skeleton`
  and `verify_track_timeline` pass.
* Full `./scripts/check.sh`: green (725 server collected, 756 web).

Iteration 71:

* **CVAT read first**: `load_anno` in `cvat/apps/dataset_manager/formats/cvat.py` (only
  `keyframe="1"` shapes are kept; an `outside` keyframe is kept as the departure) and
  `_slice_track` in `annotation.py` (a track split across jobs gets the interpolated shape
  on each part's boundary; leading departures are dropped). The import now does both.
* `tests/api/test_import_fidelity.py`: five new tests through the import route —
  interpolated between two keyframes, checked through an export of the result (frame 2
  halfway, frame 5 held); a `keyframe="0"` frame not made a keyframe; an `outside`
  keyframe ending a run and a later keyframe starting one; a track split at a job boundary
  carrying on moving into the next job; a one-frame track closed at once a shape, one left
  open a track. **All five fail against the old code**, as does the rewritten CVAT-file
  test, whose expectation was the old rule's and is now CVAT's (held on frame 5, frame 1
  interpolated rather than a keyframe).
* A gapped track round-trips through the native format, CVAT XML and MOTChallenge, and
  comes back absent where it was absent. With the new reader and the old exporter, the
  CVAT XML case fails; `test_export_conformance.py` pins the export itself (an `outside`
  keyframe on the first frame of each gap and after the last run).
* MOTChallenge and the native format keep "a gap is the object leaving": both list a
  track on every frame it is on and on no other.
* `verify_annotation_import.py` (imports a CVAT XML track) and `verify_cuboid.py` (exports
  CVAT XML) against a rebuilt sidecar: both pass.
* Full `./scripts/check.sh`: green (716 server collected, 756 web).

Iteration 70:

* **The CI failures, read from the runner logs**: every `main` run of `browser.yml` since
  10-08 failed three or four of `verify_mask_brush`, `verify_attribute_values`,
  `verify_attribute_editor`, `verify_save_refusals` — each a 30-second timeout clicking a
  disabled Save, except `verify_attribute_values`, where a new box was saved with `{}`
  instead of the value typed into it. All passed locally, so the difference was timing.
* **Reproduced deterministically**: waiting 4.5 s (one autosave flush) after drawing a box
  made its attributes panel disappear, every time, and the value typed afterwards was never
  saved. `scene.test.ts` gains two tests (one failing first). The fix needed a second pass:
  a drawn box's `id` and the `clientId` it is saved under are different values.
* `verify_attribute_values` now waits past an autosave on purpose and checks the panel is
  still there; against the old editor (fix stashed, rebuilt) it fails, and passes with it.
* `save_now` in `scripts/screenshot.py` replaces five unconditional Save clicks.
* **All 32 harnesses in `browser.yml`, run locally against the packaged app: 32 passing.**
* **On GitHub's runners, first dispatch (run 38279585168, `cd3fc42`): 31 of 32.** The one
  left, `verify_attribute_editor`, said its last editor move was "refused" — but before
  `save_now` the same step had timed out on a Save that stayed *disabled*, so no save was
  sent at all: the drag had landed on the canvas before the job's box was on it (a fixed
  1.2 s wait after loading). Not reproducible locally, even with Chromium's CPU throttled
  6×. The step now waits for the box to be listed in the objects panel, and its failure
  names which way it failed — refused with the server's answer, never selected, or selected
  but not moved (checked by a copy that clicks off the box: "never selected").
* **On GitHub's runners, second dispatch (run 38282080179, `0b6b38e`): all 32 harnesses
  passing** — the first green `browser.yml` since 10-08. (Before it, the one harness alone:
  run 38281668412, green.)
* Full `./scripts/check.sh`: green (756 web).

Iteration 69:

* `tests/api/test_joint_repair_migration.py`, on a real migrated installation: data made
  through the API, three rows rewritten the old ways with SQL (joints by name and out of
  order; a skeleton on a label with no joints; a keyframe carrying another project's ids),
  then migrated down past the repair and up, and read back through the API. It failed
  before the migration existed (the by-name row came back raw). **Runs on SQLite and on
  PostgreSQL 16** (`CURVEVISION_TEST_POSTGRES_URL`; CI's PostgreSQL job now sets it). The
  PostgreSQL run failed first — the migration declared `created_at` as a naive `DateTime`,
  and asyncpg refuses an aware value for it — and passes with the app's `UTCDateTime`.
* The type contract: with `WithoutJoints` gone, mistyping `ApiSkeletonElement.label_id`
  gives five `contract.ts` errors; restored, none.
* `test_the_newest_migration_runs_in_both_directions` drove whatever was newest (`-1`),
  which stopped being the index migration it asserts about; it now names that revision.
* Full `./scripts/check.sh`: green.

Iteration 68:

* **Server**: `TestTrackedSkeleton` (4, two failing first: joints frozen, joints paired by
  position) and `test_a_tracked_skeleton_s_joints_move_between_keyframes` (API, through the
  per-frame endpoint and a COCO export; fails without the fix with the frame-0 joints).
* **Editor**: `trackedSkeleton.test.ts` (7 — interpolation with the server's vectors,
  drawing, saving with joints, adding a keyframe, a placed keyframe, a departure; all 7 fail
  with the four source files stashed) and two in `tools.test.ts` (moving a skeleton,
  dragging one joint past a skipped one; both failed first).
* **Browser**: `scripts/verify_tracked_skeleton.py`, 7 checks, all passing on the packaged
  app. Against the old editor (fix stashed, rebuilt) four fail: nothing drawn at the
  interpolated joints, no keyframe saved, the untracked move saving nothing. Its first run
  had one check wrong — the frame-0 nose is where this frame's label chip is drawn — and the
  check was moved to the frame-0 tail, not loosened.
* Full `./scripts/check.sh`: green.

Iteration 67:

* **Ultralytics 8.4.175 with PyTorch 2.14.1**, from PyPI into a scratch environment with the
  server package: `scripts/verify_ultralytics.py`, 15 checks, all passing. For detection
  (boxes only, and with a polygon), segmentation, OBB, pose and classification, Ultralytics'
  `check_det_dataset`/`check_cls_dataset` accept the archive, `YOLODataset` and
  `ClassificationDataset` load every image (`0 corrupt`) with labels equal to values
  computed from the source geometry, and one epoch of each trains through validation (from
  `yolo11n*.yaml`, no weights downloaded). Run from a working directory outside the export.
* **The script's first run failed**, before any fix: `images not found, missing path
  '/home/user/CurveVision/images/val'` — the `path: .` defect.
* **Sabotage, so the checks are known to fail**: with the iteration-66 mixed-rows bug
  restored and `path: .` put back, four checks fail by name — Ultralytics 8.4 refuses a
  file mixing box and segment rows outright ("labels mix segment and detection rows", every
  such image dropped as corrupt), and the OBB and pose yaml cannot be found. Restored.
* `tests/unit/test_export_conformance.py` gains 9: `flip_idx` derived and refused, the val
  split for `yolo`/`yolo_obb`/`yolo_pose`, no `path:` key in any `data.yaml`, and the
  classification README asking for `val/` only without one. The `flip_idx`, split and
  `path` tests failed before their fixes; the README test was checked by stashing the fix.
* `verify_workspace.py` was claimed (iteration 66) to run nightly and was not in
  `browser.yml`; it also assumed a `server/.venv` a runner does not have. Both fixed; it
  has not yet run on a runner.

Iteration 66:

* **Readers.** A rich dataset (tracks, a rotated box, a polygon, a mask, a skeleton with
  visible, occluded and absent joints, a polyline, attributes) exported through every format
  and read by Datumaro 1.13.11: VOC, KITTI, MOTChallenge, segmentation and COCO load with the
  right labels and boxes. CVAT XML was then read by **CVAT's own extractor** (CVAT's
  `develop` `formats/cvat.py`, against `cvat-ai/datumaro`, Django stubbed) in both modes:
  every box, the rotated box with its rotation, polygon, polyline and the skeleton with
  `head`/`hand`/`foot` as visible/hidden/absent come back. Datumaro's own CVAT reader cannot
  read skeletons (it parses their joints as track shapes) or masks inside tracks, which CVAT
  itself writes; those are Datumaro's limits, recorded under *Known issues*.
* `tests/unit/test_export_conformance.py` (17), each against the reader's rule; the YOLO
  ones restate Ultralytics' `img2label_paths`, the [0, 1] range, the class bound and the
  per-task row widths.
* **The escalation**, reproduced first: as an admin, `PATCH` of their own membership to
  `owner` answered 200 and adding a newcomer as `owner` 201. `TestWhoManagesWhom` (5).
* **Reclaiming media**: `tests/api/test_deletion.py` (3) fail with the new enqueue removed —
  checked by doing exactly that, then restoring.
* **Reproducible releases**: `TestAReleaseIsReproducible` (5) — an edit after release does
  not reach the release's export while it does reach the project's; images by hash; a draft
  exports live; an altered frozen copy is refused; deleting the project deletes the copies.
  `read_view` is pinned as the exact inverse of the native export.
* **Browser**: `scripts/verify_workspace.py`, 20 checks, all passing — against the real
  server (uvicorn, SQLite, the built bundle) as an admin, then the packaged desktop server.
  Its screenshots found two things the tests could not: "1 frames · 1 annotations", and the
  delete form squeezed beside the task's status badge. Both fixed.
* Full `./scripts/check.sh`: green (690 server, 16 SDK, 745 web). It caught one test
  written against the old behaviour — the local-media collector test called the collector by
  hand after a delete, which now runs it — updated to assert the same thing directly.

Iteration 65:

* `tests/unit/test_coco_reference.py` (9) and `tests/api/test_coco_export.py` (1), written
  first: on the old exporter six fail — the missing mask, the unrotated `bbox`, the stale
  absent joint and `num_keypoints`, and the end-to-end export. With the fix, pycocotools
  loads every export, rasterises every segmentation, the mask is pixel-identical after
  COCO's RLE (an L-shape, so a transposed decode cannot pass), a compressed RLE made by
  pycocotools' own encoder reads back identically, and `COCOeval` gives AP 1.0 on boxes,
  masks and keypoints.
* The YOLO Pose absent-joint test failed first (`0.950000` where `0.000000` belonged).
* What the tests themselves had wrong, for the next person: pycocotools cannot segm-evaluate
  a category holding a box written with `segmentation: []` (as CVAT and Datumaro write
  boxes), and keypoint evaluation needs per-joint sigmas for a non-COCO skeleton.
* `./scripts/check.sh`: **all thirteen pass** — 658 server, 15 SDK, 718 web.

Iteration 64:

* `annotationImport.test.ts` (7). `contract.ts` now holds `AnnotationImportResult` to
  `ImportResultOut`.
* `verify_annotation_import.py` (10 checks) against the packaged server, importing an
  archive written as CVAT writes one. Its first run failed one check and was right to: a
  CVAT XML track lands in a task whose files are named differently, because CVAT places
  tracks by frame number. The panel's copy said frames match by file name; it now says which
  formats match how, and the "nothing matched" step uses COCO. One sabotage build (replace
  sendable unticked, the client always sending `append`, tracks left out of the summary)
  failed exactly those three checks; the restored build matches the clean bundle hash.
* `./scripts/check.sh`: **all thirteen pass** — 647 server, 15 SDK, 718 web.

Iteration 63:

* `tests/unit/test_hosted_vision.py` (22): answer reading (fences, case, swapped corners,
  percentages, no JSON), image downscaling, Claude through the real SDK on an `httpx2` mock
  transport (image block, schema, `fallbacks` + beta header on Opus 5.5 and not on Haiku
  5.5, refusal, wrong key, unknown model), and the OpenAI-compatible provider (data URL, no
  `response_format`/`temperature`, answer in parts, model-list filtering, wrong key and
  base URL). The first run caught a real bug: rounding the downscaled size landed 102
  pixels over the 1.15-megapixel cap; it floors now.
* `test_model_registration.py::TestHostedModels`: discover, register and run a hosted model
  through the API; the box lands in the frame's pixels and the prompt names the project's
  labels.
* `verify_hosted_model.py` (15 checks) against the packaged server and a real localhost
  OpenAI-shaped service, through *Other OpenAI-compatible service*. Made to fail first: one
  sabotage build (unscaled boxes, no non-chat filter, no privacy note, no class names in the
  prompt) failed exactly those four checks. `verify_model_registration.py` updated for the
  new tab and passing.
* The packaged desktop server builds with the SDK in it and passes its smoke test.
* `./scripts/check.sh`: **all thirteen pass** — 647 server, 15 SDK, 711 web; notices cover
  `anthropic`, `httpx2`, `jiter`, `docstring-parser`.
* **Not done: any call to a real service.** No key was available.

Iteration 62:

* `tests/api/test_import_fidelity.py` (8) written first; all seven that existed then failed
  on the old route — no track came back from any format, and the CVAT file's track frames
  came back as loose boxes. The eighth (a track crossing a job boundary) was added with the
  fix. Two rules were then sabotaged one at a time: no `outside` keyframes fails five tests,
  no attributes kept fails four.
* The first fix failed both CVAT XML round trips: its exporter writes a standalone shape as
  a one-frame track when the dataset has tracks (CVAT's own convention), so it came back as
  a track. One-frame tracks are now shapes.
* `pytest tests/api tests/unit/test_formats*.py` and the SDK suite pass;
  `./scripts/check.sh`: **all thirteen pass** — 624 server, 15 SDK, 699 web; `api types`
  regenerated for `ImportResultOut`.
* No browser harness: nothing in the application reaches import yet (the next best action).

Iteration 61:

* `tests/api/test_model_registration.py` (10) written against the route before it existed:
  all ten fail on the old server and pass on the new. `registration.test.ts` (13) for the
  form's rules.
* `verify_model_registration.py`, against the packaged server and a real localhost model
  server that wants a key: **24 checks pass**. Each was made to fail first, in three
  sabotage builds (each confirmed to compile, by bundle hash): no link in the empty panel;
  discovery's model id dropped; the key not part of "connected"; the key left out of the
  registration; `config` (with the key) added to `ModelRegistrationOut` together with the
  card rendering the model; and the editor listing every workspace's models. The first
  build's config sabotage passed — the key sabotage had already removed the key it would
  have leaked — so it was rebuilt alone, and then failed both key checks. Restored builds
  match the clean bundle hash.
* The workspace check found a harness bug, not a product one: with two workspaces the
  Models page opens on the first, and the removal step removed the other one's model. The
  step now picks the workspace.
* `verify_auto_annotate.py` still passes (33), after the panel's change.
* `./scripts/check.sh`: **all thirteen pass** — 616 server, 15 SDK, 699 web; `api types`
  regenerated for the two new schemas, and the contract covers both.
* Not done: the page was not driven as an annotator (the desktop shape has one person); the
  rank is pinned by the API test and `canRegisterModels`.

Iteration 60:

* Reproduced first, as tests that failed before the change:
  `TestImportingSkeletons` (COCO stored `{"name": "nose", ...}` with no `label_id`; the
  native format stored the source project's joint ids; a label the import created had no
  children), the inference test (`KeyError: 'label_id'` — the model's joints stored as sent),
  `test_a_skeleton_label_comes_back_with_its_joints` (500 on `POST` without the
  `_label_out` fix), and five of the six in `tests/unit/test_http_provider.py` (the sixth,
  joints in pixels kept as sent, is a guard that passes either way).
* `./scripts/check.sh`: **all thirteen pass** — 606 server, 15 SDK, 686 web. `api
  types` unchanged: no response schema changed.
* No browser harness: the editor was not changed, and what it reads was pinned at the API.
  Not done: importing a real third-party COCO keypoints file (the tests round-trip this
  project's own COCO export, which is what the reader is written against).

Iteration 59:

* `./scripts/check.sh`: **all thirteen pass** (the new step is `api types`) — 591 server,
  15 SDK, 686 web.
* Both directions bite. Renaming `z_order` in `ApiShape` makes `tsc -b` *and* `npm run
  typecheck` (what CI's web job runs) fail with `["missing", "zorder"]`; renaming a field
  of a server schema makes `scripts/api_types.py --check` exit 1. Both restored.
* Typing `elements` on the server made the contract hold with no exception, and the server
  suite passed — but the change was reverted on reading the import path, which stores
  joints the strict type would refuse on read (see *Next best action*). Not run: CI's new
  "API types match the server" step, which only runs on GitHub.

Iteration 58:

* `TestAResentCreate` (3 tests) written first: the resent shape failed with an
  `IntegrityError` on `uq_shape_client_id` before the change. All three pass after, and all
  three fail again with the client-id lookup disabled.
* `./scripts/check.sh`: **all twelve pass** — 591 server, 15 SDK, 686 web. No browser
  harness: nothing the editor sends changed, and it could not reach the defect.

Iteration 57:

* `./scripts/check.sh` after: **all twelve pass** — 588 server, 15 SDK, 686 web (no unit
  change: `draftToPayload` already carried `required`, and was already tested for it).
* `verify_attribute_editor.py` gained step 7b. Against the build before the change, exactly
  its two new checks fail (no control to tick). Against the new build (`index-D7GUoz04.js`)
  all checks pass, as do `verify_label_schema` and `verify_save_refusals`.

Iteration 56:

* `./scripts/check.sh` on arrival (branch restarted from `origin/main` after #26 merged):
  **all twelve pass** — 584 server, 15 SDK, 671 web. After: **all twelve pass** — 588
  server (4 new, `TestTheSamePortAcrossLaunches`), 15 SDK, 686 web (15 new: 14 in
  `drafts.test.ts`, 1 in `unsaved.test.ts`).
* Server sabotage: without `SO_REUSEADDR` in the probe, exactly "a port the last run just
  let go of is reused" fails (the TIME_WAIT case); with the remembered port ignored, the
  three tests that depend on it fail. Restored.
* `scripts/verify_crash_recovery.py`, 10 checks. Against the pre-change build (saved before
  any edit, `index-C6upVjdo.js`): 8 fail — nothing is offered, and the relaunched server
  comes back on another port; the two that pass are guards against offering too much, which
  a build that offers nothing trivially meets. Against the final build
  (`index-B55s3UYP.js`): all 10 pass. One combined sabotage build (`index-O2zLKjtu.js`:
  restore without the client-id check, and the server ignoring its remembered port): exactly
  the landed-unheard check (the offer read "2 changes") and the two desktop checks fail.
* The first run on the new code failed two checks, both found and fixed rather than
  explained away: the restored box was not drawn while saves failed (`restore` saves at
  once, and `unsavedOn` did not include the batch in flight); and the relaunch took a new
  port because `process.kill()` had killed only the packaged binary's bootloader, leaving
  its server child holding the port — a harness fault, fixed with `crash()`.
* On the build before the last two small changes (`index-Dq2XEwlK.js`: restore's error
  message and the notice's grammar), every check passes in `verify_crash_recovery`,
  `verify_save_refusals`, `verify_track_canvas_edit`, `verify_attribute_values`,
  `verify_attribute_editor`, `verify_shape_frame`, `verify_keyframe_editing`,
  `verify_label_schema`, `verify_mask_brush`, `verify_skeleton_tool`, `verify_cuboid`,
  `verify_tool_sync`, `verify_job_review`, `verify_local_import` and
  `verify_resumable_upload`; on the final build, `verify_crash_recovery` and
  `verify_save_refusals` again. No `curvevision-local` left running after any of them.

Iteration 55:

* `./scripts/check.sh` on arrival (branch restarted from `origin/main` after #25 merged):
  **all twelve pass** — 582 server, 15 SDK, 653 web.
* The defect reproduced first, in a browser against the packaged pre-change build: a `car`
  box with a required `plate` → `422 Attribute 'plate' is required`; a `sign` drawn after
  it → 422 again, and again on the timer; the server held 0 shapes; the banner named the
  attribute and no object.
* Server: `pytest tests/api/test_workflow.py -k TestAnnotationEngine` — 10 pass. With
  `_entry` made a no-op, both new tests fail. Restored.
* `./scripts/check.sh` after: **all twelve pass** — 584 server (2 new), 15 SDK, 671 web
  (18 new: 3 engine, 6 `attributeValues`, 3 `refusals`, 6 `unsaved`).
* `scripts/verify_save_refusals.py`, 14 checks. Against the pre-change build (the 12 it had
  then): 10 fail — every check but "mounts" and "raises nothing". Against the final build:
  all 14 pass. Sabotage A+C, one build (`index-BfeNfpst.js`: overlay emptied, seeding
  removed): exactly "still on the canvas after that save", "after that save the bus still
  shows the route cleared" and the van check fail, plus the two fix checks that depend on
  them. Sabotage B (a held object never released): **the first attempt did not compile**
  (`web exit 1`, a narrowing to `never`) and the sidecar packaged the previous bundle —
  caught by the exit status; redone (`index-dMuKk8-_.js`): exactly the two "fixing it saves"
  checks fail. The Submit check failed on the build without the guard and passes with it;
  the deletion check failed on the build without the translation (`[150, 150] → [150, 150,
  250]`: the deleted box still there, the next never saved) and passes with it. Its first
  draft **could not fail** (it counted boxes) — see `docs/CONTRIBUTING.md`.
* `verify_track_canvas_edit.py` **failed once**, two checks with a 422 on every later save,
  in about fourteen runs this session. Twelve re-runs (six on the pre-change build, six on
  the new) did not repeat it. A scratch probe holding the editor's reads back two seconds
  reproduced the same signature every run — `deleted_shapes: ["local-…"]` → 422, every save
  after — which check 8 above now pins. That the one failure took exactly this road is
  inferred from the signature, not proven.
* After the translation fix it **failed once more, differently**: "the never-saved shape was
  lost although its deletion was undone". Cause: the harness's own premise. The 4-second
  autosave saved the box before its Delete, the reload landed before the Ctrl+Z and cleared
  the undo stack, and the deletion — now sent correctly — deleted it. (Before this
  iteration the same race poisoned every later save instead.) The step now repeats an
  attempt an autosave went out during; in the next four runs one attempt was repeated, and
  all four passed. The same race showed a real display bug, fixed: after that reload the
  deleted box reappeared until the next save, because the overlay hid it by its local id.
* `./scripts/check.sh` on the final code: all twelve pass. On the final build
  (`index-C6upVjdo.js`): `verify_save_refusals` and `verify_track_canvas_edit` (four runs)
  pass. The build before the last two fixes (`index-StK0f35Z.js`, differing only in the
  overlay's deleted ids and the notice's wording) also passed `verify_attribute_values`,
  `verify_attribute_editor`, `verify_shape_frame`, `verify_keyframe_editing`,
  `verify_label_schema`, `verify_mask_brush`, `verify_skeleton_tool`, `verify_cuboid`,
  `verify_tool_sync`, `verify_job_review`, `verify_track_timeline`, `verify_scissors` and
  `verify_view_settings`.

Iteration 54:

* `./scripts/check.sh` after the change: **all twelve pass** — 582 server, 15 SDK, 653 web
  (16 new: 4 engine, 8 `attributeValues`, 4 track-attribute tests in `keyframes.test.ts`).
  The baseline run at the start was killed with its shell and not repeated; `main` had been
  green in CI on the merge of #24.
* `scripts/verify_attribute_values.py` against the build from before the change: 6 of 8
  checks fail. After: all 8 pass. Sabotage E (`frameAnnotations` back to the track's
  attributes only): exactly "on the next frame the editor shows the value as held" fails.
  Sabotage F (autosave told nothing is mutable): exactly the two track checks fail. Each
  sabotage build's hash was checked to differ; the final bundle `index-CwZHHqck.js` matches
  the first good build.
* On the final build `verify_track_canvas_edit`, `verify_keyframe_editing`,
  `verify_shape_frame` and `verify_attribute_editor` also pass.

```
./scripts/check.sh                    all 9 steps green
  ruff · ruff format · mypy · pytest server (434) · pytest sdk (13)
  notices (52 deps) · eslint · tsc · vitest (317)
```

Iteration 26 added no tests: it is a CI workflow, and the thing it runs is the test. The shell
logic was exercised against stub harnesses (pass, fail, pass) to confirm the loop continues
past a failure and still exits non-zero, and the YAML was parsed rather than eyeballed.

Iteration 25 added 35 server tests (434, up from 399) — webhooks had none at all, which is
its own finding for a feature the roadmap called partly built. The `delivered_at` fix was
confirmed by restoring the old line and watching four tests fail.

Iteration 24 added 5 server tests (399, up from 394) and no web tests — the change is
entirely server-side. All five were confirmed to fail with the chaining reverted, and the one
that matters most was confirmed to fail with the idempotency key restored:

```
FAILED test_a_probe_that_discards_chunks_rebuilds_them   -   assert []
```

That is the bug the key caused, reproduced exactly: chunks discarded, build deduplicated
against a job that had already succeeded, nothing rebuilt.

Iteration 23 added 8 web tests (317, up from 309) and no server tests — `position` has been
in the schema since the first iteration; what was missing was anything that wrote to it.

```
ok   clicking the image places a pin and the panel says where
     pinned at 55, 75
     position stored: [55.0, 75.0]
ok   the issue carries a two-number point
     expected the focused box's centre (55.0, 75.0); off by 0.0, 0.0 px
ok   the stored point is in image space, through the live viewport
```

Iteration 22 added 16 web tests (309, up from 293) and no server tests — the issues API was
covered from the first iteration; what was missing was a caller.

```
     zoom: 335% -> 479%
ok   clicking an object reaches the engine and focuses it
ok   the panel says it will attach the issue to the selected object
     anchor: shape_id=None track_id=45ae1a7b-…
ok   an issue on a track anchors by track_id, not as a phantom shape
     thread: ['this box is too loose on the left', 'tightened it']
ok   the reply landed on the same thread, after the first comment
ok   resolving records who closed it and when
ok   a resolved issue leaves the open list
ok   but is still reachable, rather than hidden
```

The zoom line is the discriminating one: it is what fails when the canvas handle is dead, and
it failed twice before the fix — the first time for a different reason, because the harness
located object rows as `aside li button` and the *label* list matches that selector too.
Clicking a label row selects the active label and leaves the selection empty, which looks
exactly like a broken anchor. `data-object-id` now tells them apart.

Iteration 21 added 21 web tests (293, up from 272) and no server tests — the ground-truth
endpoint was already covered by `tests/api/test_quality.py`; what was missing was a caller.

```
ok   a task with no ground truth offers to create one
ok   a ground-truth job now exists on the task
     it covers frames 0-5 of 0-5
ok   leaving both frame fields blank means the whole task, not frame 0
ok   the form is replaced by a description once one exists
ok   the ground-truth job is marked as the answer key
ok   an empty answer key says so, rather than looking ready to score
ok   the editor offers to score the job against the new answer key
     score: P=1.00 R=0.50 F1=0.67 over 6 frames
ok   the score reflects the ground truth just declared (one of two objects found)
ok   all 6 frames were compared, because the answer key covers them
```

Iteration 20 added 7 web tests (272, up from 265) and no server tests — the drag is entirely
client-side, and `moveKeyframe` was already covered. The browser harness is what proves it:

```
ok   the keyframe at frame 10 is a grabbable marker
     keyframes after dragging 10 -> 5: [0, 5, 14, 15, 20]
ok   dragging moved the keyframe from 10 to 5
     its x is 110.0 (the dragged keyframe's own x was 110)
ok   the keyframe kept its geometry across the move
     frame readout: '16 / 24' -> '16 / 24'
ok   releasing a dragged keyframe does not also seek the editor
ok   dragging raises nothing
```

The frame readout is the discriminating one: it is the assertion that fails if the lane's
click-to-seek fires after a drop.

Iteration 19 added 5 server tests (394, up from 389) and 30 web tests (265, up from 235).
Both defects were confirmed to fail when reverted rather than assumed:

* Removing `annotation_version=job.annotation_version` from `build_report` fails
  `test_a_report_records_the_version_of_the_job_it_scored` with `assert None == 1`.
* The conflict-label fix is pinned by four tests in `TestConflictLabelsMeanOneThing`,
  including the one that would have caught it: a loose box whose label differs from the
  ground truth's must report *its own* label, not the reference's.

Migration `4b1c7de9a20f` was applied and rolled back against a real SQLite database rather
than only generated — `quality_reports.annotation_version` present after `upgrade head`,
gone after `downgrade -1`. The test suite builds its schema with `create_all`, so a
migration is never exercised there.

`scripts/verify_quality_panel.py` drives the whole path in Chromium against the packaged
server:

```
ok   an unscored job offers to check itself against ground truth
ok   and says plainly that it has not been scored
     server-side score: P=0.25 R=0.25 F1=0.25;
     conflicts ['extra', 'missing', 'poor_overlap', 'wrong_label']
ok   all four conflict kinds are exercised
ok   the panel shows the score
ok   conflicts are listed as rows a reviewer can act on
     frame readout: '1 / 6' -> '5 / 6'
ok   clicking a conflict seeks the editor to the frame it is about
ok   a report is marked stale once the job is annotated further
```

Iteration 18 added 28 web tests (235, up from 207). The no-movement rule is checked by
`framesThatMoved` across every frame in the range, and replacing `toggleKeyframe` with the
obvious wrong implementation — copy the previous keyframe's points — fails four of them.

`scripts/verify_keyframe_editing.py` drives it in Chromium against the packaged server and
asserts against the **API**, not the DOM: the question is whether the annotation is now what
the annotator asked for. It reported the new keyframe's x as exactly **110.0**, the
interpolated position, and confirmed frame 14 was pinned ahead of the departure at 15. It also
found the broken-image bug above on its first run — the fifth harness, and the fifth time one
has caught something the unit suites could not.

Iteration 17 added 28 server tests (389, up from 361). The rotation fix is pinned by
`test_a_rotated_box_exports_its_real_extent`, confirmed to fail when the fix is reverted, and
by `test_the_capabilities_no_longer_claim_it_is_dropped` for the second half of the bug. The
Docker check fixed last iteration was **confirmed red→green on main**: run 25 (the PR #9
merge) failed, run 27 (the PR #10 merge) succeeded.

Iteration 16 added 35 server tests (361, up from 326) and 2 web tests (207). Every new
format is round-tripped through its own reader: an exporter that writes something its own
importer cannot read is the failure that file exists to catch, and it is invisible from
reading either half alone. Two bugs the tests caught while writing them — `ShapeRecord` is a
slots dataclass with no `__dict__`, and my first fixtures passed `str` where `ImportSource`
returns `bytes` by contract.

The Docker failure was **reproduced before it was fixed**: the web tree copied without its
`__tests__` directories, then `npx tsc -b --noEmit`, which failed with the same
`'test' does not exist in type 'UserConfigExport'` CI reported. The same command passes after
the fix.

Iteration 15 added 35 web tests (205, up from 170): 22 on the live-wire algorithm and 13 on
the tool. The load-bearing ones use images whose correct answer is known and is visibly *not*
a straight line — a bulging band and a circle — so an implementation that ignored the pixels
would fail. Replacing the cost function with a constant fails four of them.

`scripts/verify_scissors.py` then drove it in Chromium against the packaged server: 36
vertices, every one within 1.5 px of a disc's rim, and the nearest vertex to the chord's
midpoint 45 px away.

Iteration 14 added 54 server tests (326, up from 272): 24 on the merge rules, 23 on the
assignment solver and 8 over HTTP (including a frame four jobs all cover). Two were written to **fail first** and did — the
duplicate-on-export and the track-id collision, both of which were real bugs rather than
hypotheticals. Verified to bite by breaking the code they cover:

| Broken deliberately | Caught by |
| --- | --- |
| Track-pair recording in the merge disabled | `test_a_track_crossing_the_seam_keeps_one_identity` |
| The optimal solver swapped for a greedy one | `test_the_optimal_assignment_is_used_where_greedy_would_fail`, plus 8 of the solver's brute-force cases |

The solver is checked **against brute force** — every permutation, on hundreds of random
matrices from 1×1 to 5×5, square and rectangular. An assignment algorithm that is subtly
wrong does not crash; it quietly returns a slightly worse pairing and every caller believes
it, so computing the true optimum independently is the only honest test.

One test was caught checking nothing and rewritten: the first version of the seam test
asserted that the *shared frames* carried one track id, which is trivially true once the
duplicate is dropped. It passed with the feature disabled. The property that matters is that
the id **before** the seam equals the id **after** it.

Iteration 13 added 51 server tests (272, up from 221): 32 in
`tests/services/test_comparison.py` and 19 in `tests/api/test_quality.py`, plus one SDK test
that drives the whole loop over real HTTP. Two of them were written to **fail first** and
did, which is how the precision bug above was caught rather than argued about. Three more
were confirmed to bite by breaking the code they cover:

| Broken deliberately | Caught by |
| --- | --- |
| `Action.UPDATE` → `Action.VIEW` on ground-truth creation | `test_an_annotator_cannot_declare_the_ground_truth` |
| The ground-truth annotation guard disabled | `test_an_annotator_cannot_read_the_answer_key` |
| `frames=None` instead of the overlap | `test_frames_the_ground_truth_never_covered_are_not_scored` |

The load-bearing one is `test_a_polygon_is_not_compared_by_its_bounding_box`: two triangles
sharing a bounding box must score under 0.02, because a bbox approximation would report them
as the same object and every polygon score would be fiction.

Both CLI commands were run against a live uvicorn server — `task ground-truth` (including
its 409 on a second) and `job score` at two thresholds — because a CLI has no test harness
here and "it type-checks" is not the same as "it works".

Iteration 8 added 8 tests in `server/tests/api/test_frame_count_correction.py` (221 server
tests, up from 213) and confirmed they bite: with the correction disabled, 6 of the 8 fail,
including the one that matters — `test_the_frame_the_estimate_lost_is_servable`, which asks
for the last frame over HTTP and gets it.

Iteration 11 added 19 web tests in `timeline.test.ts` (170 web tests, up from 151) and
confirmed they bite: the naive one-span implementation fails 6 of them.

Iteration 7 added 26 web tests (151 total, up from 125): 7 on the ZIP reader, with fixtures
built by Node's own zlib rather than by the reader under test, and 19 on the cache, which
count *requests* — a cache that produced the right pixels while still fetching per frame
would pass a pixel test and miss the entire point.

`scripts/verify_chunked_frames.py` then drove it in Chromium against the packaged server,
in both configurations, with the numbers in the table above. It found two things worth
recording:

* **The test clip had duplicate frames, and the check blamed the editor.** 13 of 36 frames
  came back byte-identical to their predecessor. Decoding the clip directly server-side
  reproduced exactly the same 13 positions — a 4/255 colour ramp is quantised away by
  mpeg4. The fixture was wrong, not the code; it now moves a bar 8 pixels per frame.
* **The first fingerprint was the tail of a data URL**, which collided between frames that
  were genuinely different. A fingerprint cheaper than the thing it identifies is not one.

Iteration 6 added 12 tests in `server/tests/api/test_video_chunks.py` — 213 server tests in
total, up from 201 — and confirmed three of them bite by breaking the code they cover:

| Broken deliberately | Caught by |
| --- | --- |
| The chunk path disabled entirely | `test_serving_a_frame_builds_its_chunk_and_the_next_frames_reuse_it` |
| The offset → task-frame mapping shifted by one | `test_a_frame_from_a_chunk_is_the_same_picture_as_a_decoded_one` |
| The SAVEPOINT and `IntegrityError` handling removed | `test_two_builders_racing_for_the_same_chunk_produce_one_row` |

The second is the one that matters: a chunk that silently changed which picture frame 7 is
would move every annotation already drawn on it.

Iteration 5 ran `scripts/verify_local_import.py` against a freshly built bundle
and sidecar — eleven checks, all green — and confirmed it bites by removing the `isDesktop()`
guard and watching the browser-build check fail.

Iteration 4 rebuilt the web bundle and the PyInstaller sidecar and re-ran
`scripts/screenshot.py` against the packaged binary end to end: four photographs uploaded,
three boxes drawn through real pointer events, autosave settled, both screenshots
regenerated. Each screenshot was then **looked at**, including a 1:1 crop — which is what
caught the label-list clipping and the 4x-magnified mush described under *Tried and
rejected*. A screenshot script that is never run with human eyes on its output is a script
that ships a broken picture.

13 of those server tests are new and assert response **headers** — what a browser acts on,
and what nothing previously checked.

**In a real browser, against the packaged binary** (this is the verification that was
missing, and it is the reason this iteration found anything):

| Check | Before | After |
| --- | --- | --- |
| Page renders | blank; 5 CSP violations in console | renders, console clean |
| Frame image | 401, `drawImage` on a broken element | image drawn |
| Drawing with real pointer events | n/a | 5 shapes, mixed labels, autosave settled |
| Desktop injection path end to end | never exercised in a browser | works; the version chip confirms it |

122 relative links and images across the docs resolve.

## Bugs fixed

| Bug | Root cause | Verified by |
| --- | --- | --- |
| **`cvat_xml` dropped every pixel of every mask** | The writer had no mask branch, so a mask fell through to the generic `points` one and was written as the two corners of its bounding box — while the format's capabilities declared `ShapeType.MASK` and its notes said masks were carried. The file parsed cleanly and looked complete. | Four tests in `test_formats_masks.py::TestCvatXmlMasks`, confirmed to fail with the old branch restored |
| **`segmentation_mask` could not export a segmentation mask** | A mask shape matched nothing in `FILLABLE`, so it contributed no pixels and a frame of masks exported as a page of background. | Four tests in `test_formats_masks.py::TestSegmentationMask`, confirmed to fail with `ShapeType.MASK` taken back out of `FILLABLE` |
| **`yolo_pose` collapsed a straight pose's box to zero area** | The box is derived from the located keypoints, so collinear joints — an arm seen straight on, or a pose with one visible joint — gave `w=0` or `h=0`. Every trainer that reads these files drops a zero-area box, so the annotation vanished silently. A degenerate side now gets one pixel. | `scripts/verify_skeleton_tool.py` exported `h=0.000000`; `test_a_collapsed_box_is_given_a_pixel_rather_than_written_as_nothing` and `test_a_single_visible_joint_still_gets_a_box`, both confirmed to fail without the guard |
| **A deleted asset's frames were still counted** | `delete_asset` marked the row deleted; every caller then recounts the task's frames. The sessionmaker is built with `autoflush=False`, so the DELETE had not reached the database and the recount summed the asset it was dropping — leaving a frame count, and job ranges, for media that was gone. One `await session.flush()`. | `scripts/verify_frame_count_warning.py` found it; `test_deleting_an_asset_leaves_the_task_counting_only_what_is_left` reproduces it on three images with no video involved |
| Every upload re-decoded video that had already been counted | `needs_exact_count` meant only "this task holds video", so adding three photographs to a task holding a counted two-hour clip scheduled a full decode of the clip. It now also requires the count to be unestablished, and `correct_frame_counts` skips an asset already marked exact. | `test_a_counted_video_is_not_decoded_a_second_time`, which counts the decodes |
| Handlers read a different configuration than their own app | `SettingsDep` resolved via `get_settings()` (the **environment**) while the engine was bound to `create_app(settings)`. Silently wrote media to the wrong directory and made `local_mode` false inside a local install. | `test_request_handlers_read_the_app_s_settings_not_the_environment` |
| Background jobs could disagree with the request that queued them | Job handlers, the storage factory and the queue factory all call `get_settings()`. Added `configure_settings()`, bound in the app lifespan, mirroring `configure_engine()`. | Full suite; media now lands in the app data dir |
| A moved/deleted source file returned a truncated 200 | The error was raised inside the streaming response body, after the status line had been sent. | `test_a_file_the_user_moved_reports_a_missing_frame_not_a_server_error` |
| Packaged binary died at Alembic | Frozen entry script unpacks at the bundle root while its data keeps the package path, so `__file__` pointed nowhere. Now resolves through `sys._MEIPASS`. | Smoke test in `desktop/sidecar/build.py` |
| `check.sh` skipped the notices gate CI runs | Step was never added. | Nine steps now run; gate caught PyInstaller immediately |
| Two ADR links pointed at filenames that do not exist | Guessed names. | Link checker over 91 links |
| Two doc sections both numbered 0.2 | New section collided with Phase 0's numbering. | Manual |

| A video frame request returned the entire video | `frame_data` streamed the blob. For an image the blob *is* the frame; for a video it is a container holding thousands. Video annotation did not work at all. | `tests/api/test_video_media.py` — proved to fail with the fix disabled |
| The web application never loaded when the server served it | `Content-Security-Policy: default-src 'none'` — correct for a JSON API, and correct when written — blocked every script and stylesheet once the same process began serving the bundle. The desktop window opened blank. Every request returned 200. | `tests/api/test_web_app_serving.py` (13 tests), plus a real browser with a clean console |
| No frame image ever rendered in the editor | `<img>.src` on the frame endpoint with `crossOrigin = 'use-credentials'` sends cookies; the API uses bearer tokens, so every frame was 401 and the canvas drew a broken element. | Frames fetched through the API client as object URLs; verified by screenshotting a drawn annotation over a rendered frame |
| Video tests would have skipped silently in CI | `av` was in the `media` extra but not `dev`, and CI installs `[dev]`. `pytest.importorskip` would have skipped every video test while the suite reported green. | Added to `dev`; the tests run rather than skip |
| The editor's label list was cut through the middle of a row | A fixed `max-h-52` (13rem) cap on the list; six labels need ~14rem. Functional — it scrolled — but it looked broken, and a six-label schema is not unusual. Now `max-h-[30vh]`. | Regenerated screenshot: all six labels visible, `OBJECTS` heading intact below |
| Two documents claimed no third-party source is present, while a third section of one of them listed the file that is | Iteration 3 corrected that sentence in the README only; two other documents kept their copies. A licensing claim that contradicts itself three sections apart is worse than no claim. | Both now defer to **THIRD_PARTY_NOTICES § Adapted source** as the authoritative list |
| Scrubbing frames quickly **threw in the canvas** | `AnnotationCanvas` called `image.decode()`, caught the rejection with `.catch(() => undefined)`, and then carried on into the success path anyway — handing a *broken* `HTMLImageElement` to the renderer, where `drawImage` throws. A swallowed error that does not stop the code it was swallowed for. | `scripts/verify_keyframe_editing.py`, which steps frames fast enough to lose a decode; it now asserts the page raises nothing |
| Marking a departure **froze the frames leading up to it** | `interpolateTrack` holds the previous position when the next keyframe is `outside`, so a departure at frame 6 on a track keyframed at 0 and 10 stopped the object moving on frames 1–5. | `pins the frame before, because a departure freezes what leads up to it` |
| A **rotated rectangle exported as its unrotated box** in YOLO | A rotated rectangle is stored as the unrotated box plus an angle; the exporter used `points[:4]` directly, so a 100×20 bar turned 90° (occupying 20×100) was written as 100×20 — a box that does not contain its object. `capabilities` also omitted `ROTATED_RECTANGLE`, so the warning said such shapes were *dropped* while they were being written wrong. | `test_a_rotated_box_exports_its_real_extent` and `test_the_capabilities_no_longer_claim_it_is_dropped`; the first confirmed to fail with the fix reverted |
| A quality report **did not record what it measured** | `QualityReport` stored a score and a timestamp and nothing about the annotations behind it, so a report read as current however much work had landed since. The failure ran the wrong way: the annotator fixes everything, the old F1 stays on screen, and a reviewer rejects the job on a measurement of work that no longer exists. | `test_a_report_records_the_version_of_the_job_it_scored`, confirmed to fail with the fix reverted (`assert None == 1`) |
| A conflict's two label fields **swapped meaning depending on the kind** | `label_id` carried the ground truth's label on `missing` and `poor_overlap` and the annotator's on `extra` and `wrong_label`; `expected_label_id` was set on `wrong_label` alone. The panel showed `Missed: unlabelled` where the ground truth said *car*. Worse: candidates are paired by **geometry, not label**, so a `poor_overlap` reported the reference's label while `shape_id` named the annotator's shape — "Loose geometry: car" clicking through to a box labelled *person*. | `TestConflictLabelsMeanOneThing` (4 tests) and `scripts/verify_quality_panel.py`, which is what caught it: the unit fixture happened to be built the way the client read it, so both agreed and both were wrong |
| **Seven editor controls were wired to nothing** | `AnnotationCanvas` built its imperative handle as `{ engine: engineRef.current }` with an empty dependency list. `useImperativeHandle` runs as a layout effect and was declared above the effect that constructs the engine, so it captured `null` and never updated. Undo, redo, delete selection, fit to frame, both label toggles and focus-an-object all silently did nothing — no error, no warning. | `scripts/verify_issues_panel.py`, which clicks an object row and asserts the zoom changes (335% → 479%); it failed before the fix and passes after |
| Issues were marked **Done** with no UI at all | The model, API and permissions shipped in the first iteration and the roadmap row was never qualified. A reviewer could not see or open one from the application. | The row now says what exists, and `verify_issues_panel.py` drives open → reply → resolve → reopen |
| Every object on a job seam was **exported twice** | A task with `overlap > 0` shares frames between two jobs by design; export appended each job's shapes instead of reconciling them. The archive is well-formed and nothing errors, so a model simply trains on doubled boxes. `overlap` is API-settable and had no test coverage at all. | `test_one_object_annotated_in_both_jobs_is_exported_once`, written to fail first |
| Two unrelated tracks in different jobs shared one `track_id` | The id fell back to a job-local `enumerate` index, so job 1's first object and job 2's first object were both `0`. Any consumer grouping by track id welds them into one. No overlap needed — a plain segmented task was enough. | `test_two_unrelated_tracks_in_different_jobs_get_different_ids`, written to fail first |
| A track crossing a job seam was exported as two objects | Even once the duplicate was removed, the two halves kept different ids, so the export said the car vanished and a stranger appeared — the precise discontinuity the overlap exists to prevent. | `test_a_track_crossing_the_seam_keeps_one_identity`; confirmed to fail with unification disabled |
| A box drawn too loosely scored **precision 1.0** | A below-threshold annotated shape was counted as a false negative against the ground truth but skipped in the false-positive pass, so it never reached precision's denominator. An annotator who drew everything sloppily got "everything you drew was right". Found by dumping a real report to check a doc example, not by a test. | `test_a_near_miss_costs_precision_as_well_as_recall` and `test_one_loose_box_over_two_objects_is_counted_once`, both written to fail first |
| An annotator could read the ground truth they were scored against | `(ANNOTATION, VIEW)` floors at `Role.VIEWER`, and nothing distinguished a ground-truth job from any other. The answer key was readable by everyone being tested on it. | `test_an_annotator_cannot_read_the_answer_key`; confirmed to fail with the guard disabled |
| A polyline could "match" a rectangle | `to_polygon` returned a polyline's vertices, which the shoelace formula closes into a phantom triangle — a three-point polyline reported an area of 25 and could claim agreement that does not exist. | `AREA_SHAPES` gates it; `test_a_polyline_encloses_nothing` |

---

## Known issues

- **A recount on a task that carries annotations decodes the file to reach the same
  refusal.** When `rebuild_jobs` declines, the whole correction is rolled back — including the
  `frame_count_exact` flags, which is right, because the numbers on the rows are the estimates
  again and claiming they were established by decoding would be false. The cost is that the
  next probe walks the file again. The alternative is a task that stops warning about a number
  nobody ever managed to fix, which is worse. If this ever matters, recording the counted
  number *without* applying it is the route — it would also let the warning say "the real
  count is 1,438, not 1,500", which is more useful than what it says now.
- **A sparse scrub costs more than it used to.** Jumping to every 100th frame builds a chunk
  at each landing that it mostly does not use, and each build JPEG-encodes 36 frames rather
  than one: 0.40s → 0.99s across six such jumps in the measurement. Sequential stepping — what
  annotation actually is — got 4.6× faster in exchange, and the chunks a scrub builds make the
  work that follows it free. If this ever needs fixing, building the chunk *after* answering
  the request is the obvious route; it costs a second walk to the chunk start, so measure
  before adopting it.
- **The first frame of a chunk is slower than it was**: 36 decodes where there used to be 1.
  Unavoidable if the other 35 are to be free, and it is why the measurement above reports
  frames 0–35 as a whole rather than frame 0 alone.
- **The stored-ZIP reader handles only what this server writes.** No ZIP64, no compressed
  entries, no encryption. That is deliberate — both ends of the format are ours — and it
  refuses rather than guesses, so the cost of meeting something else is a fallback to
  per-frame fetching, not a wrong picture. If the server ever compresses a chunk, the client
  silently gets slower; the archive format is effectively part of the API contract now.
- **A video task's frame count is an estimate for as long as the correction job takes.** The
  upload still records `int(duration x rate)` when the container declares no count, and
  `media.probe_task` replaces it with a counted one immediately afterwards. Between the two,
  the task is briefly wrong — which is the right trade, because the alternative is decoding
  a two-hour clip inside an HTTP request.
- **A task that already has annotations keeps a wrong frame count.** `rebuild_jobs` refuses
  to repartition frames under existing work, and the correction declines rather than
  applying half of itself. The job reports it; nothing surfaces that to a user yet. Rare by
  construction (the job runs right after upload), but it is a real hole: a task that
  acquired annotations before the job ran stays wrong permanently.
- **Merging happens at export, not in the editor.** Two annotators working the same seam
  still both see their own copy while annotating; the reconciliation is applied when the
  dataset is built. That is the right place for it — merging live would mean editing
  someone's job under them — but it means the duplicate is invisible until export.
- **A merged object keeps the earlier job's geometry verbatim.** No averaging of the two
  annotators' boxes. Averaging is defensible and is what a consensus pass would do; picking
  one is predictable, which matters more when nobody is watching. `consensus/intersect_merge.py`
  upstream is the piece to adapt if averaging is ever wanted.
- **Keyframe edits are one write each, not batched.** Each `K`, `O`, or a completed drag
  flushes the shape buffer, re-reads the version and PATCHes once, on drop rather than per
  pointer-move. Right for deliberate discrete edits; would need rethinking for something
  that streamed writes continuously, which nothing here does.
- **YOLO Pose and Classification are export-only.** Pose because `data.yaml` records how
  many keypoints there are but not what they are called, so an import would attach every
  joint to the wrong name; classification because the directory tree *is* the annotation, so
  importing means matching images to frames and a mismatch tags the wrong picture. Both
  refuse with the reason rather than half-working.
- **YOLO OBB writes a polygon as its axis-aligned bounding quadrilateral**, which is a real
  approximation rather than a minimum-area fit. Polygons belong in `yolo` segmentation; the
  capability note says so. A proper rotating-calipers minimum-area rectangle would be the fix
  if anyone needs it.
- **The scissors run on the main thread.** A cursor move that jumps across a large frame can
  cost ~100 ms in the worst case (full 1920 px width, 285k pixels settled). Typical use is
  single-digit milliseconds because the search is lazy, but a very long drag will stutter. A
  worker is the fix if it ever bites; the per-pixel feature pass would move first.
- **Scissors output is a polygon, not a mask.** Which is what the upstream tool produces too,
  and what every shipped export format can carry — but a mask brush would want the region,
  not the boundary.
- **The scissors search grid caps at 1024 on the long side.** On a 4K frame that is a 4x
  downscale, so the wire lands within a few source pixels of the true edge rather than on it
  exactly. Raising it is a constant, and costs time quadratically.
- **The comparison runs inline, not on the queue.** It is arithmetic over rows already in
  the database and a reviewer asking "how did this go" should get an answer rather than a
  task id to poll — but a ground truth of many thousands of frames would make that a slow
  request. `QUEUE_ROUTING` already has a `quality` queue waiting for the day it matters.
- **A ground-truth job covers one contiguous frame range.** `Job` has `start_frame` and
  `stop_frame` and no per-job frame list, so ground-truth frames cannot be *sprinkled*
  through a task the way a honeypot scheme wants. Checking a contiguous slice is the honest
  version of the feature that fits the model; anything finer needs a schema change first.
- **Playwright drives Chromium, not the Tauri webview.** The React half is now testable end
  to end; an actual `invoke()` across the IPC bridge still is not.
- **The screenshots are generated, not committed by hand** — re-run `scripts/screenshot.py`
  after any visible UI change or they will drift from the product, which is the specific
  failure mode a screenshot in a README has.
- **The window-close path is code-reviewed, not exercised.** Graceful shutdown is covered by
  a Rust test that boots the real packaged server and proves shutdown reaps it, and the crash
  path is verified by `kill -9` — but *a human clicking the close button* could not be tested
  headlessly. Worth exercising on a real desktop.
- **No signed installers.** `cargo build --release` produces a working binary; producing
  `.dmg`/`.msi`/`.AppImage` needs the Tauri CLI and one runner per platform. Not yet in CI.
- **Docker images have never been built here.** Docker Hub is blocked from this environment
  (403 via the egress proxy). CI's docker job is the first real verification of the
  Dockerfiles.
- **Thumbnails are not generated for in-place media**, deliberately — that would mean writing
  a derived copy of a file we were asked not to copy. The editor scales the original. If this
  becomes a performance problem, the fix is a cache in the app data dir, not a silent copy.
- **Folder import sorts by full path**, so `survey/2024/IMG_0001.jpg` precedes
  `survey/IMG_0000.jpg`. Deterministic and documented, but may surprise. Change only with a
  reason, and update the test that pins it.

---

## Tried and rejected

- **Greedy matching for the merge.** Four lines, and it loses pairs that matter. With the
  similarity matrix `[[0.951, 0.860], [0.818, 0.667]]` it takes the best pair first and then
  finds the remainder below the floor, keeping a duplicate the optimal assignment removes.
  `test_the_optimal_assignment_is_used_where_greedy_would_fail` computes the greedy answer
  inline so the test fails if anyone swaps the solver back. Note the deliberate
  inconsistency: `comparison.py` *does* match greedily, because greedy-by-descending-IoU is
  COCO's rule and a quality score that disagrees with COCO would be the wrong number.
- **SciPy for the assignment**, as the upstream uses. Correct and battle-tested, and tens of
  megabytes inside a single-file desktop executable for one function on matrices that are
  almost always smaller than 10×10.
- **Porting the upstream similarity function along with the merge design.** It returns 0 for
  points, polylines, ellipses and 2D cuboids, with a `FIXME` saying so. Ours already computes
  exact IoU for every area shape, so taking theirs would have been a downgrade wearing the
  authority of upstream code. Take the strategy, keep the better primitive.
- **Replacing our interpolation with the upstream `TrackManager`.** Theirs handles mask and
  skeleton interpolation, which ours holds rather than interpolates — a real gap. Not taken:
  our interpolation is implemented identically in TypeScript and Python against shared test
  vectors, and that parity is what makes client-side scrubbing safe. Half of a matched pair
  cannot be swapped for a different algorithm. Revisit when the mask brush and keypoint UI
  exist and the parity can be re-established on both sides at once.
- **Deleting the "every format declares shape types" assertion** when a whole-image
  classification format made it fail. The format is right and the assertion was too narrow,
  but removing it would have left nothing stopping an exporter that carries nothing at all.
  Widened to "shapes **or** tags", with a companion test proving the guard can still fail.
- **Forcing every four-corner OBB label back into a rotated rectangle on import.** The format
  stores a quadrilateral, which is more general; squaring off one that is not rectangular
  quietly moves somebody's annotation. Non-rectangular quads come back as polygons.
- **Loading OpenCV.js for the scissors, as upstream does.** 9,991,739 bytes for one tool, in
  a web bundle that is ~320 kB today and a desktop app that ships as one executable. Their
  196 lines are state management; the algorithm is OpenCV's C++, so reusing their code would
  have bought the wrapper and none of the substance. Full reasoning in ADR 0009. Revisit only
  if a tool needs *several* OpenCV algorithms, at which point the asset is amortised.
- **Building the whole shortest-path tree on each scissors click.** The textbook shape of the
  algorithm, and a 200 ms hitch per click of which almost all was wasted. Expanding the
  frontier lazily is the same algorithm with the same answers and ~70x less work for a
  typical drag.
- **Treating an exactly-zero Laplacian as an edge** in the scissors cost. It looks like the
  obvious reading of "zero crossing" and it is wrong: flat regions are full of exact zeros,
  so it made empty space cheap to cross and the wire stopped tracking boundaries. Only a sign
  change between neighbours is a crossing.
- **A honeypot-frame selector**, adapted from the same upstream source as the comparison
  strategy. It was written, and then deleted: `Job` carries only a contiguous frame range,
  so nothing in this codebase can *call* a function that picks scattered ground-truth frames
  per job. Committing it would have been dead code that reads like a shipped feature —
  precisely what this iteration existed to remove. Revisit if `Job` ever grows an explicit
  frame list; the selector is ~60 lines and easy to rewrite then.
- **Comparing shapes by their bounding boxes.** Vastly simpler, and it would make every
  polygon score fiction: two triangles that share a bounding box would report IoU 1.0.
  Sutherland–Hodgman clipping plus the shoelace formula is about 40 lines and is pinned by
  `test_a_polygon_is_not_compared_by_its_bounding_box`.
- **Matching annotations to ground truth by object identity.** The obvious reading of
  "compare two jobs", and it scores every track against every shape at zero — which would
  make the quality feature useless on exactly the video work it exists for. Matching is by
  *position*: tracks are flattened to their interpolated shape on each frame first.
- **Shipping `fflate` to read the chunk archives.** The obvious "reuse before you build"
  answer, and wrong here: the server writes `ZIP_STORED`, so there is nothing to decompress
  and the library would have been carried for the half we do not use. What is actually
  needed is ~90 lines of container parsing that refuses anything unexpected. Revisit the
  moment the server has a reason to compress a chunk — at which point the library is the
  right answer, not a hand-rolled inflater.
- **Fingerprinting a rendered canvas by the tail of its data URL.** Cheap, and it reported
  collisions between frames that were genuinely different. A fingerprint cheaper than the
  thing it identifies is not a fingerprint. Hash the whole string.
- **Trusting a synthetic test clip to have distinct frames.** A 4/255 colour ramp per frame
  is quantised away by mpeg4: 13 of 36 frames came back identical to their predecessor, and
  the browser check duly reported the editor as broken. Decoding the clip server-side
  reproduced the same 13 positions, which is what isolated it. Move something by 8 pixels,
  not 4 grey levels — and when a check fails, reproduce it one layer down before believing it.
- **A chunk endpoint that only *reads* chunks, with a background job building them.** The
  first scoping of chunked delivery. It passed its tests and delivered nothing: nothing
  enqueued the job, so no chunk ever existed, so every frame took the fallback path and the
  change was invisible. Caught by asking what a user would notice, which is the question the
  contract puts at the end of the task-ranking list for exactly this reason. The endpoint
  that needs the data is the one that should build it.
- **Counting decoded frames by wrapping `iterate_frames`.** The first measurement did this
  and reported 36 decodes for a walk that really cost 15,066: the wrapper counts frames
  *yielded*, and the cost being measured is the frames walked past to reach them. The
  instrumentation has to go inside the decode loop. A benchmark that measures the wrong thing
  is worse than no benchmark, because it gets quoted.
- **Packing image assets into chunks.** An image already serves in constant time, and putting
  one in a chunk would mean re-encoding somebody's PNG as a JPEG for no gain. Chunks hold
  video frames only, which is why every chunk read falls back rather than assuming a hit.
- **`session.rollback()` when losing the build race.** Correct for the row, wrong for the
  caller: it discards whatever else that session had pending. A SAVEPOINT (`begin_nested`)
  confines it, and the race test fails without it.
- **Hand-rolling photorealism in PIL.** The first answer to "the images do not look real"
  was a more elaborate synthetic renderer — single vanishing point, atmospheric perspective,
  contact shadows, depth of field, sensor grain, vignette. It was rendered, looked at, and
  was **worse**: noisy, with buildings floating translucent over the road, and still
  unmistakably vector art. Deleted rather than kept alongside the original. The ceiling on
  procedural realism in a 2D drawing library is low, and real public-domain photography costs
  four files and an attribution table. Do not re-attempt this.
- **Fetching photographs from the obvious places.** Wikimedia Commons, NASA and stock
  libraries are all refused by the egress proxy (403 on CONNECT). PyPI and GitHub are
  reachable, which is why the images come from a Python package's bundled sample data.
  Anything larger in that dataset needs `pooch` and is either poorly suited (a retinal
  fundus, a deep field) or of unclear licence (Middlebury stereo pairs), so 600×400 is the
  practical ceiling here.
- **Capturing the editor at `device_scale_factor=2`.** Sharper chrome, *softer* photograph:
  the editor already fits a 600×400 frame to a ~1200px canvas, and doubling that magnifies it
  to 4× native, which is visibly mushy in a 1:1 crop. Now captured at 1, which is close to
  1:1 for a README on a high-density display anyway. If a larger source photograph ever
  becomes available, revisit — the trade only exists because the frames are small.
- **Computing `start_frame` from a `SUM` per asset during import.** Looked like a bug fix;
  was not. `tasks.recount_frames` already reindexes every offset from position order after
  the batch, so the per-asset value is provisional either way — and the SUM added a query per
  file, which for a 50,000-image folder is 50,000 extra queries. Reverted to the cheap
  provisional value plus an explicit `position` passed by the bulk importer.
- **`asyncio.run()` inside an async test** to drive `desktop.bootstrap`. It cannot work:
  Alembic owns its own event loop. `bootstrap` is a synchronous entry point by design; tests
  call it through `asyncio.to_thread`, exactly as the packaged sidecar does before uvicorn
  starts.
- **Keeping `default-src 'none'` on the served web application.** It reads as the secure
  choice and it is not a choice at all: it blocks the page's own scripts, so the result is
  a blank window, not a hardened one. The API keeps it; the application gets the narrowest
  policy that still runs. If someone tightens this again, the tests in
  `test_web_app_serving.py` say why they should not.
- **Serving frames from a public bucket, or via a query-string token**, to make `<img src>`
  work. Both give up the permission check the media endpoint performs, which is the point
  of it. Fetching with the client's credential and wrapping the bytes in an object URL keeps
  authorisation intact and costs one hook.
- **Deferring the open-folder flow, twice** — *resolved in iteration 5, kept because the
  reasoning still applies to anything else that touches IPC.* Both deferrals were for the
  same reason: proving `invoke()` works from the page needs a rendered Tauri webview, and
  this environment has no way to drive one. That never became possible. What changed is the
  conclusion drawn from it — the *uncoverable* part is three functions, and everything
  around them (which build offers the picker, what happens when the shell is missing, what
  the user is told about a partial import) is coverable and now covered. Waiting for total
  coverage would have meant waiting forever. See ADR 0008.
- **Flipping `withGlobalTauri` to `true`, and calling `__TAURI_INTERNALS__` directly.** The
  two alternatives to taking the `@tauri-apps/api` dependency. Reading the Tauri source
  settled what had been treated as a security question: `withGlobalTauri` only controls
  whether the convenience object is attached to `window`; the IPC bootstrap is injected
  either way, so the real boundary is `capabilities/default.json`, not the flag. That makes
  it a question of surface area and types, which the dependency wins — and calling the
  internals directly buys the same thing with no stability contract at all. ADR 0008.
- **Rotating video frames through NumPy**, as the upstream code does. It is the natural
  port, but it would add NumPy as a dependency for an operation Pillow — already required —
  performs on the very next line, when the frame becomes an image. Rotation is applied at
  image conversion instead.
- **Counting a video's frames accurately at upload time.** It is the correct number, and it
  means decoding the entire file inside an HTTP request; a two-hour video would time out.
  The fast estimate is kept at upload with the reason written in the code, and the exact
  count is made by `media.probe_task` immediately afterwards. *Resolved in iteration 8; the
  reasoning still stands for anything else tempted to decode inside a request.*
- **Seeking to a video frame instead of decoding to it.** Much faster, and wrong: seeking
  lands on the nearest keyframe and container timestamps are approximate, so the same frame
  number can resolve to different pictures. Annotations are anchored to frame numbers, so
  that trade is not available. Chunked delivery recovers the speed without giving up the
  guarantee.
- **Storing the injected desktop token in `localStorage`** alongside ordinary sessions.
  Tempting because it needs no change to the client, but wrong: the shell mints a fresh
  token each launch and revokes the previous one, so a stored copy is a stale credential
  that outlives the session that owned it. The token now lives only in memory, read from
  the injected object.
- **Loading the desktop window from a `tauri://` asset URL.** Would have created a second
  origin, a CORS boundary and a desktop-only auth path. The window loads the editor from the
  local server instead — same-origin by construction.

---

## Decisions

Significant ones have ADRs; these are the ones a future agent would otherwise second-guess.

- **[ADR 0006](./docs/adr/0006-one-codebase-two-shapes.md) — one codebase, two shapes.** The
  difference between desktop and server is a `Settings` value in every case. `services/` must
  not be able to tell which shape it is in. **A change that improves one shape by degrading
  the other is the wrong change.**
- **[ADR 0007](./docs/adr/0007-reusing-third-party-code.md) — reusing third-party source.**
  No source is adapted until a licence audit has been run against the upstream repository at
  a named commit. Reuse pays for hard-won domain knowledge (video decoding) and costs for
  framework glue (Django, DRF, SVG.js). **Under MIT the copyright notice travels with the
  code**, and removing it while keeping the code is not an option the ADR leaves open — the
  answer to an unwanted attribution is to re-derive the file, not to drop the notice.
  Never adopt an architecture an ADR rejected on measured grounds: Canvas2D was chosen over
  an SVG DOM on a picking advantage of roughly 7,000× at 100k shapes
  ([ADR 0003](./docs/adr/0003-canvas2d-with-spatial-index.md)).
- **Desktop-only capability is gated at the API edge, never in a service.** Reading arbitrary
  local paths is a feature on your own machine and arbitrary file disclosure on a shared one.
  `api/v1/local.py` returns 404 unless `local_mode`, so the capability is *absent* on a
  server rather than merely forbidden.
- **The server can serve the web bundle** (`web_root`, SPA fallback). This is what makes the
  desktop app one executable and the editor same-origin with its API. A container deployment
  leaves it unset and keeps nginx in front.
- **A fresh desktop token per launch, previous revoked**, so a token leaked into a log or a
  crash report stops working on restart.
- **A frame number identifies a picture, permanently.** This is the constraint behind the
  video design: it rules out seeking, forces decode-order addressing, and makes chunking
  (rather than caching or approximation) the correct way to get speed back. An annotation
  that drifts to a different frame is worse than a slow one.
- **The product gets tested as a user meets it, not only through its API.** Two defects
  that made the application unusable survived 300 passing tests because both return 200 to
  a non-browser client. Status codes and response bodies are not enough; headers and a real
  rendering engine are.
- **[ADR 0008](./docs/adr/0008-calling-the-desktop-shell.md) — reaching the shell.** The page
  calls Tauri through `@tauri-apps/api`, dynamically imported behind `isDesktop()`, with
  `withGlobalTauri` left `false`. The corollary matters more than the choice: **anything that
  cannot be covered gets confined, not avoided.** IPC has no automated coverage anywhere and
  will not get any here, so it lives in three functions whose browser behaviour *is* tested,
  and every caller is written against that contract.
- **Screenshots are generated from the running product, never mocked up.** A flattering
  mockup is a lie anyone who installs the app can check.
- **Optional dependencies are installed in `dev`.** Pillow and PyAV are optional at runtime
  and the server degrades honestly without them — but a test that skips is not a test that
  passes, so CI installs both.

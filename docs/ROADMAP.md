# Roadmap

CurveVision is built by volunteers. **This roadmap has no dates**, because a date we cannot
keep is worse than no date at all. It states what is done, what is next, and what we have
decided against — in that order of usefulness.

**The product is one thing you can run two ways:** a desktop application you install, and a
server your team opens in a browser. Both are first-class, both are the same code, and no
item below may improve one at the other's expense. See
[ARCHITECTURE.md § 1.1](./ARCHITECTURE.md#11-two-shapes-one-codebase).

Status markers match [IMPLEMENTATION_PLAN.md](./IMPLEMENTATION_PLAN.md) and the README:
**Done** means implemented and tested; **In Progress** means partially usable; **Planned**
means designed, not built.

---

## MVP — a useful individual annotation platform

*A single person can upload images, annotate them well, and export a real dataset.*

| | Status |
| --- | --- |
| Users, organizations, projects, tasks, jobs | **Done** |
| Label schema with typed attributes | **Done** — and editable after the project exists: a label is added from the project page and appended to the schema, renamed or recoloured in place, and removed unless annotations still use it, which the server refuses rather than cascading. A rename carries the whole label, so it keeps the label's attributes, its position and its shape restriction — `PUT` is a replace. A label's **attributes** are edited from the same form: added, renamed, given more options or a default, and removed — and an edit that would leave values already recorded unable to be saved again is refused. Following CVAT, a saved attribute's type and per-frame flag are fixed and a select may gain options but not lose them; a rename or removal is refused while any annotation records a value under that name, since values are stored by name. An object's attribute **values** are set from the editor's right rail, for the one selected object — on a tracked object a per-frame value goes on the keyframe at that frame and any other on the track. A new object starts with its label's defaults, and one the server refuses — a `required` value nobody has filled in — is set aside and named while everything else saves. Since iteration 57 the label form offers `required` too, and the server refuses it while an annotation has no value and there is no default |
| Image upload with content-addressed deduplication | **Done** |
| Annotation editor: rectangle, polygon, polyline, points, ellipse | **Done** |
| Selection, move, vertex editing, marquee | **Done** |
| Undo/redo, zoom/pan, keyboard-first workflow | **Done** — and an undo is now what gets saved: until iteration 53, deleting an object and undoing it before the next autosave still deleted it on the server |
| Autosave with crash recovery | **Done** in a browser, driven through a closed page, a dropped connection and a save that landed unheard; since iteration 55 one object the server refuses no longer fails every save after it, and since iteration 56 what never reached the server is offered back when the job is opened again. Desktop: the local server now keeps its port, so the page keeps its origin and its copy across a relaunch — verified with the packaged server and a persistent Chromium profile, not yet in the Tauri shell's own webview. (This row said Done through iteration 54 while the copy was never read back.) |
| Export: COCO, YOLO (detection + segmentation), Pascal VOC, CurveVision JSON | **Done** — and held to the readers that consume them: pycocotools for COCO (iteration 65); Datumaro, CVAT's own reader and Ultralytics' loader rules for the rest (iteration 66), which found every YOLO export refused by Ultralytics until then; and Ultralytics itself reads and trains on every YOLO export (iteration 67, `scripts/verify_ultralytics.py`), which found one more |
| Export: YOLO OBB, Pose and Classification — the other three Ultralytics tasks | **Done** — OBB imports too, and is the only YOLO variant that keeps a rotated box's angle |
| Export/import: KITTI, MOTChallenge, CVAT XML | **Done** — the robotics/driving convention, multi-object tracking with identity, and a two-way bridge to CVAT |
| Export: segmentation masks (indexed PNG) | **Done** — export only; a mask cannot be turned back into the polygons it came from |
| Import with append/replace conflict policy | **Done** — and since iteration 62 an import keeps what the file carries: attributes the label declares (the rest dropped and named), and a track as one track rather than a box per frame. Reachable from the task page's *Import annotations* panel since iteration 64, as well as the API, SDK and CLI |
| Docker Compose deployment | **Done** |
| Desktop application: zero-config local mode, packaged server, Tauri shell | **Done** |
| Annotate local folders in place, without copying | **Done** |
| Python SDK and CLI | **Done** |

**MVP is complete.** You can run CurveVision today — as a server or as a desktop
application — and produce a real dataset with it.

---

## Beta — collaboration, review, AI assistance

*A team can divide work, review it, and use models to go faster.*

| | Status |
| --- | --- |
| Roles and per-organization membership | **Done** — and run from the application: the *Workspace* page adds people by username or email, changes roles and removes them. Below the owner, a member manages only members ranked below them (CVAT's rule; until iteration 66 an admin could make themselves owner) |
| Job assignment and the review state machine | **Done** — and reachable: an annotator submits from the editor, and a reviewer accepts or sends the job back from the same rail. Sending it back **requires a reason**, which is filed as an issue on the job, so the annotator meets it on the page rather than being told only that the work was refused. A job is handed to an annotator or a reviewer from a picker on the task page, and can be unassigned again, and a named reviewer asks the My work page what is waiting on them rather than opening every task |
| Overlapping jobs reconciled on export (no duplicated objects at a job seam; track identity survives it) | **Done** |
| Issues and comment threads anchored to frames | **Done** — and reachable: the editor lists them, opens one on the current frame anchored to the selected object **or pinned to a point you click on the image**, replies on a thread, and resolves or reopens it |
| Annotation history | **Done** |
| `ModelProvider` abstraction and the HTTP inference contract | **Done** |
| Model predictions as accept/reject suggestions | **Done** — in bulk, or one at a time with *Next suggestion* (iteration 99), least confident first if you choose (iteration 100) |
| AI by API key (Claude, OpenAI, Gemini, xAI, OpenRouter, Mistral, Groq, Together, Ollama) | **In progress** — built and tested against fakes of each request shape (ADR 0010); not yet run against a real service. Boxes only |
| Adding a model from the application | **Done** — a Models page: paste an endpoint and its API key, *Connect* asks the endpoint what it serves (`GET <endpoint>/models`, which nothing called until iteration 61), and the model's kind and labels are filled in from the answer. A wrong key or a dead endpoint is reported before anything is saved. Driven end to end in a browser against a real model server, through to the key and the model's id arriving with an inference request |
| Dataset versions with immutable releases | **Done** — a release freezes its annotations (until iteration 66 it kept only a hash, and "exporting a release" read the current project); create, release and download any version in any format from the project page |
| REST API and API tokens | **Done** — tokens minted and revoked from the *Workspace* page |
| Webhooks with HMAC signing | **Done** — delivery is signed, and a failure that is worth retrying is retried with capped exponential backoff and jitter, up to 5 attempts. A 4xx is not retried: the receiver understood and said no, so repeating it cannot change the answer. A retry resends the same `delivery_id` and bytes, so a receiver can deduplicate. **Until iteration 96 no event was ever sent** — nothing queued a delivery — so this row was a false Done for a long time; events are now emitted and each one is tested arriving signed at a receiver, with a ping and a recent-deliveries list for integrators. Managed from the Workspace page since iteration 97 — add, choose events, *Send a test*, pause, delete, recent deliveries — driven in a browser against a receiver that checks every signature (`scripts/verify_webhooks.py`) |
| Video annotation | **Done** — a video task is annotatable; frames are served from chunks decoded one pass at a time (17× fewer decodes when stepping through frames; see the implementation plan for the measurements), the editor fetches a chunk rather than 36 frames, and **chunks are built when the video is uploaded** rather than by whoever opens the task first. A missing chunk still falls back to decoding one frame, so a frame is never unavailable, only slower |
| Track editing UI (keyframe timeline) | **Done** — the timeline shows every track's keyframes and where it is present, `,`/`.` step between them, `K` adds or removes a keyframe, `O` marks where the object leaves, and a keyframe can be **dragged along its lane** to another frame, keeping its geometry. A drop onto an occupied frame is refused rather than merged. A tracked object **moved on the canvas** becomes a keyframe on that frame, and deleting it deletes the track — until iteration 53, either one broke every save for the rest of the session |
| Intelligent scissors (edge-snapping boundaries) | **Done** — live-wire, implemented directly rather than by loading a ~10 MB OpenCV build; see [ADR 0009](./adr/0009-intelligent-scissors.md) |
| Mask brush tool | **Done** — a stroke paints a filled disc, dragging leaves a continuous line, right-click or Alt erases, `[`/`]` resizes, and painting into the current selection edits that mask instead of starting a new one. Erasing every pixel deletes the object rather than leaving the invalid empty mask the server would refuse to store. Driven end to end in a browser: a real stroke visibly paints the shapes layer, the resulting mask is stored, grown, shrunk and finally deleted through the same tool. Masks are no longer the one shape type this platform could carry but not create. |
| Skeleton / keypoint editing UI | **Done** — a tool that places a label's declared joints in order, skips the ones nobody can see rather than dropping them, and draws the bones. Verified end to end in a browser, through to the exported `yolo_pose` rows. Since iteration 68 a skeleton can also be **moved and its joints dragged** — until then both changed nothing that was drawn or saved — and a **tracked** skeleton is drawn, interpolated joint by joint and edited like any tracked object |
| Ground-truth quality reports | **Done** — a task can hold a ground-truth job; scoring an annotation job against it gives precision/recall/F1 per label plus classified conflicts (missing, extra, wrong label, poor overlap), and the editor shows the report beside the frames, where clicking a conflict seeks to it. A report records which version of the job it scored, so a stale one is marked stale rather than read as current. The comparison runs inline, and stays inline deliberately: Measured rather than assumed: 200,000 shapes a side over 10,000 frames of 20 objects each score in **4.4 seconds**, and 100,000 frames of two objects in 4.6 — see `tests/benchmarks/test_comparison_scale.py`. A ground-truth job is created from the task page, which also shows each job's latest F1 and marks a stale one |
| Cuboid (2D wireframe box) | **Done** — a two-stage tool draws the front face then a depth offset; the renderer draws it as 12 wireframe edges, never filled; CVAT XML exports and imports it using CVAT's own 16-attribute convention, so a box drawn here reads back as the same box in real CVAT |
| Frame tags in the editor | **Done** — iteration 102: the frame's tags shown in the right rail and over the canvas, added from the project's labels and removed, written through autosave's turn so a tag never races a shape save (`scripts/verify_frame_tags.py`). The server and every tag-carrying format had them since alpha; the editor did not. Where the rest of the editor stands against CVAT: [CVAT_PARITY.md](./CVAT_PARITY.md) |
| Resumable uploads | **Done** — `POST /tasks/{id}/uploads` declares a filename and size, `PATCH` appends chunks at a stated offset (a mismatch is a 409 naming the real one, so a retried chunk cannot duplicate bytes), and `POST .../complete` finalises through the same dedupe path a direct upload uses. Reachable from the SDK (`upload_resumable`), the CLI (`task upload-resumable`) and a task-page "Upload media" panel that sends a file at or over 20 MB in chunks with a progress bar and everything smaller in one request; resuming works after a crash or a page reload by re-selecting the same file |

**Beta's criteria are met.** Video annotation, the track timeline and webhook retries are
all Done and tested. Whether to *call* a release Beta is a judgement about maturity rather
than a checklist, and nobody has run this in anger yet — the honest position is that the work
Beta named is finished, and the label waits for use.

---

## 1.0 — a production-grade annotation platform

*An organization can run this for real work and sleep at night.*

| | Status |
| --- | --- |
| Redis-backed distributed rate limiting | **Done** — `rate_limit_backend = "redis"`, tested against a real Redis in CI |
| OpenTelemetry tracing | **Done** — requests, SQL, outbound HTTP and jobs, to any OTLP collector |
| Content scanning (ClamAV) | **Done** — `content_scanner = "clamd"`, tested against a real clamd in CI |
| OIDC single sign-on | **Done** — Keycloak, Okta, Entra ID, Google, Authentik…; driven in a browser in CI |
| SAML single sign-on | **Done** — iteration 91: SP-initiated Web SSO through python3-saml, assertions signed and checked, each sign-in tied to the browser tab that began it; tested against signed, forged, tampered, wrapped, misdirected, expired and unsolicited responses. Single logout not implemented |
| Kubernetes Helm chart | **Done** — `deploy/helm/curvevision`, linted and schema-validated, and installed into a live `kind` cluster and used on every CI run (iteration 83). That first install found the chart had never started: list settings set as text crashed every pod, and the worker sent and consumed no job — both fixed in iteration 85. Since iteration 93 it makes its own bucket on install (`storage.s3.createBucket`, on by default), and CI's S3 starts with none |
| Backup and restore tooling | **Done** — `curvevision-server backup` / `restore`, either shape, across databases, restored in CI |
| TypeScript client package | **Done** — `sdk/typescript` (`@curvevision/client`), typed from the server's schema and tested against a real server in CI. **Publishing to npm needs the maintainers' account**: a manual workflow is ready for an `NPM_TOKEN` |
| Additional formats: LabelMe, Open Images, TFRecord, Cityscapes | **Done** — all four both ways, each held in CI to a reader written by other people: **LabelMe (JSON)** (iteration 86) read and written by labelme's own code; **Cityscapes** (87) every label image identical to cityscapesScripts' own drawing, and read by Datumaro; **Open Images (CSV)** (88) read and written by Datumaro; **TFRecord** (89) written without TensorFlow, read by TensorFlow with the Object Detection API's own feature specification and by Datumaro. KITTI, MOTChallenge, CVAT XML and segmentation masks shipped ahead of this list |
| Datumaro bridge for the long tail of formats | **Done** — iteration 90 ([ADR 0011](./adr/0011-datumaro-bridge.md)): with the optional `datumaro` extra, fourteen more formats (ImageNet, CIFAR, MNIST, LFW, VGGFace2, WIDER FACE, DOTA, CamVid, Pascal VOC segmentation layouts, COCO panoptic, LabelMe 3.0, Datumaro's own). What each carries is measured by round-tripping every shape type through it, and re-measured in CI |
| An external security review | **Planned** — an *internal* review was done before 1.0 and is written up in [SECURITY_REVIEW.md](./SECURITY_REVIEW.md): four findings fixed (SSRF through user-supplied endpoints, memory exhaustion through import, archive path handling, and malformed uploads returning 500), six attack classes checked and found already defended, every importer fuzzed in CI, every route swept for access from another organization, and `pip-audit` and Bandit run with nothing that applies. It was done by the people who wrote the code, so it is not the independent review this row means, and this row stays **Planned** until one happens |

Backup/restore is documented, tested and restored in CI, so that half is met.

On the security review, this bar was **changed deliberately rather than quietly crossed**,
and the reasoning belongs in the open. The original wording said 1.0 waits on "a security
review" without saying by whom. What has happened is a thorough internal one
([SECURITY_REVIEW.md](./SECURITY_REVIEW.md)) — four real findings fixed, six attack classes
verified as already defended, every importer fuzzed, every route swept
for cross-organization access, external scanners run with nothing that applies. What has
not happened is an *independent* review, and no amount of our own testing converts into
one.

Two things pushed the decision to ship 1.0 anyway. The free audit programmes that would
provide an independent review — OSTIF, and an NLnet grant carrying a Radically Open
Security audit — fund software that people already depend on, so adoption has to come
first; waiting would mean waiting forever. And nothing here is hidden: [the security
policy](./SECURITY.md) and the review both state plainly, on the first screen, that no
outsider has looked at this code.

So: 1.0 means the feature set is complete, tested and supported. It does not mean the code
has been audited by anyone independent. Weigh that when deciding what data to put in it,
and see the *Known limitations* in [SECURITY.md](./SECURITY.md) for the rest.

---

## Future

Directions we believe in, without commitment:

* **Active learning** — rank unlabelled frames by model uncertainty, so annotation effort
  goes where it changes the model. *First step, iteration 100:* run a model over a job and
  review what it proposed **least confident first** — the suggestions panel's order for
  *Next suggestion*. Ranking frames nobody has run a model on yet is still to come.
* **Model-assisted labelling loops** — train on accepted work, re-run, measure whether
  suggestions are getting better. The `source` provenance chain (`model` →
  `model_corrected`) exists precisely to make this measurable.
* ~~**Interactive segmentation**~~ — shipped in iteration 98: the editor's *Outline* tool
  sends clicks to an `interactor` model and keeps its outline.
* **Dataset analytics** — annotation quality over time, inter-annotator agreement,
  per-annotator throughput and drift.
* **Distributed processing** — parallel frame extraction and export for very large datasets.
* **Offline desktop with sync** — annotate on a plane, reconcile on landing.
* **Advanced QA** — consensus scoring, honeypot frames, automatic reviewer assignment.
* **ML pipeline integrations** — export straight into a training job; import predictions
  back as suggestions.
* **Experiment tracking hooks** — link a dataset release to the runs trained on it, so
  "which data produced this model" has an answer.
* **3D / point cloud annotation** — a large piece of work, and honestly not close.

## The desktop application

A **Tauri v2 shell** that spawns the CurveVision server, packaged by PyInstaller as one
executable, and opens a window on it. Installing it requires no Python, no PostgreSQL, no
Redis and no object store.

**Working today**, verified end to end against the packaged binary:

| | Status |
| --- | --- |
| Zero-configuration local mode: app data dir, Alembic migration, one local account | **Done** |
| Handshake: loopback only, the same port each launch when it is free, fresh token per launch, previous one revoked | **Done** |
| Packaged server (~38 MB, ~1.5–2.1 s from spawn to handshake on Linux) | **Done** |
| Tauri shell: process supervision, no-sign-in token injection, native folder dialogs | **Done** |
| Annotating local folders in place, with nothing copied | **Done** |
| The editor served by the app itself, same-origin with its API | **Done** |
| Frontend reads the injected connection and skips sign-in | **Done** |
| Open-folder and choose-files flows wired to the shell's native pickers | **Done** — *Add media from this computer* and File ▸ Open Folder… call the folder picker; a second button calls the file picker for individual files, one `local-import` call per file, a failed one reported without aborting the rest |
| Installers built per platform in CI (`.deb`, `.rpm`, `.AppImage`, `.dmg`, NSIS `.exe`) | **Done, unsigned** — the `.deb` is installed and its server used on every run |
| Code signing for macOS and Windows | **Blocked** — needs the project's certificates |
| The real application driven in CI over WebDriver (Linux) | **Done** — it found that the shell's commands had never been granted, so the native pickers never worked in a built app; fixed in iteration 85. Since iterations 94–95 the native menu and the system's folder and file dialogs are driven too, at the keyboard (`xdotool`) |
| Auto-update | **Done, unreleased** — wired and tested to the refusal of a bad signature; real updates need the maintainers' key and a release |
| Pointing the desktop app at a shared team server | **Done** — the team server opens in a window of its own, with no access to the shell and none of this computer's credentials |

Explicitly **not** a second implementation of the product: the shell is ~450 lines of Rust
whose whole job is starting a child process and opening native dialogs. The editor, the API
and the exporters are the same code the server runs. See
[`desktop/`](../desktop/) and
[ARCHITECTURE.md § 1.1](./ARCHITECTURE.md#11-two-shapes-one-codebase).

Two numbers to keep honest: **1,460 lines added and 42 removed** across the four commits
that turned the server into a desktop application. Nothing was rewritten to get here,
because storage, jobs, the database dialect and the formats were already interfaces.

## What it does not do

Limitations belong in the same document as the plans, stated plainly, because a reader
deciding whether to adopt this needs them more than they need the roadmap.

* **No 3D or point-cloud annotation.** No LiDAR, no cuboids in 3D. Not close, and not
  planned for 1.0.
* **Fifteen dataset formats**, not thirty-three. COCO, YOLO (detection, segmentation, OBB,
  pose, classification), Pascal VOC, KITTI, MOTChallenge, CVAT XML, LabelMe, Cityscapes,
  Open Images, TFRecord, segmentation masks and
  the lossless native format, each declaring honestly what it can represent. The mature tool in this space ships 33 exporters; most of the remainder
  are single-dataset conventions (LFW, VGGFace2, Market-1501, ICDAR, WiderFace) that matter
  to whoever needs them and to nobody else. The registry takes plugins through entry points,
  so a ninth is an add-on rather than a fork.
* **S3-compatible object storage only.** MinIO, Ceph, Backblaze B2, AWS S3 and anything else
  speaking that API. **Azure Blob Storage and Google Cloud Storage are not supported**, and
  adding them means a new `Storage` implementation — a contained piece of work nobody has
  done yet.
* **No consensus or honeypot quality workflows.** Quality starts and ends with ground-truth
  comparison: one answer key per task, scored per job. Consensus scoring, honeypot frames and
  automatic reviewer assignment are under *Future*. Scoring runs inline and stays there: it
  was measured rather than guessed at, and the worst realistic ground truth finishes in a few
  seconds. The unused `quality` queue would have hidden the real cost, which was a quadratic
  matcher, not the request path.
* **No signed installers, and no published release.** CI builds an installer per platform
  (`.deb`, `.rpm`, `.AppImage`, `.dmg`, `.exe`) and keeps them as workflow artifacts, but
  they are unsigned: macOS makes a person open the app from System Settings, and Windows
  SmartScreen warns. Signing needs certificates the project does not have.
* **Young.** This has not been through years of production use across many organisations.
  Anyone choosing an annotation platform for critical work today should weigh that
  seriously — the README says so too, and it is the honest reason to prefer something older
  for that job.

## What we have decided against

Saying no is part of a roadmap:

* **A plugin marketplace.** Entry points for formats and providers are enough.
* **A bundled model zoo.** Model licenses are frequently more restrictive than the code
  around them; keeping weights on the operator's side of the boundary keeps the core
  unencumbered.
* **A hosted-only feature tier.** The core stays complete. Optional paid services would be
  infrastructure — managed hosting, support, hosted inference — never the ability to
  annotate.
* **Microservices.** The modular monolith holds until a module boundary demonstrably needs
  to become a network boundary. The interfaces are already the seams.

## Contributing to the roadmap

Open an issue describing the problem you have, not just the feature you want — the problem
is what tells us whether the feature is the right answer. Items marked **In Progress** are
the best places to help; see [CONTRIBUTING.md](./CONTRIBUTING.md).

# Security review — December 2026

This records a security review of CurveVision carried out before the 1.0 release, what it
tested, what it found, what was fixed, and what it could not establish.

## Read this first: what this review is not

[ROADMAP.md](./ROADMAP.md) says a release will not be called 1.0 until the project "has had
a security review". **This document does not discharge that clause.** It was produced by
the same party that wrote the code under review, and a review by the author is not an
independent one — the blind spots that put a bug in the code are the blind spots that miss
it on the way back through. Its value is narrower and real: it is a record of specific
attacks attempted against specific code, with the results, which is the thing an external
reviewer would otherwise spend their first days reconstructing.

Treat it as evidence about the code, not as an assurance about the project.

## Method

Each class below was investigated by reading the code path from the route inward, and, where
something looked wrong, by writing a test that performs the attack. A finding is only
recorded as fixed where a test fails against the unfixed code — every fix in this document
was confirmed that way, by reverting the fix and watching the specific checks fail.

Classes were chosen by what this product actually does: it accepts uploaded archives from
users, parses untrusted XML, fetches URLs that users supply, and signs download links.

## Findings

### 1. Server-side request forgery through user-supplied endpoints — **fixed**

`POST /models/discover`, model registration, and webhook delivery each take a URL from a
user and make the server request it. Nothing validated the address. An organization
maintainer could point any of the three at `http://169.254.169.254/...` — the cloud instance
metadata service, which hands out credentials to anything asking from inside the instance —
or at internal services the server can reach and the caller cannot. `/models/discover`
returns what it fetched (and reports failures as a 502 describing them), so it is an
exfiltrating SSRF rather than a blind one.

This matters most on a server hosting organizations that do not trust each other, where an
organization's own maintainer is exactly the person this should stop.

**Fixed** in `core/net.py`, applied wherever a user supplies the address. Link-local ranges are refused
unconditionally; private and loopback addresses are allowed by default and refused when
`outbound_allow_private` is off. Hostnames are resolved before judging, so
`metadata.google.internal` is refused too. Covered by `server/tests/test_outbound_addresses.py`.

**The first version of this fix was incomplete**, and was corrected before 1.0. Probing it
as an attacker would found that the metadata address got through when written as
IPv4-mapped, NAT64 or 6to4 IPv6, or with a trailing dot; that Alibaba Cloud's and Google
Cloud's IPv6 metadata addresses were not listed; that a malformed host raised an unhandled
error; and that a fourth caller had been missed. The Claude provider takes a `base_url` too,
never consulted the guard, and its SDK follows redirects by default, so an allowed host
could have redirected it anywhere. Each is a test now.

**Deliberately not closed: DNS rebinding.** See *Known limitations* in
[SECURITY.md](./SECURITY.md).

**Why private addresses are still allowed by default.** A model server at
`http://inference:8000` inside the cluster is the documented arrangement
([ADR 0005](./adr/0005-http-inference-contract.md)). A default that refused it would be a
default that gets turned off, and a control nobody runs protects nobody.

### 2. Memory exhaustion through annotation import — **fixed**

`POST /tasks/{id}/import` called `await file.read()` — the whole request body into memory,
whatever its size, before anything could object — and then decompressed archive members
with no limit either. `max_upload_bytes` was checked only on the media path, not this one.
A few megabytes of compressed zeros was enough to exhaust the process, which on a shared
server is a denial of service for everybody on it.

**Fixed** in two places, because they are two different holes: the route now reads the body
in 1 MiB chunks and abandons it past `max_import_bytes` (256 MiB), and `ZipImportSource`
refuses an archive whose members claim to expand past 2 GiB, checked on open before any
member is decompressed. Covered by `server/tests/test_import_limits.py`, including a check
that the refused archive is genuinely tiny, since that is the whole attack.

### 3. Windows drive letters passed the archive path check — **fixed**

`ZipImportSource` documented that it rejected "a path escaping the archive root (`../`, an
absolute path, a drive letter)". On a POSIX server it did not reject the drive letter:
`Path("C:/x").is_absolute()` is `False` and the path holds no `..`, so neither check saw
it, and `Path("C:\\Windows\\x")` is a *single* component, so none of them did.

Nothing writes a member to disk under its own name today, so this was a false claim in a
security comment rather than an exploitable bug — which is its own problem, because the next
person to add a write would have trusted it.

**Fixed**: separators are normalised and a drive letter is checked explicitly, in both
spellings.

## Checked and found properly defended

Recorded because knowing what was tested and found sound is as useful as the findings, and
because each of these is a place a later change could break something that currently holds.

| Class | Where | What is already there |
| --- | --- | --- |
| Zip-slip on import | `formats/io.py` | Members validated on open; nothing extracted to disk |
| Tar-slip on backup restore | `services/backup.py` | Never calls `extractall`; streams members through `storage.put` |
| Filesystem escape via storage keys | `storage/local.py` | `_path` resolves and refuses anything outside the root, unconditionally |
| XXE in annotation importers | `formats/cvat_xml.py`, `formats/voc.py` | Both parse with `defusedxml`; plain `ElementTree` is used only for writing |
| Image decompression bombs | Pillow | `MAX_IMAGE_PIXELS` left at Pillow's default, which warns and then raises |
| Signed download links | `api/v1/datasets.py` | HMAC; tampered, expired, other-export and other-user links all tested |

## Authorization, on every route

`server/tests/api/test_route_authorization.py` asks the application for its own route table
and calls all of it, so a route added later without a check fails on the day it is added:

* **Signed out**: every route answers 401 except a short list, each with its reason.
* **From another organization**: every route naming a resource refuses with 403 or 404, given
  real ids belonging to somebody else. A control confirms their owner can reach them.
* **A foreign id under your own parent** (another team's label under your project): 404.
* **Lists, and creates that name an organization in a query or body**: nothing leaks.

No hole was found. The sweep was checked by removing four ownership checks and confirming it
named the routes each one exposed. It proves isolation *between* organizations; what each
role may do *within* one is covered by the policy tests, not by a sweep.

## External tooling

Run against the tree as it stands, because a review by the author needs tools that are not.

| Tool | What it covers | Result |
| --- | --- | --- |
| `pip-audit` | Python dependencies against the OSV database | One finding: `pillow` 13.0.0, CVE-2026-137940 |
| Bandit | Python static analysis for security defects | **0 high, 0 medium**, 9 low across 23,107 lines |
| `npm audit` | JavaScript dependencies, both packages | **0 vulnerabilities** |
| CodeQL | Static analysis, on every push and weekly | Already in CI (`.github/workflows/codeql.yml`) |
| Trivy, Scorecard, Sigstore, SBOM | Container, supply chain, provenance | Already in CI |
| Semgrep | Static analysis | **Not run** — its rule registry was unreachable from the review environment. CodeQL covers the same ground and runs continuously |

**On the Pillow CVE: this project is not exposed.** CVE-2026-137940 is an integer overflow
in Pillow's `ImageMath` module, reached by dividing `INT32_MIN` by `-1` (CWE-190, CVSS
~4.7, rated not automatable). There is no fixed release — 13.0.0 is the newest. But
CurveVision imports `Image`, `ImageOps` and `ImageDraw` and **never `ImageMath`**, which
only evaluates expressions explicitly handed to it and is not reachable from decoding an
uploaded file. Recorded here rather than silently dismissed, so the next person who runs a
scanner finds the reasoning instead of repeating the work — and so that it is revisited if
anything ever does import `ImageMath`. `security.yml` exempts this one advisory by
its id, and `server/tests/test_unreachable_advisories.py` fails if anything starts using it.

The low-severity Bandit findings are things like `random.uniform` for retry jitter, which
carries a comment saying it is deliberately not cryptographic.

## Dependency advisories, as of this review

Every advisory open against the project at the time of review was resolved by updating:
`cross-spawn` (GHSA-w3gc-668g-rf8f and two others, critical, command injection on Windows),
`minimatch` (GHSA-cf2h-pxjq-68xw, high), `vite` (GHSA-p4f5-76q4-ffq7, critical, dev-server
RCE), and `postcss-selector-parser` (CVE-2026-104844). `npm audit` reports zero
vulnerabilities across `web` and `sdk/typescript` after the update.

Worth being precise about severity: all four lived in the **build and lint toolchain**, not
in anything the server runs or a browser is served. The Vite dev-server RCE affects a
contributor running `npm run dev` on a network-exposed interface; it is not a hole in a
deployed CurveVision. That is a materially better position than the advisory count suggests,
and it is not the same as "there was nothing to fix".

### 4. A malformed upload was a 500, not a 422 — **fixed**

Found by fuzzing rather than by reading: 2,148 malformed archives, 179 against each of the
twelve importable formats, built from hostile payloads, from archives corrupted byte-by-byte
under a fixed seed, and from archives truncated at four points. Nineteen produced a 500 —
`coco` 8, `cvat_xml` 6, `voc` 4, `mot` 1.

`fmt.import_(source, context)` had no error handling, so whatever a hand-written reader
raised reached the catch-all handler. Nothing leaked: that handler returns a generic message
and logs the detail. But a caller who picked the wrong format was told "an unexpected error
occurred" rather than that their file is malformed, and every bad upload wrote an
`unhandled exception` into the error log — which is where a real incident is supposed to
stand out. Filling that log with ordinary bad input is a small security problem in itself.

**Fixed** by wrapping the parse and returning a 422 naming the format that was tried, with
the real exception still logged at warning so a reader that breaks on a *valid* file is not
hidden. `server/tests/test_import_fuzz.py` holds all twelve formats to it, and runs in the
normal suite rather than as separate infrastructure.

Worth recording what this showed about the readers: they are better than expected. COCO
already handles malformed JSON gracefully, reporting it in `warnings`. What reached a 500
was mostly the *container* breaking underneath them — a truncated or partially-overwritten
upload — not the parsing logic.

## What this review did not cover

* **Anything requiring a live deployment**: TLS configuration, reverse-proxy header
  handling, rate-limiting under real concurrency, container escape.
* **Cryptographic review** of the HMAC link scheme and the SAML request-ID construction
  beyond reading them.
* **The desktop shell's Rust surface** and the Tauri IPC boundary.
* **Dependency supply chain** beyond advisory status — no review of what the dependencies
  themselves do.
* **Coverage-guided fuzzing.** The fuzzing above is seeded mutation over hostile payloads,
  not coverage-guided (Atheris or similar), which explores deeper paths. It was chosen
  because it needs no new dependency and runs in the ordinary suite; a coverage-guided pass
  over the same readers would be worth doing and would likely find more.

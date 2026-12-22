"""Malformed archives, fed to every importer that will take one.

An import is the one place where a stranger's file is parsed by this server. Twelve
formats read zip, XML, JSON, CSV and TFRecord, and every test they had fed them files
this project had just written. Nothing established what happens to a file that is
truncated, lying about its own structure, or simply not what it claims to be.

The contract being held here is the route's, not the parser's: a bad file is the caller's
mistake, so it must come back as a 4xx saying so. A 500 would be wrong twice over -- the
person who uploaded it cannot tell they picked the wrong format, and every malformed file
writes an `unhandled exception` into the error log, which is where a real incident is
supposed to stand out.

The mutations are deterministic (one fixed seed) so a failure here is reproducible rather
than a thing that happened once on someone's branch.
"""

from __future__ import annotations

import io
import random
import zipfile

import pytest

from curvevision.formats.registry import all_formats
from tests.api.test_collaboration import make_task

#: Fixed, so the suite fuzzes the same archives on every run and a failure can be chased.
SEED = 20261222

IMPORTABLE = sorted(fmt.id for fmt in all_formats() if fmt.capabilities.supports_import)

#: Member names the readers look for, so a mutation lands on a path a parser will open
#: rather than on a file it ignores. Drawn from what each reader globs for.
PLAUSIBLE_NAMES = [
    "annotations.xml",
    "annotations/instances_default.json",
    "annotations.json",
    "labels/frame_000.txt",
    "data.csv",
    "gt/gt.txt",
    "label_map.pbtxt",
    "Annotations/frame_000.xml",
    "frame_000.json",
    "obj_train_data/frame_000.txt",
    "manifest.json",
]

#: Payloads chosen for the failure each one provokes in a hand-written parser: a number
#: that is not one, a structure that ends early, a field that is the wrong type.
HOSTILE_PAYLOADS = [
    b"",
    b"\x00" * 64,
    b"not json, not xml, not anything",
    b"{",
    b"{}",
    b'{"images": null, "annotations": null}',
    b'{"images": [{"id": "not-an-int"}], "annotations": [{"bbox": "nope"}]}',
    b"<?xml version='1.0'?><annotations>",
    b"<?xml version='1.0'?><annotations><image id='x' width='y'/></annotations>",
    b"0 nan nan nan nan\n",
    b"0 1e400 -1e400 0 0\n",
    b"-1 -1 -1 -1 -1 -1 -1 -1 -1\n",
    b"\xff\xfe\x00\x00 invalid utf-16 surrogate",
    b"a,b,c\n1,2\n",
    "日本語,ünïcödé,\x00\x01\x02".encode(),
]


def _archive(members: dict[str, bytes]) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_DEFLATED) as bundle:
        for name, payload in members.items():
            bundle.writestr(name, payload)
    return buffer.getvalue()


def _hostile_archives() -> list[tuple[str, bytes]]:
    """One archive per (name, payload) pair, plus a few shaped to break the container."""
    cases: list[tuple[str, bytes]] = []
    for name in PLAUSIBLE_NAMES:
        for index, payload in enumerate(HOSTILE_PAYLOADS):
            cases.append((f"{name}:{index}", _archive({name: payload})))

    rng = random.Random(SEED)
    # A valid-looking archive whose bytes have been corrupted after the fact: the central
    # directory still parses, individual members do not decompress to what they claim.
    base = _archive({"annotations.xml": b"<annotations><image id='0'/></annotations>" * 4})
    for attempt in range(8):
        corrupted = bytearray(base)
        for _ in range(6):
            corrupted[rng.randrange(len(corrupted))] = rng.randrange(256)
        cases.append((f"corrupted:{attempt}", bytes(corrupted)))

    # Truncated at several points, including mid-header.
    for fraction in (0.1, 0.4, 0.75, 0.95):
        cases.append((f"truncated:{fraction}", base[: int(len(base) * fraction)]))

    cases.append(("empty-archive", _archive({})))
    cases.append(("not-a-zip", b"This is plainly not a zip file at all."))
    return cases


HOSTILE = _hostile_archives()


@pytest.mark.parametrize("format_id", IMPORTABLE)
async def test_no_malformed_archive_makes_the_server_fail(owner, project, format_id) -> None:
    """Every importer, every hostile archive: a 4xx, never a 5xx.

    One test per format rather than one per archive, because the point is the format's
    whole surface and a failure should name the format a maintainer has to go and read.
    """
    task, _jobs = await make_task(owner, project)
    failures: list[str] = []

    for label, payload in HOSTILE:
        try:
            response = await owner.post(
                f"/api/v1/tasks/{task['id']}/import?format={format_id}",
                files={"file": ("import.zip", io.BytesIO(payload), "application/zip")},
            )
        except Exception as exc:
            # Starlette's server-error middleware sends the 500 and then re-raises so the
            # ASGI server can log it, and httpx's in-process transport lets that through.
            # A real client gets the 500; here the exception itself arrives. Same defect.
            failures.append(f"{label} -> {type(exc).__name__}: {exc}")
            continue
        if response.status_code >= 500:
            failures.append(f"{label} -> {response.status_code}")

    assert not failures, (
        f"{format_id}: {len(failures)} of {len(HOSTILE)} malformed archives produced a 5xx "
        f"(first few: {failures[:5]})"
    )


async def test_a_corrupted_archive_is_told_it_is_malformed(owner, project) -> None:
    """Not merely "no 5xx": the caller has to learn what to do about it.

    A truncated or corrupted upload is the realistic case -- the readers themselves cope
    with a lot of nonsense *inside* a readable archive, reporting it in `warnings`, and
    what reached the 500 was mostly the container being broken underneath them.

    The likeliest cause after that is the wrong format picked from the dropdown, so the
    message names the format that was tried.
    """
    task, _jobs = await make_task(owner, project)
    # The central directory still says `annotations.json`; the local header no longer
    # agrees, which is what a partially-overwritten or truncated upload looks like.
    archive = bytearray(_archive({"annotations.json": b'{"images": []}'}))
    archive[archive.index(b"annotations.json")] = ord("Y")
    response = await owner.post(
        f"/api/v1/tasks/{task['id']}/import?format=coco",
        files={"file": ("import.zip", io.BytesIO(bytes(archive)), "application/zip")},
    )
    assert response.status_code == 422, response.text
    assert "could not be read as" in response.text
    assert "COCO" in response.text


async def test_a_valid_import_is_not_swallowed_by_the_guard(owner, project) -> None:
    """The catch around `import_` is broad, so this is what stops it hiding success."""
    task, _jobs = await make_task(owner, project)
    coco = (
        b'{"images": [{"id": 1, "file_name": "frame_000.png", "width": 64, "height": 64}],'
        b' "annotations": [], "categories": [{"id": 1, "name": "car"}]}'
    )
    response = await owner.post(
        f"/api/v1/tasks/{task['id']}/import?format=coco",
        files={
            "file": (
                "import.zip",
                io.BytesIO(_archive({"annotations.json": coco})),
                "application/zip",
            )
        },
    )
    assert response.status_code == 200, response.text

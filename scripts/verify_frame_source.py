#!/usr/bin/env python3
"""Name the file the frame on screen came from, in the real editor.

    python scripts/verify_frame_source.py

The frame bar said `3 / 120` and nothing else, so an annotator who found a bad image could
not say which one it was. `GET /tasks/{id}/frames/{n}` had carried the name since the first
release and had no caller. This drives Chromium against the real server and checks:

1. the bar names the file the first frame came from;
2. stepping a frame names the next file -- not the same one again;
3. a long name is elided in the bar but whole in the tooltip;
4. the tooltip gives that frame's own pixel size, not the task's first image's;
5. in a job that does not start at frame 0, the tooltip names the task-wide frame, while
   the bar still counts from 1 within the job;
6. a job that does start at 0 does not say it, because there it would be noise.

**The fixture is the check.** The five files are named so that showing the wrong one is
visible (`alpha-one`, `bravo-two`, ...) rather than an off-by-one hidden among `00.png`,
`01.png`; one of them is a different size so the dimensions cannot be the first image's
read twice; and `segment_size=3` splits the task into two jobs so the job-relative and
task-wide frame numbers genuinely differ.

Needs the built web application (`npm --prefix web run build`) and a Chromium.
"""

from __future__ import annotations

import io
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from screenshot import api, find_chromium
from verify_workspace import PASSWORD, anonymous, start_web_server

#: The multiplication sign the editor renders between the dimensions. Written as an
#: escape so `ruff`'s ambiguous-character rule does not have to be silenced, and so it
#: is obvious that an ASCII "x" here would not match what the page shows.
TIMES = "\u00d7"

LONG_NAME = "charlie-three-with-a-very-long-descriptive-name.png"

#: (file name, width, height). Frame N comes from entry N.
FILES: list[tuple[str, int, int]] = [
    ("alpha-one.png", 320, 200),
    ("bravo-two.png", 320, 200),
    (LONG_NAME, 320, 200),
    # Deliberately a different size: the tooltip must read this frame's own dimensions.
    ("delta-four.png", 640, 400),
    ("echo-five.png", 320, 200),
]
SEGMENT = 3


def png_bytes(width: int, height: int, shade: int) -> bytes:
    from PIL import Image

    buffer = io.BytesIO()
    Image.new("RGB", (width, height), (shade, 60, 120)).save(buffer, format="PNG")
    return buffer.getvalue()


def main() -> int:
    from playwright.sync_api import TimeoutError as PlaywrightTimeout
    from playwright.sync_api import sync_playwright

    failures: list[str] = []

    def check(condition: bool, passed: str, failed: str) -> None:
        if condition:
            print(f"  ok   {passed}")
        else:
            failures.append(failed)
            print(f"  FAIL {failed}")

    with tempfile.TemporaryDirectory(prefix="curvevision-frame-source-") as workdir:
        server, base = start_web_server(Path(workdir))
        try:
            anonymous(
                base,
                "/auth/register",
                {"username": "rae", "email": "rae@example.com", "password": PASSWORD},
            )
            session = anonymous(base, "/auth/login", {"identifier": "rae", "password": PASSWORD})
            token = session["access_token"]
            org = api(base, token, "/organizations", {"slug": "lab", "name": "Lab"})
            project = api(
                base,
                token,
                "/projects",
                {
                    "organization_id": org["id"],
                    "slug": "survey",
                    "name": "Survey",
                    "labels": [{"name": "car", "color": "#ef4444"}],
                },
            )
            task = api(
                base,
                token,
                "/tasks",
                {
                    "project_id": project["id"],
                    "name": "Survey",
                    "media_kind": "image",
                    "segment_size": SEGMENT,
                },
            )
            for index, (name, width, height) in enumerate(FILES):
                api(
                    base,
                    token,
                    f"/tasks/{task['id']}/assets",
                    files=png_bytes(width, height, 20 * index),
                    filename=name,
                    content_type="image/png",
                )
            jobs = sorted(
                api(base, token, f"/tasks/{task['id']}/jobs"), key=lambda job: job["start_frame"]
            )
            if len(jobs) < 2:
                print(f"  FAIL the fixture did not split into two jobs: {len(jobs)}")
                return 1

            with sync_playwright() as p:
                launch: dict[str, object] = {"headless": True}
                if (chromium := find_chromium()) is not None:
                    launch["executable_path"] = chromium
                browser = p.chromium.launch(**launch)
                context = browser.new_context(viewport={"width": 1400, "height": 900})
                context.add_init_script(
                    f"localStorage.setItem('curvevision.access', {json.dumps(token)});"
                    "localStorage.setItem('curvevision.refresh', "
                    f"{json.dumps(session['refresh_token'])});"
                )
                page = context.new_page()
                raised: list[str] = []
                page.on("pageerror", lambda exc: raised.append(str(exc)))

                def open_job(job: dict[str, object]) -> None:
                    page.goto(f"{base}/jobs/{job['id']}", wait_until="networkidle")
                    page.wait_for_selector("canvas", timeout=60_000)
                    # Wait for the element itself, never for the value being asserted.
                    try:
                        page.wait_for_selector("[data-frame-source]", timeout=20_000)
                    except PlaywrightTimeout:
                        failures.append("the frame bar never rendered a source at all")
                        print("  FAIL the frame bar never rendered a source at all")

                def settle(expected: str, *, differs_from: str | None = None) -> bool:
                    """Wait for the bar to name `expected` (or anything but `differs_from`).

                    A timeout is recorded as a failure and the run carries on. Letting
                    Playwright raise would end the run at the first wrong frame and print a
                    stack trace in place of the nine other checks -- which is how a wrong
                    queue buried four real failures in iteration 47.
                    """
                    if differs_from is not None:
                        script = (
                            "name => {"
                            "  const el = document.querySelector('[data-frame-source]');"
                            "  return el && el.getAttribute('data-frame-source') !== name;"
                            "}"
                        )
                        arg, described = differs_from, f"anything but {differs_from!r}"
                    else:
                        script = (
                            "name => {"
                            "  const el = document.querySelector('[data-frame-source]');"
                            "  return el && el.getAttribute('data-frame-source') === name;"
                            "}"
                        )
                        arg, described = expected, repr(expected)
                    try:
                        page.wait_for_function(script, arg=arg, timeout=15_000)
                        return True
                    except PlaywrightTimeout:
                        shown = read()[0]
                        failures.append(f"the bar never became {described}; it showed {shown!r}")
                        print(f"  FAIL the bar never became {described}; it showed {shown!r}")
                        return False

                def read() -> tuple[str, str, str]:
                    """(name attribute, visible label, tooltip) -- "" for anything absent.

                    Read defensively: on a build where the bar never renders, a direct
                    `get_attribute` raises a Playwright timeout and buries every other
                    failure in this run under one stack trace.
                    """
                    found = page.query_selector("[data-frame-source]")
                    if found is None:
                        return "", "", ""
                    return (
                        found.get_attribute("data-frame-source") or "",
                        (found.inner_text() or "").strip(),
                        found.get_attribute("title") or "",
                    )

                # ---------------------------------------------------- the first job
                open_job(jobs[0])
                name, label, title = read()
                check(
                    name == FILES[0][0] and label == FILES[0][0],
                    f"the bar names the first frame's file ({FILES[0][0]})",
                    f"frame 0 named {name!r}, shown as {label!r}",
                )
                check(
                    f"320{TIMES}200" in title,
                    "the tooltip gives the frame's pixel size",
                    f"frame 0 tooltip {title!r}",
                )
                check(
                    "of the task" not in title,
                    "a job starting at frame 0 does not restate the frame number",
                    f"frame 0 tooltip {title!r}",
                )

                page.keyboard.press("ArrowRight")
                settle(FILES[1][0], differs_from=FILES[0][0])
                name, label, title = read()
                check(
                    name == FILES[1][0],
                    f"stepping a frame names the next file ({FILES[1][0]})",
                    f"frame 1 named {name!r}",
                )

                page.keyboard.press("ArrowRight")
                settle(LONG_NAME)
                name, label, title = read()
                check(
                    label != LONG_NAME and "…" in label and len(label) < len(LONG_NAME),
                    "a long name is elided in the bar",
                    f"long name shown in full as {label!r}",
                )
                check(
                    LONG_NAME in title,
                    "the whole long name is in the tooltip",
                    f"long-name tooltip {title!r}",
                )

                # ---------------------------------------------------- the second job
                open_job(jobs[1])
                settle(FILES[SEGMENT][0])
                name, label, title = read()
                check(
                    name == FILES[SEGMENT][0],
                    f"the second job's first frame names its own file ({FILES[SEGMENT][0]})",
                    f"frame {SEGMENT} named {name!r}",
                )
                check(
                    f"640{TIMES}400" in title,
                    "the tooltip gives that frame's size, not the first image's",
                    f"frame {SEGMENT} tooltip {title!r}",
                )
                check(
                    f"frame {SEGMENT + 1} of the task" in title,
                    "the tooltip names the task-wide frame in a job that starts later",
                    f"frame {SEGMENT} tooltip {title!r}",
                )
                counter = (
                    page.query_selector("footer span.tabular-nums").inner_text()
                    if page.query_selector("footer span.tabular-nums")
                    else ""
                )
                check(
                    counter.strip().startswith("1 /"),
                    "the bar still counts from 1 within the job",
                    f"counter {counter!r}",
                )

                check(not raised, "no page errors", f"page errors: {raised}")
                browser.close()
        finally:
            server.terminate()

    print("PASS" if not failures else f"FAIL ({len(failures)})")
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())

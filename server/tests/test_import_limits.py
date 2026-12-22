"""What an uploaded annotation archive is not allowed to do to the server.

An import is read whole into memory and parsed, so the two things that matter are how
large the upload may be and how large it may claim to become once decompressed. Before
these limits existed a few megabytes of compressed zeros could exhaust the process.
"""

from __future__ import annotations

import io
import zipfile

import pytest

from curvevision.formats.io import MAX_IMPORT_EXPANDED_BYTES, ZipImportSource


def _zip(members: dict[str, bytes], *, compress: bool = True) -> bytes:
    buffer = io.BytesIO()
    mode = zipfile.ZIP_DEFLATED if compress else zipfile.ZIP_STORED
    with zipfile.ZipFile(buffer, "w", compression=mode) as archive:
        for name, data in members.items():
            archive.writestr(name, data)
    return buffer.getvalue()


class TestTheZipBomb:
    def test_an_archive_claiming_to_expand_past_the_limit_is_refused(self) -> None:
        """Refused on open, before a single member is decompressed."""
        with pytest.raises(ValueError, match="Refusing to read an archive"):
            ZipImportSource(_zip({"annotations.xml": b"\0" * 2048}), max_expanded_bytes=1024)

    def test_the_refusal_says_what_it_measured(self) -> None:
        with pytest.raises(ValueError, match="expands to 2048 bytes"):
            ZipImportSource(_zip({"a.xml": b"\0" * 2048}), max_expanded_bytes=1024)

    def test_the_total_is_across_members_not_each_one(self) -> None:
        """Ten members under the limit individually, over it together."""
        members = {f"frame_{index}.xml": b"\0" * 200 for index in range(10)}
        with pytest.raises(ValueError, match="expands to 2000 bytes"):
            ZipImportSource(_zip(members), max_expanded_bytes=1024)

    def test_a_real_annotation_archive_is_not_refused(self) -> None:
        source = ZipImportSource(_zip({"annotations.xml": b"<annotations/>"}))
        assert source.read("annotations.xml") == b"<annotations/>"

    def test_the_shipped_limit_is_what_the_route_relies_on(self) -> None:
        # A number a future edit could lower to nothing without a test noticing.
        assert MAX_IMPORT_EXPANDED_BYTES == 2 * 1024 * 1024 * 1024

    def test_compression_ratio_is_what_makes_this_worth_checking(self) -> None:
        """The archive this refuses is small: that is the whole attack."""
        bomb = _zip({"a.xml": b"\0" * (4 * 1024 * 1024)})
        assert len(bomb) < 16 * 1024, "a megabytes-of-zeros archive should be tiny"
        with pytest.raises(ValueError, match="expands to"):
            ZipImportSource(bomb, max_expanded_bytes=1024 * 1024)


class TestUnsafeMemberPaths:
    @pytest.mark.parametrize(
        "name",
        [
            "../../../etc/cron.d/x",
            "a/../../b.xml",
            "/etc/passwd",
            "C:/Windows/System32/x.xml",
            "C:\\Windows\\x.xml",
        ],
    )
    def test_a_path_leaving_the_archive_root_is_refused(self, name: str) -> None:
        with pytest.raises(ValueError, match="unsafe archive path"):
            ZipImportSource(_zip({name: b"x"}))

    def test_an_ordinary_nested_path_is_fine(self) -> None:
        source = ZipImportSource(_zip({"Annotations/frame_000.xml": b"x"}))
        assert source.names() == ["Annotations/frame_000.xml"]


class TestTheRouteItself:
    """The limits above are only useful if the route applies them to a real request."""

    async def test_an_oversized_archive_is_refused_by_the_route(
        self, owner, project, settings
    ) -> None:
        """The body is read in chunks and abandoned once it passes the limit, so the
        server never holds the whole of an upload it was always going to reject."""
        from tests.api.test_collaboration import make_task

        settings.max_import_bytes = 4096
        task, _jobs = await make_task(owner, project)

        payload = io.BytesIO(_zip({"annotations.xml": b"<annotations/>" * 2000}, compress=False))
        response = await owner.post(
            f"/api/v1/tasks/{task['id']}/import?format=curvevision",
            files={"file": ("import.zip", payload, "application/zip")},
        )
        assert response.status_code == 422, response.text
        assert "larger than 4096 bytes" in response.text

    async def test_an_archive_under_the_limit_still_reaches_the_importer(
        self, owner, project, settings
    ) -> None:
        """The guard must not be the reason every import fails: a 422 complaining about
        the format means the bytes arrived and the reader got them."""
        from tests.api.test_collaboration import make_task

        settings.max_import_bytes = 1024 * 1024
        task, _jobs = await make_task(owner, project)

        payload = io.BytesIO(_zip({"annotations.xml": b"<annotations/>"}))
        response = await owner.post(
            f"/api/v1/tasks/{task['id']}/import?format=curvevision",
            files={"file": ("import.zip", payload, "application/zip")},
        )
        assert "larger than" not in response.text

"""Concrete sinks and sources: zip archives and in-memory maps."""

from __future__ import annotations

import io
import zipfile
from pathlib import Path, PurePosixPath

from curvevision.formats.base import FrameRecord

#: Already-compressed image formats: deflating them again costs CPU and saves nothing.
_STORED_SUFFIXES = (".jpg", ".jpeg", ".png", ".webp", ".gif", ".avif", ".heic", ".mp4", ".webm")


class ZipExportSink:
    """Streams format output into a zip archive.

    In memory by default. Given ``path``, the archive is written to that file instead, and
    images given as files (``FrameRecord.media_path``) are streamed into it from disk, so
    an export's memory stays flat however many gigabytes of images it carries. ``close``
    then returns ``b""``; the archive is the file.
    """

    def __init__(self, path: Path | None = None) -> None:
        self._path = path
        self._buffer: io.BytesIO | None = None if path is not None else io.BytesIO()
        target: Path | io.BytesIO = path if path is not None else self._buffer  # type: ignore[assignment]
        self._zip = zipfile.ZipFile(
            target, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6, allowZip64=True
        )
        self._closed = False

    def write(self, path: str, data: bytes | str) -> None:
        payload = data.encode("utf-8") if isinstance(data, str) else data
        self._zip.writestr(path, payload, compress_type=_compression(path))

    def write_file(self, path: str, source: Path) -> None:
        self._zip.write(source, arcname=path, compress_type=_compression(path))

    def write_media(self, path: str, frame: FrameRecord) -> None:
        if frame.media_path is not None:
            self._zip.write(frame.media_path, arcname=path, compress_type=_compression(path))
        elif frame.media is not None:
            self.write(path, frame.media)

    def close(self) -> bytes:
        if not self._closed:
            self._zip.close()
            self._closed = True
        return self._buffer.getvalue() if self._buffer is not None else b""

    def __enter__(self) -> ZipExportSink:
        return self

    def __exit__(self, *_exc: object) -> None:
        if not self._closed:
            self._zip.close()
            self._closed = True


class MemoryExportSink:
    """Collects output into a dict. Used by tests and by format round-trip checks."""

    def __init__(self) -> None:
        self.files: dict[str, bytes] = {}

    def write(self, path: str, data: bytes | str) -> None:
        self.files[path] = data.encode("utf-8") if isinstance(data, str) else data

    def write_file(self, path: str, source: Path) -> None:
        self.files[path] = source.read_bytes()

    def write_media(self, path: str, frame: FrameRecord) -> None:
        media = frame.read_media()
        if media is not None:
            self.files[path] = media


def _compression(path: str) -> int:
    return zipfile.ZIP_STORED if path.lower().endswith(_STORED_SUFFIXES) else zipfile.ZIP_DEFLATED


#: The most an uploaded archive may claim to expand to, across all its members. An
#: annotation archive is text and a few label images: the largest this project writes for
#: 100,000 frames is comfortably under a gigabyte, so two is generous. Without a cap, a
#: small archive of compressible zeros expands until the process is killed -- the oldest
#: denial of service there is against anything that accepts a zip.
MAX_IMPORT_EXPANDED_BYTES = 2 * 1024 * 1024 * 1024


def _unsafe_member(name: str) -> bool:
    """Whether an archive member's path tries to leave the archive root.

    A Windows drive letter is checked explicitly: on a POSIX server `Path("C:/x")` is not
    absolute and has no `..`, so neither of the other two checks sees it. Nothing here
    writes a member to disk by its own name today, but importers join these names, and the
    check costs nothing next to the cost of being wrong later.
    """
    # Backslashes first: on a POSIX server `Path("C:\\Windows\\x")` is a single component,
    # so every check below would see one harmless-looking name. A zip writer is free to use
    # either separator, and an attacker certainly is.
    normalized = name.replace("\\", "/")
    if normalized.startswith("/"):
        return True
    parts = PurePosixPath(normalized).parts
    if ".." in parts or PurePosixPath(normalized).is_absolute():
        return True
    # A Windows drive letter: "C:" or "C:/..." -- not absolute on POSIX and holding no "..",
    # so nothing above catches it.
    head = parts[0] if parts else ""
    return len(head) >= 2 and head[1] == ":" and head[0].isalpha()


class ZipImportSource:
    """Reads a format's input from a zip archive.

    Archive members are validated on open: a path escaping the archive root (``../``, an
    absolute path, a Windows drive letter) is rejected rather than trusted, because
    importers pass these names to path-joining code. The archive's declared expanded size
    is checked at the same time, so a zip bomb is refused before a member is decompressed
    rather than while the process runs out of memory.
    """

    def __init__(self, data: bytes, *, max_expanded_bytes: int = MAX_IMPORT_EXPANDED_BYTES) -> None:
        self._zip = zipfile.ZipFile(io.BytesIO(data))
        self._names = [name for name in self._zip.namelist() if not name.endswith("/")]
        for name in self._names:
            if _unsafe_member(name):
                raise ValueError(f"Refusing to read unsafe archive path: {name!r}")
        # `file_size` is the central directory's own claim, so a lying header is not
        # believed either way: a member that claims to be small and is not would still be
        # read in full, which is why `read` checks the member it is about to decompress.
        expanded = sum(info.file_size for info in self._zip.infolist())
        if expanded > max_expanded_bytes:
            raise ValueError(
                f"Refusing to read an archive that expands to {expanded} bytes; "
                f"the limit is {max_expanded_bytes}"
            )
        self._max_expanded_bytes = max_expanded_bytes

    def names(self) -> list[str]:
        return list(self._names)

    def read(self, path: str) -> bytes:
        info = self._zip.getinfo(path)
        if info.file_size > self._max_expanded_bytes:
            raise ValueError(
                f"Refusing to read {path!r}: it expands to {info.file_size} bytes, "
                f"over the limit of {self._max_expanded_bytes}"
            )
        return self._zip.read(path)

    def exists(self, path: str) -> bool:
        return path in self._names


class MemoryImportSource:
    """A dict-backed source, for tests and for single-file imports."""

    def __init__(self, files: dict[str, bytes]) -> None:
        self.files = files

    def names(self) -> list[str]:
        return sorted(self.files)

    def read(self, path: str) -> bytes:
        return self.files[path]

    def exists(self, path: str) -> bool:
        return path in self.files

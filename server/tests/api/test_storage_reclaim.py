"""Transient storage a long-running server never got back.

Two objects are written for one reader and then wanted by nobody: a finished export's
archive, whose download link lasts ten minutes, and an abandoned resumable upload's
partial bytes, which completing or aborting would have removed but which a browser closed
mid-upload leaves behind. Until `storage.reclaim` existed nothing deleted either, so a
team exporting every morning grew its storage by a whole copy of the dataset a day.

Each "it is reclaimed" test here is paired with a control that is too young to reclaim, in
the same database, in the same sweep. Without the control the assertion passes just as
happily against a sweep that deletes everything it can see.
"""

from __future__ import annotations

import io
import uuid
from datetime import timedelta
from typing import Any

import pytest
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from curvevision.core.config import Settings
from curvevision.core.db import utcnow
from curvevision.domain.enums import BackgroundTaskState
from curvevision.domain.media import UploadSession
from curvevision.domain.system import BackgroundTask
from curvevision.jobs.tasks import reclaim_expired_objects
from curvevision.storage import get_storage
from tests.conftest import ApiActor

Image = pytest.importorskip("PIL.Image")


async def _photographs(owner: ApiActor, project: dict[str, Any], count: int = 2) -> dict[str, Any]:
    task = (
        await owner.post("/api/v1/tasks", json={"project_id": project["id"], "name": "Photos"})
    ).json()
    files = []
    for index in range(count):
        buffer = io.BytesIO()
        Image.new("RGB", (24, 16), (index * 70, 40, 90)).save(buffer, format="PNG")
        files.append(("files", (f"p{index}.png", buffer.getvalue(), "image/png")))
    assert (await owner.post(f"/api/v1/tasks/{task['id']}/assets", files=files)).is_success
    return dict(task)


async def _export(owner: ApiActor, project: dict[str, Any]) -> dict[str, Any]:
    """Run one background export with images and return its finished task row."""
    started = await owner.post(
        f"/api/v1/projects/{project['id']}/exports",
        json={"format": "coco", "include_images": True},
    )
    assert started.status_code == 202, started.text
    finished = (await owner.get(f"/api/v1/background-tasks/{started.json()['id']}")).json()
    assert finished["state"] == "succeeded", finished
    assert finished["result"]["storage_key"], finished
    return dict(finished)


async def _age_export(session: AsyncSession, export_id: str, *, hours: int) -> None:
    """Backdate a finished export so the sweep sees it as old."""
    row = await session.get(BackgroundTask, uuid.UUID(export_id))
    assert row is not None
    row.finished_at = utcnow() - timedelta(hours=hours)
    await session.commit()


async def _begin_upload(owner: ApiActor, task_id: str, *, sent: bytes) -> dict[str, Any]:
    """Open a resumable upload and send part of it, leaving the session incomplete."""
    opened = await owner.post(
        f"/api/v1/tasks/{task_id}/uploads",
        json={"filename": f"{uuid.uuid4().hex[:8]}.png", "size": len(sent) + 1024},
    )
    assert opened.status_code == 201, opened.text
    upload = opened.json()
    appended = await owner.client.patch(
        f"/api/v1/tasks/{task_id}/uploads/{upload['id']}",
        content=sent,
        headers={**owner.headers, "Upload-Offset": "0"},
    )
    assert appended.status_code == 200, appended.text
    return dict(upload)


async def _age_upload(session: AsyncSession, upload_id: str, *, hours: int) -> None:
    """Backdate an upload. Both timestamps, so a test can prove which one the sweep reads.

    Ageing only `updated_at` would leave a sweep that selected on `created_at` passing
    every test here, and the claim that a slow upload survives would be unchecked.
    """
    row = await session.get(UploadSession, uuid.UUID(upload_id))
    assert row is not None
    row.created_at = utcnow() - timedelta(hours=hours)
    row.updated_at = utcnow() - timedelta(hours=hours)
    await session.commit()


class TestFinishedExportArchives:
    async def test_an_archive_past_its_retention_is_deleted_and_a_recent_one_is_not(
        self,
        owner: ApiActor,
        project: dict[str, Any],
        settings: Settings,
        sessionmaker_: async_sessionmaker[AsyncSession],
    ) -> None:
        await _photographs(owner, project)
        stale = await _export(owner, project)
        fresh = await _export(owner, project)
        stale_key = stale["result"]["storage_key"]
        fresh_key = fresh["result"]["storage_key"]
        assert stale_key != fresh_key
        storage = get_storage(settings)
        assert await storage.exists(stale_key)
        assert await storage.exists(fresh_key)

        async with sessionmaker_() as session:
            await _age_export(session, stale["id"], hours=settings.export_retention_hours + 1)

        result = await reclaim_expired_objects({})

        assert result["export_archives_removed"] == 1
        assert not await storage.exists(stale_key)
        # The control: the sweep is selecting by age, not deleting every archive it finds.
        assert await storage.exists(fresh_key)

    async def test_the_row_stops_pointing_at_bytes_that_are_gone(
        self,
        owner: ApiActor,
        project: dict[str, Any],
        settings: Settings,
        sessionmaker_: async_sessionmaker[AsyncSession],
    ) -> None:
        await _photographs(owner, project)
        export = await _export(owner, project)
        async with sessionmaker_() as session:
            await _age_export(session, export["id"], hours=settings.export_retention_hours + 1)

        await reclaim_expired_objects({})

        row = (await owner.get(f"/api/v1/background-tasks/{export['id']}")).json()
        assert row["result"]["archive_removed"] is True
        assert "storage_key" not in row["result"]
        # The export itself is still a true record of what ran: only the bytes have gone.
        assert row["state"] == "succeeded"
        assert row["result"]["format"] == "coco"

    async def test_a_second_sweep_finds_nothing_left_to_do(
        self,
        owner: ApiActor,
        project: dict[str, Any],
        settings: Settings,
        sessionmaker_: async_sessionmaker[AsyncSession],
    ) -> None:
        await _photographs(owner, project)
        export = await _export(owner, project)
        async with sessionmaker_() as session:
            await _age_export(session, export["id"], hours=settings.export_retention_hours + 1)

        first = await reclaim_expired_objects({})
        second = await reclaim_expired_objects({})

        assert first["export_archives_removed"] == 1
        assert second["export_archives_removed"] == 0

    async def test_a_retention_of_zero_leaves_every_archive_alone(
        self,
        owner: ApiActor,
        project: dict[str, Any],
        settings: Settings,
        sessionmaker_: async_sessionmaker[AsyncSession],
    ) -> None:
        """For a bucket with its own lifecycle rule, CurveVision should keep its hands off."""
        await _photographs(owner, project)
        export = await _export(owner, project)
        key = export["result"]["storage_key"]
        async with sessionmaker_() as session:
            await _age_export(session, export["id"], hours=settings.export_retention_hours + 500)
        settings.export_retention_hours = 0

        result = await reclaim_expired_objects({})

        assert result["export_archives_removed"] == 0
        assert await get_storage(settings).exists(key)


class TestWhatAReclaimedExportTellsTheClient:
    async def test_asking_for_a_link_says_the_archive_expired_not_that_it_never_finished(
        self,
        owner: ApiActor,
        project: dict[str, Any],
        settings: Settings,
        sessionmaker_: async_sessionmaker[AsyncSession],
    ) -> None:
        await _photographs(owner, project)
        export = await _export(owner, project)
        async with sessionmaker_() as session:
            await _age_export(session, export["id"], hours=settings.export_retention_hours + 1)
        await reclaim_expired_objects({})

        refused = await owner.post(f"/api/v1/exports/{export['id']}/link")

        assert refused.status_code == 409, refused.text
        assert "has been removed" in refused.text
        assert "has not finished" not in refused.text

    async def test_a_link_minted_just_before_the_sweep_says_so_too(
        self,
        owner: ApiActor,
        project: dict[str, Any],
        settings: Settings,
        sessionmaker_: async_sessionmaker[AsyncSession],
    ) -> None:
        """A link lasts ten minutes, an archive hours, so the two can just overlap."""
        await _photographs(owner, project)
        export = await _export(owner, project)
        link = (await owner.post(f"/api/v1/exports/{export['id']}/link")).json()["url"]
        async with sessionmaker_() as session:
            await _age_export(session, export["id"], hours=settings.export_retention_hours + 1)
        await reclaim_expired_objects({})

        followed = await owner.client.get(link)

        assert followed.status_code == 404, followed.text
        assert "has been removed" in followed.text


class TestAbandonedUploads:
    async def test_partial_bytes_nobody_came_back_for_are_reclaimed_with_their_session(
        self,
        owner: ApiActor,
        project: dict[str, Any],
        settings: Settings,
        sessionmaker_: async_sessionmaker[AsyncSession],
    ) -> None:
        task = await _photographs(owner, project, count=1)
        abandoned = await _begin_upload(owner, task["id"], sent=b"half a picture")
        still_arriving = await _begin_upload(owner, task["id"], sent=b"also half")
        storage = get_storage(settings)
        abandoned_key = f"uploads/{abandoned['id']}.part"
        arriving_key = f"uploads/{still_arriving['id']}.part"
        assert await storage.exists(abandoned_key)
        assert await storage.exists(arriving_key)

        async with sessionmaker_() as session:
            await _age_upload(session, abandoned["id"], hours=settings.upload_retention_hours + 1)

        result = await reclaim_expired_objects({})

        assert result["upload_sessions_removed"] == 1
        assert not await storage.exists(abandoned_key)
        # The control: an upload still arriving, however long ago it opened, is not rubbish.
        assert await storage.exists(arriving_key)
        async with sessionmaker_() as session:
            left = (await session.execute(select(UploadSession.id))).scalars().all()
            assert [str(row) for row in left] == [still_arriving["id"]]

    async def test_a_chunk_arriving_slowly_keeps_the_upload_alive(
        self,
        owner: ApiActor,
        project: dict[str, Any],
        settings: Settings,
        sessionmaker_: async_sessionmaker[AsyncSession],
    ) -> None:
        """Age is measured from the last accepted chunk, not from when the upload opened."""
        task = await _photographs(owner, project, count=1)
        upload = await _begin_upload(owner, task["id"], sent=b"first")
        async with sessionmaker_() as session:
            await _age_upload(session, upload["id"], hours=settings.upload_retention_hours + 1)

        nudged = await owner.client.patch(
            f"/api/v1/tasks/{task['id']}/uploads/{upload['id']}",
            content=b"second",
            headers={**owner.headers, "Upload-Offset": "5"},
        )
        assert nudged.status_code == 200, nudged.text

        result = await reclaim_expired_objects({})

        assert result["upload_sessions_removed"] == 0
        assert await get_storage(settings).exists(f"uploads/{upload['id']}.part")

    async def test_a_completed_upload_is_not_the_sweep_s_business(
        self,
        owner: ApiActor,
        project: dict[str, Any],
        settings: Settings,
        sessionmaker_: async_sessionmaker[AsyncSession],
    ) -> None:
        """Completing already removed the partial bytes; the session row is a receipt."""
        task = await _photographs(owner, project, count=1)
        buffer = io.BytesIO()
        Image.new("RGB", (8, 8), (10, 20, 30)).save(buffer, format="PNG")
        body = buffer.getvalue()
        opened = (
            await owner.post(
                f"/api/v1/tasks/{task['id']}/uploads",
                json={"filename": "whole.png", "size": len(body)},
            )
        ).json()
        assert (
            await owner.client.patch(
                f"/api/v1/tasks/{task['id']}/uploads/{opened['id']}",
                content=body,
                headers={**owner.headers, "Upload-Offset": "0"},
            )
        ).status_code == 200
        done = await owner.post(f"/api/v1/tasks/{task['id']}/uploads/{opened['id']}/complete")
        assert done.status_code == 201, done.text
        async with sessionmaker_() as session:
            await _age_upload(session, opened["id"], hours=settings.upload_retention_hours + 1)

        result = await reclaim_expired_objects({})

        assert result["upload_sessions_removed"] == 0
        async with sessionmaker_() as session:
            row = await session.get(UploadSession, uuid.UUID(opened["id"]))
            assert row is not None and row.completed

    async def test_a_retention_of_zero_leaves_every_upload_alone(
        self,
        owner: ApiActor,
        project: dict[str, Any],
        settings: Settings,
        sessionmaker_: async_sessionmaker[AsyncSession],
    ) -> None:
        task = await _photographs(owner, project, count=1)
        upload = await _begin_upload(owner, task["id"], sent=b"orphan")
        async with sessionmaker_() as session:
            await _age_upload(session, upload["id"], hours=settings.upload_retention_hours + 500)
        settings.upload_retention_hours = 0

        result = await reclaim_expired_objects({})

        assert result["upload_sessions_removed"] == 0
        assert await get_storage(settings).exists(f"uploads/{upload['id']}.part")


class TestHowTheSweepGetsQueued:
    """There is no scheduler, so the acts that create these objects queue the sweep.

    Bucketed to one an hour, which matters because a bulk upload opens a session per file.
    """

    async def test_starting_an_export_queues_one_sweep_however_many_exports_run(
        self,
        owner: ApiActor,
        project: dict[str, Any],
        sessionmaker_: async_sessionmaker[AsyncSession],
    ) -> None:
        await _photographs(owner, project)

        await _export(owner, project)
        await _export(owner, project)
        await _export(owner, project)

        async with sessionmaker_() as session:
            sweeps = (
                (
                    await session.execute(
                        select(BackgroundTask).where(BackgroundTask.kind == "storage.reclaim")
                    )
                )
                .scalars()
                .all()
            )
        assert len(sweeps) == 1
        assert sweeps[0].state is BackgroundTaskState.SUCCEEDED

    async def test_opening_uploads_queues_one_sweep_not_one_per_file(
        self,
        owner: ApiActor,
        project: dict[str, Any],
        sessionmaker_: async_sessionmaker[AsyncSession],
    ) -> None:
        task = await _photographs(owner, project, count=1)

        for index in range(4):
            await _begin_upload(owner, task["id"], sent=f"chunk {index}".encode())

        async with sessionmaker_() as session:
            sweeps = (
                (
                    await session.execute(
                        select(BackgroundTask).where(BackgroundTask.kind == "storage.reclaim")
                    )
                )
                .scalars()
                .all()
            )
        assert len(sweeps) == 1


class TestEveryHandlerHasAQueue:
    """A registered kind with no `QUEUE_ROUTING` entry falls through to `default`.

    That looks harmless, because the Helm chart's worker serves `default` among the rest.
    It is not harmless for the split-queue deployment `docs/OPERATIONS.md` recommends --
    `--queues media` beside `--queues import export inference webhooks` runs no worker on
    `default` at all, so an unrouted job would sit in the queue for ever, with the task row
    pending and nothing to say why. Cheaper to assert than to diagnose.
    """

    async def test_every_registered_job_kind_is_routed_to_a_real_queue(self, app: Any) -> None:
        del app  # Importing the app registers the handler table.
        from curvevision.jobs.base import QUEUES, registered_kinds
        from curvevision.services.background import QUEUE_ROUTING

        unrouted = [kind for kind in registered_kinds() if kind not in QUEUE_ROUTING]
        assert unrouted == []
        unknown = {kind: queue for kind, queue in QUEUE_ROUTING.items() if queue not in QUEUES}
        assert unknown == {}

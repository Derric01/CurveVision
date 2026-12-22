"""Every route, called by the people who should not be able to call it.

Other tests check that particular routes refuse particular people. This one asks the
application for its whole route table and sweeps it, so a route added next year without an
authorization check fails here on the day it is added, with nobody having to remember.
"""

from __future__ import annotations

import re
import uuid
from typing import Any

import pytest
from fastapi import FastAPI

from curvevision.domain.enums import WebhookEvent
from tests.api.test_collaboration import make_task
from tests.conftest import ApiActor, register

#: Routes that work without signing in. Each is here for a reason; adding one is a decision.
PUBLIC = {
    ("GET", "/api/v1/health"),
    ("GET", "/api/v1/formats"),  # what the build supports; says nothing about any data
    ("POST", "/api/v1/auth/register"),
    ("POST", "/api/v1/auth/login"),
    ("GET", "/api/v1/auth/options"),
    ("POST", "/api/v1/auth/sso/start"),
    ("POST", "/api/v1/auth/sso/complete"),
    ("GET", "/api/v1/auth/saml/metadata"),
    ("POST", "/api/v1/auth/saml/start"),
    ("POST", "/api/v1/auth/saml/acs"),
    ("POST", "/api/v1/auth/saml/complete"),
    ("POST", "/api/v1/auth/refresh"),  # the refresh token is the credential
    ("POST", "/api/v1/auth/logout"),  # likewise
    ("GET", "/api/v1/exports/{task_id}/archive"),  # the signature is the credential
}

EVENTS = [WebhookEvent.TASK_CREATED.value]

METHODS = ("get", "post", "put", "patch", "delete")


def _routes(app: FastAPI) -> list[tuple[str, str]]:
    found = [
        (method.upper(), path)
        for path, operations in app.openapi()["paths"].items()
        for method in operations
        if method in METHODS
    ]
    assert len(found) > 90, "the sweep is only worth something if it sees the routes"
    return found


def _fill(path: str, ids: dict[str, str]) -> str:
    """``path`` with real ids where there are some, and a random one where there are not."""
    if path.startswith(("/api/v1/background-tasks/", "/api/v1/exports/")):
        ids = {**ids, "task_id": ids.get("background_task_id", str(uuid.uuid4()))}

    def value(match: re.Match[str]) -> str:
        name = match.group(1)
        return "0" if name in ("frame", "chunk") else ids.get(name, str(uuid.uuid4()))

    return re.sub(r"\{(\w+)\}", value, path)


async def test_no_route_answers_a_stranger(app: FastAPI, client: Any) -> None:
    answered = []
    for method, path in _routes(app):
        if (method, path) in PUBLIC:
            continue
        response = await client.request(method, _fill(path, {}))
        if response.status_code != 401:
            answered.append(f"{method} {path} -> {response.status_code}")
    assert answered == []


async def _created(response: Any) -> dict[str, Any]:
    assert response.status_code in (200, 201, 202), response.text
    return dict(response.json())


async def _workspace(actor: ApiActor, slug: str) -> dict[str, str]:
    """One of everything a route can name, owned by ``actor``, keyed by path parameter."""
    organization = await _created(
        await actor.post("/api/v1/organizations", json={"slug": slug, "name": slug})
    )
    project = await _created(
        await actor.post(
            "/api/v1/projects",
            json={
                "organization_id": organization["id"],
                "slug": slug,
                "name": slug,
                "labels": [{"name": "car", "color": "#ef4444"}],
            },
        )
    )
    task, jobs = await make_task(actor, project)
    job = jobs[0]["id"]
    members = (await actor.get(f"/api/v1/organizations/{organization['id']}/members")).json()
    assets = (await actor.get(f"/api/v1/tasks/{task['id']}/assets")).json()
    issue = await _created(
        await actor.post(f"/api/v1/jobs/{job}/issues", json={"frame": 0, "body": "Too tight."})
    )
    version = await _created(
        await actor.post(f"/api/v1/projects/{project['id']}/versions", json={"name": "v1"})
    )
    upload = await _created(
        await actor.post(
            f"/api/v1/tasks/{task['id']}/uploads", json={"filename": "a.png", "size": 1024}
        )
    )
    webhook = await _created(
        await actor.post(
            "/api/v1/webhooks",
            params={"organization_id": organization["id"]},
            json={"target_url": "https://example.com/hook", "events": EVENTS},
        )
    )
    model = await _created(
        await actor.post(
            "/api/v1/models",
            params={"organization_id": organization["id"]},
            json={
                "slug": slug,
                "name": slug,
                "kind": "detector",
                "provider": "http",
                "config": {"endpoint": "https://example.com/infer"},
            },
        )
    )
    export = await _created(
        await actor.post(f"/api/v1/projects/{project['id']}/exports", json={"format": "coco"})
    )
    token = await _created(await actor.post("/api/v1/auth/tokens", json={"name": slug}))
    return {
        "organization_id": organization["id"],
        "membership_id": members[0]["id"],
        "project_id": project["id"],
        "label_id": project["labels"][0]["id"],
        "task_id": task["id"],
        "asset_id": (assets["results"] if isinstance(assets, dict) else assets)[0]["id"],
        "upload_id": upload["id"],
        "job_id": job,
        "issue_id": issue["id"],
        "comment_id": issue["comments"][0]["id"],
        "version_id": version["id"],
        "webhook_id": webhook["id"],
        "model_id": model["id"],
        "background_task_id": export["id"],
        "token_id": token["id"],
    }


#: A body good enough to get past validation, for the routes that validate before they look
#: anything up. Without one the sweep would see a 422 and learn nothing about access.
BODIES: dict[tuple[str, str], dict[str, Any]] = {
    ("PATCH", "/api/v1/organizations/{organization_id}"): {"name": "Taken"},
    ("POST", "/api/v1/organizations/{organization_id}/members"): {
        "identifier": "victim",
        "role": "viewer",
    },
    ("PATCH", "/api/v1/organizations/{organization_id}/members/{membership_id}"): {
        "role": "viewer"
    },
    ("PUT", "/api/v1/projects/{project_id}/labels/{label_id}"): {
        "name": "taken",
        "color": "#000000",
    },
    ("PATCH", "/api/v1/jobs/{job_id}/issues/{issue_id}"): {"state": "resolved"},
    ("POST", "/api/v1/jobs/{job_id}/issues/{issue_id}/comments"): {"body": "Hello."},
    ("POST", "/api/v1/projects/{project_id}/versions/{version_id}/export"): {"format": "coco"},
    ("PATCH", "/api/v1/models/{model_id}"): {"name": "Taken"},
    ("PATCH", "/api/v1/webhooks/{webhook_id}"): {"is_active": False},
}

#: Ids that hang off another resource, and the parent the route finds them through.
NESTED = {
    "membership_id": "organization_id",
    "label_id": "project_id",
    "version_id": "project_id",
    "asset_id": "task_id",
    "upload_id": "task_id",
    "issue_id": "job_id",
    "comment_id": "job_id",
}


@pytest.fixture
async def victim(owner: ApiActor) -> tuple[ApiActor, dict[str, str]]:
    # Not `owner`: the first account is the superuser, who is meant to see everything.
    actor = await register(owner.client, "victim")
    return actor, await _workspace(actor, "victim-org")


async def test_the_ids_in_the_sweep_are_real(
    app: FastAPI, victim: tuple[ApiActor, dict[str, str]]
) -> None:
    """The control: a mistyped id would be "refused" to an outsider and prove nothing."""
    actor, ids = victim
    missing = []
    for method, path in _routes(app):
        if method != "GET" or "{" not in path or (method, path) in PUBLIC:
            continue
        response = await actor.get(_fill(path, ids))
        if any(reason in response.text for reason in ("no video frames", "No quality report")):
            continue  # the task and job were found; there is just nothing of that kind on them
        if response.status_code in (401, 403, 404):
            missing.append(f"{path} -> {response.status_code} {response.text[:160]}")
    assert not missing, "\n".join(missing)


async def test_another_organizations_things_are_refused_on_every_route(
    app: FastAPI, victim: tuple[ApiActor, dict[str, str]]
) -> None:
    actor, ids = victim
    outsider = await register(actor.client, "outsider")
    reached = []
    for method, path in _routes(app):
        if "{" not in path or (method, path) in PUBLIC:
            continue
        response = await actor.client.request(
            method,
            _fill(path, ids),
            headers=outsider.headers,
            json=BODIES.get((method, path)),
            params={"format": "coco"} if path.endswith("/import") else None,
        )
        if response.status_code not in (403, 404):
            reached.append(f"{method} {path} -> {response.status_code} {response.text[:160]}")
    assert not reached, "\n".join(reached)


async def test_an_id_from_elsewhere_is_refused_under_a_parent_you_own(
    app: FastAPI, victim: tuple[ApiActor, dict[str, str]]
) -> None:
    """The subtler hole: the parent check passes, and nobody checks the child belongs to it."""
    actor, theirs = victim
    attacker = await register(actor.client, "attacker")
    mine = await _workspace(attacker, "attacker-org")
    reached = []
    for method, path in _routes(app):
        for child in NESTED:
            if f"{{{child}}}" not in path:
                continue
            ids = {**mine, child: theirs[child]}
            response = await actor.client.request(
                method,
                _fill(path, ids),
                headers={**attacker.headers, "Upload-Offset": "0"},
                json=BODIES.get((method, path)),
            )
            if response.status_code != 404:
                reached.append(
                    f"{method} {path} ({child}) -> {response.status_code} {response.text[:160]}"
                )
    assert not reached, "\n".join(reached)


async def test_lists_and_creates_do_not_reach_another_organization(
    app: FastAPI, victim: tuple[ApiActor, dict[str, str]]
) -> None:
    """The routes with no id in the path, which name the organization in a query or a body."""
    actor, ids = victim
    outsider = await register(actor.client, "outsider")

    leaked = []
    for method, path in _routes(app):
        if method != "GET" or "{" in path or (method, path) in PUBLIC:
            continue
        for params in (
            {},
            {"organization_id": ids["organization_id"]},
            {"project_id": ids["project_id"]},
            {"resource_id": ids["project_id"]},
        ):
            response = await outsider.get(path, params=params)
            if any(value in response.text for value in ids.values()):
                leaked.append(f"{path} {params}")
    assert leaked == []

    organization = {"organization_id": ids["organization_id"]}
    model = {"provider": "http", "config": {"endpoint": "https://example.com/infer"}}
    attempts: list[tuple[str, dict[str, str], dict[str, Any]]] = [
        ("projects", {}, {**organization, "slug": "mine-now", "name": "Mine"}),
        ("tasks", {}, {"project_id": ids["project_id"], "name": "Mine"}),
        ("models", organization, {**model, "slug": "mine-now", "name": "M", "kind": "detector"}),
        ("models/discover", organization, model),
        ("webhooks", organization, {"target_url": "https://example.com/hook", "events": EVENTS}),
    ]
    for name, params, body in attempts:
        response = await outsider.post(f"/api/v1/{name}", params=params, json=body)
        assert response.status_code in (403, 404), f"{name}: {response.status_code} {response.text}"

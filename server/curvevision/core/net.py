"""Where the server is willing to send a request it was told to send.

Three features take a URL from a user and make the server fetch it: registering a model
(`ml.http_provider`), asking an endpoint what it serves (`POST /models/discover`), and
delivering a webhook (`services.webhooks`). That is server-side request forgery by
construction -- the request comes from inside the deployment, with whatever the network
lets the server reach, and `/models/discover` hands the result back to the caller.

The useful distinction is not public versus private. A model server at
``http://inference:8000`` inside a cluster is the documented arrangement (ADR 0005), and
so is a webhook to an internal bot, so refusing private addresses by default would refuse
the normal case. What nobody legitimately does is point either at a *link-local* address:
169.254.0.0/16 and fd00:ec2::/32 are where every cloud keeps its instance metadata
service, which hands out credentials to anything that asks from the instance. That is
refused always, and cannot be configured back on.

Anything further is a deployment's decision, which `settings.outbound_allow_private` makes:
a single-team install leaves it on, and a server hosting organizations that do not trust
each other turns it off, because there an organization's own maintainer is not someone to
hand the server's internal network to.
"""

from __future__ import annotations

import ipaddress
import socket
from urllib.parse import urlparse

#: Cloud instance-metadata ranges. Refused whatever the configuration says: reaching these
#: is not a use, it is the exploit.
_METADATA_NETWORKS = (
    ipaddress.ip_network("169.254.0.0/16"),  # AWS, Azure, GCP, DigitalOcean, Oracle
    ipaddress.ip_network("fe80::/10"),  # IPv6 link-local
    ipaddress.ip_network("fd00:ec2::/32"),  # EC2 IMDSv2 over IPv6
)

ALLOWED_SCHEMES = ("http", "https")


class OutboundAddressError(ValueError):
    """A URL the server declines to fetch, with a reason meant for the person who gave it."""


def _addresses(host: str) -> list[ipaddress.IPv4Address | ipaddress.IPv6Address]:
    """Every address ``host`` resolves to, or just itself when it is already one.

    Resolution is worth doing because `metadata.google.internal` is not a literal and only
    an address can be judged. Two things it deliberately does not do:

    A name that will not resolve returns nothing rather than raising, so the request goes
    ahead and fails wherever it would have failed anyway. Refusing here would read as "this
    server will not request that address" when the truth is that this process could not look
    it up, and it would break every deployment whose egress is an HTTP proxy: there the
    server never resolves names itself, the proxy does, so failing closed on an empty answer
    would refuse every named endpoint. The address this guard most needs to stop --
    169.254.169.254 -- is a literal, and a literal needs no lookup.

    It is also not a defence against DNS rebinding: the name is resolved again when the
    request is made, and nothing here sees that second answer. Closing that needs the
    connection pinned to an address already checked, which is a larger change than this.
    """
    try:
        return [ipaddress.ip_address(host)]
    except ValueError:
        pass
    try:
        infos = socket.getaddrinfo(host, None, proto=socket.IPPROTO_TCP)
    except socket.gaierror:
        return []
    return [ipaddress.ip_address(info[4][0]) for info in infos]


def check_outbound_url(url: str, *, allow_private: bool = True) -> None:
    """Raise `OutboundAddressError` unless the server should fetch ``url``.

    ``allow_private`` leaves loopback and private ranges reachable, which a single-node or
    single-team deployment needs. Link-local is refused either way.
    """
    parsed = urlparse(url)
    if parsed.scheme not in ALLOWED_SCHEMES:
        raise OutboundAddressError(
            f"{parsed.scheme or 'that'!r} is not a scheme this server will request; "
            f"use {' or '.join(ALLOWED_SCHEMES)}"
        )
    host = parsed.hostname
    if not host:
        raise OutboundAddressError(f"{url!r} names no host")

    for address in _addresses(host):
        if any(address in network for network in _METADATA_NETWORKS):
            raise OutboundAddressError(
                f"{host!r} resolves to {address}, a link-local address. That is where cloud "
                f"providers serve instance credentials, so this server will not request it."
            )
        if not allow_private and not address.is_global:
            raise OutboundAddressError(
                f"{host!r} resolves to {address}, which is not a public address. This server "
                f"is configured to make outbound requests to public addresses only."
            )

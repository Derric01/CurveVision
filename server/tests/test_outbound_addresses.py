"""Where the server refuses to send a request it was told to send.

Three features take a URL from a user and make the server fetch it. The address that
matters most is the one no deployment legitimately uses: 169.254.169.254, where every
cloud serves instance credentials to anything that asks from inside the instance.
"""

from __future__ import annotations

import pytest

from curvevision.core.net import OutboundAddressError, check_outbound_url


class TestTheMetadataService:
    """Refused whatever the configuration says, because reaching it is not a use."""

    @pytest.mark.parametrize(
        "url",
        [
            "http://169.254.169.254/latest/meta-data/iam/security-credentials/",
            "http://169.254.169.254:80/computeMetadata/v1/",
            "https://169.254.170.2/v2/credentials",  # ECS task role
            "http://[fd00:ec2::254]/latest/meta-data/",
            "http://[fe80::1]/",
        ],
    )
    def test_link_local_is_refused_even_when_private_is_allowed(self, url: str) -> None:
        with pytest.raises(OutboundAddressError, match="link-local"):
            check_outbound_url(url, allow_private=True)

    def test_the_reason_names_the_address_it_resolved_to(self) -> None:
        with pytest.raises(OutboundAddressError) as caught:
            check_outbound_url("http://169.254.169.254/", allow_private=True)
        # Whoever typed the URL has to be able to tell what was wrong with it.
        assert "169.254.169.254" in str(caught.value)


class TestWhatASingleTeamDeploymentNeeds:
    """The default has to allow the documented arrangement, or it would be turned off."""

    @pytest.mark.parametrize(
        "url",
        [
            "http://localhost:9000/v1/models",
            "http://127.0.0.1:8080/",
            "http://10.0.0.5:8000/predict",
            "https://192.168.1.10/hook",
        ],
    )
    def test_private_addresses_are_allowed_by_default(self, url: str) -> None:
        check_outbound_url(url, allow_private=True)

    @pytest.mark.parametrize(
        "url",
        [
            "http://localhost:9000/v1/models",
            "http://127.0.0.1:8080/",
            "http://10.0.0.5:8000/predict",
            "https://192.168.1.10/hook",
        ],
    )
    def test_and_refused_when_a_multi_tenant_server_turns_them_off(self, url: str) -> None:
        with pytest.raises(OutboundAddressError, match="not a public address"):
            check_outbound_url(url, allow_private=False)


class TestSchemes:
    @pytest.mark.parametrize("url", ["file:///etc/passwd", "gopher://x/", "ftp://x/", "/no-scheme"])
    def test_only_http_and_https_are_requested(self, url: str) -> None:
        with pytest.raises(OutboundAddressError, match="scheme"):
            check_outbound_url(url)

    def test_a_url_with_no_host_is_refused(self) -> None:
        with pytest.raises(OutboundAddressError, match="no host"):
            check_outbound_url("http:///just-a-path")

    @pytest.mark.parametrize("url", ["https://93.184.216.34/v1", "http://8.8.8.8:8000/predict"])
    def test_a_public_endpoint_is_fine_either_way(self, url: str) -> None:
        check_outbound_url(url, allow_private=False)


class TestNamesNotJustAddresses:
    def test_a_name_resolving_to_the_metadata_address_is_refused(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """The whole point of resolving: `metadata.google.internal` is not a literal."""
        import socket

        def fake(host: str, *_args: object, **_kwargs: object) -> list[tuple]:
            assert host == "metadata.google.internal"
            return [(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("169.254.169.254", 0))]

        monkeypatch.setattr(socket, "getaddrinfo", fake)
        with pytest.raises(OutboundAddressError, match="link-local"):
            check_outbound_url("http://metadata.google.internal/computeMetadata/v1/")

    def test_a_name_that_will_not_resolve_is_left_alone(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """Deliberately not refused: `core.net` says why -- a proxied deployment resolves
        nothing itself, and refusing here would refuse every named endpoint it has."""
        import socket

        def fake(*_args: object, **_kwargs: object) -> list[tuple]:
            raise socket.gaierror("Name or service not known")

        monkeypatch.setattr(socket, "getaddrinfo", fake)
        check_outbound_url("http://nothing.invalid/")

    def test_a_cluster_hostname_is_allowed_when_it_resolves_privately(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """The documented arrangement: a model server beside the app (ADR 0005)."""
        import socket

        def fake(*_args: object, **_kwargs: object) -> list[tuple]:
            return [(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("10.42.0.7", 0))]

        monkeypatch.setattr(socket, "getaddrinfo", fake)
        check_outbound_url("http://inference:8000/predict", allow_private=True)
        with pytest.raises(OutboundAddressError, match="not a public address"):
            check_outbound_url("http://inference:8000/predict", allow_private=False)

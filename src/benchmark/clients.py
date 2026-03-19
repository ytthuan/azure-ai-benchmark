"""OpenAI client factories for API-key and Entra ID authentication.

Uses the standard OpenAI SDK with base_url pointing to the Azure AI Foundry
endpoint, as recommended by the Azure AI Foundry portal.

Clients and credentials are cached to avoid repeated authentication overhead.
"""

from __future__ import annotations

import logging

import httpx
from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from openai import OpenAI

from benchmark.config import AZURE_OPENAI_ENDPOINT, AZURE_OPENAI_KEY

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Cached singletons
# ---------------------------------------------------------------------------

_credential: DefaultAzureCredential | None = None
_client_cache: dict[str, OpenAI] = {}

_CLIENT_TIMEOUT = httpx.Timeout(60.0, connect=10.0)
_CLIENT_MAX_RETRIES = 2


def _get_credential() -> DefaultAzureCredential:
    """Return a cached DefaultAzureCredential singleton.

    Skips credential types that are unavailable on a local dev machine
    (environment vars, managed identity, PowerShell) to avoid noisy timeouts
    and unnecessary auth attempts.
    """
    global _credential  # noqa: PLW0603
    if _credential is None:
        logger.debug("Creating DefaultAzureCredential (singleton)")
        _credential = DefaultAzureCredential(
            exclude_environment_credential=True,
            exclude_managed_identity_credential=True,
            exclude_powershell_credential=True,
            exclude_shared_token_cache_credential=True,
        )
    return _credential


def create_api_key_client() -> OpenAI:
    """Create an OpenAI client using API-key authentication."""
    return OpenAI(
        base_url=AZURE_OPENAI_ENDPOINT,
        api_key=AZURE_OPENAI_KEY,
        timeout=_CLIENT_TIMEOUT,
        max_retries=_CLIENT_MAX_RETRIES,
    )


def create_entra_id_client() -> OpenAI:
    """Create an OpenAI client using Entra ID (Azure AD) authentication."""
    token_provider = get_bearer_token_provider(
        _get_credential(),
        "https://cognitiveservices.azure.com/.default",
    )
    return OpenAI(
        base_url=AZURE_OPENAI_ENDPOINT,
        api_key=token_provider,
        timeout=_CLIENT_TIMEOUT,
        max_retries=_CLIENT_MAX_RETRIES,
    )


def get_client(auth_type: str) -> OpenAI:
    """Return a cached client for the given auth type."""
    if auth_type in _client_cache:
        logger.debug("Reusing cached client for auth_type=%s", auth_type)
        return _client_cache[auth_type]

    logger.info("Creating OpenAI client for auth_type=%s", auth_type)
    if auth_type == "api_key":
        client = create_api_key_client()
    elif auth_type == "entra_id":
        client = create_entra_id_client()
    else:
        raise ValueError(f"Unknown auth_type: {auth_type!r}")

    _client_cache[auth_type] = client
    return client


def clear_client_cache() -> None:
    """Clear the client cache.  Useful for testing or credential rotation."""
    global _credential  # noqa: PLW0603
    _client_cache.clear()
    _credential = None
    logger.debug("Client cache cleared")

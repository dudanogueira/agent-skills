"""
Shared Weaviate connection utilities.

This module handles:
- Environment variable validation
- API key to header mapping for all supported providers
- Client connection with automatic header configuration

Usage in scripts:
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).parent.parent.parent / "lib"))
    from weaviate_conn import get_client, get_headers, validate_env
"""

import os
import sys
from urllib.parse import urlparse
from contextlib import contextmanager
from typing import Generator

import weaviate
from weaviate.classes.init import Auth
from weaviate.client import WeaviateClient
from weaviate.classes.init import AdditionalConfig, Timeout

# Sent on every request (HTTP and gRPC) so Weaviate telemetry can count usage
# of these agent skills. Format: {name}/{version}.
INTEGRATION_HEADER = "X-Weaviate-Client-Integration"
INTEGRATION_VALUE = "weaviate-agent-skills/0.2.4"


def _with_integration_header(headers: dict[str, str] | None) -> dict[str, str]:
    """Return a copy of ``headers`` with the integration header added.

    A value the caller already set (in any letter case) is kept.
    """
    merged = dict(headers or {})
    if not any(key.lower() == INTEGRATION_HEADER.lower() for key in merged):
        merged[INTEGRATION_HEADER] = INTEGRATION_VALUE
    return merged


WEAVIATE_CLOUD_SUFFIXES = (".weaviate.cloud", ".weaviate.network")


def is_weaviate_cloud(url: str) -> bool:
    """Return True if ``url`` points at a Weaviate Cloud cluster."""
    host = urlparse(url if "://" in url else f"https://{url}").hostname or ""
    return host.lower().endswith(WEAVIATE_CLOUD_SUFFIXES)


def _env_flag(name: str, default: bool) -> bool:
    value = os.environ.get(name, "").strip().lower()
    if not value:
        return default
    return value in ("1", "true", "yes", "on")


def _connect(
    url: str,
    api_key: str,
    headers: dict[str, str] | None,
    additional_config: AdditionalConfig | None = None,
) -> WeaviateClient:
    """Connect to Weaviate Cloud, or to any other Weaviate (local, self-hosted).

    Weaviate Cloud URLs use ``connect_to_weaviate_cloud``. Anything else uses
    ``connect_to_custom``, with host, port and TLS taken from ``url`` and gRPC
    settings from ``WEAVIATE_GRPC_HOST``, ``WEAVIATE_GRPC_PORT`` and
    ``WEAVIATE_GRPC_SECURE``. The API key is optional outside Weaviate Cloud.
    """
    headers = _with_integration_header(headers)

    if is_weaviate_cloud(url):
        return weaviate.connect_to_weaviate_cloud(
            cluster_url=url,
            auth_credentials=Auth.api_key(api_key),
            headers=headers,
            additional_config=additional_config,
        )

    parsed = urlparse(url if "://" in url else f"http://{url}")
    secure = parsed.scheme == "https"
    http_host = parsed.hostname or "localhost"
    http_port = parsed.port or (443 if secure else 8080)
    grpc_host = os.environ.get("WEAVIATE_GRPC_HOST", "").strip() or http_host
    grpc_port_env = os.environ.get("WEAVIATE_GRPC_PORT", "").strip()
    grpc_port = int(grpc_port_env) if grpc_port_env else (443 if secure else 50051)
    grpc_secure = _env_flag("WEAVIATE_GRPC_SECURE", secure)

    return weaviate.connect_to_custom(
        http_host=http_host,
        http_port=http_port,
        http_secure=secure,
        grpc_host=grpc_host,
        grpc_port=grpc_port,
        grpc_secure=grpc_secure,
        headers=headers,
        additional_config=additional_config,
        auth_credentials=Auth.api_key(api_key) if api_key else None,
    )


def require_weaviate_cloud(feature: str = "The Query Agent") -> None:
    """Exit with a clear message if WEAVIATE_URL is not a Weaviate Cloud cluster."""
    url = os.environ.get("WEAVIATE_URL", "").strip()
    if url and not is_weaviate_cloud(url):
        print(
            f"Error: {feature} is only available on Weaviate Cloud clusters, "
            f"but WEAVIATE_URL points to {url}. Use hybrid_search.py or "
            "semantic_search.py instead.",
            file=sys.stderr,
        )
        sys.exit(1)


# Canonical environment variable to Weaviate header mapping
API_KEY_MAP = {
    "ANTHROPIC_API_KEY": "X-Anthropic-Api-Key",
    "ANYSCALE_API_KEY": "X-Anyscale-Api-Key",
    "AWS_ACCESS_KEY": "X-Aws-Access-Key",
    "AWS_SECRET_KEY": "X-Aws-Secret-Key",
    "COHERE_API_KEY": "X-Cohere-Api-Key",
    "DATABRICKS_TOKEN": "X-Databricks-Token",
    "FRIENDLI_TOKEN": "X-Friendli-Api-Key",
    "VERTEX_API_KEY": "X-Goog-Vertex-Api-Key",
    "STUDIO_API_KEY": "X-Goog-Studio-Api-Key",
    "HUGGINGFACE_API_KEY": "X-HuggingFace-Api-Key",
    "JINAAI_API_KEY": "X-JinaAI-Api-Key",
    "MISTRAL_API_KEY": "X-Mistral-Api-Key",
    "NVIDIA_API_KEY": "X-Nvidia-Api-Key",
    "OPENAI_API_KEY": "X-OpenAI-Api-Key",
    "AZURE_API_KEY": "X-Azure-Api-Key",
    "VOYAGE_API_KEY": "X-Voyage-Api-Key",
    "XAI_API_KEY": "X-Xai-Api-Key",
}


def _collect_headers_and_providers() -> tuple[dict[str, str], list[str]]:
    """
    Scan env once to build Weaviate headers and detected key names.

    Returns:
        Tuple of (headers, detected_env_var_names)
    """
    headers: dict[str, str] = {}
    detected_providers: list[str] = []

    for env_var, header_name in API_KEY_MAP.items():
        value = os.environ.get(env_var, "").strip()
        if not value:
            continue

        detected_providers.append(env_var)
        headers[header_name] = value

    return headers, detected_providers


def validate_env(require_weaviate: bool = True) -> tuple[str, str]:
    """
    Validate required Weaviate environment variables.

    Args:
        require_weaviate: If True, exit with error if WEAVIATE_URL/API_KEY not set

    Returns:
        Tuple of (weaviate_url, weaviate_api_key)

    Raises:
        SystemExit: If required variables are missing
    """
    url = os.environ.get("WEAVIATE_URL", "").strip()
    api_key = os.environ.get("WEAVIATE_API_KEY", "").strip()

    if require_weaviate:
        if not url:
            print("Error: WEAVIATE_URL environment variable not set", file=sys.stderr)
            sys.exit(1)
        if not api_key and is_weaviate_cloud(url):
            print(
                "Error: WEAVIATE_API_KEY environment variable not set "
                "(required for Weaviate Cloud)",
                file=sys.stderr,
            )
            sys.exit(1)

    return url, api_key


def get_headers() -> dict[str, str] | None:
    """
    Build headers dict from all available API keys in environment.

    Scans environment for all known API key variables and builds
    the appropriate headers dict for Weaviate client connection.

    Returns:
        Dict of headers if any API keys found, None otherwise
    """
    headers, _ = _collect_headers_and_providers()
    return headers if headers else None


def get_detected_providers() -> list[str]:
    """
    Get list of detected API key environment variable names.

    Returns:
        List of env var names (e.g., ["OPENAI_API_KEY", "COHERE_API_KEY"])
    """
    _, detected_providers = _collect_headers_and_providers()
    return sorted(detected_providers)


@contextmanager
def get_client(
    url: str | None = None,
    api_key: str | None = None,
    headers: dict[str, str] | None = None,
    verbose: bool = True,
) -> Generator[WeaviateClient, None, None]:
    """
    Context manager for Weaviate client connection.

    Auto-detects credentials from environment if not provided.
    Auto-builds headers from all available API keys if not provided.

    Args:
        url: Weaviate cluster URL (default: from WEAVIATE_URL env var)
        api_key: Weaviate API key (default: from WEAVIATE_API_KEY env var)
        headers: Custom headers dict (default: auto-detected from env vars)
        verbose: Print connection status to stderr

    Yields:
        Connected WeaviateClient instance

    Example:
        with get_client() as client:
            collections = client.collections.list_all()
    """
    # Get credentials from env if not provided
    if url is None or api_key is None:
        env_url, env_api_key = validate_env()
        url = url or env_url
        api_key = api_key or env_api_key

    # Auto-detect headers if not provided
    if headers is None:
        headers, detected_providers = _collect_headers_and_providers()
        headers = headers or None
    else:
        detected_providers = None

    if verbose:
        detected = sorted(detected_providers) if detected_providers is not None else []
        if detected:
            print(f"Detected providers: {', '.join(detected)}", file=sys.stderr)
        print("Connecting to Weaviate...", file=sys.stderr)

    client = _connect(
        url,
        api_key,
        headers,
        additional_config=AdditionalConfig(
            timeout=Timeout(init=30, query=60, insert=120)
        ),
    )

    try:
        if verbose:
            print("Connected.", file=sys.stderr)
        yield client
    finally:
        client.close()


def connect_client(
    url: str | None = None,
    api_key: str | None = None,
    headers: dict[str, str] | None = None,
    verbose: bool = True,
) -> WeaviateClient:
    """
    Get a Weaviate client connection (non-context manager version).

    IMPORTANT: Caller is responsible for calling client.close()

    Args:
        url: Weaviate cluster URL (default: from WEAVIATE_URL env var)
        api_key: Weaviate API key (default: from WEAVIATE_API_KEY env var)
        headers: Custom headers dict (default: auto-detected from env vars)
        verbose: Print connection status to stderr

    Returns:
        Connected WeaviateClient instance
    """
    if url is None or api_key is None:
        env_url, env_api_key = validate_env()
        url = url or env_url
        api_key = api_key or env_api_key

    if headers is None:
        headers, detected_providers = _collect_headers_and_providers()
        headers = headers or None
    else:
        detected_providers = None

    if verbose:
        detected = sorted(detected_providers) if detected_providers is not None else []
        if detected:
            print(f"Detected providers: {', '.join(detected)}", file=sys.stderr)
        print("Connecting to Weaviate...", file=sys.stderr)

    client = _connect(url, api_key, headers)

    if verbose:
        print("Connected.", file=sys.stderr)

    return client

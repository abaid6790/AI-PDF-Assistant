"""
Thin wrapper around Google's Gemini API.

Isolating all raw API calls in one service means the rest of the app talks
to a stable Python interface (`generate`, `embed`) rather than to the
`google-genai` SDK directly - if the SDK or model names change, this is the
only file that needs updating.
"""
from __future__ import annotations

import logging
import re
from typing import Iterable

from flask import current_app

logger = logging.getLogger(__name__)

try:
    from google import genai
    from google.genai import types as genai_types
except ImportError:  # SDK not installed yet in this environment
    genai = None
    genai_types = None


class GeminiServiceError(RuntimeError):
    pass


class GeminiQuotaError(GeminiServiceError):
    """Raised specifically for 429 RESOURCE_EXHAUSTED responses (rate limit
    or quota exceeded), so callers/routes can show a friendly, actionable
    message instead of a generic 500."""

    def __init__(self, message: str, retry_after_seconds: float | None = None):
        super().__init__(message)
        self.retry_after_seconds = retry_after_seconds


class GeminiModelUnavailableError(GeminiServiceError):
    """Raised for 404 NOT_FOUND responses, which usually mean the configured
    GEMINI_CHAT_MODEL / GEMINI_EMBEDDING_MODEL string is deprecated, retired,
    or restricted for this account (Google periodically closes older/preview
    models off to new API keys)."""

    def __init__(self, message: str, model_name: str):
        super().__init__(message)
        self.model_name = model_name


def _is_quota_error(exc: Exception) -> bool:
    """The google-genai SDK raises errors.ClientError for HTTP 4xx responses.
    We check status_code == 429 (rather than string-matching the message) so
    this keeps working regardless of wording changes on Google's side."""
    status_code = getattr(exc, "status_code", None)
    if status_code == 429:
        return True
    # Fallback for older/newer SDK versions that might not expose status_code
    return "RESOURCE_EXHAUSTED" in str(exc) or "429" in str(exc)


def _is_model_not_found_error(exc: Exception) -> bool:
    status_code = getattr(exc, "status_code", None)
    if status_code == 404:
        return True
    return "NOT_FOUND" in str(exc) or " 404 " in f" {exc} "


def _extract_retry_delay(exc: Exception) -> float | None:
    """Best-effort parse of the 'Please retry in Ns' hint Google includes."""
    match = re.search(r"retry in ([\d.]+)s", str(exc))
    return float(match.group(1)) if match else None


class GeminiService:
    """Wraps chat generation and embeddings. Instantiate per-request via
    `get_gemini_service()` so it always reads the current app config."""

    def __init__(self, api_key: str, chat_model: str, embedding_model: str):
        if not api_key:
            logger.warning("GEMINI_API_KEY is not set - AI features will fail until configured.")
        self.api_key = api_key
        self.chat_model = chat_model
        self.embedding_model = embedding_model
        self._client = None

    @property
    def client(self):
        if genai is None:
            raise GeminiServiceError(
                "google-genai package is not installed. Run: pip install google-genai"
            )
        if self._client is None:
            self._client = genai.Client(api_key=self.api_key)
        return self._client

    # ------------------------------------------------------------------
    # Text generation
    # ------------------------------------------------------------------
    def generate(self, prompt: str, system_instruction: str | None = None,
                 temperature: float = 0.4, max_output_tokens: int = 2048) -> str:
        """Single-shot text generation. Returns plain text."""
        try:
            config = genai_types.GenerateContentConfig(
                system_instruction=system_instruction,
                temperature=temperature,
                max_output_tokens=max_output_tokens,
            )
            response = self.client.models.generate_content(
                model=self.chat_model,
                contents=prompt,
                config=config,
            )
            return (response.text or "").strip()
        except GeminiServiceError:
            raise
        except Exception as e:  # noqa: BLE001
            if _is_quota_error(e):
                logger.warning("Gemini quota/rate-limit hit in generate(): %s", e)
                raise GeminiQuotaError(
                    "The Gemini API quota for this project/model has been exceeded. "
                    "This is a Google account/billing limit, not an app bug - see the "
                    "chat error message for what to do next.",
                    retry_after_seconds=_extract_retry_delay(e),
                ) from e
            if _is_model_not_found_error(e):
                logger.warning("Gemini model '%s' not found/unavailable: %s", self.chat_model, e)
                raise GeminiModelUnavailableError(
                    f"The model '{self.chat_model}' is not available for this API key "
                    "(it may be deprecated, retired, or restricted to existing users only).",
                    model_name=self.chat_model,
                ) from e
            logger.exception("Gemini generate() failed")
            raise GeminiServiceError(f"AI generation failed: {e}") from e

    def stream(self, prompt: str, system_instruction: str | None = None,
               temperature: float = 0.4) -> Iterable[str]:
        """Yields text chunks as they arrive, for SSE streaming in the chat UI."""
        try:
            config = genai_types.GenerateContentConfig(
                system_instruction=system_instruction,
                temperature=temperature,
            )
            for chunk in self.client.models.generate_content_stream(
                model=self.chat_model, contents=prompt, config=config
            ):
                if chunk.text:
                    yield chunk.text
        except Exception as e:  # noqa: BLE001
            if _is_quota_error(e):
                logger.warning("Gemini quota/rate-limit hit in stream(): %s", e)
                raise GeminiQuotaError(
                    "The Gemini API quota for this project/model has been exceeded.",
                    retry_after_seconds=_extract_retry_delay(e),
                ) from e
            logger.exception("Gemini stream() failed")
            raise GeminiServiceError(f"AI streaming failed: {e}") from e

    # ------------------------------------------------------------------
    # Embeddings
    # ------------------------------------------------------------------
    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        """Returns one embedding vector per input text."""
        try:
            result = self.client.models.embed_content(
                model=self.embedding_model,
                contents=texts,
            )
            return [e.values for e in result.embeddings]
        except Exception as e:  # noqa: BLE001
            if _is_quota_error(e):
                logger.warning("Gemini quota/rate-limit hit in embed_texts(): %s", e)
                raise GeminiQuotaError(
                    "The Gemini API quota for embeddings has been exceeded.",
                    retry_after_seconds=_extract_retry_delay(e),
                ) from e
            if _is_model_not_found_error(e):
                logger.warning("Gemini embedding model '%s' not found/unavailable: %s", self.embedding_model, e)
                raise GeminiModelUnavailableError(
                    f"The embedding model '{self.embedding_model}' is not available for this API key.",
                    model_name=self.embedding_model,
                ) from e
            logger.exception("Gemini embed_texts() failed")
            raise GeminiServiceError(f"Embedding generation failed: {e}") from e

    def embed_query(self, text: str) -> list[float]:
        return self.embed_texts([text])[0]


def get_gemini_service() -> GeminiService:
    """Factory reading config from the current Flask app context."""
    cfg = current_app.config
    return GeminiService(
        api_key=cfg["GEMINI_API_KEY"],
        chat_model=cfg["GEMINI_CHAT_MODEL"],
        embedding_model=cfg["GEMINI_EMBEDDING_MODEL"],
    )

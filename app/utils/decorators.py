"""Reusable route decorators."""
import functools

from flask import jsonify, abort
from flask_login import current_user


def json_errors(fn):
    """Catch exceptions in JSON API endpoints and return a clean error payload
    instead of an HTML 500 page."""

    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        from app.services.gemini_service import GeminiQuotaError, GeminiModelUnavailableError, GeminiServiceError

        try:
            return fn(*args, **kwargs)
        except GeminiQuotaError as e:
            retry_msg = f" Please retry in about {int(e.retry_after_seconds)}s." if e.retry_after_seconds else ""
            return jsonify({
                "success": False,
                "error": (
                    "Gemini API quota exceeded for this project/model." + retry_msg +
                    " This is a limit on your Google AI account (often the free tier's "
                    "0-request allowance for a given model), not a bug in the app. "
                    "Fix it by enabling billing on your Google AI Studio project, or by "
                    "setting GEMINI_CHAT_MODEL in your .env to gemini-flash-latest (an "
                    "alias that always points to Google's current stable Flash model, so "
                    "it won't break again when a model gets retired). If you still see a "
                    "404, that specific model isn't available to your account - check "
                    "https://ai.google.dev/gemini-api/docs/models for what's currently "
                    "offered, or wait for the quota to reset."
                ),
                "error_type": "quota_exceeded",
                "retry_after_seconds": e.retry_after_seconds,
            }), 429
        except GeminiModelUnavailableError as e:
            return jsonify({
                "success": False,
                "error": (
                    f"The model '{e.model_name}' is not available for your Gemini API key "
                    "(commonly because it was deprecated/retired, or restricted to accounts "
                    "that used it before a cutoff date). Set GEMINI_CHAT_MODEL (or "
                    "GEMINI_EMBEDDING_MODEL) in your .env to gemini-flash-latest, which "
                    "always points to Google's current stable Flash model, or check "
                    "https://ai.google.dev/gemini-api/docs/models for what's currently "
                    "offered to your account."
                ),
                "error_type": "model_unavailable",
                "model_name": e.model_name,
            }), 502
        except GeminiServiceError as e:
            return jsonify({"success": False, "error": str(e), "error_type": "ai_service_error"}), 502
        except ValueError as e:
            return jsonify({"success": False, "error": str(e)}), 400
        except PermissionError as e:
            return jsonify({"success": False, "error": str(e)}), 403
        except Exception as e:  # noqa: BLE001
            from flask import current_app

            current_app.logger.exception("Unhandled error in %s", fn.__name__)
            return jsonify({"success": False, "error": "Internal server error"}), 500

    return wrapper


def owns_pdf(fn):
    """Ensure the current user owns the pdf referenced by `pdf_id` kwarg/arg."""

    @functools.wraps(fn)
    def wrapper(*args, pdf_id=None, **kwargs):
        from app.models.pdf import PDF

        pdf = PDF.query.get_or_404(pdf_id)
        if pdf.user_id != current_user.id:
            abort(403)
        return fn(*args, pdf_id=pdf_id, pdf=pdf, **kwargs)

    return wrapper

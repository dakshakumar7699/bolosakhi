"""Live provider using Claude via the official Anthropic Python SDK.
Configured only through environment variables (see .env.example)."""
from __future__ import annotations

import logging
from typing import Optional

from .base import AIConfigurationError, AIProvider, AIProviderError, Attachment
from .prompts import chat_system_prompt, prescription_prompt, report_prompt

log = logging.getLogger(__name__)

# Models that accept the server-side refusal fallback ("fallbacks": "default").
_FALLBACK_MODELS = {"claude-opus-5-5", "claude-opus-5", "claude-fable-5-1", "claude-fable-5-2", "claude-sonnet-5-5"}
_IMAGE_TYPES = {"image/jpeg", "image/png", "image/gif", "image/webp"}
MAX_HISTORY_TURNS = 20

REFUSAL_TEXT = {
    "en": "I'm not able to help with that request. Please speak to a doctor or call the health helpline 104.",
    "kn": "ಈ ವಿನಂತಿಗೆ ನಾನು ಸಹಾಯ ಮಾಡಲು ಸಾಧ್ಯವಿಲ್ಲ. ದಯವಿಟ್ಟು ವೈದ್ಯರನ್ನು ಸಂಪರ್ಕಿಸಿ ಅಥವಾ ಆರೋಗ್ಯ ಸಹಾಯವಾಣಿ 104 ಕರೆ ಮಾಡಿ.",
    "hi": "मैं इस अनुरोध में मदद नहीं कर सकती। कृपया डॉक्टर से बात करें या स्वास्थ्य हेल्पलाइन 104 पर कॉल करें।",
}


_MAX_IMAGE_B64 = 5 * 1024 * 1024  # the API's per-image limit
_MAX_EDGE = 1568  # larger images are downscaled by the API anyway


def _fit_image(media_type: str, data_b64: str) -> tuple[str, str]:
    """Phone photos often exceed the 5 MB image limit: shrink them to a JPEG
    that fits, keeping enough resolution to read a prescription."""
    if len(data_b64) <= _MAX_IMAGE_B64:
        return media_type, data_b64
    import base64
    import io

    from PIL import Image, ImageOps

    img = ImageOps.exif_transpose(Image.open(io.BytesIO(base64.b64decode(data_b64)))).convert("RGB")
    img.thumbnail((_MAX_EDGE, _MAX_EDGE))
    for quality in (85, 70, 55):
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=quality)
        out = base64.b64encode(buf.getvalue()).decode()
        if len(out) <= _MAX_IMAGE_B64:
            return "image/jpeg", out
    return "image/jpeg", out


class AnthropicProvider(AIProvider):
    name = "anthropic"

    def __init__(self, api_key: str, model: str):
        if not api_key or api_key.startswith("your-"):  # unset, or the .env.example placeholder
            raise AIConfigurationError(
                "AI_PROVIDER=anthropic but ANTHROPIC_API_KEY is not set. Add it to your .env file "
                "or set AI_PROVIDER=demo."
            )
        try:
            import anthropic
        except ImportError as exc:  # pragma: no cover
            raise AIConfigurationError("The 'anthropic' Python package is not installed.") from exc
        self._anthropic = anthropic
        self.client = anthropic.Anthropic(api_key=api_key, timeout=90.0, max_retries=2)
        self.model = model

    # -- low-level call ----------------------------------------------------
    def _create(self, system: str, messages: list[dict], language: str) -> str:
        a = self._anthropic
        kwargs = dict(model=self.model, max_tokens=16000, system=system, messages=messages)
        try:
            resp = None
            if self.model in _FALLBACK_MODELS:
                try:
                    # Server-side refusal fallback: if a safety classifier declines,
                    # the API retries on a fallback model automatically.
                    resp = self.client.beta.messages.create(
                        betas=["server-side-fallback-2026-07-01"], fallbacks="default", **kwargs
                    )
                except TypeError:  # older SDK without the `fallbacks` parameter
                    resp = None
            if resp is None:
                resp = self.client.messages.create(**kwargs)
        except a.AuthenticationError as exc:
            raise AIConfigurationError("ANTHROPIC_API_KEY was rejected (invalid or revoked key).") from exc
        except a.PermissionDeniedError as exc:
            raise AIConfigurationError("This API key does not have access to the configured model.") from exc
        except a.NotFoundError as exc:
            raise AIConfigurationError(f"Model '{self.model}' was not found. Check ANTHROPIC_MODEL.") from exc
        except a.RateLimitError as exc:
            raise AIProviderError("The AI service is busy (rate limited). Please try again shortly.") from exc
        except a.APIStatusError as exc:
            log.warning("Anthropic API error %s: %s", exc.status_code, exc)
            raise AIProviderError(f"The AI service returned an error ({exc.status_code}).") from exc
        except a.APIConnectionError as exc:
            raise AIProviderError("Could not reach the AI service. Check the network connection.") from exc

        if resp.stop_reason == "refusal":
            return REFUSAL_TEXT.get(language, REFUSAL_TEXT["en"])
        text = "".join(b.text for b in resp.content if getattr(b, "type", "") == "text").strip()
        if not text:
            raise AIProviderError("The AI service returned an empty answer.")
        return text

    # -- public API --------------------------------------------------------
    def chat(self, history: list[dict], message: str, language: str) -> str:
        msgs: list[dict] = []
        for turn in history[-MAX_HISTORY_TURNS:]:
            if msgs and msgs[-1]["role"] == turn["role"]:
                msgs[-1]["content"] += "\n" + turn["content"]  # keep strict alternation
            else:
                msgs.append({"role": turn["role"], "content": turn["content"]})
        while msgs and msgs[0]["role"] != "user":
            msgs.pop(0)
        if msgs and msgs[-1]["role"] == "user":
            msgs[-1]["content"] += "\n" + message
        else:
            msgs.append({"role": "user", "content": message})
        return self._create(chat_system_prompt(language), msgs, language)

    def explain_prescription(
        self, extracted_text: str, language: str, attachment: Optional[Attachment] = None
    ) -> str:
        content: list[dict] = []
        if attachment and attachment.media_type in _IMAGE_TYPES:
            media_type, data_b64 = _fit_image(attachment.media_type, attachment.data_b64)
            content.append({"type": "image", "source": {"type": "base64", "media_type": media_type, "data": data_b64}})
        elif attachment and attachment.media_type == "application/pdf":
            content.append({"type": "document", "source": {"type": "base64", "media_type": "application/pdf", "data": attachment.data_b64}})
        note = extracted_text.strip() or "(no machine-extracted text available)"
        content.append({"type": "text", "text": f"Machine-extracted text (may contain OCR errors):\n{note}\n\nPlease explain this prescription."})
        return self._create(prescription_prompt(language), [{"role": "user", "content": content}], language)

    def explain_report(self, structured_summary: str, language: str) -> str:
        msg = f"Parsed results:\n{structured_summary}\n\nPlease explain these results."
        return self._create(report_prompt(language), [{"role": "user", "content": msg}], language)

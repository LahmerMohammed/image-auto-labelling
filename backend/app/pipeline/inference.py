import base64
import json
import logging
import os
from typing import Any, Dict, List

import ollama

from app.models import InferenceResult, PreprocessResult


_DEFAULT_MODEL = "gemma3:12b"
_DEFAULT_PROMPT = (
    "You are an image labeling assistant. "
    "Return only JSON with keys 'label' and 'confidence' (0-1 float) describing the primary subject."
)

logger = logging.getLogger(__name__)


class InferenceClient:
    def __init__(
        self,
        model: str | None = None,
    ):
        self.model = model or os.getenv("OLLAMA_MODEL", _DEFAULT_MODEL)

    def predict(self, items: List[PreprocessResult]) -> List[InferenceResult]:
        results: List[InferenceResult] = []
        for it in items:
            raw_output = self._predict_single(it)
            print("Raw output for image_id", it.image_id, ":", raw_output)
            results.append(InferenceResult(image_id=it.image_id, raw_output=raw_output))
        return results

    def _predict_single(self, item: PreprocessResult) -> Dict[str, Any]:
        try:
            response = self._call_ollama(item)
            print("Response:", response)
            return self._parse_response(response)
        except Exception as exc:  # noqa: BLE001 - capture errors for downstream visibility
            logger.exception("Inference failed for image_id=%s path=%s", item.image_id, item.processed_path)
            return {"label": "unknown", "confidence": 0.0, "error": str(exc)}

    def _call_ollama(self, item: PreprocessResult) -> ollama.ChatResponse:
        with open(item.processed_path, "rb") as f:
            image_b64 = base64.b64encode(f.read()).decode("utf-8")

        return ollama.chat(
            model=self.model,
            messages=[
                {
                    "role": "user",
                    "content": _DEFAULT_PROMPT,
                    "images": [image_b64],
                }
            ],
            stream=False,
        )

    def _parse_response(self, response: ollama.ChatResponse) -> Dict[str, Any]:
        if isinstance(response, dict):
            message = response.get("message", {})  # type: ignore[assignment]
            content = str(message.get("content", "")).strip() if isinstance(message, dict) else ""
        else:
            message_obj = getattr(response, "message", None)
            content = str(getattr(message_obj, "content", "")).strip()

        content = self._strip_code_fence(content)

        if content:
            try:
                parsed = json.loads(content)
                if isinstance(parsed, dict):
                    label = str(parsed.get("label", "")).strip() or "unknown"
                    confidence_raw = parsed.get("confidence", 0.0)
                    try:
                        confidence = float(confidence_raw)
                    except (TypeError, ValueError):
                        logger.warning("Invalid confidence value: %s", confidence_raw)

                        confidence = 0.0
                    return {"label": label, "confidence": confidence, "raw_response": parsed}
            except json.JSONDecodeError:
                logger.warning("Non-JSON response for image content: %s", content)
                pass

        label = content or "unknown"
        return {"label": label, "confidence": 0.0, "raw_response": response}

    @staticmethod
    def _strip_code_fence(text: str) -> str:
        if text.startswith("```"):
            lines = text.splitlines()
            # drop opening fence (may include language)
            lines = lines[1:]
            if lines and lines[-1].strip().startswith("```"):
                lines = lines[:-1]
            return "\n".join(lines).strip()
        return text


def run_inference(client: InferenceClient, items: List[PreprocessResult]) -> List[InferenceResult]:
    return client.predict(items)

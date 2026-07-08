"""
BrowserPilot AI - Vision Agent
Last-resort recovery step: when a CSS selector fails, take a screenshot and
ask Gemini's multimodal model to describe where the target element is and
suggest an alternative selector or approximate click coordinates. This lets
the Browser Agent keep going instead of crashing on brittle selectors.
"""
import base64
import json
import re

from config import settings


class VisionAgent:
    def __init__(self):
        self.enabled = bool(settings.GEMINI_API_KEY) and settings.AI_PROVIDER == "gemini"

    def locate_element(self, screenshot_path: str, target_description: str) -> dict:
        """Returns {"selector_guess": str | None, "x": int | None, "y": int | None,
        "reasoning": str}. Falls back to an empty guess if vision assistance
        is unavailable so callers can always treat this as best-effort."""
        if not self.enabled:
            return {"selector_guess": None, "x": None, "y": None, "reasoning": "vision agent disabled"}

        try:
            import google.generativeai as genai

            genai.configure(api_key=settings.GEMINI_API_KEY)
            model = genai.GenerativeModel(settings.GEMINI_MODEL)
            with open(screenshot_path, "rb") as f:
                image_bytes = f.read()

            prompt = (
                "You are helping a browser automation agent recover from a failed "
                f"selector. The agent is looking for: '{target_description}'. "
                "Look at the attached screenshot and respond with ONLY JSON: "
                '{"x": <int pixel x or null>, "y": <int pixel y or null>, '
                '"reasoning": "<short reasoning>"}'
            )
            response = model.generate_content(
                [
                    {"mime_type": "image/png", "data": base64.b64encode(image_bytes).decode()},
                    prompt,
                ]
            )
            cleaned = re.sub(r"^```json|```$", "", response.text.strip(), flags=re.MULTILINE).strip()
            data = json.loads(cleaned)
            return {
                "selector_guess": None,
                "x": data.get("x"),
                "y": data.get("y"),
                "reasoning": data.get("reasoning", ""),
            }
        except Exception as exc:  # noqa: BLE001 - vision is best-effort only
            return {"selector_guess": None, "x": None, "y": None, "reasoning": f"vision fallback failed: {exc}"}


vision_agent = VisionAgent()

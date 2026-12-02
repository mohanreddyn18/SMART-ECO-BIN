import asyncio
import os
import logging
from typing import Dict, Any, Optional

logger = logging.getLogger("ecosort.gemini")

DEFAULT_GEMINI_MODEL = "gemini-2.0-flash"


class GeminiServiceUnavailable(RuntimeError):
    pass


class GeminiAIService:
    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY", "").strip()
        self.model_name = os.getenv("GEMINI_MODEL", DEFAULT_GEMINI_MODEL).strip() or DEFAULT_GEMINI_MODEL
        timeout_seconds = float(os.getenv("GEMINI_REQUEST_TIMEOUT_SECONDS", "20"))
        self.timeout_seconds = timeout_seconds
        self.client_available = False
        self.client = None

        if not self.api_key:
            return

        try:
            from google import genai
            from google.genai import types

            http_options = types.HttpOptions(timeout=int(timeout_seconds * 1000))
            self.client = genai.Client(api_key=self.api_key, http_options=http_options)
            self.client_available = True
            logger.info("Gemini API client configured.")
        except Exception as e:
            logger.warning("Failed to initialize Gemini API client: %s", type(e).__name__)
            self.client = None

    async def _generate(self, prompt: str, system_instruction: str, max_output_tokens: int = 512) -> str:
        if not self.client_available or not self.client:
            raise GeminiServiceUnavailable("Gemini AI is not configured.")

        try:
            from google.genai import types

            config = types.GenerateContentConfig(
                system_instruction=system_instruction,
                max_output_tokens=max_output_tokens,
            )
            operation = self.client.aio.models.generate_content(
                model=self.model_name,
                contents=prompt,
                config=config,
            )
            response = await asyncio.wait_for(operation, timeout=self.timeout_seconds)
            text = getattr(response, "text", None)
            if not isinstance(text, str) or not text.strip():
                raise GeminiServiceUnavailable("Gemini returned an empty response.")
            return text.strip()
        except GeminiServiceUnavailable:
            raise
        except asyncio.TimeoutError as e:
            raise GeminiServiceUnavailable("The Gemini request took too long to complete.") from e
        except Exception as e:
            logger.warning("Gemini request failed: %s", type(e).__name__)
            raise GeminiServiceUnavailable("Gemini AI is temporarily unavailable.") from e

    async def query_waste_ai(self, prompt: str, classification: Optional[Dict[str, Any]] = None) -> str:
        system_instruction = (
            "You are WasteAI for EcoSort AI. Answer waste segregation questions clearly and safely without changing classification metadata. "
            "Use only the provided classifier metadata, user prompt, and recognized local waste guidance. "
            "Never invent classification results or unsupported disposal facilities."
        )
        if classification:
            import json
            provider_prompt = (
                f"User request: {prompt}\n"
                f"Classifier metadata: {json.dumps(classification, ensure_ascii=False)}"
            )
        else:
            provider_prompt = prompt

        return await self._generate(provider_prompt, system_instruction)

    def get_grounded_fallback(self, prompt: str) -> str:
        q = prompt.lower()
        if "battery" in q:
            return "Keep batteries isolated, tape exposed terminals, and take them to a designated hazardous waste or e-waste collection point."
        if "pizza" in q or "grease" in q:
            return "Remove clean, dry cardboard sections for recycling. Discard the greasy, food-contaminated portion in organic or residual waste according to local rules."
        if "plastic" in q or "bottle" in q:
            return "Empty and rinse plastic containers, leave loose caps as required locally, and place accepted items in the dry recycling stream."
        if "glass" in q:
            return "Rinse glass containers and place them in the appropriate glass or dry recycling stream. Keep broken glass safely contained."
        return "Separate clean dry recyclables from biodegradable waste. Use hazardous collection services for batteries, chemicals, and electronic equipment."

    async def query_sanitation_ai(self, prompt: str, telemetry: Dict[str, Any]) -> Dict[str, Any]:
        import json

        san = telemetry.get("sanitation", {})
        anoms = telemetry.get("anomalies", [])
        analytics = telemetry.get("analytics", {})
        grounded = {
            "analytics": analytics,
            "sanitation": san,
            "anomalies": anoms,
        }

        system_instruction = (
            "You are SanitationAI for EcoSort AI. Use only the supplied verified telemetry. "
            "Never invent numbers or sanitation incidents; no physical sensors are connected."
        )
        provider_prompt = f"User request: {prompt}\nVerified telemetry: {json.dumps(grounded, ensure_ascii=False)}"

        if "summarize" in prompt.lower() or "summary" in prompt.lower():
            function_called = None
        elif "anomal" in prompt.lower() or "outlier" in prompt.lower():
            function_called = "get_anomalies()"
        elif "status" in prompt.lower() or "posture" in prompt.lower():
            function_called = "get_sanitation_status()"
        elif "distribution" in prompt.lower() or "category" in prompt.lower():
            function_called = "get_waste_distribution()"
        else:
            function_called = None

        try:
            reply = await self._generate(provider_prompt, system_instruction)
        except GeminiServiceUnavailable:
            reply = (
                f"Current sanitation status: {san.get('currentStatus', 'UNAVAILABLE')}. "
                f"The system reports {len(anoms)} active anomalies. "
                f"Use the verified analytics and anomaly views for operational decisions."
            )

        return {
            "reply": reply,
            "function_called": function_called,
            "telemetry_grounded": True,
        }


gemini_service = GeminiAIService()

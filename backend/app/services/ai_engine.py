"""
RivalWatch — AI Analysis Engine

Multi-provider AI analysis using LiteLLM.
Supports OpenAI, Anthropic, Google Gemini, and Ollama (local).
"""

from __future__ import annotations

import json
import os
from typing import Any

import litellm

from app.config import settings
from app.utils.helpers import build_unified_diff, get_logger, truncate

logger = get_logger(__name__)

# Keep LiteLLM output concise in production logs
litellm.suppress_debug_info = True


class AIEngine:
    """
    AI analysis engine using LiteLLM for multi-provider support.

    One unified interface for OpenAI, Claude, Gemini, and Ollama.
    Users just set AI_MODEL (and matching API key) in .env and it works.
    """

    def __init__(self, model: str = ""):
        self._explicit_model = model
        logger.info(f"AI Engine initialized with model: {self.model}")

    @property
    def model(self) -> str:
        return self._explicit_model or settings.ai_model

    @property
    def provider(self) -> str:
        model = (self.model or "").lower()
        if model.startswith("ollama/"):
            return "ollama"
        if model.startswith("gemini/") or "gemini" in model:
            return "gemini"
        if model.startswith("anthropic/") or model.startswith("claude"):
            return "anthropic"
        return "openai"

    def _get_api_key(self) -> str | None:
        provider = self.provider
        if provider == "openai":
            return settings.openai_api_key or os.getenv("OPENAI_API_KEY") or None
        if provider == "anthropic":
            return settings.anthropic_api_key or os.getenv("ANTHROPIC_API_KEY") or None
        if provider == "gemini":
            return settings.gemini_api_key or os.getenv("GEMINI_API_KEY") or None
        return None

    def is_configured(self) -> bool:
        """Return True when the active AI provider has usable credentials."""
        if self.provider == "ollama":
            return bool(settings.ollama_base_url)
        return bool(self._get_api_key())

    def _parse_json_response(self, text: str) -> dict[str, Any]:
        cleaned = text.strip()
        if cleaned.startswith("```"):
            cleaned = cleaned.split("\n", 1)[1] if "\n" in cleaned else cleaned
            cleaned = cleaned.rsplit("```", 1)[0]
        return dict(json.loads(cleaned.strip()))

    async def _complete(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.3,
        max_tokens: int = 2000,
        history: list[dict[str, str]] | None = None,
    ) -> tuple[str, int]:
        """
        Send a completion request to the configured LLM.

        Returns:
            Tuple of (response_text, tokens_used)
        """
        if not self.is_configured():
            raise RuntimeError(
                f"AI provider '{self.provider}' is not configured. "
                "Add the matching API key to .env to enable AI analysis."
            )

        try:
            messages: list[dict[str, str]] = [{"role": "system", "content": system_prompt}]
            if history:
                for turn in history[-8:]:
                    role = turn.get("role", "")
                    content = turn.get("content", "")
                    if role in {"user", "assistant"} and content:
                        messages.append({"role": role, "content": content})
            messages.append({"role": "user", "content": user_prompt})

            kwargs: dict[str, Any] = {
                "model": self.model,
                "messages": messages,
                "temperature": temperature,
                "max_tokens": max_tokens,
            }

            if self.provider == "ollama":
                kwargs["api_base"] = settings.ollama_base_url
            else:
                api_key = self._get_api_key()
                if api_key:
                    kwargs["api_key"] = api_key

            response = await litellm.acompletion(**kwargs)

            text = response.choices[0].message.content or ""
            tokens = response.usage.total_tokens if response.usage else 0

            logger.info(f"AI completion: {tokens} tokens used ({self.model})")
            return text, tokens

        except Exception as e:
            logger.exception(f"AI completion error: {e}")
            raise

    async def analyze_changes(
        self,
        old_content: str,
        new_content: str,
        competitor_name: str,
        url: str,
    ) -> dict[str, Any]:
        """
        Analyze changes between two snapshots of a competitor's page.

        Sends a compact unified diff instead of truncating full pages so changes
        anywhere on long pricing/product pages are caught accurately.
        """
        system_prompt = """You are a competitive intelligence analyst. Compare a unified diff of a
competitor's web page and identify meaningful business changes (ignore timestamps, cookie banners,
minor typos, or navigation noise).

Respond in valid JSON with this structure:
{
    "has_significant_changes": true/false,
    "change_type": "price_change|new_product|offer_launched|content_update|new_feature|general",
    "priority": "critical|high|medium|low",
    "title": "Brief title of the change (max 100 chars)",
    "summary": "2-3 sentence summary of what changed and why it matters",
    "details": {
        "changes": ["list", "of", "specific", "changes"],
        "business_impact": "How this could affect the market",
        "recommended_action": "What the user should consider doing"
    }
}

If no significant changes, set has_significant_changes to false and provide minimal details."""

        diff_text = build_unified_diff(old_content, new_content, max_chars=8000)
        if not diff_text:
            diff_text = (
                f"PREVIOUS:\n{truncate(old_content, 3000)}\n\n"
                f"CURRENT:\n{truncate(new_content, 3000)}"
            )

        user_prompt = f"""Competitor: {competitor_name}
URL: {url}

=== UNIFIED DIFF ===
{diff_text}

Analyze the business significance of these changes."""

        text, tokens = await self._complete(system_prompt, user_prompt)

        try:
            result = self._parse_json_response(text)
            result["model_used"] = self.model
            result["tokens_used"] = tokens
            return result
        except json.JSONDecodeError:
            logger.warning("Failed to parse AI response as JSON, returning raw text")
            return {
                "has_significant_changes": True,
                "change_type": "general",
                "priority": "medium",
                "title": "Changes detected",
                "summary": text[:500],
                "details": {"raw_response": text},
                "model_used": self.model,
                "tokens_used": tokens,
            }

    async def generate_swot(self, competitor_data: dict[str, Any]) -> dict[str, Any]:
        """Generate a SWOT analysis for a competitor."""
        system_prompt = """You are a strategic business analyst. Generate a SWOT analysis based on
the competitor data provided.

Respond in valid JSON:
{
    "strengths": ["list of strengths"],
    "weaknesses": ["list of weaknesses"],
    "opportunities": ["list of opportunities for our user against this competitor"],
    "threats": ["list of threats this competitor poses"],
    "summary": "Overall strategic assessment in 2-3 sentences"
}"""

        user_prompt = f"Analyze this competitor:\n{json.dumps(competitor_data, indent=2, default=str)}"

        text, tokens = await self._complete(system_prompt, user_prompt, max_tokens=3000)

        try:
            result = self._parse_json_response(text)
            result["model_used"] = self.model
            result["tokens_used"] = tokens
            return result
        except json.JSONDecodeError:
            return {"raw_response": text, "model_used": self.model, "tokens_used": tokens}

    async def analyze_pricing(self, pricing_content: str, competitor_name: str) -> dict[str, Any]:
        """Extract and analyze pricing information from page content."""
        system_prompt = """You are a pricing analyst. Extract pricing information from the
competitor's pricing page content.

Respond in valid JSON:
{
    "plans": [
        {
            "name": "Plan name",
            "price": "$XX/mo",
            "billing_cycle": "monthly|yearly|one-time",
            "features": ["feature 1", "feature 2"],
            "target_audience": "Who this plan is for"
        }
    ],
    "pricing_model": "subscription|freemium|usage-based|one-time|enterprise",
    "has_free_tier": true/false,
    "has_enterprise_plan": true/false,
    "notable_observations": "Any notable pricing strategy observations",
    "currency": "USD"
}"""

        user_prompt = (
            f"Competitor: {competitor_name}\n\n"
            f"Pricing page content:\n{truncate(pricing_content, 6000)}"
        )

        text, tokens = await self._complete(system_prompt, user_prompt, max_tokens=3000)

        try:
            result = self._parse_json_response(text)
            result["model_used"] = self.model
            result["tokens_used"] = tokens
            return result
        except json.JSONDecodeError:
            return {"raw_response": text, "model_used": self.model, "tokens_used": tokens}

    async def chat(
        self,
        message: str,
        context: str = "",
        history: list[dict[str, str]] | None = None,
    ) -> tuple[str, str]:
        """
        Chat with the AI about competitors.

        Args:
            message: User's question
            context: Additional context about competitors
            history: Optional recent conversation turns

        Returns:
            Tuple of (response_text, model_used)
        """
        system_prompt = """You are RivalWatch AI, a competitive intelligence assistant.
You help users understand their competitors based on the data collected by the monitoring system.

Be concise, actionable, and data-driven. When referencing specific data points, cite the source.
If you don't have enough data to answer, say so clearly and suggest what monitoring could help."""

        user_prompt = message
        if context:
            user_prompt = f"Context about competitors:\n{context}\n\nUser question: {message}"

        text, _tokens = await self._complete(
            system_prompt,
            user_prompt,
            temperature=0.5,
            max_tokens=2000,
            history=history,
        )
        return text, self.model


# Singleton instance
ai_engine = AIEngine()

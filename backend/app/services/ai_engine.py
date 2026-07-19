"""
RivalWatch — AI Analysis Engine

Multi-provider AI analysis using LiteLLM.
Supports OpenAI, Anthropic, Google Gemini, and Ollama (local).
"""

from __future__ import annotations

import json
from typing import Any, Optional

import litellm

from app.config import settings
from app.utils.helpers import get_logger, truncate

logger = get_logger(__name__)

# Configure LiteLLM
litellm.set_verbose = False

# Set API keys from settings
if settings.openai_api_key:
    litellm.openai_key = settings.openai_api_key
if settings.anthropic_api_key:
    litellm.anthropic_key = settings.anthropic_api_key
if settings.gemini_api_key:
    litellm.gemini_key = settings.gemini_api_key


class AIEngine:
    """
    AI analysis engine using LiteLLM for multi-provider support.

    One unified interface for OpenAI, Claude, Gemini, and Ollama.
    Users just set AI_MODEL in .env and it works.
    """

    def __init__(self, model: str = ""):
        self.model = model or settings.ai_model
        logger.info(f"AI Engine initialized with model: {self.model}")

    async def _complete(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.3,
        max_tokens: int = 2000,
    ) -> tuple[str, int]:
        """
        Send a completion request to the configured LLM.

        Returns:
            Tuple of (response_text, tokens_used)
        """
        try:
            # Build kwargs for LiteLLM
            kwargs: dict[str, Any] = {
                "model": self.model,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                "temperature": temperature,
                "max_tokens": max_tokens,
            }

            # Add Ollama base URL if using Ollama
            if self.model.startswith("ollama/"):
                kwargs["api_base"] = settings.ollama_base_url

            response = await litellm.acompletion(**kwargs)

            text = response.choices[0].message.content or ""
            tokens = response.usage.total_tokens if response.usage else 0

            logger.info(f"AI completion: {tokens} tokens used")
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

        Returns structured analysis with change type, priority, and summary.
        """
        system_prompt = """You are a competitive intelligence analyst. Compare two versions of a 
competitor's web page and identify meaningful business changes.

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

        user_prompt = f"""Competitor: {competitor_name}
URL: {url}

=== PREVIOUS VERSION ===
{truncate(old_content, 3000)}

=== CURRENT VERSION ===
{truncate(new_content, 3000)}

Analyze the changes between these two versions."""

        text, tokens = await self._complete(system_prompt, user_prompt)

        try:
            # Try to parse JSON from the response
            # Handle markdown code blocks
            cleaned = text.strip()
            if cleaned.startswith("```"):
                cleaned = cleaned.split("\n", 1)[1] if "\n" in cleaned else cleaned
                cleaned = cleaned.rsplit("```", 1)[0]
            result = json.loads(cleaned)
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
            cleaned = text.strip()
            if cleaned.startswith("```"):
                cleaned = cleaned.split("\n", 1)[1] if "\n" in cleaned else cleaned
                cleaned = cleaned.rsplit("```", 1)[0]
            result = json.loads(cleaned)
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

        user_prompt = f"Competitor: {competitor_name}\n\nPricing page content:\n{truncate(pricing_content, 4000)}"

        text, tokens = await self._complete(system_prompt, user_prompt, max_tokens=3000)

        try:
            cleaned = text.strip()
            if cleaned.startswith("```"):
                cleaned = cleaned.split("\n", 1)[1] if "\n" in cleaned else cleaned
                cleaned = cleaned.rsplit("```", 1)[0]
            result = json.loads(cleaned)
            result["model_used"] = self.model
            result["tokens_used"] = tokens
            return result
        except json.JSONDecodeError:
            return {"raw_response": text, "model_used": self.model, "tokens_used": tokens}

    async def chat(
        self,
        message: str,
        context: str = "",
    ) -> tuple[str, str]:
        """
        Chat with the AI about competitors.

        Args:
            message: User's question
            context: Additional context about competitors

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

        text, tokens = await self._complete(system_prompt, user_prompt, temperature=0.5, max_tokens=2000)
        return text, self.model


# Singleton instance
ai_engine = AIEngine()

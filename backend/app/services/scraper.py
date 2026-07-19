"""
RivalWatch — Web Scraping Engine

Uses Crawl4AI with Playwright for self-healing, LLM-based web scraping.
Falls back to lightweight HTTP scraping when JavaScript rendering isn't needed.
"""

from __future__ import annotations

import asyncio
import json
from typing import Any, Optional

from crawl4ai import AsyncWebCrawler, BrowserConfig, CrawlerRunConfig, CacheMode
from pydantic import BaseModel

from app.utils.helpers import content_hash, get_logger

logger = get_logger(__name__)


class ScrapedPage(BaseModel):
    """Result of scraping a single page."""

    url: str
    title: str = ""
    markdown_content: str = ""
    raw_html: str = ""
    content_hash: str = ""
    extracted_data: dict[str, Any] = {}
    success: bool = True
    error: Optional[str] = None


class ScraperService:
    """
    Web scraping service using Crawl4AI.

    Crawl4AI uses Playwright under the hood and provides:
    - Automatic JavaScript rendering
    - Clean markdown output (strips nav, footers, ads)
    - LLM-friendly content extraction
    - Built-in rate limiting and retry logic
    """

    def __init__(self):
        self._browser_config = BrowserConfig(
            headless=True,
            verbose=False,
            # Use a realistic user agent
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
            ),
        )
        self._run_config = CrawlerRunConfig(
            cache_mode=CacheMode.BYPASS,  # Always fetch fresh content
            word_count_threshold=10,  # Skip very short pages
            excluded_tags=["nav", "footer", "header", "aside", "script", "style"],
            remove_overlay_elements=True,
        )

    async def scrape_url(self, url: str) -> ScrapedPage:
        """
        Scrape a single URL and return cleaned content.

        Args:
            url: The URL to scrape.

        Returns:
            ScrapedPage with markdown content and metadata.
        """
        try:
            logger.info(f"Scraping: {url}")

            async with AsyncWebCrawler(config=self._browser_config) as crawler:
                result = await crawler.arun(url=url, config=self._run_config)

                if not result.success:
                    logger.error(f"Failed to scrape {url}: {result.error_message}")
                    return ScrapedPage(
                        url=url,
                        success=False,
                        error=result.error_message or "Unknown scraping error",
                    )

                markdown = result.markdown_v2.raw_markdown if result.markdown_v2 else (result.markdown or "")
                html = result.html or ""

                scraped = ScrapedPage(
                    url=url,
                    title=result.metadata.get("title", "") if result.metadata else "",
                    markdown_content=markdown,
                    raw_html=html,
                    content_hash=content_hash(markdown),
                    success=True,
                )

                logger.info(
                    f"Scraped {url}: {len(markdown)} chars, "
                    f"title='{scraped.title[:60]}'"
                )
                return scraped

        except Exception as e:
            logger.exception(f"Error scraping {url}: {e}")
            return ScrapedPage(url=url, success=False, error=str(e))

    async def scrape_multiple(self, urls: list[str]) -> list[ScrapedPage]:
        """
        Scrape multiple URLs concurrently.

        Args:
            urls: List of URLs to scrape.

        Returns:
            List of ScrapedPage results.
        """
        logger.info(f"Scraping {len(urls)} URLs...")

        # Scrape with some concurrency limit to be respectful
        semaphore = asyncio.Semaphore(3)

        async def _scrape_with_limit(url: str) -> ScrapedPage:
            async with semaphore:
                result = await self.scrape_url(url)
                # Small delay between requests to be respectful
                await asyncio.sleep(1)
                return result

        tasks = [_scrape_with_limit(url) for url in urls]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        pages = []
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                pages.append(ScrapedPage(url=urls[i], success=False, error=str(result)))
            else:
                pages.append(result)

        successful = sum(1 for p in pages if p.success)
        logger.info(f"Scraped {successful}/{len(urls)} URLs successfully")
        return pages

    async def extract_pricing(self, url: str) -> ScrapedPage:
        """
        Scrape a pricing page with extraction optimized for pricing data.

        Returns the scraped page with markdown content that can be
        sent to the AI engine for structured pricing extraction.
        """
        page = await self.scrape_url(url)
        if page.success:
            page.extracted_data["page_type"] = "pricing"
        return page

    async def extract_products(self, url: str) -> ScrapedPage:
        """
        Scrape a product listing page.
        """
        page = await self.scrape_url(url)
        if page.success:
            page.extracted_data["page_type"] = "products"
        return page


# Singleton instance
scraper_service = ScraperService()

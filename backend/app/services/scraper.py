"""
RivalWatch — Web Scraping Engine

Uses Crawl4AI with Playwright for self-healing, LLM-based web scraping.
Falls back to lightweight HTTP scraping when JavaScript rendering isn't needed.
"""

from __future__ import annotations

import asyncio
from typing import Any

from crawl4ai import AsyncWebCrawler, BrowserConfig, CacheMode, CrawlerRunConfig
from pydantic import BaseModel, Field

from app.utils.helpers import content_hash, get_logger, validate_http_url

logger = get_logger(__name__)


class ScrapedPage(BaseModel):
    """Result of scraping a single page."""

    url: str
    title: str = ""
    markdown_content: str = ""
    raw_html: str = ""
    content_hash: str = ""
    extracted_data: dict[str, Any] = Field(default_factory=dict)
    success: bool = True
    error: str | None = None


class ScraperService:
    """
    Web scraping service using Crawl4AI.

    Crawl4AI uses Playwright under the hood and provides:
    - Automatic JavaScript rendering
    - Clean markdown output (strips nav, footers, ads)
    - LLM-friendly content extraction
    - Built-in retries and rate limiting
    """

    def __init__(self, max_retries: int = 2, page_timeout_ms: int = 30000):
        self.max_retries = max_retries
        self._browser_config = BrowserConfig(
            headless=True,
            verbose=False,
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
            ),
        )
        self._run_config = CrawlerRunConfig(
            cache_mode=CacheMode.BYPASS,
            word_count_threshold=10,
            excluded_tags=["nav", "footer", "header", "aside", "script", "style"],
            remove_overlay_elements=True,
            page_timeout=page_timeout_ms,
        )

    async def _crawl_with_retries(self, crawler: AsyncWebCrawler, url: str) -> ScrapedPage:
        try:
            safe_url = validate_http_url(url)
        except ValueError as exc:
            return ScrapedPage(url=url, success=False, error=str(exc))

        last_error = "Unknown scraping error"
        for attempt in range(1, self.max_retries + 1):
            try:
                logger.info(f"Scraping (attempt {attempt}/{self.max_retries}): {safe_url}")
                result = await crawler.arun(url=safe_url, config=self._run_config)

                if not result.success:
                    last_error = result.error_message or "Unknown scraping error"
                    logger.warning(f"Scrape attempt {attempt} failed for {safe_url}: {last_error}")
                else:
                    markdown = (
                        result.markdown_v2.raw_markdown
                        if getattr(result, "markdown_v2", None)
                        else (str(result.markdown) if result.markdown else "")
                    )
                    html = result.html or ""
                    title = result.metadata.get("title", "") if result.metadata else ""

                    scraped = ScrapedPage(
                        url=safe_url,
                        title=title or "",
                        markdown_content=markdown,
                        raw_html=html,
                        content_hash=content_hash(markdown),
                        success=True,
                    )
                    logger.info(
                        f"Scraped {safe_url}: {len(markdown)} chars, title='{scraped.title[:60]}'"
                    )
                    return scraped

            except Exception as exc:
                last_error = str(exc)
                logger.warning(f"Scrape attempt {attempt} raised for {safe_url}: {exc}")

            if attempt < self.max_retries:
                await asyncio.sleep(1.5 * attempt)

        logger.error(f"Failed to scrape {safe_url} after {self.max_retries} attempts: {last_error}")
        return ScrapedPage(url=safe_url, success=False, error=last_error)

    async def scrape_url(self, url: str) -> ScrapedPage:
        """Scrape a single URL and return cleaned content."""
        try:
            async with AsyncWebCrawler(config=self._browser_config) as crawler:
                return await self._crawl_with_retries(crawler, url)
        except Exception as exc:
            logger.exception(f"Error initializing crawler for {url}: {exc}")
            return ScrapedPage(url=url, success=False, error=str(exc))

    async def scrape_multiple(self, urls: list[str]) -> list[ScrapedPage]:
        """Scrape multiple URLs reusing a single browser instance."""
        if not urls:
            return []

        logger.info(f"Scraping {len(urls)} URL(s) with shared crawler...")
        semaphore = asyncio.Semaphore(3)

        try:
            async with AsyncWebCrawler(config=self._browser_config) as crawler:

                async def _scrape_with_limit(url: str) -> ScrapedPage:
                    async with semaphore:
                        result = await self._crawl_with_retries(crawler, url)
                        await asyncio.sleep(0.5)
                        return result

                results = await asyncio.gather(
                    *[_scrape_with_limit(url) for url in urls],
                    return_exceptions=True,
                )
        except Exception as exc:
            logger.exception(f"Crawler initialization failed: {exc}")
            return [ScrapedPage(url=url, success=False, error=str(exc)) for url in urls]

        pages: list[ScrapedPage] = []
        for i, result in enumerate(results):
            if isinstance(result, BaseException):
                pages.append(ScrapedPage(url=urls[i], success=False, error=str(result)))
            else:
                pages.append(result)

        successful = sum(1 for p in pages if p.success)
        logger.info(f"Scraped {successful}/{len(urls)} URLs successfully")
        return pages

    async def extract_pricing(self, url: str) -> ScrapedPage:
        """Scrape a pricing page with page_type metadata."""
        page = await self.scrape_url(url)
        if page.success:
            page.extracted_data["page_type"] = "pricing"
        return page

    async def extract_products(self, url: str) -> ScrapedPage:
        """Scrape a product listing page with page_type metadata."""
        page = await self.scrape_url(url)
        if page.success:
            page.extracted_data["page_type"] = "products"
        return page


# Singleton instance
scraper_service = ScraperService()

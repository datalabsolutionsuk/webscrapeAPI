"""HTML scraper using requests and BeautifulSoup."""

import aiohttp
from bs4 import BeautifulSoup
from typing import Dict, Any, Optional, List
from urllib.parse import urljoin

from .base import BaseScraper
from ..schemas import SelectorConfig


class HTMLScraper(BaseScraper):
    """Scraper for static HTML pages using aiohttp and BeautifulSoup."""

    async def scrape(
        self,
        selectors: Optional[List[SelectorConfig]] = None,
        extract_images: bool = False,
        extract_links: bool = False,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Scrape HTML content from URL.

        Args:
            selectors: List of CSS/XPath selectors
            extract_images: Extract all image URLs
            extract_links: Extract all links
            **kwargs: Additional options

        Returns:
            Dictionary with scraped data
        """
        result = {
            "url": self.url,
            "status_code": None,
            "title": None,
            "meta_description": None,
            "extracted_data": {},
            "images": [],
            "links": [],
            "raw_html": None
        }

        async with aiohttp.ClientSession() as session:
            async with session.get(
                self.url,
                headers=self.headers,
                cookies=self.cookies,
                proxy=self.proxy,
                timeout=aiohttp.ClientTimeout(total=self.timeout),
                allow_redirects=True
            ) as response:
                result["status_code"] = response.status
                html_content = await response.text()

        # Parse HTML
        soup = BeautifulSoup(html_content, 'lxml')

        # Extract basic metadata
        result["title"] = soup.title.string if soup.title else None

        meta_desc = soup.find("meta", attrs={"name": "description"})
        if meta_desc:
            result["meta_description"] = meta_desc.get("content", "")

        # Extract data using selectors
        if selectors:
            for selector_config in selectors:
                result["extracted_data"][selector_config.name] = self._extract_with_selector(
                    soup, selector_config
                )

        # Extract images
        if extract_images:
            result["images"] = self._extract_images(soup)

        # Extract links
        if extract_links:
            result["links"] = self._extract_links(soup)

        # Optionally include raw HTML
        if kwargs.get("include_html", False):
            result["raw_html"] = html_content

        return result

    def _extract_with_selector(self, soup: BeautifulSoup, config: SelectorConfig) -> Any:
        """
        Extract data using selector configuration.

        Args:
            soup: BeautifulSoup object
            config: Selector configuration

        Returns:
            Extracted data
        """
        if config.selector_type == "css":
            elements = soup.select(config.selector)
        else:  # xpath - convert to css if possible or use lxml
            elements = soup.select(config.selector)

        if not elements:
            return None if not config.multiple else []

        def extract_element(elem):
            if config.attribute:
                return elem.get(config.attribute, "")
            return self.clean_text(elem.get_text())

        if config.multiple:
            return [extract_element(elem) for elem in elements]
        else:
            return extract_element(elements[0]) if elements else None

    def _extract_images(self, soup: BeautifulSoup) -> List[Dict[str, str]]:
        """
        Extract all images from the page.

        Args:
            soup: BeautifulSoup object

        Returns:
            List of image data
        """
        images = []
        for img in soup.find_all("img"):
            src = img.get("src", "")
            if src:
                images.append({
                    "url": urljoin(self.url, src),
                    "alt": img.get("alt", ""),
                    "title": img.get("title", "")
                })
        return images

    def _extract_links(self, soup: BeautifulSoup) -> List[Dict[str, str]]:
        """
        Extract all links from the page.

        Args:
            soup: BeautifulSoup object

        Returns:
            List of link data
        """
        links = []
        for link in soup.find_all("a", href=True):
            href = link.get("href", "")
            if href:
                links.append({
                    "url": urljoin(self.url, href),
                    "text": self.clean_text(link.get_text()),
                    "title": link.get("title", "")
                })
        return links

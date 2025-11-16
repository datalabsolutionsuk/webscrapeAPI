"""Selenium-based scraper for JavaScript-heavy pages."""

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup
from typing import Dict, Any, Optional, List
from urllib.parse import urljoin
import asyncio
import base64

from .base import BaseScraper
from ..schemas import SelectorConfig


class SeleniumScraper(BaseScraper):
    """Scraper for dynamic JavaScript pages using Selenium."""

    async def scrape(
        self,
        selectors: Optional[List[SelectorConfig]] = None,
        extract_images: bool = False,
        extract_links: bool = False,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Scrape dynamic content using Selenium.

        Args:
            selectors: List of CSS/XPath selectors
            extract_images: Extract all image URLs
            extract_links: Extract all links
            **kwargs: Additional options (wait_for, screenshot, etc.)

        Returns:
            Dictionary with scraped data
        """
        # Run Selenium in executor to avoid blocking
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            None,
            self._scrape_sync,
            selectors,
            extract_images,
            extract_links,
            kwargs
        )

    def _scrape_sync(
        self,
        selectors: Optional[List[SelectorConfig]],
        extract_images: bool,
        extract_links: bool,
        options: Dict
    ) -> Dict[str, Any]:
        """
        Synchronous scraping with Selenium.

        Args:
            selectors: List of selectors
            extract_images: Extract images flag
            extract_links: Extract links flag
            options: Additional options

        Returns:
            Scraped data dictionary
        """
        result = {
            "url": self.url,
            "title": None,
            "extracted_data": {},
            "images": [],
            "links": [],
            "screenshot": None
        }

        # Configure Chrome options
        chrome_options = Options()
        chrome_options.add_argument("--headless")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument(f"user-agent={self.headers.get('User-Agent', 'Mozilla/5.0')}")

        driver = None
        try:
            # Initialize driver
            driver = webdriver.Chrome(options=chrome_options)
            driver.set_page_load_timeout(self.timeout)

            # Load page
            driver.get(self.url)

            # Wait for specific element if specified
            wait_for = options.get("wait_for")
            if wait_for:
                WebDriverWait(driver, 10).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, wait_for))
                )

            # Get page source
            page_source = driver.page_source
            soup = BeautifulSoup(page_source, 'lxml')

            # Extract title
            result["title"] = driver.title

            # Extract data using selectors
            if selectors:
                for selector_config in selectors:
                    result["extracted_data"][selector_config.name] = self._extract_with_selenium(
                        driver, soup, selector_config
                    )

            # Extract images
            if extract_images:
                result["images"] = self._extract_images(soup)

            # Extract links
            if extract_links:
                result["links"] = self._extract_links(soup)

            # Take screenshot if requested
            if options.get("screenshot", False):
                screenshot = driver.get_screenshot_as_png()
                result["screenshot"] = base64.b64encode(screenshot).decode('utf-8')

        finally:
            if driver:
                driver.quit()

        return result

    def _extract_with_selenium(
        self,
        driver: webdriver.Chrome,
        soup: BeautifulSoup,
        config: SelectorConfig
    ) -> Any:
        """
        Extract data using Selenium and selector config.

        Args:
            driver: Selenium WebDriver
            soup: BeautifulSoup object
            config: Selector configuration

        Returns:
            Extracted data
        """
        try:
            if config.selector_type == "css":
                if config.multiple:
                    elements = driver.find_elements(By.CSS_SELECTOR, config.selector)
                else:
                    elements = [driver.find_element(By.CSS_SELECTOR, config.selector)]
            else:  # xpath
                if config.multiple:
                    elements = driver.find_elements(By.XPATH, config.selector)
                else:
                    elements = [driver.find_element(By.XPATH, config.selector)]

            def extract_element(elem):
                if config.attribute:
                    return elem.get_attribute(config.attribute) or ""
                return self.clean_text(elem.text)

            if config.multiple:
                return [extract_element(elem) for elem in elements]
            else:
                return extract_element(elements[0]) if elements else None

        except Exception:
            return None if not config.multiple else []

    def _extract_images(self, soup: BeautifulSoup) -> List[Dict[str, str]]:
        """Extract all images."""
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
        """Extract all links."""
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

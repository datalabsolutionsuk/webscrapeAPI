"""Base scraper class."""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List
from ..schemas import SelectorConfig


class BaseScraper(ABC):
    """Abstract base class for all scrapers."""

    def __init__(
        self,
        url: str,
        headers: Optional[Dict[str, str]] = None,
        cookies: Optional[Dict[str, str]] = None,
        proxy: Optional[str] = None,
        timeout: int = 30
    ):
        """
        Initialize scraper.

        Args:
            url: URL to scrape
            headers: Custom HTTP headers
            cookies: Cookies to include
            proxy: Proxy URL
            timeout: Request timeout in seconds
        """
        self.url = url
        self.headers = headers or {}
        self.cookies = cookies or {}
        self.proxy = proxy
        self.timeout = timeout

    @abstractmethod
    async def scrape(
        self,
        selectors: Optional[List[SelectorConfig]] = None,
        extract_images: bool = False,
        extract_links: bool = False,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Perform the scraping operation.

        Args:
            selectors: List of selectors to extract data
            extract_images: Whether to extract all images
            extract_links: Whether to extract all links
            **kwargs: Additional scraper-specific options

        Returns:
            Dict containing scraped data
        """
        pass

    def extract_with_selector(self, soup, selector_config: SelectorConfig) -> Any:
        """
        Extract data using a selector configuration.

        Args:
            soup: BeautifulSoup object or similar
            selector_config: Selector configuration

        Returns:
            Extracted data
        """
        pass

    @staticmethod
    def clean_text(text: str) -> str:
        """
        Clean extracted text.

        Args:
            text: Text to clean

        Returns:
            Cleaned text
        """
        if not text:
            return ""
        return " ".join(text.split()).strip()

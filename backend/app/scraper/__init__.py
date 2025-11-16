"""Web scraping engine."""

from .base import BaseScraper
from .html_scraper import HTMLScraper
from .selenium_scraper import SeleniumScraper

__all__ = ["BaseScraper", "HTMLScraper", "SeleniumScraper"]

"""
Website Redesign System - Crawler Module

This module provides web crawling and content extraction capabilities:
- SiteCrawler: Main crawler with JS rendering support
- ContentExtractor: Extract structured content from pages
- AssetDownloader: Download images, fonts, and media
- BrandAnalyzer: Analyze brand elements (colors, typography, style)
"""

from .site_crawler import SiteCrawler, CrawlConfig, CrawlResult, PageData
from .content_extractor import ContentExtractor, ProductData
from .asset_downloader import AssetDownloader, AssetConfig, DownloadedAsset
from .brand_analyzer import BrandAnalyzer, ColorPalette, Typography, VisualStyle

__all__ = [
    'SiteCrawler',
    'CrawlConfig',
    'CrawlResult',
    'PageData',
    'ContentExtractor',
    'ProductData',
    'AssetDownloader',
    'AssetConfig',
    'DownloadedAsset',
    'BrandAnalyzer',
    'ColorPalette',
    'Typography',
    'VisualStyle'
]

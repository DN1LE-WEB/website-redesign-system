"""
Crawler CLI Module
Website Redesign System

Command-line interface for website crawling.
"""

import json
import logging
from pathlib import Path
from typing import Dict, Any, Optional
from datetime import datetime

logger = logging.getLogger(__name__)


def crawl_site(
    url: str,
    output_dir: str,
    max_pages: int = 50,
    rate_limit: float = 2.0,
    js_render: bool = True,
    extract_products: bool = True,
    download_assets: bool = True
) -> Dict[str, Any]:
    """
    Crawl a website and extract content.

    Args:
        url: URL to crawl
        output_dir: Output directory for crawled data
        max_pages: Maximum pages to crawl
        rate_limit: Requests per second
        js_render: Enable JavaScript rendering
        extract_products: Extract product data
        download_assets: Download media assets

    Returns:
        Result dictionary with crawl statistics
    """
    try:
        from src.crawler import SiteCrawler, ContentExtractor, AssetDownloader, BrandAnalyzer

        # Create output directory
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        # Initialize crawler
        crawler = SiteCrawler(
            rate_limit=rate_limit,
            max_pages=max_pages,
            javascript_enabled=js_render
        )

        logger.info(f"Starting crawl of {url}")

        # Crawl site
        crawl_data = crawler.crawl(url)

        pages_crawled = len(crawl_data.get('pages', []))
        logger.info(f"Crawled {pages_crawled} pages")

        # Extract content
        extractor = ContentExtractor()
        content_data = extractor.extract(crawl_data)

        # Extract products if requested
        products_found = 0
        if extract_products:
            products = content_data.get('products', [])
            products_found = len(products)
            logger.info(f"Found {products_found} products")

        # Download assets if requested
        assets_downloaded = 0
        if download_assets:
            downloader = AssetDownloader(output_dir=str(output_path / 'assets'))
            assets = downloader.download(crawl_data.get('assets', []))
            assets_downloaded = len(assets)
            logger.info(f"Downloaded {assets_downloaded} assets")

        # Extract brand elements
        brand_analyzer = BrandAnalyzer()
        brand_data = brand_analyzer.analyze(crawl_data)

        # Compile results
        result_data = {
            'url': url,
            'crawled_at': datetime.now().isoformat(),
            'pages': crawl_data.get('pages', []),
            'navigation': crawl_data.get('navigation', []),
            'content': content_data,
            'brand': brand_data,
            'products': content_data.get('products', []),
            'statistics': {
                'pages_crawled': pages_crawled,
                'products_found': products_found,
                'assets_downloaded': assets_downloaded
            }
        }

        # Save crawl data
        data_file = output_path / 'crawl_data.json'
        with open(data_file, 'w', encoding='utf-8') as f:
            json.dump(result_data, f, indent=2, default=str)

        logger.info(f"Crawl data saved to {data_file}")

        return {
            'success': True,
            'output_path': str(output_path),
            'pages_crawled': pages_crawled,
            'products_found': products_found,
            'assets_downloaded': assets_downloaded,
            'data_file': str(data_file)
        }

    except ImportError as e:
        logger.warning(f"Module not available: {e}. Using mock crawl.")
        return _mock_crawl(url, output_dir)

    except Exception as e:
        logger.error(f"Crawl failed: {e}")
        return {
            'success': False,
            'error': str(e)
        }


def _mock_crawl(url: str, output_dir: str) -> Dict[str, Any]:
    """
    Mock crawl for demonstration when modules aren't available.
    """
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    # Generate mock data
    domain = url.replace('https://', '').replace('http://', '').split('/')[0]

    mock_data = {
        'url': url,
        'crawled_at': datetime.now().isoformat(),
        'site_name': domain.replace('.com', '').replace('.', ' ').title(),
        'pages': [
            {'url': url, 'title': 'Home', 'type': 'homepage'},
            {'url': f'{url}/collections', 'title': 'Collections', 'type': 'collection'},
            {'url': f'{url}/products/sample', 'title': 'Sample Product', 'type': 'product'},
            {'url': f'{url}/about', 'title': 'About Us', 'type': 'about'},
            {'url': f'{url}/contact', 'title': 'Contact', 'type': 'contact'}
        ],
        'navigation': [
            {'title': 'Home', 'url': '/'},
            {'title': 'Shop', 'url': '/collections'},
            {'title': 'About', 'url': '/about'},
            {'title': 'Contact', 'url': '/contact'}
        ],
        'content': {
            'hero': {
                'headline': 'Welcome to Our Store',
                'subheadline': 'Quality products for every need',
                'cta_text': 'Shop Now'
            },
            'about': 'We are a company dedicated to quality and customer satisfaction.'
        },
        'brand': {
            'colors': {
                'primary': '#1a1a1a',
                'secondary': '#6b7280',
                'accent': '#3b82f6',
                'background': '#ffffff',
                'text': '#1f2937'
            },
            'typography': {
                'heading': 'Inter',
                'body': 'Inter'
            },
            'logo': None
        },
        'products': [
            {
                'id': 'prod-1',
                'title': 'Sample Product 1',
                'price': 49.99,
                'description': 'A great product for your needs.',
                'images': []
            },
            {
                'id': 'prod-2',
                'title': 'Sample Product 2',
                'price': 79.99,
                'description': 'Another excellent choice.',
                'images': []
            }
        ],
        'statistics': {
            'pages_crawled': 5,
            'products_found': 2,
            'assets_downloaded': 0
        }
    }

    # Save mock data
    data_file = output_path / 'crawl_data.json'
    with open(data_file, 'w', encoding='utf-8') as f:
        json.dump(mock_data, f, indent=2)

    logger.info(f"Mock crawl data saved to {data_file}")

    return {
        'success': True,
        'output_path': str(output_path),
        'pages_crawled': 5,
        'products_found': 2,
        'assets_downloaded': 0,
        'data_file': str(data_file),
        'mock': True
    }

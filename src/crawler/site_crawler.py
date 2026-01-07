"""
Site Crawler Module
Website Redesign System

Main crawling logic with support for:
- Robots.txt compliance
- Rate limiting
- JavaScript rendering (Playwright)
- Structured data extraction
- Site architecture mapping
"""

import asyncio
import logging
import re
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional
from urllib.parse import urljoin, urlparse
from urllib.robotparser import RobotFileParser

import yaml
from playwright.async_api import async_playwright, Page, Browser

from content_extractor import ContentExtractor
from asset_downloader import AssetDownloader
from brand_analyzer import BrandAnalyzer

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class CrawlConfig:
    """Configuration for the crawler."""
    requests_per_second: float = 2.0
    delay_between_requests: int = 500
    max_concurrent_requests: int = 3
    page_timeout: int = 30000
    navigation_timeout: int = 60000
    max_depth: int = 5
    max_pages: int = 100
    follow_external_links: bool = False
    user_agent: str = "WebsiteRedesignBot/1.0"
    respect_robots_txt: bool = True
    render_javascript: bool = True
    wait_for_network_idle: bool = True

    @classmethod
    def from_yaml(cls, path: str) -> "CrawlConfig":
        """Load configuration from YAML file."""
        with open(path, 'r') as f:
            data = yaml.safe_load(f)
        crawler_config = data.get('crawler', {})
        return cls(**{k: v for k, v in crawler_config.items() if k in cls.__dataclass_fields__})


@dataclass
class PageData:
    """Data extracted from a single page."""
    url: str
    title: str = ""
    html: str = ""
    text_content: str = ""
    meta_description: str = ""
    meta_keywords: str = ""
    headings: dict = field(default_factory=dict)
    links: list = field(default_factory=list)
    images: list = field(default_factory=list)
    scripts: list = field(default_factory=list)
    stylesheets: list = field(default_factory=list)
    structured_data: list = field(default_factory=list)
    open_graph: dict = field(default_factory=dict)
    twitter_card: dict = field(default_factory=dict)
    canonical_url: str = ""
    status_code: int = 0
    load_time: float = 0.0
    screenshot_path: str = ""


@dataclass
class CrawlResult:
    """Complete crawl result for a website."""
    base_url: str
    pages: list = field(default_factory=list)
    site_structure: dict = field(default_factory=dict)
    navigation: list = field(default_factory=list)
    products: list = field(default_factory=list)
    brand_data: dict = field(default_factory=dict)
    platform_detected: str = ""
    crawl_stats: dict = field(default_factory=dict)


class SiteCrawler:
    """
    Main site crawler that orchestrates the crawling process.

    Features:
    - Respects robots.txt
    - Rate limiting to avoid server overload
    - JavaScript rendering with Playwright
    - Extracts structured data (JSON-LD, microdata, Open Graph)
    - Maps site architecture and navigation hierarchy
    - Identifies e-commerce platform
    """

    def __init__(self, config: Optional[CrawlConfig] = None):
        self.config = config or CrawlConfig()
        self.visited_urls: set = set()
        self.url_queue: asyncio.Queue = asyncio.Queue()
        self.pages_crawled: int = 0
        self.robot_parser: Optional[RobotFileParser] = None
        self.base_domain: str = ""
        self.browser: Optional[Browser] = None
        self.content_extractor = ContentExtractor()
        self.asset_downloader = AssetDownloader()
        self.brand_analyzer = BrandAnalyzer()
        self.last_request_time: float = 0

    async def initialize_browser(self):
        """Initialize Playwright browser."""
        playwright = await async_playwright().start()
        self.browser = await playwright.chromium.launch(headless=True)
        logger.info("Browser initialized")

    async def close_browser(self):
        """Close the browser."""
        if self.browser:
            await self.browser.close()
            logger.info("Browser closed")

    def can_fetch(self, url: str) -> bool:
        """Check if URL can be fetched according to robots.txt."""
        if not self.config.respect_robots_txt or not self.robot_parser:
            return True
        return self.robot_parser.can_fetch(self.config.user_agent, url)

    async def fetch_robots_txt(self, base_url: str):
        """Fetch and parse robots.txt."""
        robots_url = urljoin(base_url, '/robots.txt')
        self.robot_parser = RobotFileParser()
        self.robot_parser.set_url(robots_url)
        try:
            self.robot_parser.read()
            logger.info(f"Robots.txt loaded from {robots_url}")
        except Exception as e:
            logger.warning(f"Could not fetch robots.txt: {e}")
            self.robot_parser = None

    async def rate_limit(self):
        """Enforce rate limiting between requests."""
        elapsed = time.time() - self.last_request_time
        min_delay = 1.0 / self.config.requests_per_second
        if elapsed < min_delay:
            await asyncio.sleep(min_delay - elapsed)
        self.last_request_time = time.time()

    def is_same_domain(self, url: str) -> bool:
        """Check if URL belongs to the same domain."""
        parsed = urlparse(url)
        return parsed.netloc == self.base_domain or parsed.netloc == ""

    def normalize_url(self, url: str, base_url: str) -> str:
        """Normalize a URL to absolute form."""
        # Remove fragments
        url = url.split('#')[0]
        # Convert to absolute URL
        absolute_url = urljoin(base_url, url)
        # Remove trailing slash for consistency
        if absolute_url.endswith('/') and len(urlparse(absolute_url).path) > 1:
            absolute_url = absolute_url.rstrip('/')
        return absolute_url

    async def crawl_page(self, url: str, depth: int = 0) -> Optional[PageData]:
        """Crawl a single page and extract data."""
        if not self.can_fetch(url):
            logger.info(f"Blocked by robots.txt: {url}")
            return None

        await self.rate_limit()

        page_data = PageData(url=url)
        context = await self.browser.new_context(
            user_agent=self.config.user_agent,
            viewport={'width': 1920, 'height': 1080}
        )
        page = await context.new_page()

        try:
            start_time = time.time()

            # Navigate to page
            response = await page.goto(
                url,
                timeout=self.config.navigation_timeout,
                wait_until='networkidle' if self.config.wait_for_network_idle else 'load'
            )

            page_data.status_code = response.status if response else 0
            page_data.load_time = time.time() - start_time

            if response and response.status >= 400:
                logger.warning(f"HTTP {response.status} for {url}")
                return page_data

            # Wait for dynamic content
            if self.config.render_javascript:
                await page.wait_for_load_state('networkidle')
                await asyncio.sleep(0.5)  # Extra time for JS rendering

            # Extract page content
            page_data.html = await page.content()
            page_data.title = await page.title()

            # Extract metadata and content using ContentExtractor
            extracted = await self.content_extractor.extract(page)
            page_data.meta_description = extracted.get('meta_description', '')
            page_data.meta_keywords = extracted.get('meta_keywords', '')
            page_data.headings = extracted.get('headings', {})
            page_data.text_content = extracted.get('text_content', '')
            page_data.structured_data = extracted.get('structured_data', [])
            page_data.open_graph = extracted.get('open_graph', {})
            page_data.twitter_card = extracted.get('twitter_card', {})
            page_data.canonical_url = extracted.get('canonical_url', '')

            # Extract links
            page_data.links = await self.extract_links(page, url)

            # Extract images
            page_data.images = await self.extract_images(page, url)

            # Extract stylesheets and scripts
            page_data.stylesheets = extracted.get('stylesheets', [])
            page_data.scripts = extracted.get('scripts', [])

            logger.info(f"Crawled: {url} ({page_data.load_time:.2f}s)")

        except Exception as e:
            logger.error(f"Error crawling {url}: {e}")
        finally:
            await context.close()

        return page_data

    async def extract_links(self, page: Page, base_url: str) -> list:
        """Extract all links from a page."""
        links = []
        try:
            elements = await page.query_selector_all('a[href]')
            for el in elements:
                href = await el.get_attribute('href')
                text = await el.inner_text()
                if href:
                    absolute_url = self.normalize_url(href, base_url)
                    links.append({
                        'url': absolute_url,
                        'text': text.strip()[:100] if text else '',
                        'is_internal': self.is_same_domain(absolute_url)
                    })
        except Exception as e:
            logger.error(f"Error extracting links: {e}")
        return links

    async def extract_images(self, page: Page, base_url: str) -> list:
        """Extract all images from a page."""
        images = []
        try:
            elements = await page.query_selector_all('img')
            for el in elements:
                src = await el.get_attribute('src')
                alt = await el.get_attribute('alt')
                if src:
                    absolute_url = self.normalize_url(src, base_url)
                    images.append({
                        'url': absolute_url,
                        'alt': alt or '',
                    })
        except Exception as e:
            logger.error(f"Error extracting images: {e}")
        return images

    def detect_platform(self, pages: list) -> str:
        """Detect the e-commerce platform from crawled pages."""
        platform_indicators = {
            'shopify': [
                'cdn.shopify.com',
                'shopify.com',
                'Shopify.theme',
                '/cart.js',
                'shopify-section'
            ],
            'woocommerce': [
                'woocommerce',
                'wc-block',
                'wp-content/plugins/woocommerce',
                'add_to_cart'
            ],
            'bigcommerce': [
                'bigcommerce.com',
                'bc-sf-filter',
                'stencil-framework'
            ],
            'magento': [
                'Magento',
                'mage/',
                'requirejs-config.js',
                'checkout/cart'
            ],
            'squarespace': [
                'squarespace.com',
                'static.squarespace.com',
                'squarespace-cdn'
            ],
            'wix': [
                'wix.com',
                'wixstatic.com',
                'wix-code-sdk'
            ],
            'custom': []
        }

        platform_scores = {platform: 0 for platform in platform_indicators}

        for page in pages:
            html_lower = page.html.lower()
            for platform, indicators in platform_indicators.items():
                for indicator in indicators:
                    if indicator.lower() in html_lower:
                        platform_scores[platform] += 1

        # Return platform with highest score
        detected = max(platform_scores, key=platform_scores.get)
        if platform_scores[detected] == 0:
            return 'custom'
        return detected

    def build_site_structure(self, pages: list) -> dict:
        """Build a hierarchical site structure from crawled pages."""
        structure = {'pages': [], 'hierarchy': {}}

        for page in pages:
            parsed = urlparse(page.url)
            path = parsed.path or '/'

            structure['pages'].append({
                'url': page.url,
                'path': path,
                'title': page.title,
                'depth': path.count('/') - 1
            })

            # Build hierarchy
            parts = [p for p in path.split('/') if p]
            current = structure['hierarchy']
            for part in parts:
                if part not in current:
                    current[part] = {}
                current = current[part]

        return structure

    def extract_navigation(self, pages: list) -> list:
        """Extract main navigation from pages."""
        nav_items = []

        if not pages:
            return nav_items

        # Focus on homepage for navigation
        homepage = pages[0]

        # Common navigation patterns
        nav_patterns = [
            r'href="(/[^"]*)"[^>]*>([^<]+)</a>',
        ]

        # Look for common nav elements in HTML
        # This is a simplified version - the ContentExtractor has more detailed logic
        for page in pages[:1]:  # Just use homepage
            links = page.links
            # Filter to internal, top-level links
            for link in links:
                if link.get('is_internal') and link.get('text'):
                    parsed = urlparse(link['url'])
                    path = parsed.path
                    # Top-level pages (depth 1)
                    if path.count('/') <= 2 and len(path) < 30:
                        nav_items.append({
                            'url': link['url'],
                            'text': link['text']
                        })

        # Remove duplicates while preserving order
        seen = set()
        unique_nav = []
        for item in nav_items:
            if item['url'] not in seen:
                seen.add(item['url'])
                unique_nav.append(item)

        return unique_nav[:15]  # Limit to reasonable nav size

    async def crawl(self, url: str, scope: str = 'full', custom_pages: list = None) -> CrawlResult:
        """
        Main crawl method.

        Args:
            url: The starting URL to crawl
            scope: 'full', 'key-pages', or 'custom'
            custom_pages: List of specific pages to crawl (for 'custom' scope)

        Returns:
            CrawlResult with all extracted data
        """
        # Parse and normalize base URL
        parsed = urlparse(url)
        if not parsed.scheme:
            url = 'https://' + url
            parsed = urlparse(url)

        self.base_domain = parsed.netloc
        base_url = f"{parsed.scheme}://{parsed.netloc}"

        logger.info(f"Starting crawl of {base_url}")
        logger.info(f"Scope: {scope}, Max pages: {self.config.max_pages}")

        result = CrawlResult(base_url=base_url)

        try:
            await self.initialize_browser()

            if self.config.respect_robots_txt:
                await self.fetch_robots_txt(base_url)

            # Determine pages to crawl based on scope
            urls_to_crawl = []

            if scope == 'custom' and custom_pages:
                urls_to_crawl = [urljoin(base_url, page) for page in custom_pages]
            elif scope == 'key-pages':
                # Crawl homepage and discover key pages
                urls_to_crawl = [base_url]
                # Will add more after initial crawl
            else:  # full
                urls_to_crawl = [base_url]

            # Crawl pages
            pages = []

            while urls_to_crawl and self.pages_crawled < self.config.max_pages:
                current_url = urls_to_crawl.pop(0)

                if current_url in self.visited_urls:
                    continue

                self.visited_urls.add(current_url)

                page_data = await self.crawl_page(current_url, depth=0)

                if page_data and page_data.status_code < 400:
                    pages.append(page_data)
                    self.pages_crawled += 1

                    # For full crawl, add discovered internal links
                    if scope == 'full':
                        for link in page_data.links:
                            link_url = link.get('url', '')
                            if (link.get('is_internal') and
                                link_url not in self.visited_urls and
                                link_url not in urls_to_crawl and
                                self.can_fetch(link_url)):
                                # Filter out non-page URLs
                                if not any(ext in link_url.lower() for ext in
                                          ['.jpg', '.png', '.gif', '.pdf', '.css', '.js']):
                                    urls_to_crawl.append(link_url)

                    # For key-pages, add common e-commerce pages
                    elif scope == 'key-pages' and self.pages_crawled == 1:
                        key_paths = [
                            '/about', '/about-us', '/contact', '/products',
                            '/collections', '/shop', '/cart', '/faq',
                            '/shipping', '/returns', '/privacy-policy'
                        ]
                        for path in key_paths:
                            key_url = urljoin(base_url, path)
                            if key_url not in self.visited_urls:
                                urls_to_crawl.append(key_url)

                    logger.info(f"Progress: {self.pages_crawled}/{self.config.max_pages} pages")

            result.pages = pages

            # Analyze collected data
            if pages:
                result.platform_detected = self.detect_platform(pages)
                result.site_structure = self.build_site_structure(pages)
                result.navigation = self.extract_navigation(pages)

                # Extract brand data from first few pages
                brand_pages = pages[:5]
                result.brand_data = await self.brand_analyzer.analyze(brand_pages)

                # Extract products if detected
                result.products = self.content_extractor.extract_products(pages)

            # Compile stats
            result.crawl_stats = {
                'pages_crawled': len(pages),
                'total_urls_found': len(self.visited_urls),
                'platform': result.platform_detected,
                'total_images': sum(len(p.images) for p in pages),
                'total_links': sum(len(p.links) for p in pages)
            }

            logger.info(f"Crawl complete: {result.crawl_stats}")

        except Exception as e:
            logger.error(f"Crawl failed: {e}")
            raise
        finally:
            await self.close_browser()

        return result

    async def save_results(self, result: CrawlResult, output_path: str):
        """Save crawl results to files."""
        import json

        output_dir = Path(output_path)
        output_dir.mkdir(parents=True, exist_ok=True)

        # Save main result as JSON
        result_dict = {
            'base_url': result.base_url,
            'platform_detected': result.platform_detected,
            'crawl_stats': result.crawl_stats,
            'site_structure': result.site_structure,
            'navigation': result.navigation,
            'brand_data': result.brand_data,
            'pages': [
                {
                    'url': p.url,
                    'title': p.title,
                    'meta_description': p.meta_description,
                    'headings': p.headings,
                    'status_code': p.status_code,
                    'load_time': p.load_time,
                    'images_count': len(p.images),
                    'links_count': len(p.links),
                    'structured_data': p.structured_data,
                    'open_graph': p.open_graph
                }
                for p in result.pages
            ],
            'products': result.products
        }

        with open(output_dir / 'crawl_result.json', 'w', encoding='utf-8') as f:
            json.dump(result_dict, f, indent=2, ensure_ascii=False)

        # Save full HTML for each page
        html_dir = output_dir / 'html'
        html_dir.mkdir(exist_ok=True)

        for i, page in enumerate(result.pages):
            safe_name = re.sub(r'[^\w\-]', '_', urlparse(page.url).path or 'index')
            with open(html_dir / f'{i}_{safe_name}.html', 'w', encoding='utf-8') as f:
                f.write(page.html)

        logger.info(f"Results saved to {output_dir}")


async def main():
    """CLI entry point."""
    import argparse

    parser = argparse.ArgumentParser(description='Website Redesign System - Site Crawler')
    parser.add_argument('url', help='URL to crawl')
    parser.add_argument('--config', '-c', default='config/crawler-config.yaml',
                       help='Path to crawler config YAML')
    parser.add_argument('--scope', '-s', choices=['full', 'key-pages', 'custom'],
                       default='full', help='Crawl scope')
    parser.add_argument('--pages', '-p', nargs='*', help='Custom pages to crawl')
    parser.add_argument('--output', '-o', default='output/crawled-data',
                       help='Output directory')

    args = parser.parse_args()

    # Load config
    config_path = Path(args.config)
    if config_path.exists():
        config = CrawlConfig.from_yaml(str(config_path))
    else:
        config = CrawlConfig()
        logger.warning(f"Config not found at {config_path}, using defaults")

    # Run crawler
    crawler = SiteCrawler(config)
    result = await crawler.crawl(args.url, scope=args.scope, custom_pages=args.pages)

    # Save results
    await crawler.save_results(result, args.output)

    print(f"\nCrawl Summary:")
    print(f"  URL: {result.base_url}")
    print(f"  Platform: {result.platform_detected}")
    print(f"  Pages crawled: {result.crawl_stats['pages_crawled']}")
    print(f"  Images found: {result.crawl_stats['total_images']}")
    print(f"  Results saved to: {args.output}")


if __name__ == '__main__':
    asyncio.run(main())

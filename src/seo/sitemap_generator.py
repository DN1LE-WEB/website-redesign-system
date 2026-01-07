"""
Sitemap Generator Module
Website Redesign System

Generates XML sitemaps:
- Standard sitemap with URLs, priorities, and change frequencies
- Sitemap index for large sites
- Image sitemap for product images
- Video sitemap (if applicable)
- News sitemap for blog content
"""

import logging
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any
from xml.dom import minidom

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class SitemapImage:
    """Image in sitemap."""
    url: str
    title: str = ""
    caption: str = ""
    geo_location: str = ""
    license_url: str = ""


@dataclass
class SitemapEntry:
    """Single URL entry in sitemap."""
    url: str
    lastmod: Optional[datetime] = None
    changefreq: str = "weekly"  # always, hourly, daily, weekly, monthly, yearly, never
    priority: float = 0.5
    images: List[SitemapImage] = field(default_factory=list)

    def to_xml_element(self, include_images: bool = True) -> ET.Element:
        """Convert to XML element."""
        url_elem = ET.Element('url')

        loc = ET.SubElement(url_elem, 'loc')
        loc.text = self.url

        if self.lastmod:
            lastmod = ET.SubElement(url_elem, 'lastmod')
            lastmod.text = self.lastmod.strftime('%Y-%m-%d')

        if self.changefreq:
            changefreq = ET.SubElement(url_elem, 'changefreq')
            changefreq.text = self.changefreq

        if self.priority:
            priority = ET.SubElement(url_elem, 'priority')
            priority.text = f"{self.priority:.1f}"

        # Add images
        if include_images and self.images:
            for img in self.images:
                image_elem = ET.SubElement(url_elem, 'image:image')
                img_loc = ET.SubElement(image_elem, 'image:loc')
                img_loc.text = img.url

                if img.title:
                    img_title = ET.SubElement(image_elem, 'image:title')
                    img_title.text = img.title

                if img.caption:
                    img_caption = ET.SubElement(image_elem, 'image:caption')
                    img_caption.text = img.caption

        return url_elem


@dataclass
class SitemapIndex:
    """Entry in sitemap index."""
    url: str
    lastmod: Optional[datetime] = None

    def to_xml_element(self) -> ET.Element:
        """Convert to XML element."""
        sitemap_elem = ET.Element('sitemap')

        loc = ET.SubElement(sitemap_elem, 'loc')
        loc.text = self.url

        if self.lastmod:
            lastmod = ET.SubElement(sitemap_elem, 'lastmod')
            lastmod.text = self.lastmod.strftime('%Y-%m-%d')

        return sitemap_elem


class SitemapGenerator:
    """
    Generates XML sitemaps for SEO.

    Features:
    - Standard sitemap generation
    - Sitemap index for large sites (> 50,000 URLs)
    - Image sitemap with product images
    - Automatic URL limit handling
    - Priority and changefreq assignment
    """

    # Sitemap limits
    MAX_URLS_PER_SITEMAP = 50000
    MAX_SITEMAP_SIZE_MB = 50

    # Default priorities by page type
    DEFAULT_PRIORITIES = {
        'homepage': 1.0,
        'collection': 0.8,
        'product': 0.8,
        'page': 0.6,
        'blog': 0.7,
        'article': 0.6
    }

    # Default change frequencies by page type
    DEFAULT_CHANGEFREQ = {
        'homepage': 'daily',
        'collection': 'weekly',
        'product': 'weekly',
        'page': 'monthly',
        'blog': 'weekly',
        'article': 'monthly'
    }

    def __init__(self, site_url: str):
        self.site_url = site_url.rstrip('/')
        self.entries: List[SitemapEntry] = []

    def add_url(
        self,
        path: str,
        lastmod: Optional[datetime] = None,
        changefreq: str = "weekly",
        priority: float = 0.5,
        images: List[Dict] = None
    ):
        """
        Add a URL to the sitemap.

        Args:
            path: URL path (will be combined with site_url)
            lastmod: Last modification date
            changefreq: Change frequency
            priority: Priority (0.0 - 1.0)
            images: List of image dicts with url, title, caption
        """
        url = f"{self.site_url}{path}" if not path.startswith('http') else path

        sitemap_images = []
        if images:
            for img in images:
                sitemap_images.append(SitemapImage(
                    url=img.get('url', img.get('src', '')),
                    title=img.get('title', img.get('alt', '')),
                    caption=img.get('caption', '')
                ))

        entry = SitemapEntry(
            url=url,
            lastmod=lastmod,
            changefreq=changefreq,
            priority=priority,
            images=sitemap_images
        )

        self.entries.append(entry)

    def add_homepage(self, lastmod: Optional[datetime] = None):
        """Add homepage to sitemap."""
        self.add_url(
            '/',
            lastmod=lastmod,
            changefreq=self.DEFAULT_CHANGEFREQ['homepage'],
            priority=self.DEFAULT_PRIORITIES['homepage']
        )

    def add_product(
        self,
        product: Dict,
        lastmod: Optional[datetime] = None
    ):
        """
        Add product to sitemap.

        Args:
            product: Product dictionary with handle, title, images, updated_at
            lastmod: Optional override for last modification date
        """
        images = []
        for img in product.get('images', []):
            images.append({
                'url': img.get('src', ''),
                'title': product.get('title', ''),
                'caption': img.get('alt', '')
            })

        if not lastmod and product.get('updated_at'):
            try:
                lastmod = datetime.fromisoformat(product['updated_at'].replace('Z', '+00:00'))
            except (ValueError, TypeError):
                lastmod = None

        self.add_url(
            f"/products/{product.get('handle', '')}",
            lastmod=lastmod,
            changefreq=self.DEFAULT_CHANGEFREQ['product'],
            priority=self.DEFAULT_PRIORITIES['product'],
            images=images
        )

    def add_collection(
        self,
        collection: Dict,
        lastmod: Optional[datetime] = None
    ):
        """
        Add collection to sitemap.

        Args:
            collection: Collection dictionary with handle, title, image, updated_at
            lastmod: Optional override for last modification date
        """
        images = []
        if collection.get('image'):
            images.append({
                'url': collection['image'].get('src', ''),
                'title': collection.get('title', '')
            })

        self.add_url(
            f"/collections/{collection.get('handle', '')}",
            lastmod=lastmod,
            changefreq=self.DEFAULT_CHANGEFREQ['collection'],
            priority=self.DEFAULT_PRIORITIES['collection'],
            images=images
        )

    def add_page(
        self,
        page: Dict,
        lastmod: Optional[datetime] = None
    ):
        """
        Add static page to sitemap.

        Args:
            page: Page dictionary with handle, title, updated_at
            lastmod: Optional override for last modification date
        """
        self.add_url(
            f"/pages/{page.get('handle', '')}",
            lastmod=lastmod,
            changefreq=self.DEFAULT_CHANGEFREQ['page'],
            priority=self.DEFAULT_PRIORITIES['page']
        )

    def add_article(
        self,
        article: Dict,
        blog_handle: str = "blog",
        lastmod: Optional[datetime] = None
    ):
        """
        Add blog article to sitemap.

        Args:
            article: Article dictionary with handle, title, image, updated_at
            blog_handle: Blog handle/slug
            lastmod: Optional override for last modification date
        """
        images = []
        if article.get('image'):
            images.append({
                'url': article['image'],
                'title': article.get('title', '')
            })

        self.add_url(
            f"/{blog_handle}/{article.get('handle', '')}",
            lastmod=lastmod,
            changefreq=self.DEFAULT_CHANGEFREQ['article'],
            priority=self.DEFAULT_PRIORITIES['article'],
            images=images
        )

    def add_products(self, products: List[Dict]):
        """Add multiple products to sitemap."""
        for product in products:
            self.add_product(product)

    def add_collections(self, collections: List[Dict]):
        """Add multiple collections to sitemap."""
        for collection in collections:
            self.add_collection(collection)

    def add_pages(self, pages: List[Dict]):
        """Add multiple pages to sitemap."""
        for page in pages:
            self.add_page(page)

    def add_articles(self, articles: List[Dict], blog_handle: str = "blog"):
        """Add multiple articles to sitemap."""
        for article in articles:
            self.add_article(article, blog_handle)

    def generate_sitemap(self, include_images: bool = True) -> str:
        """
        Generate XML sitemap.

        Args:
            include_images: Whether to include image sitemap data

        Returns:
            XML string
        """
        # Create root element with namespaces
        nsmap = {
            'xmlns': 'http://www.sitemaps.org/schemas/sitemap/0.9'
        }

        if include_images:
            nsmap['xmlns:image'] = 'http://www.google.com/schemas/sitemap-image/1.1'

        root = ET.Element('urlset')
        for prefix, uri in nsmap.items():
            root.set(prefix, uri)

        # Add URL entries
        for entry in self.entries:
            root.append(entry.to_xml_element(include_images))

        return self._prettify(root)

    def generate_sitemap_index(self, sitemap_urls: List[str]) -> str:
        """
        Generate sitemap index XML.

        Args:
            sitemap_urls: List of sitemap URLs

        Returns:
            XML string
        """
        root = ET.Element('sitemapindex')
        root.set('xmlns', 'http://www.sitemaps.org/schemas/sitemap/0.9')

        for url in sitemap_urls:
            index_entry = SitemapIndex(url=url, lastmod=datetime.now())
            root.append(index_entry.to_xml_element())

        return self._prettify(root)

    def generate_split_sitemaps(
        self,
        output_dir: str,
        base_name: str = "sitemap"
    ) -> List[str]:
        """
        Generate multiple sitemaps if entries exceed limit.

        Args:
            output_dir: Output directory
            base_name: Base name for sitemap files

        Returns:
            List of generated sitemap filenames
        """
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        filenames = []

        if len(self.entries) <= self.MAX_URLS_PER_SITEMAP:
            # Single sitemap
            filename = f"{base_name}.xml"
            sitemap_content = self.generate_sitemap()
            with open(output_path / filename, 'w', encoding='utf-8') as f:
                f.write(sitemap_content)
            filenames.append(filename)
        else:
            # Multiple sitemaps
            for i in range(0, len(self.entries), self.MAX_URLS_PER_SITEMAP):
                chunk = self.entries[i:i + self.MAX_URLS_PER_SITEMAP]
                chunk_num = i // self.MAX_URLS_PER_SITEMAP + 1

                # Create temporary generator with chunk
                temp_gen = SitemapGenerator(self.site_url)
                temp_gen.entries = chunk

                filename = f"{base_name}-{chunk_num}.xml"
                sitemap_content = temp_gen.generate_sitemap()

                with open(output_path / filename, 'w', encoding='utf-8') as f:
                    f.write(sitemap_content)
                filenames.append(filename)

            # Generate index
            sitemap_urls = [f"{self.site_url}/{f}" for f in filenames]
            index_content = self.generate_sitemap_index(sitemap_urls)

            with open(output_path / f"{base_name}-index.xml", 'w', encoding='utf-8') as f:
                f.write(index_content)

            filenames.insert(0, f"{base_name}-index.xml")

        logger.info(f"Generated {len(filenames)} sitemap file(s) in {output_dir}")
        return filenames

    def save(self, file_path: str, include_images: bool = True):
        """
        Save sitemap to file.

        Args:
            file_path: Output file path
            include_images: Whether to include image sitemap data
        """
        content = self.generate_sitemap(include_images)

        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)

        logger.info(f"Saved sitemap with {len(self.entries)} URLs to {file_path}")

    def _prettify(self, elem: ET.Element) -> str:
        """Return pretty-printed XML string."""
        rough_string = ET.tostring(elem, encoding='unicode')
        reparsed = minidom.parseString(rough_string)
        return reparsed.toprettyxml(indent="  ", encoding=None)

    def get_stats(self) -> Dict:
        """Get sitemap statistics."""
        total_images = sum(len(e.images) for e in self.entries)

        return {
            'total_urls': len(self.entries),
            'total_images': total_images,
            'needs_index': len(self.entries) > self.MAX_URLS_PER_SITEMAP,
            'estimated_sitemaps': (len(self.entries) // self.MAX_URLS_PER_SITEMAP) + 1
        }


def generate_sitemap_from_data(
    site_url: str,
    products: List[Dict] = None,
    collections: List[Dict] = None,
    pages: List[Dict] = None,
    articles: List[Dict] = None,
    output_path: str = None
) -> str:
    """
    Convenience function to generate sitemap from data.

    Args:
        site_url: Site base URL
        products: List of products
        collections: List of collections
        pages: List of static pages
        articles: List of blog articles
        output_path: Optional output file path

    Returns:
        XML sitemap string
    """
    generator = SitemapGenerator(site_url)

    # Add homepage
    generator.add_homepage()

    # Add content
    if products:
        generator.add_products(products)

    if collections:
        generator.add_collections(collections)

    if pages:
        generator.add_pages(pages)

    if articles:
        generator.add_articles(articles)

    sitemap = generator.generate_sitemap()

    if output_path:
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(sitemap)

    return sitemap

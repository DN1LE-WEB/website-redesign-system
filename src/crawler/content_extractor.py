"""
Content Extractor Module
Website Redesign System

Extracts and categorizes content from web pages:
- Hero sections
- Product listings
- About/company information
- Testimonials and reviews
- Blog/article content
- Contact information
- FAQ sections
- Policies
"""

import json
import logging
import re
from dataclasses import dataclass, field
from typing import Optional
from bs4 import BeautifulSoup
from playwright.async_api import Page

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class ProductData:
    """Extracted product information."""
    name: str = ""
    price: str = ""
    currency: str = ""
    description: str = ""
    images: list = field(default_factory=list)
    url: str = ""
    sku: str = ""
    availability: str = ""
    brand: str = ""
    category: str = ""
    variants: list = field(default_factory=list)
    reviews_count: int = 0
    rating: float = 0.0


@dataclass
class HeroSection:
    """Hero section content."""
    headline: str = ""
    subheadline: str = ""
    cta_text: str = ""
    cta_url: str = ""
    background_image: str = ""


@dataclass
class Testimonial:
    """Customer testimonial."""
    text: str = ""
    author: str = ""
    role: str = ""
    company: str = ""
    rating: float = 0.0
    image: str = ""


class ContentExtractor:
    """
    Extracts structured content from web pages.

    Handles:
    - Metadata (title, description, keywords)
    - Structured data (JSON-LD, microdata)
    - Open Graph and Twitter Card data
    - Product information
    - Page content categorization
    """

    def __init__(self):
        self.product_selectors = [
            '.product', '[class*="product"]', '[data-product]',
            '.item', '[itemtype*="Product"]'
        ]
        self.price_selectors = [
            '.price', '[class*="price"]', '[data-price]',
            '.amount', '.cost', '[itemprop="price"]'
        ]

    async def extract(self, page: Page) -> dict:
        """
        Extract all content from a page.

        Args:
            page: Playwright Page object

        Returns:
            Dictionary with extracted content
        """
        result = {
            'meta_description': '',
            'meta_keywords': '',
            'headings': {},
            'text_content': '',
            'structured_data': [],
            'open_graph': {},
            'twitter_card': {},
            'canonical_url': '',
            'stylesheets': [],
            'scripts': []
        }

        try:
            html = await page.content()
            soup = BeautifulSoup(html, 'html.parser')

            # Meta tags
            result['meta_description'] = self._get_meta(soup, 'description')
            result['meta_keywords'] = self._get_meta(soup, 'keywords')
            result['canonical_url'] = self._get_canonical(soup)

            # Headings
            result['headings'] = self._extract_headings(soup)

            # Text content
            result['text_content'] = self._extract_text(soup)

            # Structured data (JSON-LD)
            result['structured_data'] = self._extract_json_ld(soup)

            # Open Graph
            result['open_graph'] = self._extract_open_graph(soup)

            # Twitter Card
            result['twitter_card'] = self._extract_twitter_card(soup)

            # Assets
            result['stylesheets'] = self._extract_stylesheets(soup)
            result['scripts'] = self._extract_scripts(soup)

        except Exception as e:
            logger.error(f"Error extracting content: {e}")

        return result

    def _get_meta(self, soup: BeautifulSoup, name: str) -> str:
        """Get meta tag content by name."""
        tag = soup.find('meta', attrs={'name': name})
        if tag:
            return tag.get('content', '')
        return ''

    def _get_canonical(self, soup: BeautifulSoup) -> str:
        """Get canonical URL."""
        link = soup.find('link', rel='canonical')
        if link:
            return link.get('href', '')
        return ''

    def _extract_headings(self, soup: BeautifulSoup) -> dict:
        """Extract all headings organized by level."""
        headings = {}
        for level in range(1, 7):
            tag = f'h{level}'
            elements = soup.find_all(tag)
            if elements:
                headings[tag] = [el.get_text(strip=True) for el in elements]
        return headings

    def _extract_text(self, soup: BeautifulSoup) -> str:
        """Extract main text content, excluding scripts and styles."""
        # Remove script and style elements
        for element in soup(['script', 'style', 'nav', 'footer', 'header']):
            element.decompose()

        # Get text
        text = soup.get_text(separator=' ', strip=True)

        # Clean up whitespace
        text = re.sub(r'\s+', ' ', text)

        return text[:10000]  # Limit length

    def _extract_json_ld(self, soup: BeautifulSoup) -> list:
        """Extract JSON-LD structured data."""
        structured_data = []
        scripts = soup.find_all('script', type='application/ld+json')

        for script in scripts:
            try:
                data = json.loads(script.string)
                structured_data.append(data)
            except (json.JSONDecodeError, TypeError):
                continue

        return structured_data

    def _extract_open_graph(self, soup: BeautifulSoup) -> dict:
        """Extract Open Graph meta tags."""
        og_data = {}
        og_tags = soup.find_all('meta', property=re.compile(r'^og:'))

        for tag in og_tags:
            prop = tag.get('property', '').replace('og:', '')
            content = tag.get('content', '')
            if prop and content:
                og_data[prop] = content

        return og_data

    def _extract_twitter_card(self, soup: BeautifulSoup) -> dict:
        """Extract Twitter Card meta tags."""
        twitter_data = {}
        twitter_tags = soup.find_all('meta', attrs={'name': re.compile(r'^twitter:')})

        for tag in twitter_tags:
            name = tag.get('name', '').replace('twitter:', '')
            content = tag.get('content', '')
            if name and content:
                twitter_data[name] = content

        return twitter_data

    def _extract_stylesheets(self, soup: BeautifulSoup) -> list:
        """Extract stylesheet URLs."""
        stylesheets = []
        links = soup.find_all('link', rel='stylesheet')

        for link in links:
            href = link.get('href')
            if href:
                stylesheets.append(href)

        return stylesheets

    def _extract_scripts(self, soup: BeautifulSoup) -> list:
        """Extract script URLs."""
        scripts = []
        script_tags = soup.find_all('script', src=True)

        for script in script_tags:
            src = script.get('src')
            if src:
                scripts.append(src)

        return scripts

    def extract_products(self, pages: list) -> list:
        """
        Extract product data from crawled pages.

        Args:
            pages: List of PageData objects

        Returns:
            List of product dictionaries
        """
        products = []
        seen_products = set()

        for page in pages:
            # First, try to extract from structured data
            page_products = self._extract_products_from_structured_data(page)

            # Then try HTML extraction
            if not page_products:
                page_products = self._extract_products_from_html(page)

            for product in page_products:
                # Deduplicate by URL or name
                product_key = product.get('url') or product.get('name')
                if product_key and product_key not in seen_products:
                    seen_products.add(product_key)
                    products.append(product)

        logger.info(f"Extracted {len(products)} products")
        return products

    def _extract_products_from_structured_data(self, page) -> list:
        """Extract products from JSON-LD structured data."""
        products = []

        for data in page.structured_data:
            if isinstance(data, dict):
                # Single product
                if data.get('@type') == 'Product':
                    products.append(self._parse_product_schema(data, page.url))

                # Product list
                elif data.get('@type') in ['ItemList', 'ProductCollection']:
                    items = data.get('itemListElement', [])
                    for item in items:
                        if item.get('@type') == 'Product' or item.get('item', {}).get('@type') == 'Product':
                            product_data = item.get('item', item)
                            products.append(self._parse_product_schema(product_data, page.url))

                # Graph with multiple items
                elif '@graph' in data:
                    for item in data['@graph']:
                        if item.get('@type') == 'Product':
                            products.append(self._parse_product_schema(item, page.url))

        return products

    def _parse_product_schema(self, data: dict, page_url: str) -> dict:
        """Parse a Product schema.org object."""
        product = {
            'name': data.get('name', ''),
            'description': data.get('description', ''),
            'url': data.get('url', page_url),
            'sku': data.get('sku', ''),
            'brand': '',
            'price': '',
            'currency': '',
            'availability': '',
            'images': [],
            'rating': 0.0,
            'reviews_count': 0
        }

        # Brand
        brand = data.get('brand', {})
        if isinstance(brand, dict):
            product['brand'] = brand.get('name', '')
        elif isinstance(brand, str):
            product['brand'] = brand

        # Offers/Price
        offers = data.get('offers', {})
        if isinstance(offers, list):
            offers = offers[0] if offers else {}
        if isinstance(offers, dict):
            product['price'] = str(offers.get('price', ''))
            product['currency'] = offers.get('priceCurrency', '')
            product['availability'] = offers.get('availability', '').split('/')[-1]

        # Images
        images = data.get('image', [])
        if isinstance(images, str):
            images = [images]
        elif isinstance(images, dict):
            images = [images.get('url', '')]
        product['images'] = [img for img in images if img]

        # Reviews
        aggregate_rating = data.get('aggregateRating', {})
        if aggregate_rating:
            product['rating'] = float(aggregate_rating.get('ratingValue', 0))
            product['reviews_count'] = int(aggregate_rating.get('reviewCount', 0))

        return product

    def _extract_products_from_html(self, page) -> list:
        """Fallback: Extract products from HTML structure."""
        products = []
        soup = BeautifulSoup(page.html, 'html.parser')

        # Try common product container patterns
        product_containers = []

        for selector in self.product_selectors:
            try:
                elements = soup.select(selector)
                if elements:
                    product_containers.extend(elements)
            except Exception:
                continue

        for container in product_containers[:50]:  # Limit
            product = self._parse_product_html(container, page.url)
            if product.get('name'):
                products.append(product)

        return products

    def _parse_product_html(self, element, page_url: str) -> dict:
        """Parse product from HTML element."""
        product = {
            'name': '',
            'price': '',
            'url': page_url,
            'images': [],
            'description': ''
        }

        # Name - look for heading or specific class
        name_el = (
            element.find(['h1', 'h2', 'h3', 'h4'], class_=re.compile(r'title|name|heading', re.I)) or
            element.find(class_=re.compile(r'product.*name|product.*title', re.I)) or
            element.find(['h1', 'h2', 'h3', 'h4'])
        )
        if name_el:
            product['name'] = name_el.get_text(strip=True)

        # Price
        for selector in self.price_selectors:
            try:
                price_el = element.select_one(selector)
                if price_el:
                    price_text = price_el.get_text(strip=True)
                    # Extract numeric price
                    price_match = re.search(r'[\$\£\€]?\s*(\d+[.,]?\d*)', price_text)
                    if price_match:
                        product['price'] = price_match.group(0)
                        break
            except Exception:
                continue

        # Link
        link_el = element.find('a', href=True)
        if link_el:
            product['url'] = link_el.get('href', page_url)

        # Image
        img_el = element.find('img', src=True)
        if img_el:
            src = img_el.get('src') or img_el.get('data-src')
            if src:
                product['images'] = [src]

        return product

    def extract_hero_section(self, page) -> Optional[HeroSection]:
        """Extract hero section content."""
        soup = BeautifulSoup(page.html, 'html.parser')

        hero = HeroSection()

        # Look for hero section
        hero_el = (
            soup.find(class_=re.compile(r'hero|banner|jumbotron|masthead', re.I)) or
            soup.find('section', class_=re.compile(r'hero|banner', re.I)) or
            soup.find(id=re.compile(r'hero|banner', re.I))
        )

        if not hero_el:
            # Fallback to first major section
            hero_el = soup.find('main') or soup.find('body')

        if hero_el:
            # Headline
            h1 = hero_el.find('h1')
            if h1:
                hero.headline = h1.get_text(strip=True)

            # Subheadline
            subhead = hero_el.find(['h2', 'p'], class_=re.compile(r'sub|desc|lead', re.I))
            if subhead:
                hero.subheadline = subhead.get_text(strip=True)

            # CTA
            cta = hero_el.find(['a', 'button'], class_=re.compile(r'btn|cta|button', re.I))
            if cta:
                hero.cta_text = cta.get_text(strip=True)
                hero.cta_url = cta.get('href', '')

            # Background image
            style = hero_el.get('style', '')
            bg_match = re.search(r'url\(["\']?([^"\']+)["\']?\)', style)
            if bg_match:
                hero.background_image = bg_match.group(1)

        return hero if hero.headline else None

    def extract_testimonials(self, page) -> list:
        """Extract testimonials/reviews from page."""
        testimonials = []
        soup = BeautifulSoup(page.html, 'html.parser')

        # Look for testimonial sections
        testimonial_containers = soup.find_all(
            class_=re.compile(r'testimonial|review|quote|feedback', re.I)
        )

        for container in testimonial_containers[:10]:
            testimonial = Testimonial()

            # Quote text
            quote_el = container.find(class_=re.compile(r'text|quote|content|body', re.I))
            if quote_el:
                testimonial.text = quote_el.get_text(strip=True)

            # Author
            author_el = container.find(class_=re.compile(r'author|name|by', re.I))
            if author_el:
                testimonial.author = author_el.get_text(strip=True)

            # Rating (stars)
            stars = container.find_all(class_=re.compile(r'star|rating', re.I))
            if stars:
                # Count filled stars
                filled = len([s for s in stars if 'filled' in str(s.get('class', [])).lower()])
                testimonial.rating = float(filled) if filled else 0.0

            if testimonial.text:
                testimonials.append({
                    'text': testimonial.text,
                    'author': testimonial.author,
                    'rating': testimonial.rating
                })

        return testimonials

    def extract_contact_info(self, page) -> dict:
        """Extract contact information from page."""
        contact = {
            'email': '',
            'phone': '',
            'address': '',
            'social_links': []
        }

        soup = BeautifulSoup(page.html, 'html.parser')
        text = soup.get_text()

        # Email
        email_match = re.search(r'[\w\.-]+@[\w\.-]+\.\w+', text)
        if email_match:
            contact['email'] = email_match.group()

        # Phone
        phone_match = re.search(r'[\+]?[(]?[0-9]{1,3}[)]?[-\s\.]?[(]?[0-9]{1,4}[)]?[-\s\.]?[0-9]{1,4}[-\s\.]?[0-9]{1,9}', text)
        if phone_match:
            contact['phone'] = phone_match.group()

        # Social links
        social_patterns = ['facebook', 'twitter', 'instagram', 'linkedin', 'youtube', 'tiktok', 'pinterest']
        links = soup.find_all('a', href=True)
        for link in links:
            href = link.get('href', '').lower()
            for platform in social_patterns:
                if platform in href:
                    contact['social_links'].append({
                        'platform': platform,
                        'url': link.get('href')
                    })
                    break

        # Remove duplicates
        seen = set()
        unique_social = []
        for link in contact['social_links']:
            if link['url'] not in seen:
                seen.add(link['url'])
                unique_social.append(link)
        contact['social_links'] = unique_social

        return contact

    def extract_faq(self, page) -> list:
        """Extract FAQ content from page."""
        faqs = []
        soup = BeautifulSoup(page.html, 'html.parser')

        # Look for FAQ sections
        faq_containers = soup.find_all(
            class_=re.compile(r'faq|accordion|question|qa', re.I)
        )

        for container in faq_containers:
            # Question
            question_el = container.find(
                class_=re.compile(r'question|title|header|heading', re.I)
            )
            # Answer
            answer_el = container.find(
                class_=re.compile(r'answer|content|body|text', re.I)
            )

            if question_el and answer_el:
                faqs.append({
                    'question': question_el.get_text(strip=True),
                    'answer': answer_el.get_text(strip=True)
                })

        # Also check for structured data FAQ
        for data in page.structured_data:
            if isinstance(data, dict) and data.get('@type') == 'FAQPage':
                for item in data.get('mainEntity', []):
                    if item.get('@type') == 'Question':
                        faqs.append({
                            'question': item.get('name', ''),
                            'answer': item.get('acceptedAnswer', {}).get('text', '')
                        })

        return faqs

"""
Meta Generator Module
Website Redesign System

Generates SEO meta tags:
- Title tags with templates
- Meta descriptions
- Open Graph tags for social sharing
- Twitter Card tags
- Canonical URLs
- Hreflang tags for internationalization
"""

import html
import logging
import re
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any
from urllib.parse import urljoin, urlparse

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class MetaTags:
    """Standard meta tags."""
    title: str = ""
    description: str = ""
    keywords: List[str] = field(default_factory=list)
    robots: str = "index, follow"
    canonical: str = ""
    author: str = ""
    viewport: str = "width=device-width, initial-scale=1.0"
    charset: str = "UTF-8"
    theme_color: str = ""

    def to_html(self) -> str:
        """Generate HTML meta tags."""
        tags = [
            f'<meta charset="{self.charset}">',
            f'<meta name="viewport" content="{self.viewport}">'
        ]

        if self.title:
            tags.append(f'<title>{html.escape(self.title)}</title>')

        if self.description:
            tags.append(f'<meta name="description" content="{html.escape(self.description)}">')

        if self.keywords:
            tags.append(f'<meta name="keywords" content="{html.escape(", ".join(self.keywords))}">')

        if self.robots:
            tags.append(f'<meta name="robots" content="{self.robots}">')

        if self.canonical:
            tags.append(f'<link rel="canonical" href="{html.escape(self.canonical)}">')

        if self.author:
            tags.append(f'<meta name="author" content="{html.escape(self.author)}">')

        if self.theme_color:
            tags.append(f'<meta name="theme-color" content="{self.theme_color}">')

        return '\n'.join(tags)


@dataclass
class OpenGraphTags:
    """Open Graph meta tags for social sharing."""
    title: str = ""
    description: str = ""
    url: str = ""
    image: str = ""
    image_width: int = 0
    image_height: int = 0
    image_alt: str = ""
    type: str = "website"  # website, article, product, etc.
    site_name: str = ""
    locale: str = "en_US"
    locale_alternates: List[str] = field(default_factory=list)

    # Product-specific
    price_amount: str = ""
    price_currency: str = "USD"
    availability: str = ""  # instock, oos, preorder

    # Article-specific
    published_time: str = ""
    modified_time: str = ""
    author: str = ""
    section: str = ""
    tags: List[str] = field(default_factory=list)

    def to_html(self) -> str:
        """Generate Open Graph meta tags."""
        tags = []

        if self.title:
            tags.append(f'<meta property="og:title" content="{html.escape(self.title)}">')

        if self.description:
            tags.append(f'<meta property="og:description" content="{html.escape(self.description)}">')

        if self.url:
            tags.append(f'<meta property="og:url" content="{html.escape(self.url)}">')

        if self.type:
            tags.append(f'<meta property="og:type" content="{self.type}">')

        if self.site_name:
            tags.append(f'<meta property="og:site_name" content="{html.escape(self.site_name)}">')

        if self.locale:
            tags.append(f'<meta property="og:locale" content="{self.locale}">')

        for alt_locale in self.locale_alternates:
            tags.append(f'<meta property="og:locale:alternate" content="{alt_locale}">')

        # Image tags
        if self.image:
            tags.append(f'<meta property="og:image" content="{html.escape(self.image)}">')
            if self.image.startswith('https'):
                tags.append(f'<meta property="og:image:secure_url" content="{html.escape(self.image)}">')
            if self.image_width:
                tags.append(f'<meta property="og:image:width" content="{self.image_width}">')
            if self.image_height:
                tags.append(f'<meta property="og:image:height" content="{self.image_height}">')
            if self.image_alt:
                tags.append(f'<meta property="og:image:alt" content="{html.escape(self.image_alt)}">')

        # Product tags
        if self.type == 'product':
            if self.price_amount:
                tags.append(f'<meta property="product:price:amount" content="{self.price_amount}">')
                tags.append(f'<meta property="product:price:currency" content="{self.price_currency}">')
            if self.availability:
                tags.append(f'<meta property="product:availability" content="{self.availability}">')

        # Article tags
        if self.type == 'article':
            if self.published_time:
                tags.append(f'<meta property="article:published_time" content="{self.published_time}">')
            if self.modified_time:
                tags.append(f'<meta property="article:modified_time" content="{self.modified_time}">')
            if self.author:
                tags.append(f'<meta property="article:author" content="{html.escape(self.author)}">')
            if self.section:
                tags.append(f'<meta property="article:section" content="{html.escape(self.section)}">')
            for tag in self.tags:
                tags.append(f'<meta property="article:tag" content="{html.escape(tag)}">')

        return '\n'.join(tags)


@dataclass
class TwitterCard:
    """Twitter Card meta tags."""
    card_type: str = "summary_large_image"  # summary, summary_large_image, app, player
    site: str = ""  # @username
    creator: str = ""  # @username
    title: str = ""
    description: str = ""
    image: str = ""
    image_alt: str = ""

    # Player card specific
    player_url: str = ""
    player_width: int = 0
    player_height: int = 0

    # App card specific
    app_name_iphone: str = ""
    app_id_iphone: str = ""
    app_name_googleplay: str = ""
    app_id_googleplay: str = ""

    def to_html(self) -> str:
        """Generate Twitter Card meta tags."""
        tags = [
            f'<meta name="twitter:card" content="{self.card_type}">'
        ]

        if self.site:
            tags.append(f'<meta name="twitter:site" content="{self.site}">')

        if self.creator:
            tags.append(f'<meta name="twitter:creator" content="{self.creator}">')

        if self.title:
            tags.append(f'<meta name="twitter:title" content="{html.escape(self.title)}">')

        if self.description:
            tags.append(f'<meta name="twitter:description" content="{html.escape(self.description)}">')

        if self.image:
            tags.append(f'<meta name="twitter:image" content="{html.escape(self.image)}">')
            if self.image_alt:
                tags.append(f'<meta name="twitter:image:alt" content="{html.escape(self.image_alt)}">')

        # Player card
        if self.card_type == 'player' and self.player_url:
            tags.append(f'<meta name="twitter:player" content="{html.escape(self.player_url)}">')
            if self.player_width:
                tags.append(f'<meta name="twitter:player:width" content="{self.player_width}">')
            if self.player_height:
                tags.append(f'<meta name="twitter:player:height" content="{self.player_height}">')

        # App card
        if self.card_type == 'app':
            if self.app_name_iphone:
                tags.append(f'<meta name="twitter:app:name:iphone" content="{html.escape(self.app_name_iphone)}">')
                tags.append(f'<meta name="twitter:app:id:iphone" content="{self.app_id_iphone}">')
            if self.app_name_googleplay:
                tags.append(f'<meta name="twitter:app:name:googleplay" content="{html.escape(self.app_name_googleplay)}">')
                tags.append(f'<meta name="twitter:app:id:googleplay" content="{self.app_id_googleplay}">')

        return '\n'.join(tags)


@dataclass
class HreflangTag:
    """Hreflang tag for internationalization."""
    lang: str
    url: str

    def to_html(self) -> str:
        """Generate hreflang link tag."""
        return f'<link rel="alternate" hreflang="{self.lang}" href="{html.escape(self.url)}">'


class MetaGenerator:
    """
    Generates SEO meta tags for pages.

    Features:
    - Title templates with dynamic variables
    - Description generation with length optimization
    - Open Graph tags for social sharing
    - Twitter Card tags
    - Canonical URL handling
    - Hreflang for multi-language sites
    """

    # Character limits
    TITLE_MAX_LENGTH = 60
    TITLE_MIN_LENGTH = 30
    DESC_MAX_LENGTH = 160
    DESC_MIN_LENGTH = 120

    # Default templates
    DEFAULT_TEMPLATES = {
        'homepage': {
            'title': '{site_name} - {tagline}',
            'description': '{site_description}'
        },
        'product': {
            'title': '{product_name} | {site_name}',
            'description': '{product_description} Shop {product_name} at {site_name}. {price}'
        },
        'collection': {
            'title': '{collection_name} | {site_name}',
            'description': 'Shop our {collection_name} collection. {collection_description}'
        },
        'blog': {
            'title': '{article_title} | {site_name} Blog',
            'description': '{article_excerpt}'
        },
        'page': {
            'title': '{page_title} | {site_name}',
            'description': '{page_description}'
        }
    }

    def __init__(
        self,
        site_name: str,
        site_url: str,
        default_image: str = "",
        twitter_handle: str = "",
        default_locale: str = "en_US"
    ):
        self.site_name = site_name
        self.site_url = site_url.rstrip('/')
        self.default_image = default_image
        self.twitter_handle = twitter_handle
        self.default_locale = default_locale
        self.templates = self.DEFAULT_TEMPLATES.copy()

    def set_template(self, page_type: str, title_template: str, desc_template: str):
        """Set custom template for a page type."""
        self.templates[page_type] = {
            'title': title_template,
            'description': desc_template
        }

    def generate_meta_tags(
        self,
        page_type: str,
        variables: Dict[str, str],
        canonical_path: str = "",
        robots: str = "index, follow",
        keywords: List[str] = None
    ) -> MetaTags:
        """
        Generate meta tags for a page.

        Args:
            page_type: Type of page (homepage, product, collection, etc.)
            variables: Variables for template substitution
            canonical_path: Path for canonical URL
            robots: Robots directive
            keywords: Optional keywords list

        Returns:
            MetaTags object
        """
        template = self.templates.get(page_type, self.templates['page'])

        # Generate title
        title = self._generate_title(template['title'], variables)

        # Generate description
        description = self._generate_description(template['description'], variables)

        # Build canonical URL
        canonical = urljoin(self.site_url, canonical_path) if canonical_path else ""

        return MetaTags(
            title=title,
            description=description,
            keywords=keywords or [],
            robots=robots,
            canonical=canonical
        )

    def generate_open_graph(
        self,
        page_type: str,
        variables: Dict[str, str],
        og_type: str = "website",
        image: str = "",
        url: str = ""
    ) -> OpenGraphTags:
        """
        Generate Open Graph tags.

        Args:
            page_type: Type of page
            variables: Variables for template substitution
            og_type: Open Graph type (website, product, article)
            image: Image URL (uses default if empty)
            url: Page URL

        Returns:
            OpenGraphTags object
        """
        template = self.templates.get(page_type, self.templates['page'])

        title = self._generate_title(template['title'], variables)
        description = self._generate_description(template['description'], variables)

        og = OpenGraphTags(
            title=title,
            description=description,
            url=url or self.site_url,
            image=image or self.default_image,
            type=og_type,
            site_name=self.site_name,
            locale=self.default_locale
        )

        # Product-specific
        if og_type == 'product':
            og.price_amount = variables.get('price', '')
            og.price_currency = variables.get('currency', 'USD')
            og.availability = 'instock' if variables.get('in_stock', True) else 'oos'

        # Article-specific
        if og_type == 'article':
            og.published_time = variables.get('published_at', '')
            og.modified_time = variables.get('updated_at', '')
            og.author = variables.get('author', '')
            og.section = variables.get('category', '')
            og.tags = variables.get('tags', [])

        return og

    def generate_twitter_card(
        self,
        page_type: str,
        variables: Dict[str, str],
        card_type: str = "summary_large_image",
        image: str = ""
    ) -> TwitterCard:
        """
        Generate Twitter Card tags.

        Args:
            page_type: Type of page
            variables: Variables for template substitution
            card_type: Card type
            image: Image URL

        Returns:
            TwitterCard object
        """
        template = self.templates.get(page_type, self.templates['page'])

        title = self._generate_title(template['title'], variables)
        description = self._generate_description(template['description'], variables)

        return TwitterCard(
            card_type=card_type,
            site=self.twitter_handle,
            title=title,
            description=description,
            image=image or self.default_image,
            image_alt=variables.get('image_alt', title)
        )

    def generate_hreflang_tags(
        self,
        path: str,
        languages: Dict[str, str]
    ) -> List[HreflangTag]:
        """
        Generate hreflang tags for multi-language pages.

        Args:
            path: Page path
            languages: Dict of language code to URL or subdomain/path pattern

        Returns:
            List of HreflangTag objects
        """
        tags = []

        for lang, url_pattern in languages.items():
            if url_pattern.startswith('http'):
                url = urljoin(url_pattern, path)
            else:
                url = urljoin(self.site_url, f"{url_pattern}{path}")

            tags.append(HreflangTag(lang=lang, url=url))

        # Add x-default if not present
        if 'x-default' not in languages:
            tags.append(HreflangTag(
                lang='x-default',
                url=urljoin(self.site_url, path)
            ))

        return tags

    def generate_all_tags(
        self,
        page_type: str,
        variables: Dict[str, str],
        canonical_path: str = "",
        image: str = "",
        og_type: str = "website",
        robots: str = "index, follow",
        languages: Dict[str, str] = None
    ) -> str:
        """
        Generate all meta tags as HTML.

        Args:
            page_type: Type of page
            variables: Variables for template substitution
            canonical_path: Path for canonical URL
            image: Image URL
            og_type: Open Graph type
            robots: Robots directive
            languages: Language URLs for hreflang

        Returns:
            Complete HTML meta tags string
        """
        url = urljoin(self.site_url, canonical_path) if canonical_path else self.site_url

        # Generate all tag types
        meta = self.generate_meta_tags(page_type, variables, canonical_path, robots)
        og = self.generate_open_graph(page_type, variables, og_type, image, url)
        twitter = self.generate_twitter_card(page_type, variables, image=image)

        parts = [
            '<!-- Primary Meta Tags -->',
            meta.to_html(),
            '',
            '<!-- Open Graph / Facebook -->',
            og.to_html(),
            '',
            '<!-- Twitter -->',
            twitter.to_html()
        ]

        # Add hreflang if languages provided
        if languages:
            hreflang_tags = self.generate_hreflang_tags(canonical_path, languages)
            parts.extend([
                '',
                '<!-- Hreflang -->',
                '\n'.join(tag.to_html() for tag in hreflang_tags)
            ])

        return '\n'.join(parts)

    def generate_product_meta(
        self,
        product: Dict,
        canonical_path: str = ""
    ) -> str:
        """
        Generate complete meta tags for a product page.

        Args:
            product: Product data dictionary
            canonical_path: Canonical URL path

        Returns:
            HTML meta tags string
        """
        variables = {
            'product_name': product.get('title', ''),
            'product_description': self._clean_html(product.get('description', '')),
            'price': f"${product.get('price', '')}",
            'currency': product.get('currency', 'USD'),
            'in_stock': product.get('available', True),
            'site_name': self.site_name,
            'image_alt': product.get('title', '')
        }

        image = ''
        if product.get('images'):
            image = product['images'][0].get('src', '')

        return self.generate_all_tags(
            page_type='product',
            variables=variables,
            canonical_path=canonical_path or f"/products/{product.get('handle', '')}",
            image=image,
            og_type='product'
        )

    def generate_collection_meta(
        self,
        collection: Dict,
        canonical_path: str = ""
    ) -> str:
        """
        Generate complete meta tags for a collection page.

        Args:
            collection: Collection data dictionary
            canonical_path: Canonical URL path

        Returns:
            HTML meta tags string
        """
        variables = {
            'collection_name': collection.get('title', ''),
            'collection_description': self._clean_html(collection.get('description', '')),
            'site_name': self.site_name,
            'image_alt': collection.get('title', '')
        }

        return self.generate_all_tags(
            page_type='collection',
            variables=variables,
            canonical_path=canonical_path or f"/collections/{collection.get('handle', '')}",
            image=collection.get('image', {}).get('src', ''),
            og_type='website'
        )

    def generate_article_meta(
        self,
        article: Dict,
        canonical_path: str = ""
    ) -> str:
        """
        Generate complete meta tags for a blog article.

        Args:
            article: Article data dictionary
            canonical_path: Canonical URL path

        Returns:
            HTML meta tags string
        """
        variables = {
            'article_title': article.get('title', ''),
            'article_excerpt': self._generate_excerpt(article.get('content', '')),
            'site_name': self.site_name,
            'published_at': article.get('published_at', ''),
            'updated_at': article.get('updated_at', ''),
            'author': article.get('author', ''),
            'category': article.get('category', ''),
            'tags': article.get('tags', []),
            'image_alt': article.get('title', '')
        }

        return self.generate_all_tags(
            page_type='blog',
            variables=variables,
            canonical_path=canonical_path or f"/blog/{article.get('handle', '')}",
            image=article.get('image', ''),
            og_type='article'
        )

    def _generate_title(self, template: str, variables: Dict[str, str]) -> str:
        """Generate optimized title from template."""
        title = template.format(**{**{'site_name': self.site_name}, **variables})

        # Truncate if too long
        if len(title) > self.TITLE_MAX_LENGTH:
            # Try to cut at a word boundary
            title = title[:self.TITLE_MAX_LENGTH - 3].rsplit(' ', 1)[0] + '...'

        return title

    def _generate_description(self, template: str, variables: Dict[str, str]) -> str:
        """Generate optimized description from template."""
        try:
            description = template.format(**{**{'site_name': self.site_name}, **variables})
        except KeyError:
            description = variables.get('description', '')

        # Clean HTML
        description = self._clean_html(description)

        # Truncate if too long
        if len(description) > self.DESC_MAX_LENGTH:
            description = description[:self.DESC_MAX_LENGTH - 3].rsplit(' ', 1)[0] + '...'

        return description

    def _clean_html(self, text: str) -> str:
        """Remove HTML tags from text."""
        clean = re.sub(r'<[^>]+>', '', text)
        clean = re.sub(r'\s+', ' ', clean)
        return clean.strip()

    def _generate_excerpt(self, content: str, max_length: int = 160) -> str:
        """Generate excerpt from content."""
        clean = self._clean_html(content)

        if len(clean) <= max_length:
            return clean

        # Cut at sentence or word boundary
        excerpt = clean[:max_length]

        # Try to end at sentence
        last_period = excerpt.rfind('.')
        if last_period > max_length // 2:
            return excerpt[:last_period + 1]

        # End at word boundary
        return excerpt.rsplit(' ', 1)[0] + '...'

    def validate_meta(self, meta: MetaTags) -> List[str]:
        """
        Validate meta tags and return issues.

        Args:
            meta: MetaTags to validate

        Returns:
            List of validation issues
        """
        issues = []

        # Title validation
        if not meta.title:
            issues.append("Missing title tag")
        elif len(meta.title) < self.TITLE_MIN_LENGTH:
            issues.append(f"Title too short ({len(meta.title)} chars, min {self.TITLE_MIN_LENGTH})")
        elif len(meta.title) > self.TITLE_MAX_LENGTH:
            issues.append(f"Title too long ({len(meta.title)} chars, max {self.TITLE_MAX_LENGTH})")

        # Description validation
        if not meta.description:
            issues.append("Missing meta description")
        elif len(meta.description) < self.DESC_MIN_LENGTH:
            issues.append(f"Description too short ({len(meta.description)} chars, min {self.DESC_MIN_LENGTH})")
        elif len(meta.description) > self.DESC_MAX_LENGTH:
            issues.append(f"Description too long ({len(meta.description)} chars, max {self.DESC_MAX_LENGTH})")

        # Canonical validation
        if meta.canonical:
            parsed = urlparse(meta.canonical)
            if not parsed.scheme or not parsed.netloc:
                issues.append("Invalid canonical URL format")

        return issues

"""
Page Generator Module
Website Redesign System

Generates complete HTML pages from layouts and themes:
- Assembles sections into full pages
- Applies theme styling
- Renders components with content
- Produces preview-ready HTML
"""

import logging
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional
from pathlib import Path

from .layout_engine import PageLayout, PageType, SectionType, Section
from .component_library import ComponentLibrary, ComponentType
from .theme_generator import Theme

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class PageContent:
    """Content data for page generation."""
    # Site info
    site_name: str = "Store Name"
    logo_url: str = ""

    # Navigation
    nav_items: List[Dict] = field(default_factory=list)

    # Hero
    hero_title: str = "Welcome to Our Store"
    hero_subtitle: str = "Discover our collection of premium products"
    hero_image: str = ""
    hero_cta_text: str = "Shop Now"
    hero_cta_url: str = "/collections"

    # Products
    products: List[Dict] = field(default_factory=list)
    featured_products: List[Dict] = field(default_factory=list)

    # Categories
    categories: List[Dict] = field(default_factory=list)

    # Testimonials
    testimonials: List[Dict] = field(default_factory=list)

    # Footer
    footer_description: str = ""
    footer_columns: List[Dict] = field(default_factory=list)
    social_links: List[Dict] = field(default_factory=list)
    copyright: str = ""

    # Contact
    contact_email: str = ""
    contact_phone: str = ""
    contact_address: str = ""

    # FAQ
    faqs: List[Dict] = field(default_factory=list)


class PageGenerator:
    """
    Generates complete HTML pages from layouts and themes.

    Combines layouts, components, themes, and content
    to produce preview-ready HTML pages.
    """

    def __init__(self, theme: Theme = None):
        self.theme = theme
        self.component_library = ComponentLibrary(theme)

    def generate_page(
        self,
        layout: PageLayout,
        content: PageContent,
        theme: Theme = None
    ) -> str:
        """
        Generate a complete HTML page.

        Args:
            layout: Page layout configuration
            content: Content data for the page
            theme: Theme to apply (or use instance theme)

        Returns:
            Complete HTML string
        """
        theme = theme or self.theme

        # Generate sections HTML
        sections_html = []
        for section in layout.sections:
            if section.visible:
                section_html = self._render_section(section, content, theme)
                if section_html:
                    sections_html.append(section_html)

        # Assemble full page
        body_content = "\n".join(sections_html)

        html = self._build_html_document(
            title=f"{content.site_name} - {layout.title}",
            body=body_content,
            theme=theme,
            page_type=layout.page_type
        )

        return html

    def _render_section(
        self,
        section: Section,
        content: PageContent,
        theme: Theme
    ) -> str:
        """Render a single section."""
        section_type = section.type
        settings = section.settings

        # Map section types to render methods
        render_methods = {
            SectionType.HEADER: self._render_header,
            SectionType.HERO: self._render_hero,
            SectionType.FEATURED_PRODUCTS: self._render_featured_products,
            SectionType.PRODUCT_GRID: self._render_product_grid,
            SectionType.CATEGORIES: self._render_categories,
            SectionType.TESTIMONIALS: self._render_testimonials,
            SectionType.NEWSLETTER: self._render_newsletter,
            SectionType.TRUST_BADGES: self._render_trust_badges,
            SectionType.FOOTER: self._render_footer,
            SectionType.BREADCRUMB: self._render_breadcrumb,
            SectionType.CONTACT_FORM: self._render_contact_form,
            SectionType.FAQ_ACCORDION: self._render_faq,
            SectionType.CTA_BANNER: self._render_cta_banner,
        }

        render_method = render_methods.get(section_type)
        if render_method:
            return render_method(content, settings, theme)

        return ""

    def _render_header(self, content: PageContent, settings: Dict, theme: Theme) -> str:
        """Render header section."""
        sticky_class = "header--sticky" if settings.get('sticky') else ""

        nav_html = ""
        for item in content.nav_items[:6]:
            nav_html += f'<a href="{item.get("url", "#")}" class="header__nav-link">{item.get("text", "")}</a>\n'

        logo_html = f'<img src="{content.logo_url}" alt="{content.site_name}">' if content.logo_url else f'<span class="header__logo-text">{content.site_name}</span>'

        return f'''<header class="header {sticky_class}">
  <div class="header__container">
    <div class="header__left">
      <button class="header__menu-toggle" aria-label="Menu">
        <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <line x1="3" y1="12" x2="21" y2="12"/>
          <line x1="3" y1="6" x2="21" y2="6"/>
          <line x1="3" y1="18" x2="21" y2="18"/>
        </svg>
      </button>
      <a href="/" class="header__logo">
        {logo_html}
      </a>
    </div>
    <nav class="header__nav">
      {nav_html}
    </nav>
    <div class="header__right">
      <button class="header__search" aria-label="Search">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <circle cx="11" cy="11" r="8"/>
          <line x1="21" y1="21" x2="16.65" y2="16.65"/>
        </svg>
      </button>
      <a href="/account" class="header__account" aria-label="Account">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/>
          <circle cx="12" cy="7" r="4"/>
        </svg>
      </a>
      <button class="header__cart" aria-label="Cart">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <path d="M6 2L3 6v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V6l-3-4z"/>
          <line x1="3" y1="6" x2="21" y2="6"/>
          <path d="M16 10a4 4 0 0 1-8 0"/>
        </svg>
        <span class="header__cart-count">0</span>
      </button>
    </div>
  </div>
</header>'''

    def _render_hero(self, content: PageContent, settings: Dict, theme: Theme) -> str:
        """Render hero section."""
        style = settings.get('style', 'full-width')
        height = settings.get('height', 'large')
        text_position = settings.get('text_position', 'left')

        bg_style = f'style="background-image: url(\'{content.hero_image}\'); background-size: cover; background-position: center;"' if content.hero_image else ''

        return f'''<section class="hero hero--{style} hero--{height}">
  <div class="hero__background" {bg_style}>
    {f'<img src="{content.hero_image}" alt="" class="hero__bg-image">' if content.hero_image and not bg_style else ''}
  </div>
  <div class="hero__overlay"></div>
  <div class="hero__container">
    <div class="hero__content hero__content--{text_position}">
      <h1 class="hero__title">{content.hero_title}</h1>
      <p class="hero__subtitle">{content.hero_subtitle}</p>
      <div class="hero__actions">
        <a href="{content.hero_cta_url}" class="btn btn--primary btn--lg">{content.hero_cta_text}</a>
      </div>
    </div>
  </div>
</section>'''

    def _render_featured_products(self, content: PageContent, settings: Dict, theme: Theme) -> str:
        """Render featured products section."""
        columns = settings.get('columns', 4)
        count = settings.get('count', 8)
        title = settings.get('title', 'Featured Products')

        products = content.featured_products[:count] or content.products[:count]
        products_html = ""

        for product in products:
            products_html += self._render_product_card(product)

        return f'''<section class="section section--featured-products">
  <div class="container">
    <div class="section__header">
      <h2 class="section__title">{title}</h2>
    </div>
    <div class="product-grid product-grid--{columns}">
      {products_html}
    </div>
  </div>
</section>'''

    def _render_product_card(self, product: Dict) -> str:
        """Render a single product card."""
        name = product.get('name', 'Product Name')
        price = product.get('price', '$0.00')
        compare_price = product.get('compare_price', '')
        image = product.get('image', product.get('images', [''])[0] if product.get('images') else '')
        url = product.get('url', '#')

        compare_html = f'<span class="product-card__price-compare">{compare_price}</span>' if compare_price else ''
        badge_html = '<span class="product-card__badge product-card__badge--sale">Sale</span>' if compare_price else ''

        return f'''<article class="product-card">
  <a href="{url}" class="product-card__link">
    <div class="product-card__image-wrapper">
      <img src="{image}" alt="{name}" class="product-card__image" loading="lazy">
      {badge_html}
      <div class="product-card__actions">
        <button class="product-card__quick-add" aria-label="Quick add">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M12 5v14M5 12h14"/>
          </svg>
        </button>
      </div>
    </div>
    <div class="product-card__info">
      <h3 class="product-card__name">{name}</h3>
      <div class="product-card__price">
        {compare_html}
        <span class="product-card__price-current">{price}</span>
      </div>
    </div>
  </a>
</article>'''

    def _render_product_grid(self, content: PageContent, settings: Dict, theme: Theme) -> str:
        """Render product grid section."""
        columns = settings.get('columns', 4)

        products_html = ""
        for product in content.products:
            products_html += self._render_product_card(product)

        return f'''<section class="section section--product-grid">
  <div class="container">
    <div class="product-grid product-grid--{columns}">
      {products_html}
    </div>
  </div>
</section>'''

    def _render_categories(self, content: PageContent, settings: Dict, theme: Theme) -> str:
        """Render categories section."""
        style = settings.get('style', 'grid')
        count = settings.get('count', 6)

        categories = content.categories[:count]
        categories_html = ""

        for cat in categories:
            categories_html += f'''<a href="{cat.get('url', '#')}" class="category-card">
  <div class="category-card__image">
    <img src="{cat.get('image', '')}" alt="{cat.get('name', '')}">
  </div>
  <h3 class="category-card__name">{cat.get('name', '')}</h3>
</a>'''

        return f'''<section class="section section--categories">
  <div class="container">
    <div class="section__header">
      <h2 class="section__title">Shop by Category</h2>
    </div>
    <div class="category-grid category-grid--{style}">
      {categories_html}
    </div>
  </div>
</section>'''

    def _render_testimonials(self, content: PageContent, settings: Dict, theme: Theme) -> str:
        """Render testimonials section."""
        style = settings.get('style', 'carousel')
        count = settings.get('count', 3)

        testimonials = content.testimonials[:count]
        testimonials_html = ""

        for test in testimonials:
            stars_html = ''.join(['<svg class="rating__star" viewBox="0 0 20 20" fill="currentColor"><path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z"/></svg>' for _ in range(int(test.get('rating', 5)))])

            testimonials_html += f'''<blockquote class="testimonial-card">
  <div class="testimonial-card__rating">{stars_html}</div>
  <p class="testimonial-card__text">"{test.get('text', '')}"</p>
  <footer class="testimonial-card__footer">
    <div class="testimonial-card__author">
      <cite class="testimonial-card__name">{test.get('author', '')}</cite>
      <span class="testimonial-card__role">{test.get('role', 'Customer')}</span>
    </div>
  </footer>
</blockquote>'''

        return f'''<section class="section section--testimonials">
  <div class="container">
    <div class="section__header">
      <h2 class="section__title">What Our Customers Say</h2>
    </div>
    <div class="testimonial-grid testimonial-grid--{style}">
      {testimonials_html}
    </div>
  </div>
</section>'''

    def _render_newsletter(self, content: PageContent, settings: Dict, theme: Theme) -> str:
        """Render newsletter section."""
        style = settings.get('style', 'centered')

        return f'''<section class="section section--newsletter section--newsletter-{style}">
  <div class="container">
    <div class="newsletter">
      <h2 class="newsletter__title">Stay in the Loop</h2>
      <p class="newsletter__text">Subscribe to our newsletter for exclusive offers and updates.</p>
      <form class="newsletter__form">
        <input type="email" class="newsletter__input" placeholder="Enter your email" required>
        <button type="submit" class="btn btn--primary">Subscribe</button>
      </form>
    </div>
  </div>
</section>'''

    def _render_trust_badges(self, content: PageContent, settings: Dict, theme: Theme) -> str:
        """Render trust badges section."""
        return '''<section class="section section--trust-badges">
  <div class="container">
    <div class="trust-badges">
      <div class="trust-badge">
        <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
          <path d="M5 12h14M12 5l7 7-7 7"/>
        </svg>
        <span class="trust-badge__text">Free Shipping</span>
      </div>
      <div class="trust-badge">
        <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
          <path d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"/>
        </svg>
        <span class="trust-badge__text">Secure Checkout</span>
      </div>
      <div class="trust-badge">
        <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
          <path d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15"/>
        </svg>
        <span class="trust-badge__text">Easy Returns</span>
      </div>
      <div class="trust-badge">
        <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
          <path d="M18.364 5.636l-3.536 3.536m0 5.656l3.536 3.536M9.172 9.172L5.636 5.636m3.536 9.192l-3.536 3.536M21 12a9 9 0 11-18 0 9 9 0 0118 0zm-5 0a4 4 0 11-8 0 4 4 0 018 0z"/>
        </svg>
        <span class="trust-badge__text">24/7 Support</span>
      </div>
    </div>
  </div>
</section>'''

    def _render_footer(self, content: PageContent, settings: Dict, theme: Theme) -> str:
        """Render footer section."""
        columns_html = ""
        for col in content.footer_columns:
            links_html = ""
            for link in col.get('links', []):
                links_html += f'<li><a href="{link.get("url", "#")}" class="footer__column-link">{link.get("text", "")}</a></li>'

            columns_html += f'''<div class="footer__column">
  <h4 class="footer__column-title">{col.get('title', '')}</h4>
  <ul class="footer__column-links">
    {links_html}
  </ul>
</div>'''

        social_html = ""
        for social in content.social_links:
            social_html += f'<a href="{social.get("url", "#")}" class="footer__social-link" aria-label="{social.get("platform", "")}">{social.get("icon", "")}</a>'

        logo_html = f'<img src="{content.logo_url}" alt="{content.site_name}" class="footer__logo">' if content.logo_url else f'<span class="footer__logo-text">{content.site_name}</span>'

        return f'''<footer class="footer">
  <div class="footer__container">
    <div class="footer__grid">
      <div class="footer__brand">
        {logo_html}
        <p class="footer__description">{content.footer_description}</p>
        <div class="footer__social">
          {social_html}
        </div>
      </div>
      {columns_html}
    </div>
    <div class="footer__bottom">
      <p class="footer__copyright">{content.copyright or f"© 2024 {content.site_name}. All rights reserved."}</p>
    </div>
  </div>
</footer>'''

    def _render_breadcrumb(self, content: PageContent, settings: Dict, theme: Theme) -> str:
        """Render breadcrumb section."""
        return '''<nav class="breadcrumb" aria-label="Breadcrumb">
  <div class="container">
    <ol class="breadcrumb__list">
      <li class="breadcrumb__item"><a href="/" class="breadcrumb__link">Home</a></li>
      <li class="breadcrumb__item"><span class="breadcrumb__current">Page</span></li>
    </ol>
  </div>
</nav>'''

    def _render_contact_form(self, content: PageContent, settings: Dict, theme: Theme) -> str:
        """Render contact form section."""
        return f'''<section class="section section--contact">
  <div class="container">
    <div class="contact-grid">
      <div class="contact-info">
        <h2 class="contact-info__title">Get in Touch</h2>
        <p class="contact-info__text">We'd love to hear from you. Send us a message and we'll respond as soon as possible.</p>
        <div class="contact-info__items">
          <div class="contact-info__item">
            <strong>Email</strong>
            <span>{content.contact_email}</span>
          </div>
          <div class="contact-info__item">
            <strong>Phone</strong>
            <span>{content.contact_phone}</span>
          </div>
          <div class="contact-info__item">
            <strong>Address</strong>
            <span>{content.contact_address}</span>
          </div>
        </div>
      </div>
      <form class="contact-form">
        <div class="form-input">
          <label for="name" class="form-input__label">Name</label>
          <input type="text" id="name" name="name" class="form-input__field" required>
        </div>
        <div class="form-input">
          <label for="email" class="form-input__label">Email</label>
          <input type="email" id="email" name="email" class="form-input__field" required>
        </div>
        <div class="form-input">
          <label for="message" class="form-input__label">Message</label>
          <textarea id="message" name="message" class="form-input__field" rows="5" required></textarea>
        </div>
        <button type="submit" class="btn btn--primary btn--full">Send Message</button>
      </form>
    </div>
  </div>
</section>'''

    def _render_faq(self, content: PageContent, settings: Dict, theme: Theme) -> str:
        """Render FAQ section."""
        faqs_html = ""
        for i, faq in enumerate(content.faqs):
            faqs_html += f'''<div class="accordion__item">
  <button class="accordion__trigger" aria-expanded="false" aria-controls="faq-{i}">
    <span>{faq.get('question', '')}</span>
    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
      <polyline points="6 9 12 15 18 9"/>
    </svg>
  </button>
  <div class="accordion__content" id="faq-{i}">
    <p>{faq.get('answer', '')}</p>
  </div>
</div>'''

        return f'''<section class="section section--faq">
  <div class="container container--narrow">
    <div class="accordion">
      {faqs_html}
    </div>
  </div>
</section>'''

    def _render_cta_banner(self, content: PageContent, settings: Dict, theme: Theme) -> str:
        """Render CTA banner section."""
        return '''<section class="section section--cta-banner">
  <div class="container">
    <div class="cta-banner">
      <h2 class="cta-banner__title">Ready to get started?</h2>
      <p class="cta-banner__text">Join thousands of satisfied customers today.</p>
      <a href="/collections" class="btn btn--primary btn--lg">Shop Now</a>
    </div>
  </div>
</section>'''

    def _build_html_document(
        self,
        title: str,
        body: str,
        theme: Theme,
        page_type: PageType
    ) -> str:
        """Build complete HTML document."""
        # Get CSS
        theme_css = self._get_theme_css(theme)
        component_css = self.component_library.get_combined_css()
        page_css = self._get_page_css()

        # Google Fonts
        fonts_link = ""
        if theme and theme.fonts and theme.fonts.google_fonts_url:
            fonts_link = f'<link rel="preconnect" href="https://fonts.googleapis.com">\n  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n  <link href="{theme.fonts.google_fonts_url}" rel="stylesheet">'

        return f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{title}</title>
  {fonts_link}
  <style>
    {theme_css}
    {component_css}
    {page_css}
  </style>
</head>
<body class="page page--{page_type.value}">
  {body}
</body>
</html>'''

    def _get_theme_css(self, theme: Theme) -> str:
        """Get CSS variables from theme."""
        if not theme or not theme.colors:
            return ""

        from .color_palette import ColorPaletteGenerator
        generator = ColorPaletteGenerator()
        return generator.generate_css_variables(theme.colors)

    def _get_page_css(self) -> str:
        """Get additional page-level CSS."""
        return '''
/* Reset & Base */
*, *::before, *::after { box-sizing: border-box; }
body { margin: 0; font-family: var(--font-body, sans-serif); line-height: 1.6; color: var(--color-text); background: var(--color-background); }
img { max-width: 100%; height: auto; }
a { color: inherit; }

/* Container */
.container { max-width: var(--container-xl, 1280px); margin: 0 auto; padding: 0 var(--space-4, 1rem); }
.container--narrow { max-width: 800px; }

/* Section */
.section { padding: var(--space-16, 4rem) 0; }
.section__header { text-align: center; margin-bottom: var(--space-10, 2.5rem); }
.section__title { font-size: var(--text-3xl, 1.875rem); font-weight: 700; margin: 0; }

/* Product Grid */
.product-grid { display: grid; gap: var(--space-6, 1.5rem); }
.product-grid--4 { grid-template-columns: repeat(4, 1fr); }
.product-grid--3 { grid-template-columns: repeat(3, 1fr); }
@media (max-width: 1024px) { .product-grid--4, .product-grid--3 { grid-template-columns: repeat(3, 1fr); } }
@media (max-width: 768px) { .product-grid--4, .product-grid--3 { grid-template-columns: repeat(2, 1fr); } }

/* Category Grid */
.category-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: var(--space-6, 1.5rem); }
@media (max-width: 768px) { .category-grid { grid-template-columns: repeat(2, 1fr); } }

.category-card { display: block; text-decoration: none; text-align: center; }
.category-card__image { aspect-ratio: 1; overflow: hidden; border-radius: var(--radius-lg, 12px); margin-bottom: var(--space-3); background: var(--color-neutral-100); }
.category-card__image img { width: 100%; height: 100%; object-fit: cover; transition: transform 0.3s; }
.category-card:hover .category-card__image img { transform: scale(1.05); }
.category-card__name { font-size: var(--text-base); font-weight: 600; margin: 0; }

/* Testimonial Grid */
.testimonial-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: var(--space-6); }
@media (max-width: 768px) { .testimonial-grid { grid-template-columns: 1fr; } }

/* Newsletter */
.newsletter { max-width: 500px; margin: 0 auto; text-align: center; }
.newsletter__title { font-size: var(--text-2xl); margin: 0 0 var(--space-2); }
.newsletter__text { color: var(--color-text-secondary); margin: 0 0 var(--space-6); }
.newsletter__form { display: flex; gap: var(--space-3); }
.newsletter__input { flex: 1; padding: var(--space-3) var(--space-4); border: 1px solid var(--color-border); border-radius: var(--radius-default); font-size: var(--text-base); }
@media (max-width: 480px) { .newsletter__form { flex-direction: column; } }

/* Trust Badges */
.trust-badges { display: flex; justify-content: center; gap: var(--space-10); flex-wrap: wrap; }
.trust-badge { display: flex; flex-direction: column; align-items: center; gap: var(--space-2); text-align: center; }
.trust-badge__text { font-size: var(--text-sm); font-weight: 500; }

/* Contact Grid */
.contact-grid { display: grid; grid-template-columns: 1fr 1fr; gap: var(--space-12); }
@media (max-width: 768px) { .contact-grid { grid-template-columns: 1fr; } }
.contact-info__title { font-size: var(--text-2xl); margin: 0 0 var(--space-4); }
.contact-info__items { margin-top: var(--space-6); display: flex; flex-direction: column; gap: var(--space-4); }
.contact-info__item { display: flex; flex-direction: column; gap: var(--space-1); }
.contact-form { display: flex; flex-direction: column; gap: var(--space-4); }

/* Accordion */
.accordion__item { border-bottom: 1px solid var(--color-border); }
.accordion__trigger { display: flex; justify-content: space-between; align-items: center; width: 100%; padding: var(--space-4) 0; background: none; border: none; font-size: var(--text-base); font-weight: 500; text-align: left; cursor: pointer; }
.accordion__content { display: none; padding: 0 0 var(--space-4); }
.accordion__content p { margin: 0; color: var(--color-text-secondary); }

/* CTA Banner */
.cta-banner { text-align: center; padding: var(--space-12); background: var(--color-primary); color: white; border-radius: var(--radius-lg); }
.cta-banner__title { font-size: var(--text-3xl); margin: 0 0 var(--space-2); }
.cta-banner__text { margin: 0 0 var(--space-6); opacity: 0.9; }
'''

    def save_page(self, html: str, output_path: str):
        """Save generated HTML to file."""
        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, 'w', encoding='utf-8') as f:
            f.write(html)
        logger.info(f"Page saved to {output_path}")

"""
Shopify Export Module
Website Redesign System

Exports generated designs to Shopify-compatible theme format:
- Liquid templates
- Theme settings (settings_schema.json)
- Asset files (CSS, JS)
- Section and block configurations
"""

import json
import logging
import shutil
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Any

from ..generator.theme_generator import Theme
from ..generator.layout_engine import PageLayout, PageType
from ..generator.component_library import ComponentLibrary
from .static_generator import PreviewSite

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class ShopifyTheme:
    """A Shopify theme package."""
    name: str
    version: str = "1.0.0"
    output_dir: str = ""
    templates: List[str] = field(default_factory=list)
    sections: List[str] = field(default_factory=list)
    snippets: List[str] = field(default_factory=list)
    assets: List[str] = field(default_factory=list)


class ShopifyExporter:
    """
    Exports designs to Shopify theme format.

    Creates a complete Shopify 2.0 theme structure with:
    - JSON templates
    - Liquid sections
    - Theme settings
    - CSS/JS assets
    """

    # Shopify template mappings
    TEMPLATE_MAPPINGS = {
        PageType.HOMEPAGE: 'index',
        PageType.COLLECTION: 'collection',
        PageType.PRODUCT: 'product',
        PageType.CART: 'cart',
        PageType.CHECKOUT: 'checkout',
        PageType.ABOUT: 'page.about',
        PageType.CONTACT: 'page.contact',
        PageType.FAQ: 'page.faq',
        PageType.BLOG: 'blog',
        PageType.POLICY: 'page.policy'
    }

    def __init__(self):
        self.theme_structure = [
            'assets',
            'config',
            'layout',
            'locales',
            'sections',
            'snippets',
            'templates',
            'templates/customers'
        ]

    def export_theme(
        self,
        theme: Theme,
        layouts: Dict[PageType, PageLayout],
        output_dir: str,
        theme_name: str = "Generated Theme"
    ) -> ShopifyTheme:
        """
        Export a complete Shopify theme.

        Args:
            theme: Theme configuration
            layouts: Page layouts
            output_dir: Output directory
            theme_name: Name for the theme

        Returns:
            ShopifyTheme with export details
        """
        output_path = Path(output_dir)

        # Create directory structure
        self._create_structure(output_path)

        shopify_theme = ShopifyTheme(
            name=theme_name,
            output_dir=str(output_path)
        )

        # Generate theme files
        self._generate_config(theme, output_path, shopify_theme)
        self._generate_layout(theme, output_path, shopify_theme)
        self._generate_templates(layouts, output_path, shopify_theme)
        self._generate_sections(theme, layouts, output_path, shopify_theme)
        self._generate_snippets(theme, output_path, shopify_theme)
        self._generate_assets(theme, output_path, shopify_theme)
        self._generate_locales(output_path, shopify_theme)

        logger.info(f"Shopify theme exported to {output_path}")
        return shopify_theme

    def _create_structure(self, output_path: Path):
        """Create Shopify theme directory structure."""
        for folder in self.theme_structure:
            (output_path / folder).mkdir(parents=True, exist_ok=True)

    def _generate_config(
        self,
        theme: Theme,
        output_path: Path,
        shopify_theme: ShopifyTheme
    ):
        """Generate theme configuration files."""
        # settings_schema.json
        settings_schema = [
            {
                "name": "theme_info",
                "theme_name": shopify_theme.name,
                "theme_version": shopify_theme.version,
                "theme_author": "Website Redesign System",
                "theme_documentation_url": "",
                "theme_support_url": ""
            },
            {
                "name": "Colors",
                "settings": [
                    {
                        "type": "color",
                        "id": "color_primary",
                        "label": "Primary color",
                        "default": theme.colors.primary if theme.colors else "#000000"
                    },
                    {
                        "type": "color",
                        "id": "color_secondary",
                        "label": "Secondary color",
                        "default": theme.colors.secondary if theme.colors else "#666666"
                    },
                    {
                        "type": "color",
                        "id": "color_accent",
                        "label": "Accent color",
                        "default": theme.colors.accent if theme.colors else "#3b82f6"
                    },
                    {
                        "type": "color",
                        "id": "color_background",
                        "label": "Background color",
                        "default": theme.colors.background if theme.colors else "#ffffff"
                    },
                    {
                        "type": "color",
                        "id": "color_text",
                        "label": "Text color",
                        "default": theme.colors.text if theme.colors else "#1f2937"
                    }
                ]
            },
            {
                "name": "Typography",
                "settings": [
                    {
                        "type": "font_picker",
                        "id": "font_heading",
                        "label": "Heading font",
                        "default": theme.fonts.heading if theme.fonts else "assistant_n4"
                    },
                    {
                        "type": "font_picker",
                        "id": "font_body",
                        "label": "Body font",
                        "default": theme.fonts.body if theme.fonts else "assistant_n4"
                    },
                    {
                        "type": "range",
                        "id": "font_size_base",
                        "label": "Base font size",
                        "min": 12,
                        "max": 20,
                        "step": 1,
                        "unit": "px",
                        "default": 16
                    }
                ]
            },
            {
                "name": "Layout",
                "settings": [
                    {
                        "type": "range",
                        "id": "page_width",
                        "label": "Page width",
                        "min": 1000,
                        "max": 1600,
                        "step": 100,
                        "unit": "px",
                        "default": 1280
                    },
                    {
                        "type": "range",
                        "id": "spacing_sections",
                        "label": "Space between sections",
                        "min": 0,
                        "max": 100,
                        "step": 4,
                        "unit": "px",
                        "default": 48
                    }
                ]
            },
            {
                "name": "Buttons",
                "settings": [
                    {
                        "type": "select",
                        "id": "button_style",
                        "label": "Button style",
                        "options": [
                            {"value": "solid", "label": "Solid"},
                            {"value": "outline", "label": "Outline"},
                            {"value": "text", "label": "Text only"}
                        ],
                        "default": "solid"
                    },
                    {
                        "type": "range",
                        "id": "button_border_radius",
                        "label": "Button border radius",
                        "min": 0,
                        "max": 40,
                        "step": 2,
                        "unit": "px",
                        "default": 8
                    }
                ]
            },
            {
                "name": "Social media",
                "settings": [
                    {
                        "type": "text",
                        "id": "social_facebook",
                        "label": "Facebook URL"
                    },
                    {
                        "type": "text",
                        "id": "social_instagram",
                        "label": "Instagram URL"
                    },
                    {
                        "type": "text",
                        "id": "social_twitter",
                        "label": "Twitter URL"
                    },
                    {
                        "type": "text",
                        "id": "social_pinterest",
                        "label": "Pinterest URL"
                    }
                ]
            }
        ]

        schema_file = output_path / 'config' / 'settings_schema.json'
        with open(schema_file, 'w') as f:
            json.dump(settings_schema, f, indent=2)

        # settings_data.json (default values)
        settings_data = {
            "current": {
                "color_primary": theme.colors.primary if theme.colors else "#000000",
                "color_secondary": theme.colors.secondary if theme.colors else "#666666",
                "color_accent": theme.colors.accent if theme.colors else "#3b82f6",
                "color_background": theme.colors.background if theme.colors else "#ffffff",
                "color_text": theme.colors.text if theme.colors else "#1f2937",
                "font_size_base": 16,
                "page_width": 1280,
                "spacing_sections": 48,
                "button_style": "solid",
                "button_border_radius": 8
            }
        }

        data_file = output_path / 'config' / 'settings_data.json'
        with open(data_file, 'w') as f:
            json.dump(settings_data, f, indent=2)

    def _generate_layout(
        self,
        theme: Theme,
        output_path: Path,
        shopify_theme: ShopifyTheme
    ):
        """Generate theme layout file."""
        layout_liquid = '''<!doctype html>
<html class="no-js" lang="{{ request.locale.iso_code }}">
<head>
  <meta charset="utf-8">
  <meta http-equiv="X-UA-Compatible" content="IE=edge">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <meta name="theme-color" content="{{ settings.color_primary }}">
  <link rel="canonical" href="{{ canonical_url }}">
  <link rel="preconnect" href="https://cdn.shopify.com" crossorigin>

  {%- if settings.favicon != blank -%}
    <link rel="icon" type="image/png" href="{{ settings.favicon | image_url: width: 32, height: 32 }}">
  {%- endif -%}

  {%- unless settings.font_heading.system? and settings.font_body.system? -%}
    <link rel="preconnect" href="https://fonts.shopifycdn.com" crossorigin>
  {%- endunless -%}

  <title>
    {{ page_title }}
    {%- if current_tags %} &ndash; tagged "{{ current_tags | join: ', ' }}"{% endif -%}
    {%- if current_page != 1 %} &ndash; Page {{ current_page }}{% endif -%}
    {%- unless page_title contains shop.name %} &ndash; {{ shop.name }}{% endunless -%}
  </title>

  {% if page_description %}
    <meta name="description" content="{{ page_description | escape }}">
  {% endif %}

  {% render 'meta-tags' %}

  {{ content_for_header }}

  {%- liquid
    assign body_font_bold = settings.font_body | font_modify: 'weight', 'bold'
    assign body_font_italic = settings.font_body | font_modify: 'style', 'italic'
    assign body_font_bold_italic = body_font_bold | font_modify: 'style', 'italic'
  %}

  {% style %}
    {{ settings.font_heading | font_face: font_display: 'swap' }}
    {{ settings.font_body | font_face: font_display: 'swap' }}
    {{ body_font_bold | font_face: font_display: 'swap' }}
    {{ body_font_italic | font_face: font_display: 'swap' }}
    {{ body_font_bold_italic | font_face: font_display: 'swap' }}

    :root {
      --font-heading: {{ settings.font_heading.family }}, {{ settings.font_heading.fallback_families }};
      --font-body: {{ settings.font_body.family }}, {{ settings.font_body.fallback_families }};
      --font-body-weight: {{ settings.font_body.weight }};
      --font-body-style: {{ settings.font_body.style }};
      --font-size-base: {{ settings.font_size_base }}px;

      --color-primary: {{ settings.color_primary }};
      --color-secondary: {{ settings.color_secondary }};
      --color-accent: {{ settings.color_accent }};
      --color-background: {{ settings.color_background }};
      --color-text: {{ settings.color_text }};

      --page-width: {{ settings.page_width }}px;
      --spacing-sections: {{ settings.spacing_sections }}px;
      --button-border-radius: {{ settings.button_border_radius }}px;
    }
  {% endstyle %}

  {{ 'base.css' | asset_url | stylesheet_tag }}
  {{ 'theme.css' | asset_url | stylesheet_tag }}

  <script>document.documentElement.className = document.documentElement.className.replace('no-js', 'js');</script>
</head>

<body class="template-{{ template.name }}">
  <a class="skip-to-content-link button visually-hidden" href="#MainContent">
    {{ "accessibility.skip_to_text" | t }}
  </a>

  {% sections 'header-group' %}

  <main id="MainContent" class="content-for-layout focus-none" role="main" tabindex="-1">
    {{ content_for_layout }}
  </main>

  {% sections 'footer-group' %}

  <script src="{{ 'global.js' | asset_url }}" defer="defer"></script>
</body>
</html>'''

        layout_file = output_path / 'layout' / 'theme.liquid'
        with open(layout_file, 'w', encoding='utf-8') as f:
            f.write(layout_liquid)

        shopify_theme.templates.append('layout/theme.liquid')

    def _generate_templates(
        self,
        layouts: Dict[PageType, PageLayout],
        output_path: Path,
        shopify_theme: ShopifyTheme
    ):
        """Generate JSON templates."""
        templates_path = output_path / 'templates'

        # Index template
        index_template = {
            "sections": {
                "hero": {"type": "hero-banner"},
                "featured-collection": {"type": "featured-collection"},
                "image-with-text": {"type": "image-with-text"},
                "testimonials": {"type": "testimonials"},
                "newsletter": {"type": "newsletter"}
            },
            "order": ["hero", "featured-collection", "image-with-text", "testimonials", "newsletter"]
        }
        self._write_json(templates_path / 'index.json', index_template)
        shopify_theme.templates.append('templates/index.json')

        # Collection template
        collection_template = {
            "sections": {
                "main": {"type": "main-collection"}
            },
            "order": ["main"]
        }
        self._write_json(templates_path / 'collection.json', collection_template)
        shopify_theme.templates.append('templates/collection.json')

        # Product template
        product_template = {
            "sections": {
                "main": {"type": "main-product"},
                "related-products": {"type": "related-products"}
            },
            "order": ["main", "related-products"]
        }
        self._write_json(templates_path / 'product.json', product_template)
        shopify_theme.templates.append('templates/product.json')

        # Cart template
        cart_template = {
            "sections": {
                "main": {"type": "main-cart"}
            },
            "order": ["main"]
        }
        self._write_json(templates_path / 'cart.json', cart_template)
        shopify_theme.templates.append('templates/cart.json')

        # Page template
        page_template = {
            "sections": {
                "main": {"type": "main-page"}
            },
            "order": ["main"]
        }
        self._write_json(templates_path / 'page.json', page_template)
        shopify_theme.templates.append('templates/page.json')

        # Blog template
        blog_template = {
            "sections": {
                "main": {"type": "main-blog"}
            },
            "order": ["main"]
        }
        self._write_json(templates_path / 'blog.json', blog_template)
        shopify_theme.templates.append('templates/blog.json')

        # Article template
        article_template = {
            "sections": {
                "main": {"type": "main-article"}
            },
            "order": ["main"]
        }
        self._write_json(templates_path / 'article.json', article_template)
        shopify_theme.templates.append('templates/article.json')

        # 404 template
        not_found_template = {
            "sections": {
                "main": {"type": "main-404"}
            },
            "order": ["main"]
        }
        self._write_json(templates_path / '404.json', not_found_template)
        shopify_theme.templates.append('templates/404.json')

        # Customer templates
        customers_path = templates_path / 'customers'
        customer_templates = ['account', 'activate_account', 'addresses',
                             'login', 'order', 'register', 'reset_password']

        for template_name in customer_templates:
            template_data = {
                "sections": {
                    "main": {"type": f"main-{template_name.replace('_', '-')}"}
                },
                "order": ["main"]
            }
            self._write_json(customers_path / f'{template_name}.json', template_data)
            shopify_theme.templates.append(f'templates/customers/{template_name}.json')

    def _generate_sections(
        self,
        theme: Theme,
        layouts: Dict[PageType, PageLayout],
        output_path: Path,
        shopify_theme: ShopifyTheme
    ):
        """Generate Liquid sections."""
        sections_path = output_path / 'sections'

        # Header section
        header_section = self._generate_header_section(theme)
        self._write_liquid(sections_path / 'header.liquid', header_section)
        shopify_theme.sections.append('sections/header.liquid')

        # Footer section
        footer_section = self._generate_footer_section(theme)
        self._write_liquid(sections_path / 'footer.liquid', footer_section)
        shopify_theme.sections.append('sections/footer.liquid')

        # Hero banner section
        hero_section = self._generate_hero_section(theme)
        self._write_liquid(sections_path / 'hero-banner.liquid', hero_section)
        shopify_theme.sections.append('sections/hero-banner.liquid')

        # Featured collection section
        featured_section = self._generate_featured_collection_section(theme)
        self._write_liquid(sections_path / 'featured-collection.liquid', featured_section)
        shopify_theme.sections.append('sections/featured-collection.liquid')

        # Product card section
        product_card = self._generate_product_card_section(theme)
        self._write_liquid(sections_path / 'main-product.liquid', product_card)
        shopify_theme.sections.append('sections/main-product.liquid')

        # Collection section
        collection_section = self._generate_collection_section(theme)
        self._write_liquid(sections_path / 'main-collection.liquid', collection_section)
        shopify_theme.sections.append('sections/main-collection.liquid')

        # Cart section
        cart_section = self._generate_cart_section(theme)
        self._write_liquid(sections_path / 'main-cart.liquid', cart_section)
        shopify_theme.sections.append('sections/main-cart.liquid')

        # Testimonials section
        testimonials_section = self._generate_testimonials_section(theme)
        self._write_liquid(sections_path / 'testimonials.liquid', testimonials_section)
        shopify_theme.sections.append('sections/testimonials.liquid')

        # Newsletter section
        newsletter_section = self._generate_newsletter_section(theme)
        self._write_liquid(sections_path / 'newsletter.liquid', newsletter_section)
        shopify_theme.sections.append('sections/newsletter.liquid')

    def _generate_header_section(self, theme: Theme) -> str:
        """Generate header section."""
        return '''<header class="header" data-section-id="{{ section.id }}">
  <div class="header__container page-width">
    <div class="header__logo">
      {%- if section.settings.logo != blank -%}
        <a href="{{ routes.root_url }}" class="header__logo-link">
          <img src="{{ section.settings.logo | image_url: width: 200 }}"
               alt="{{ shop.name }}"
               width="200"
               height="{{ 200 | divided_by: section.settings.logo.aspect_ratio }}"
               loading="lazy">
        </a>
      {%- else -%}
        <a href="{{ routes.root_url }}" class="header__logo-text">
          {{ shop.name }}
        </a>
      {%- endif -%}
    </div>

    <nav class="header__nav">
      {%- for link in section.settings.menu.links -%}
        <a href="{{ link.url }}" class="header__nav-link{% if link.active %} header__nav-link--active{% endif %}">
          {{ link.title }}
        </a>
      {%- endfor -%}
    </nav>

    <div class="header__actions">
      <a href="{{ routes.search_url }}" class="header__action-link" aria-label="Search">
        {% render 'icon-search' %}
      </a>
      <a href="{{ routes.account_url }}" class="header__action-link" aria-label="Account">
        {% render 'icon-account' %}
      </a>
      <a href="{{ routes.cart_url }}" class="header__action-link header__cart" aria-label="Cart">
        {% render 'icon-cart' %}
        <span class="header__cart-count">{{ cart.item_count }}</span>
      </a>
    </div>

    <button class="header__mobile-toggle" aria-label="Menu" aria-expanded="false">
      {% render 'icon-menu' %}
    </button>
  </div>
</header>

{% schema %}
{
  "name": "Header",
  "settings": [
    {
      "type": "image_picker",
      "id": "logo",
      "label": "Logo"
    },
    {
      "type": "link_list",
      "id": "menu",
      "label": "Menu",
      "default": "main-menu"
    }
  ]
}
{% endschema %}'''

    def _generate_footer_section(self, theme: Theme) -> str:
        """Generate footer section."""
        return '''<footer class="footer" data-section-id="{{ section.id }}">
  <div class="footer__container page-width">
    <div class="footer__grid">
      <div class="footer__column footer__column--brand">
        <h3 class="footer__heading">{{ shop.name }}</h3>
        <p class="footer__description">{{ section.settings.description }}</p>
        <div class="footer__social">
          {%- if settings.social_facebook != blank -%}
            <a href="{{ settings.social_facebook }}" class="footer__social-link" aria-label="Facebook">
              {% render 'icon-facebook' %}
            </a>
          {%- endif -%}
          {%- if settings.social_instagram != blank -%}
            <a href="{{ settings.social_instagram }}" class="footer__social-link" aria-label="Instagram">
              {% render 'icon-instagram' %}
            </a>
          {%- endif -%}
          {%- if settings.social_twitter != blank -%}
            <a href="{{ settings.social_twitter }}" class="footer__social-link" aria-label="Twitter">
              {% render 'icon-twitter' %}
            </a>
          {%- endif -%}
        </div>
      </div>

      {%- for block in section.blocks -%}
        <div class="footer__column" {{ block.shopify_attributes }}>
          <h4 class="footer__column-heading">{{ block.settings.heading }}</h4>
          <ul class="footer__links">
            {%- for link in block.settings.menu.links -%}
              <li><a href="{{ link.url }}">{{ link.title }}</a></li>
            {%- endfor -%}
          </ul>
        </div>
      {%- endfor -%}
    </div>

    <div class="footer__bottom">
      <p class="footer__copyright">&copy; {{ 'now' | date: '%Y' }} {{ shop.name }}. All rights reserved.</p>
      <div class="footer__payment">
        {%- for type in shop.enabled_payment_types -%}
          {{ type | payment_type_svg_tag: class: 'footer__payment-icon' }}
        {%- endfor -%}
      </div>
    </div>
  </div>
</footer>

{% schema %}
{
  "name": "Footer",
  "settings": [
    {
      "type": "textarea",
      "id": "description",
      "label": "Description",
      "default": "Quality products for discerning customers."
    }
  ],
  "blocks": [
    {
      "type": "link_list",
      "name": "Link list",
      "settings": [
        {
          "type": "text",
          "id": "heading",
          "label": "Heading"
        },
        {
          "type": "link_list",
          "id": "menu",
          "label": "Menu"
        }
      ]
    }
  ],
  "max_blocks": 4
}
{% endschema %}'''

    def _generate_hero_section(self, theme: Theme) -> str:
        """Generate hero banner section."""
        return '''<section class="hero" data-section-id="{{ section.id }}">
  <div class="hero__container">
    {%- if section.settings.image != blank -%}
      <img class="hero__image"
           src="{{ section.settings.image | image_url: width: 1920 }}"
           alt="{{ section.settings.image.alt | escape }}"
           loading="eager"
           fetchpriority="high">
    {%- endif -%}

    <div class="hero__content page-width">
      <h1 class="hero__title">{{ section.settings.heading }}</h1>
      <p class="hero__subtitle">{{ section.settings.subheading }}</p>

      {%- if section.settings.button_text != blank -%}
        <a href="{{ section.settings.button_link }}" class="hero__button button button--primary">
          {{ section.settings.button_text }}
        </a>
      {%- endif -%}
    </div>
  </div>
</section>

{% schema %}
{
  "name": "Hero Banner",
  "settings": [
    {
      "type": "image_picker",
      "id": "image",
      "label": "Background image"
    },
    {
      "type": "text",
      "id": "heading",
      "label": "Heading",
      "default": "Welcome to our store"
    },
    {
      "type": "textarea",
      "id": "subheading",
      "label": "Subheading",
      "default": "Discover our curated collection of premium products."
    },
    {
      "type": "text",
      "id": "button_text",
      "label": "Button text",
      "default": "Shop Now"
    },
    {
      "type": "url",
      "id": "button_link",
      "label": "Button link"
    }
  ],
  "presets": [
    {
      "name": "Hero Banner"
    }
  ]
}
{% endschema %}'''

    def _generate_featured_collection_section(self, theme: Theme) -> str:
        """Generate featured collection section."""
        return '''<section class="featured-collection" data-section-id="{{ section.id }}">
  <div class="featured-collection__container page-width">
    <div class="featured-collection__header">
      <h2 class="featured-collection__title">{{ section.settings.heading }}</h2>
      {%- if section.settings.collection != blank -%}
        <a href="{{ section.settings.collection.url }}" class="featured-collection__link">
          View all
        </a>
      {%- endif -%}
    </div>

    <div class="featured-collection__grid">
      {%- for product in section.settings.collection.products limit: section.settings.products_to_show -%}
        {% render 'product-card', product: product %}
      {%- else -%}
        {%- for i in (1..section.settings.products_to_show) -%}
          {% render 'product-card-placeholder' %}
        {%- endfor -%}
      {%- endfor -%}
    </div>
  </div>
</section>

{% schema %}
{
  "name": "Featured Collection",
  "settings": [
    {
      "type": "text",
      "id": "heading",
      "label": "Heading",
      "default": "Featured Products"
    },
    {
      "type": "collection",
      "id": "collection",
      "label": "Collection"
    },
    {
      "type": "range",
      "id": "products_to_show",
      "label": "Products to show",
      "min": 2,
      "max": 12,
      "step": 1,
      "default": 4
    }
  ],
  "presets": [
    {
      "name": "Featured Collection"
    }
  ]
}
{% endschema %}'''

    def _generate_product_card_section(self, theme: Theme) -> str:
        """Generate main product section."""
        return '''<section class="product" data-section-id="{{ section.id }}">
  <div class="product__container page-width">
    <div class="product__grid">
      <div class="product__media">
        {%- if product.featured_media -%}
          <img src="{{ product.featured_media | image_url: width: 800 }}"
               alt="{{ product.featured_media.alt | escape }}"
               class="product__featured-image"
               loading="eager">
        {%- endif -%}

        {%- if product.media.size > 1 -%}
          <div class="product__thumbnails">
            {%- for media in product.media -%}
              <button class="product__thumbnail{% if forloop.first %} product__thumbnail--active{% endif %}"
                      data-media-id="{{ media.id }}">
                <img src="{{ media | image_url: width: 100 }}"
                     alt="{{ media.alt | escape }}"
                     loading="lazy">
              </button>
            {%- endfor -%}
          </div>
        {%- endif -%}
      </div>

      <div class="product__info">
        <h1 class="product__title">{{ product.title }}</h1>

        <div class="product__price">
          {%- if product.compare_at_price > product.price -%}
            <span class="product__price-compare">{{ product.compare_at_price | money }}</span>
          {%- endif -%}
          <span class="product__price-current">{{ product.price | money }}</span>
        </div>

        <div class="product__description">
          {{ product.description }}
        </div>

        {%- form 'product', product -%}
          <input type="hidden" name="id" value="{{ product.selected_or_first_available_variant.id }}">

          {%- for option in product.options_with_values -%}
            <div class="product__option">
              <label class="product__option-label">{{ option.name }}</label>
              <select name="options[{{ option.name }}]" class="product__option-select">
                {%- for value in option.values -%}
                  <option value="{{ value }}"{% if option.selected_value == value %} selected{% endif %}>
                    {{ value }}
                  </option>
                {%- endfor -%}
              </select>
            </div>
          {%- endfor -%}

          <div class="product__quantity">
            <label class="product__quantity-label">Quantity</label>
            <input type="number" name="quantity" value="1" min="1" class="product__quantity-input">
          </div>

          <button type="submit" class="product__add-button button button--primary"
                  {% unless product.available %}disabled{% endunless %}>
            {%- if product.available -%}
              Add to Cart
            {%- else -%}
              Sold Out
            {%- endif -%}
          </button>
        {%- endform -%}
      </div>
    </div>
  </div>
</section>

{% schema %}
{
  "name": "Product",
  "settings": [
    {
      "type": "checkbox",
      "id": "show_vendor",
      "label": "Show vendor",
      "default": false
    }
  ]
}
{% endschema %}'''

    def _generate_collection_section(self, theme: Theme) -> str:
        """Generate main collection section."""
        return '''<section class="collection" data-section-id="{{ section.id }}">
  <div class="collection__container page-width">
    <div class="collection__header">
      <h1 class="collection__title">{{ collection.title }}</h1>
      {%- if collection.description != blank -%}
        <div class="collection__description">{{ collection.description }}</div>
      {%- endif -%}
    </div>

    <div class="collection__toolbar">
      <div class="collection__count">
        {{ collection.products_count }} products
      </div>
      <div class="collection__sort">
        <label for="sort-by">Sort by:</label>
        <select id="sort-by" class="collection__sort-select">
          {%- for option in collection.sort_options -%}
            <option value="{{ option.value }}"{% if collection.sort_by == option.value %} selected{% endif %}>
              {{ option.name }}
            </option>
          {%- endfor -%}
        </select>
      </div>
    </div>

    <div class="collection__grid">
      {%- paginate collection.products by section.settings.products_per_page -%}
        {%- for product in collection.products -%}
          {% render 'product-card', product: product %}
        {%- endfor -%}
      {%- endpaginate -%}
    </div>

    {%- paginate collection.products by section.settings.products_per_page -%}
      {%- if paginate.pages > 1 -%}
        <div class="collection__pagination">
          {% render 'pagination', paginate: paginate %}
        </div>
      {%- endif -%}
    {%- endpaginate -%}
  </div>
</section>

{% schema %}
{
  "name": "Collection",
  "settings": [
    {
      "type": "range",
      "id": "products_per_page",
      "label": "Products per page",
      "min": 8,
      "max": 24,
      "step": 4,
      "default": 16
    }
  ]
}
{% endschema %}'''

    def _generate_cart_section(self, theme: Theme) -> str:
        """Generate main cart section."""
        return '''<section class="cart" data-section-id="{{ section.id }}">
  <div class="cart__container page-width">
    <h1 class="cart__title">Your Cart</h1>

    {%- if cart.item_count > 0 -%}
      <form action="{{ routes.cart_url }}" method="post" class="cart__form">
        <div class="cart__items">
          {%- for item in cart.items -%}
            <div class="cart__item" data-line-item-key="{{ item.key }}">
              <div class="cart__item-image">
                <a href="{{ item.url }}">
                  <img src="{{ item.image | image_url: width: 150 }}"
                       alt="{{ item.title | escape }}"
                       loading="lazy">
                </a>
              </div>

              <div class="cart__item-details">
                <h3 class="cart__item-title">
                  <a href="{{ item.url }}">{{ item.product.title }}</a>
                </h3>
                {%- if item.variant.title != 'Default Title' -%}
                  <p class="cart__item-variant">{{ item.variant.title }}</p>
                {%- endif -%}
                <p class="cart__item-price">{{ item.price | money }}</p>
              </div>

              <div class="cart__item-quantity">
                <button type="button" class="cart__quantity-btn" data-action="decrease">-</button>
                <input type="number"
                       name="updates[]"
                       value="{{ item.quantity }}"
                       min="0"
                       class="cart__quantity-input"
                       data-line="{{ forloop.index }}">
                <button type="button" class="cart__quantity-btn" data-action="increase">+</button>
              </div>

              <div class="cart__item-total">
                {{ item.line_price | money }}
              </div>

              <button type="button"
                      class="cart__item-remove"
                      data-line="{{ forloop.index }}"
                      aria-label="Remove item">
                {% render 'icon-close' %}
              </button>
            </div>
          {%- endfor -%}
        </div>

        <div class="cart__footer">
          <div class="cart__subtotal">
            <span>Subtotal</span>
            <span>{{ cart.total_price | money }}</span>
          </div>
          <p class="cart__note">Shipping and taxes calculated at checkout.</p>
          <button type="submit" name="checkout" class="cart__checkout button button--primary">
            Checkout
          </button>
        </div>
      </form>
    {%- else -%}
      <div class="cart__empty">
        <p>Your cart is empty.</p>
        <a href="{{ routes.all_products_collection_url }}" class="button button--primary">
          Continue Shopping
        </a>
      </div>
    {%- endif -%}
  </div>
</section>

{% schema %}
{
  "name": "Cart",
  "settings": []
}
{% endschema %}'''

    def _generate_testimonials_section(self, theme: Theme) -> str:
        """Generate testimonials section."""
        return '''<section class="testimonials" data-section-id="{{ section.id }}">
  <div class="testimonials__container page-width">
    <h2 class="testimonials__title">{{ section.settings.heading }}</h2>

    <div class="testimonials__grid">
      {%- for block in section.blocks -%}
        <div class="testimonials__item" {{ block.shopify_attributes }}>
          <div class="testimonials__rating">
            {%- for i in (1..5) -%}
              {% render 'icon-star', filled: i <= block.settings.rating %}
            {%- endfor -%}
          </div>
          <blockquote class="testimonials__quote">
            {{ block.settings.quote }}
          </blockquote>
          <cite class="testimonials__author">
            {{ block.settings.author }}
          </cite>
        </div>
      {%- endfor -%}
    </div>
  </div>
</section>

{% schema %}
{
  "name": "Testimonials",
  "settings": [
    {
      "type": "text",
      "id": "heading",
      "label": "Heading",
      "default": "What Our Customers Say"
    }
  ],
  "blocks": [
    {
      "type": "testimonial",
      "name": "Testimonial",
      "settings": [
        {
          "type": "textarea",
          "id": "quote",
          "label": "Quote",
          "default": "This is an amazing product! Highly recommended."
        },
        {
          "type": "text",
          "id": "author",
          "label": "Author",
          "default": "Happy Customer"
        },
        {
          "type": "range",
          "id": "rating",
          "label": "Rating",
          "min": 1,
          "max": 5,
          "step": 1,
          "default": 5
        }
      ]
    }
  ],
  "presets": [
    {
      "name": "Testimonials",
      "blocks": [
        {"type": "testimonial"},
        {"type": "testimonial"},
        {"type": "testimonial"}
      ]
    }
  ]
}
{% endschema %}'''

    def _generate_newsletter_section(self, theme: Theme) -> str:
        """Generate newsletter section."""
        return '''<section class="newsletter" data-section-id="{{ section.id }}">
  <div class="newsletter__container page-width">
    <div class="newsletter__content">
      <h2 class="newsletter__title">{{ section.settings.heading }}</h2>
      <p class="newsletter__description">{{ section.settings.description }}</p>

      {%- form 'customer', class: 'newsletter__form' -%}
        <input type="hidden" name="contact[tags]" value="newsletter">
        <div class="newsletter__field">
          <input type="email"
                 name="contact[email]"
                 placeholder="{{ section.settings.placeholder }}"
                 class="newsletter__input"
                 required>
          <button type="submit" class="newsletter__button button button--primary">
            {{ section.settings.button_text }}
          </button>
        </div>
      {%- endform -%}
    </div>
  </div>
</section>

{% schema %}
{
  "name": "Newsletter",
  "settings": [
    {
      "type": "text",
      "id": "heading",
      "label": "Heading",
      "default": "Subscribe to our newsletter"
    },
    {
      "type": "textarea",
      "id": "description",
      "label": "Description",
      "default": "Get updates on new products and exclusive offers."
    },
    {
      "type": "text",
      "id": "placeholder",
      "label": "Email placeholder",
      "default": "Enter your email"
    },
    {
      "type": "text",
      "id": "button_text",
      "label": "Button text",
      "default": "Subscribe"
    }
  ],
  "presets": [
    {
      "name": "Newsletter"
    }
  ]
}
{% endschema %}'''

    def _generate_snippets(
        self,
        theme: Theme,
        output_path: Path,
        shopify_theme: ShopifyTheme
    ):
        """Generate Liquid snippets."""
        snippets_path = output_path / 'snippets'

        # Product card snippet
        product_card = '''<div class="product-card">
  <a href="{{ product.url }}" class="product-card__link">
    <div class="product-card__media">
      {%- if product.featured_media -%}
        <img src="{{ product.featured_media | image_url: width: 400 }}"
             alt="{{ product.featured_media.alt | escape }}"
             class="product-card__image"
             loading="lazy"
             width="400"
             height="{{ 400 | divided_by: product.featured_media.aspect_ratio | round }}">
      {%- else -%}
        {{ 'product-1' | placeholder_svg_tag: 'product-card__placeholder' }}
      {%- endif -%}
    </div>

    <div class="product-card__info">
      <h3 class="product-card__title">{{ product.title }}</h3>
      <div class="product-card__price">
        {%- if product.compare_at_price > product.price -%}
          <span class="product-card__price-compare">{{ product.compare_at_price | money }}</span>
        {%- endif -%}
        <span class="product-card__price-current">{{ product.price | money }}</span>
      </div>
    </div>
  </a>
</div>'''
        self._write_liquid(snippets_path / 'product-card.liquid', product_card)
        shopify_theme.snippets.append('snippets/product-card.liquid')

        # Product card placeholder
        placeholder = '''<div class="product-card product-card--placeholder">
  <div class="product-card__media">
    {{ 'product-1' | placeholder_svg_tag: 'product-card__placeholder' }}
  </div>
  <div class="product-card__info">
    <h3 class="product-card__title">Product Title</h3>
    <div class="product-card__price">
      <span class="product-card__price-current">$0.00</span>
    </div>
  </div>
</div>'''
        self._write_liquid(snippets_path / 'product-card-placeholder.liquid', placeholder)
        shopify_theme.snippets.append('snippets/product-card-placeholder.liquid')

        # Meta tags
        meta_tags = '''<meta property="og:site_name" content="{{ shop.name }}">
<meta property="og:url" content="{{ canonical_url }}">
<meta property="og:title" content="{{ page_title }}">
<meta property="og:type" content="website">
<meta property="og:description" content="{{ page_description | escape }}">

{%- if page_image -%}
  <meta property="og:image" content="http:{{ page_image | image_url }}">
  <meta property="og:image:secure_url" content="https:{{ page_image | image_url }}">
{%- endif -%}

<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{{ page_title }}">
<meta name="twitter:description" content="{{ page_description | escape }}">'''
        self._write_liquid(snippets_path / 'meta-tags.liquid', meta_tags)
        shopify_theme.snippets.append('snippets/meta-tags.liquid')

        # Icons
        icons = {
            'icon-search': '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="8"></circle><path d="m21 21-4.3-4.3"></path></svg>',
            'icon-account': '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2"></path><circle cx="12" cy="7" r="4"></circle></svg>',
            'icon-cart': '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="8" cy="21" r="1"></circle><circle cx="19" cy="21" r="1"></circle><path d="M2.05 2.05h2l2.66 12.42a2 2 0 0 0 2 1.58h9.78a2 2 0 0 0 1.95-1.57l1.65-7.43H5.12"></path></svg>',
            'icon-menu': '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="4" x2="20" y1="12" y2="12"></line><line x1="4" x2="20" y1="6" y2="6"></line><line x1="4" x2="20" y1="18" y2="18"></line></svg>',
            'icon-close': '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M18 6 6 18"></path><path d="m6 6 12 12"></path></svg>',
            'icon-star': '{%- if filled -%}<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="currentColor"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"></polygon></svg>{%- else -%}<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"></polygon></svg>{%- endif -%}',
            'icon-facebook': '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="currentColor"><path d="M18 2h-3a5 5 0 0 0-5 5v3H7v4h3v8h4v-8h3l1-4h-4V7a1 1 0 0 1 1-1h3z"></path></svg>',
            'icon-instagram': '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect width="20" height="20" x="2" y="2" rx="5" ry="5"></rect><path d="M16 11.37A4 4 0 1 1 12.63 8 4 4 0 0 1 16 11.37z"></path><line x1="17.5" x2="17.51" y1="6.5" y2="6.5"></line></svg>',
            'icon-twitter': '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="currentColor"><path d="M22 4s-.7 2.1-2 3.4c1.6 10-9.4 17.3-18 11.6 2.2.1 4.4-.6 6-2C3 15.5.5 9.6 3 5c2.2 2.6 5.6 4.1 9 4-.9-4.2 4-6.6 7-3.8 1.1 0 3-1.2 3-1.2z"></path></svg>'
        }

        for name, svg in icons.items():
            self._write_liquid(snippets_path / f'{name}.liquid', svg)
            shopify_theme.snippets.append(f'snippets/{name}.liquid')

        # Pagination
        pagination = '''<nav class="pagination" aria-label="Pagination">
  {%- if paginate.previous -%}
    <a href="{{ paginate.previous.url }}" class="pagination__link pagination__link--prev">
      Previous
    </a>
  {%- endif -%}

  {%- for part in paginate.parts -%}
    {%- if part.is_link -%}
      <a href="{{ part.url }}" class="pagination__link">{{ part.title }}</a>
    {%- else -%}
      {%- if part.title == paginate.current_page -%}
        <span class="pagination__link pagination__link--current" aria-current="page">{{ part.title }}</span>
      {%- else -%}
        <span class="pagination__link pagination__link--gap">{{ part.title }}</span>
      {%- endif -%}
    {%- endif -%}
  {%- endfor -%}

  {%- if paginate.next -%}
    <a href="{{ paginate.next.url }}" class="pagination__link pagination__link--next">
      Next
    </a>
  {%- endif -%}
</nav>'''
        self._write_liquid(snippets_path / 'pagination.liquid', pagination)
        shopify_theme.snippets.append('snippets/pagination.liquid')

    def _generate_assets(
        self,
        theme: Theme,
        output_path: Path,
        shopify_theme: ShopifyTheme
    ):
        """Generate CSS and JS assets."""
        assets_path = output_path / 'assets'

        # Base CSS
        base_css = '''/* Base styles */
*,
*::before,
*::after {
  box-sizing: border-box;
}

html {
  font-size: var(--font-size-base, 16px);
}

body {
  margin: 0;
  font-family: var(--font-body);
  font-weight: var(--font-body-weight);
  font-style: var(--font-body-style);
  line-height: 1.6;
  color: var(--color-text);
  background-color: var(--color-background);
}

h1, h2, h3, h4, h5, h6 {
  font-family: var(--font-heading);
  line-height: 1.2;
  margin: 0 0 1rem;
}

a {
  color: var(--color-primary);
  text-decoration: none;
}

a:hover {
  text-decoration: underline;
}

img {
  max-width: 100%;
  height: auto;
}

/* Utility classes */
.page-width {
  max-width: var(--page-width);
  margin: 0 auto;
  padding: 0 1.5rem;
}

.visually-hidden {
  position: absolute;
  width: 1px;
  height: 1px;
  padding: 0;
  margin: -1px;
  overflow: hidden;
  clip: rect(0, 0, 0, 0);
  white-space: nowrap;
  border: 0;
}

/* Buttons */
.button {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 0.5rem;
  padding: 0.875rem 1.75rem;
  font-family: var(--font-body);
  font-size: 1rem;
  font-weight: 600;
  text-decoration: none;
  border: 2px solid transparent;
  border-radius: var(--button-border-radius);
  cursor: pointer;
  transition: all 0.2s ease;
}

.button--primary {
  background-color: var(--color-primary);
  color: #ffffff;
  border-color: var(--color-primary);
}

.button--primary:hover {
  background-color: transparent;
  color: var(--color-primary);
  text-decoration: none;
}

.button--secondary {
  background-color: transparent;
  color: var(--color-primary);
  border-color: var(--color-primary);
}

.button--secondary:hover {
  background-color: var(--color-primary);
  color: #ffffff;
  text-decoration: none;
}

/* Focus states */
.focus-none:focus {
  outline: none;
}

*:focus-visible {
  outline: 2px solid var(--color-accent);
  outline-offset: 2px;
}

/* Skip link */
.skip-to-content-link:focus {
  position: fixed;
  top: 1rem;
  left: 1rem;
  z-index: 9999;
  padding: 1rem 2rem;
  background: var(--color-primary);
  color: #ffffff;
  clip: auto;
  width: auto;
  height: auto;
}
'''
        with open(assets_path / 'base.css', 'w') as f:
            f.write(base_css)
        shopify_theme.assets.append('assets/base.css')

        # Theme CSS
        theme_css = self._generate_theme_css(theme)
        with open(assets_path / 'theme.css', 'w') as f:
            f.write(theme_css)
        shopify_theme.assets.append('assets/theme.css')

        # Global JS
        global_js = '''// Global JavaScript
document.addEventListener('DOMContentLoaded', function() {
  // Mobile menu toggle
  const mobileToggle = document.querySelector('.header__mobile-toggle');
  const nav = document.querySelector('.header__nav');

  if (mobileToggle && nav) {
    mobileToggle.addEventListener('click', function() {
      const expanded = this.getAttribute('aria-expanded') === 'true';
      this.setAttribute('aria-expanded', !expanded);
      nav.classList.toggle('header__nav--open');
    });
  }

  // Collection sort
  const sortSelect = document.querySelector('.collection__sort-select');
  if (sortSelect) {
    sortSelect.addEventListener('change', function() {
      const url = new URL(window.location.href);
      url.searchParams.set('sort_by', this.value);
      window.location.href = url.toString();
    });
  }

  // Cart quantity buttons
  document.querySelectorAll('.cart__quantity-btn').forEach(function(btn) {
    btn.addEventListener('click', function() {
      const input = this.parentElement.querySelector('.cart__quantity-input');
      const action = this.dataset.action;
      let value = parseInt(input.value);

      if (action === 'increase') {
        input.value = value + 1;
      } else if (action === 'decrease' && value > 0) {
        input.value = value - 1;
      }

      // Trigger form update
      input.dispatchEvent(new Event('change', { bubbles: true }));
    });
  });

  // Product thumbnails
  document.querySelectorAll('.product__thumbnail').forEach(function(thumb) {
    thumb.addEventListener('click', function() {
      const mediaId = this.dataset.mediaId;
      const mainImage = document.querySelector('.product__featured-image');
      const newSrc = this.querySelector('img').src.replace('100x', '800x');

      if (mainImage) {
        mainImage.src = newSrc;
      }

      document.querySelectorAll('.product__thumbnail').forEach(function(t) {
        t.classList.remove('product__thumbnail--active');
      });
      this.classList.add('product__thumbnail--active');
    });
  });
});
'''
        with open(assets_path / 'global.js', 'w') as f:
            f.write(global_js)
        shopify_theme.assets.append('assets/global.js')

    def _generate_theme_css(self, theme: Theme) -> str:
        """Generate theme-specific CSS."""
        return '''/* Header */
.header {
  background: var(--color-background);
  border-bottom: 1px solid rgba(0, 0, 0, 0.1);
  position: sticky;
  top: 0;
  z-index: 100;
}

.header__container {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 2rem;
  padding: 1rem 1.5rem;
}

.header__logo-text {
  font-family: var(--font-heading);
  font-size: 1.5rem;
  font-weight: 700;
  color: var(--color-text);
  text-decoration: none;
}

.header__nav {
  display: flex;
  gap: 2rem;
}

.header__nav-link {
  color: var(--color-text);
  font-weight: 500;
  transition: color 0.2s;
}

.header__nav-link:hover,
.header__nav-link--active {
  color: var(--color-primary);
  text-decoration: none;
}

.header__actions {
  display: flex;
  align-items: center;
  gap: 1rem;
}

.header__action-link {
  color: var(--color-text);
  transition: color 0.2s;
}

.header__action-link:hover {
  color: var(--color-primary);
}

.header__cart {
  position: relative;
}

.header__cart-count {
  position: absolute;
  top: -8px;
  right: -8px;
  background: var(--color-primary);
  color: #fff;
  font-size: 0.75rem;
  font-weight: 600;
  width: 18px;
  height: 18px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
}

.header__mobile-toggle {
  display: none;
  background: none;
  border: none;
  cursor: pointer;
  padding: 0.5rem;
  color: var(--color-text);
}

@media (max-width: 768px) {
  .header__nav {
    display: none;
    position: absolute;
    top: 100%;
    left: 0;
    right: 0;
    background: var(--color-background);
    flex-direction: column;
    padding: 1rem;
    gap: 1rem;
    border-bottom: 1px solid rgba(0, 0, 0, 0.1);
  }

  .header__nav--open {
    display: flex;
  }

  .header__mobile-toggle {
    display: block;
  }
}

/* Hero */
.hero {
  position: relative;
  min-height: 500px;
  display: flex;
  align-items: center;
  background: var(--color-secondary);
}

.hero__image {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.hero__content {
  position: relative;
  z-index: 1;
  max-width: 600px;
  padding: 4rem 0;
}

.hero__title {
  font-size: 3rem;
  margin-bottom: 1rem;
}

.hero__subtitle {
  font-size: 1.25rem;
  margin-bottom: 2rem;
  opacity: 0.9;
}

/* Featured Collection */
.featured-collection {
  padding: var(--spacing-sections) 0;
}

.featured-collection__header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 2rem;
}

.featured-collection__title {
  margin: 0;
}

.featured-collection__grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 2rem;
}

@media (max-width: 1024px) {
  .featured-collection__grid {
    grid-template-columns: repeat(3, 1fr);
  }
}

@media (max-width: 768px) {
  .featured-collection__grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

/* Product Card */
.product-card {
  background: var(--color-background);
  border-radius: 8px;
  overflow: hidden;
  transition: transform 0.2s, box-shadow 0.2s;
}

.product-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.1);
}

.product-card__link {
  display: block;
  text-decoration: none;
  color: inherit;
}

.product-card__media {
  aspect-ratio: 1;
  background: #f5f5f5;
  overflow: hidden;
}

.product-card__image {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform 0.3s;
}

.product-card:hover .product-card__image {
  transform: scale(1.05);
}

.product-card__info {
  padding: 1rem;
}

.product-card__title {
  font-size: 1rem;
  margin: 0 0 0.5rem;
}

.product-card__price-compare {
  text-decoration: line-through;
  color: #999;
  margin-right: 0.5rem;
}

.product-card__price-current {
  font-weight: 600;
  color: var(--color-primary);
}

/* Collection */
.collection {
  padding: var(--spacing-sections) 0;
}

.collection__header {
  margin-bottom: 2rem;
}

.collection__toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 2rem;
  padding-bottom: 1rem;
  border-bottom: 1px solid rgba(0, 0, 0, 0.1);
}

.collection__grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 2rem;
}

@media (max-width: 1024px) {
  .collection__grid {
    grid-template-columns: repeat(3, 1fr);
  }
}

@media (max-width: 768px) {
  .collection__grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

.collection__pagination {
  margin-top: 3rem;
}

/* Pagination */
.pagination {
  display: flex;
  justify-content: center;
  gap: 0.5rem;
}

.pagination__link {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 40px;
  height: 40px;
  padding: 0 0.75rem;
  border: 1px solid rgba(0, 0, 0, 0.1);
  border-radius: 4px;
  color: var(--color-text);
}

.pagination__link:hover {
  background: var(--color-primary);
  border-color: var(--color-primary);
  color: #fff;
  text-decoration: none;
}

.pagination__link--current {
  background: var(--color-primary);
  border-color: var(--color-primary);
  color: #fff;
}

/* Product Page */
.product {
  padding: var(--spacing-sections) 0;
}

.product__grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 4rem;
}

@media (max-width: 768px) {
  .product__grid {
    grid-template-columns: 1fr;
    gap: 2rem;
  }
}

.product__featured-image {
  width: 100%;
  border-radius: 8px;
}

.product__thumbnails {
  display: flex;
  gap: 0.5rem;
  margin-top: 1rem;
}

.product__thumbnail {
  width: 80px;
  height: 80px;
  padding: 0;
  border: 2px solid transparent;
  border-radius: 4px;
  overflow: hidden;
  cursor: pointer;
  background: none;
}

.product__thumbnail--active {
  border-color: var(--color-primary);
}

.product__thumbnail img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.product__title {
  font-size: 2rem;
}

.product__price {
  font-size: 1.5rem;
  margin-bottom: 1.5rem;
}

.product__price-compare {
  text-decoration: line-through;
  color: #999;
  margin-right: 0.75rem;
}

.product__description {
  margin-bottom: 2rem;
  line-height: 1.8;
}

.product__option {
  margin-bottom: 1.5rem;
}

.product__option-label {
  display: block;
  font-weight: 600;
  margin-bottom: 0.5rem;
}

.product__option-select {
  width: 100%;
  padding: 0.75rem;
  border: 1px solid rgba(0, 0, 0, 0.2);
  border-radius: 4px;
  font-size: 1rem;
}

.product__quantity {
  margin-bottom: 1.5rem;
}

.product__quantity-label {
  display: block;
  font-weight: 600;
  margin-bottom: 0.5rem;
}

.product__quantity-input {
  width: 100px;
  padding: 0.75rem;
  border: 1px solid rgba(0, 0, 0, 0.2);
  border-radius: 4px;
  font-size: 1rem;
  text-align: center;
}

.product__add-button {
  width: 100%;
}

/* Cart */
.cart {
  padding: var(--spacing-sections) 0;
}

.cart__title {
  margin-bottom: 2rem;
}

.cart__items {
  border-top: 1px solid rgba(0, 0, 0, 0.1);
}

.cart__item {
  display: grid;
  grid-template-columns: 100px 1fr auto auto auto;
  gap: 1.5rem;
  align-items: center;
  padding: 1.5rem 0;
  border-bottom: 1px solid rgba(0, 0, 0, 0.1);
}

@media (max-width: 768px) {
  .cart__item {
    grid-template-columns: 80px 1fr;
    gap: 1rem;
  }
}

.cart__item-image img {
  width: 100%;
  border-radius: 4px;
}

.cart__item-title {
  font-size: 1rem;
  margin: 0 0 0.25rem;
}

.cart__item-title a {
  color: inherit;
}

.cart__item-variant {
  color: #666;
  margin: 0;
}

.cart__item-quantity {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.cart__quantity-btn {
  width: 32px;
  height: 32px;
  border: 1px solid rgba(0, 0, 0, 0.2);
  border-radius: 4px;
  background: none;
  cursor: pointer;
  font-size: 1rem;
}

.cart__quantity-input {
  width: 50px;
  text-align: center;
  border: 1px solid rgba(0, 0, 0, 0.2);
  border-radius: 4px;
  padding: 0.5rem;
}

.cart__item-total {
  font-weight: 600;
  min-width: 80px;
  text-align: right;
}

.cart__item-remove {
  background: none;
  border: none;
  cursor: pointer;
  color: #999;
  padding: 0.5rem;
}

.cart__item-remove:hover {
  color: var(--color-primary);
}

.cart__footer {
  max-width: 400px;
  margin-left: auto;
  margin-top: 2rem;
  padding: 1.5rem;
  background: #f9f9f9;
  border-radius: 8px;
}

.cart__subtotal {
  display: flex;
  justify-content: space-between;
  font-size: 1.25rem;
  font-weight: 600;
  margin-bottom: 0.5rem;
}

.cart__note {
  color: #666;
  margin-bottom: 1.5rem;
}

.cart__checkout {
  width: 100%;
}

.cart__empty {
  text-align: center;
  padding: 4rem 0;
}

.cart__empty p {
  margin-bottom: 2rem;
  font-size: 1.25rem;
}

/* Testimonials */
.testimonials {
  padding: var(--spacing-sections) 0;
  background: #f9f9f9;
}

.testimonials__title {
  text-align: center;
  margin-bottom: 3rem;
}

.testimonials__grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 2rem;
}

@media (max-width: 768px) {
  .testimonials__grid {
    grid-template-columns: 1fr;
  }
}

.testimonials__item {
  background: var(--color-background);
  padding: 2rem;
  border-radius: 8px;
}

.testimonials__rating {
  color: #f59e0b;
  margin-bottom: 1rem;
}

.testimonials__quote {
  font-style: italic;
  margin: 0 0 1rem;
  line-height: 1.8;
}

.testimonials__author {
  font-weight: 600;
  font-style: normal;
}

/* Newsletter */
.newsletter {
  padding: var(--spacing-sections) 0;
  background: var(--color-primary);
  color: #fff;
}

.newsletter__content {
  max-width: 500px;
  margin: 0 auto;
  text-align: center;
}

.newsletter__title {
  color: inherit;
}

.newsletter__description {
  margin-bottom: 2rem;
  opacity: 0.9;
}

.newsletter__field {
  display: flex;
  gap: 0.5rem;
}

.newsletter__input {
  flex: 1;
  padding: 0.875rem 1rem;
  border: none;
  border-radius: var(--button-border-radius);
  font-size: 1rem;
}

.newsletter__button {
  background: #fff;
  color: var(--color-primary);
  border-color: #fff;
}

.newsletter__button:hover {
  background: transparent;
  color: #fff;
}

/* Footer */
.footer {
  background: var(--color-text);
  color: #fff;
  padding: var(--spacing-sections) 0 2rem;
}

.footer a {
  color: rgba(255, 255, 255, 0.8);
}

.footer a:hover {
  color: #fff;
}

.footer__grid {
  display: grid;
  grid-template-columns: 2fr repeat(3, 1fr);
  gap: 3rem;
  margin-bottom: 3rem;
}

@media (max-width: 768px) {
  .footer__grid {
    grid-template-columns: 1fr;
    gap: 2rem;
  }
}

.footer__heading {
  color: #fff;
  margin-bottom: 1rem;
}

.footer__description {
  opacity: 0.8;
  margin-bottom: 1.5rem;
}

.footer__social {
  display: flex;
  gap: 1rem;
}

.footer__social-link {
  opacity: 0.8;
  transition: opacity 0.2s;
}

.footer__social-link:hover {
  opacity: 1;
}

.footer__column-heading {
  font-size: 1rem;
  margin-bottom: 1rem;
  color: #fff;
}

.footer__links {
  list-style: none;
  padding: 0;
  margin: 0;
}

.footer__links li {
  margin-bottom: 0.5rem;
}

.footer__bottom {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-top: 2rem;
  border-top: 1px solid rgba(255, 255, 255, 0.1);
}

@media (max-width: 768px) {
  .footer__bottom {
    flex-direction: column;
    gap: 1rem;
    text-align: center;
  }
}

.footer__copyright {
  margin: 0;
  opacity: 0.8;
}

.footer__payment {
  display: flex;
  gap: 0.5rem;
}

.footer__payment-icon {
  height: 24px;
  width: auto;
}
'''

    def _generate_locales(
        self,
        output_path: Path,
        shopify_theme: ShopifyTheme
    ):
        """Generate locale files."""
        locales_path = output_path / 'locales'

        en_default = {
            "general": {
                "accessibility": {
                    "skip_to_text": "Skip to content"
                }
            },
            "products": {
                "product": {
                    "add_to_cart": "Add to cart",
                    "sold_out": "Sold out",
                    "quantity": "Quantity"
                }
            },
            "cart": {
                "general": {
                    "title": "Your Cart",
                    "empty": "Your cart is empty",
                    "continue_shopping": "Continue shopping",
                    "checkout": "Checkout",
                    "subtotal": "Subtotal"
                }
            }
        }

        locale_file = locales_path / 'en.default.json'
        with open(locale_file, 'w') as f:
            json.dump(en_default, f, indent=2)

    def _write_json(self, path: Path, data: Dict):
        """Write JSON file."""
        with open(path, 'w') as f:
            json.dump(data, f, indent=2)

    def _write_liquid(self, path: Path, content: str):
        """Write Liquid file."""
        with open(path, 'w', encoding='utf-8') as f:
            f.write(content)


def export_to_shopify(
    theme: Theme,
    layouts: Dict[PageType, PageLayout],
    output_dir: str,
    theme_name: str = "Generated Theme"
) -> ShopifyTheme:
    """
    Convenience function to export a Shopify theme.

    Args:
        theme: Theme configuration
        layouts: Page layouts
        output_dir: Output directory
        theme_name: Name for the theme

    Returns:
        ShopifyTheme export details
    """
    exporter = ShopifyExporter()
    return exporter.export_theme(theme, layouts, output_dir, theme_name)

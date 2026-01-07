"""
Static Generator Module
Website Redesign System

Generates static preview sites for client review:
- Complete HTML pages
- Combined CSS files
- Preview package with all assets
"""

import json
import logging
import shutil
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Any

from ..generator.theme_generator import Theme
from ..generator.layout_engine import LayoutEngine, PageType
from ..generator.component_library import ComponentLibrary
from ..generator.page_generator import PageGenerator, PageContent
from ..generator.remix_engine import DesignVariation

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class PreviewSite:
    """A generated preview site."""
    name: str
    output_dir: str
    pages: List[str] = field(default_factory=list)
    assets: List[str] = field(default_factory=list)
    theme_name: str = ""
    variation_id: str = ""


class StaticGenerator:
    """
    Generates static preview sites from design variations.

    Creates complete, standalone HTML/CSS previews
    that can be viewed in a browser without a server.
    """

    def __init__(self):
        self.layout_engine = LayoutEngine()

    def generate_preview(
        self,
        variation: DesignVariation,
        content: PageContent,
        output_dir: str,
        pages: List[PageType] = None
    ) -> PreviewSite:
        """
        Generate a complete preview site from a variation.

        Args:
            variation: Design variation to preview
            content: Content data for pages
            output_dir: Output directory
            pages: Page types to generate (default: main pages)

        Returns:
            PreviewSite with generated files
        """
        pages = pages or [
            PageType.HOMEPAGE,
            PageType.COLLECTION,
            PageType.PRODUCT,
            PageType.CART,
            PageType.ABOUT,
            PageType.CONTACT
        ]

        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        preview = PreviewSite(
            name=variation.name,
            output_dir=str(output_path),
            theme_name=variation.theme.name,
            variation_id=variation.id
        )

        # Initialize page generator with theme
        page_generator = PageGenerator(variation.theme)

        # Generate each page
        for page_type in pages:
            # Get or generate layout
            if page_type in variation.layouts:
                layout = variation.layouts[page_type]
            else:
                layout = self.layout_engine.generate_layout(
                    page_type=page_type,
                    industry=variation.theme.industry,
                    style=variation.theme.style
                )

            # Generate HTML
            html = page_generator.generate_page(
                layout=layout,
                content=content,
                theme=variation.theme
            )

            # Determine filename
            filename = self._get_page_filename(page_type)
            file_path = output_path / filename

            # Save page
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(html)

            preview.pages.append(filename)
            logger.info(f"Generated: {filename}")

        # Generate combined CSS file
        css_file = self._generate_css_file(variation.theme, output_path)
        preview.assets.append(css_file)

        # Generate preview metadata
        self._generate_metadata(preview, variation, output_path)

        # Generate index/preview selector
        self._generate_preview_index(preview, variation, output_path)

        logger.info(f"Preview site generated at {output_path}")
        return preview

    def _get_page_filename(self, page_type: PageType) -> str:
        """Get filename for a page type."""
        filenames = {
            PageType.HOMEPAGE: 'index.html',
            PageType.COLLECTION: 'collection.html',
            PageType.PRODUCT: 'product.html',
            PageType.CART: 'cart.html',
            PageType.CHECKOUT: 'checkout.html',
            PageType.ABOUT: 'about.html',
            PageType.CONTACT: 'contact.html',
            PageType.FAQ: 'faq.html',
            PageType.BLOG: 'blog.html',
            PageType.POLICY: 'policy.html'
        }
        return filenames.get(page_type, f'{page_type.value}.html')

    def _generate_css_file(self, theme: Theme, output_path: Path) -> str:
        """Generate combined CSS file."""
        from ..generator.color_palette import ColorPaletteGenerator
        from ..generator.font_pairing import FontPairingEngine

        css_parts = []

        # Theme variables
        if theme.colors:
            color_gen = ColorPaletteGenerator()
            css_parts.append(color_gen.generate_css_variables(theme.colors))

        # Typography
        if theme.fonts:
            font_engine = FontPairingEngine()
            css_parts.append(font_engine.generate_css(theme.fonts))

        # Component library CSS
        component_lib = ComponentLibrary(theme)
        css_parts.append(component_lib.get_combined_css())

        # Combine and save
        combined_css = '\n\n'.join(css_parts)
        css_file = output_path / 'theme.css'

        with open(css_file, 'w', encoding='utf-8') as f:
            f.write(combined_css)

        return 'theme.css'

    def _generate_metadata(
        self,
        preview: PreviewSite,
        variation: DesignVariation,
        output_path: Path
    ):
        """Generate preview metadata JSON."""
        metadata = {
            'name': preview.name,
            'variation_id': variation.id,
            'theme': variation.theme.name,
            'style': variation.theme.style,
            'industry': variation.theme.industry,
            'pages': preview.pages,
            'assets': preview.assets,
            'preview_settings': variation.preview_settings,
            'description': variation.description
        }

        meta_file = output_path / 'preview.json'
        with open(meta_file, 'w') as f:
            json.dump(metadata, f, indent=2)

    def _generate_preview_index(
        self,
        preview: PreviewSite,
        variation: DesignVariation,
        output_path: Path
    ):
        """Generate an index page for the preview."""
        pages_html = ""
        for page in preview.pages:
            page_name = page.replace('.html', '').replace('-', ' ').title()
            pages_html += f'<li><a href="{page}">{page_name}</a></li>\n'

        html = f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{preview.name} - Preview</title>
  <style>
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
      line-height: 1.6;
      color: #1f2937;
      background: #f9fafb;
    }}
    .preview-header {{
      background: white;
      border-bottom: 1px solid #e5e7eb;
      padding: 1.5rem 2rem;
    }}
    .preview-header h1 {{
      margin: 0 0 0.5rem;
      font-size: 1.5rem;
    }}
    .preview-header p {{
      margin: 0;
      color: #6b7280;
    }}
    .preview-content {{
      max-width: 800px;
      margin: 2rem auto;
      padding: 0 1rem;
    }}
    .preview-section {{
      background: white;
      border: 1px solid #e5e7eb;
      border-radius: 8px;
      padding: 1.5rem;
      margin-bottom: 1.5rem;
    }}
    .preview-section h2 {{
      margin: 0 0 1rem;
      font-size: 1.125rem;
    }}
    .preview-section ul {{
      list-style: none;
      padding: 0;
      margin: 0;
    }}
    .preview-section li {{
      margin-bottom: 0.5rem;
    }}
    .preview-section a {{
      color: #3b82f6;
      text-decoration: none;
    }}
    .preview-section a:hover {{
      text-decoration: underline;
    }}
    .color-preview {{
      display: flex;
      gap: 0.5rem;
      margin-top: 0.5rem;
    }}
    .color-swatch {{
      width: 32px;
      height: 32px;
      border-radius: 4px;
      border: 1px solid #e5e7eb;
    }}
    .info-grid {{
      display: grid;
      grid-template-columns: 1fr 2fr;
      gap: 0.5rem;
    }}
    .info-grid dt {{
      font-weight: 500;
      color: #6b7280;
    }}
    .info-grid dd {{
      margin: 0;
    }}
  </style>
</head>
<body>
  <header class="preview-header">
    <h1>{preview.name}</h1>
    <p>{variation.description}</p>
  </header>

  <main class="preview-content">
    <section class="preview-section">
      <h2>Pages</h2>
      <ul>
        {pages_html}
      </ul>
    </section>

    <section class="preview-section">
      <h2>Theme Details</h2>
      <dl class="info-grid">
        <dt>Style</dt>
        <dd>{variation.theme.style}</dd>
        <dt>Industry</dt>
        <dd>{variation.theme.industry}</dd>
        <dt>Heading Font</dt>
        <dd>{variation.theme.fonts.heading if variation.theme.fonts else 'N/A'}</dd>
        <dt>Body Font</dt>
        <dd>{variation.theme.fonts.body if variation.theme.fonts else 'N/A'}</dd>
      </dl>
      <div class="color-preview">
        <div class="color-swatch" style="background: {variation.theme.colors.primary if variation.theme.colors else '#000'}" title="Primary"></div>
        <div class="color-swatch" style="background: {variation.theme.colors.secondary if variation.theme.colors else '#666'}" title="Secondary"></div>
        <div class="color-swatch" style="background: {variation.theme.colors.accent if variation.theme.colors else '#3b82f6'}" title="Accent"></div>
      </div>
    </section>
  </main>
</body>
</html>'''

        index_file = output_path / '_preview.html'
        with open(index_file, 'w', encoding='utf-8') as f:
            f.write(html)

    def generate_all_variations(
        self,
        variations: List[DesignVariation],
        content: PageContent,
        output_dir: str
    ) -> List[PreviewSite]:
        """
        Generate preview sites for all variations.

        Args:
            variations: List of design variations
            content: Content data
            output_dir: Base output directory

        Returns:
            List of generated PreviewSite objects
        """
        previews = []
        base_path = Path(output_dir)

        for variation in variations:
            var_path = base_path / variation.id
            preview = self.generate_preview(
                variation=variation,
                content=content,
                output_dir=str(var_path)
            )
            previews.append(preview)

        # Generate comparison index
        self._generate_comparison_index(variations, previews, base_path)

        return previews

    def _generate_comparison_index(
        self,
        variations: List[DesignVariation],
        previews: List[PreviewSite],
        output_path: Path
    ):
        """Generate an index page comparing all variations."""
        cards_html = ""
        for var, preview in zip(variations, previews):
            colors = var.theme.colors
            cards_html += f'''
    <div class="variation-card">
      <div class="variation-preview" style="background: {colors.surface if colors else '#f9fafb'};">
        <div class="preview-colors">
          <span style="background: {colors.primary if colors else '#000'}"></span>
          <span style="background: {colors.accent if colors else '#3b82f6'}"></span>
        </div>
      </div>
      <div class="variation-info">
        <h2>{var.name}</h2>
        <p>{var.description}</p>
        <div class="variation-meta">
          <span>Style: {var.theme.style}</span>
          <span>Font: {var.theme.fonts.heading if var.theme.fonts else 'N/A'}</span>
        </div>
        <a href="{var.id}/index.html" class="view-btn">View Preview</a>
      </div>
    </div>'''

        html = f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Design Options - Preview</title>
  <style>
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
      line-height: 1.6;
      color: #1f2937;
      background: #f3f4f6;
    }}
    .header {{
      background: white;
      border-bottom: 1px solid #e5e7eb;
      padding: 2rem;
      text-align: center;
    }}
    .header h1 {{
      margin: 0 0 0.5rem;
      font-size: 2rem;
    }}
    .header p {{
      margin: 0;
      color: #6b7280;
    }}
    .variations {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(350px, 1fr));
      gap: 2rem;
      max-width: 1200px;
      margin: 2rem auto;
      padding: 0 1rem;
    }}
    .variation-card {{
      background: white;
      border-radius: 12px;
      overflow: hidden;
      box-shadow: 0 1px 3px rgba(0,0,0,0.1);
    }}
    .variation-preview {{
      height: 200px;
      display: flex;
      align-items: center;
      justify-content: center;
    }}
    .preview-colors {{
      display: flex;
      gap: 8px;
    }}
    .preview-colors span {{
      width: 48px;
      height: 48px;
      border-radius: 50%;
      border: 3px solid white;
      box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }}
    .variation-info {{
      padding: 1.5rem;
    }}
    .variation-info h2 {{
      margin: 0 0 0.5rem;
      font-size: 1.25rem;
    }}
    .variation-info p {{
      margin: 0 0 1rem;
      color: #6b7280;
      font-size: 0.9rem;
    }}
    .variation-meta {{
      display: flex;
      gap: 1rem;
      margin-bottom: 1rem;
      font-size: 0.85rem;
      color: #9ca3af;
    }}
    .view-btn {{
      display: inline-block;
      padding: 0.75rem 1.5rem;
      background: #1f2937;
      color: white;
      text-decoration: none;
      border-radius: 6px;
      font-weight: 500;
      transition: background 0.2s;
    }}
    .view-btn:hover {{
      background: #111827;
    }}
  </style>
</head>
<body>
  <header class="header">
    <h1>Design Options</h1>
    <p>Select a design variation to preview</p>
  </header>

  <main class="variations">
    {cards_html}
  </main>
</body>
</html>'''

        index_file = output_path / 'index.html'
        with open(index_file, 'w', encoding='utf-8') as f:
            f.write(html)

        logger.info(f"Comparison index generated at {index_file}")


def generate_static_preview(
    variation: DesignVariation,
    crawl_data: Dict,
    output_dir: str
) -> PreviewSite:
    """
    Convenience function to generate a static preview.

    Args:
        variation: Design variation
        crawl_data: Data from site crawler
        output_dir: Output directory

    Returns:
        Generated PreviewSite
    """
    # Build content from crawl data
    content = PageContent(
        site_name=crawl_data.get('site_name', 'Store'),
        logo_url=crawl_data.get('logo', {}).get('url', ''),
        nav_items=crawl_data.get('navigation', []),
        products=crawl_data.get('products', []),
        categories=crawl_data.get('categories', []),
        testimonials=crawl_data.get('testimonials', [])
    )

    generator = StaticGenerator()
    return generator.generate_preview(variation, content, output_dir)

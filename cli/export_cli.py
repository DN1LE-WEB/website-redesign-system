"""
Export CLI Module
Website Redesign System

Command-line interface for theme export.
"""

import json
import logging
import shutil
from pathlib import Path
from typing import Dict, Any, Optional
from datetime import datetime

logger = logging.getLogger(__name__)


def export_theme(
    input_path: str,
    output_dir: str,
    format: str = 'shopify',
    theme_name: Optional[str] = None,
    minify: bool = True,
    optimize_images: bool = True
) -> Dict[str, Any]:
    """
    Export design variation to theme format.

    Args:
        input_path: Path to design variation
        output_dir: Output directory for export
        format: Export format (shopify, static, tokens, all)
        theme_name: Name for the theme
        minify: Minify CSS and JS
        optimize_images: Optimize images

    Returns:
        Result dictionary with export details
    """
    try:
        # Load variation data
        variation_data = _load_variation(input_path)

        if not variation_data:
            return {
                'success': False,
                'error': f'Could not load variation from {input_path}'
            }

        # Create output directory
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        # Determine theme name
        name = theme_name or variation_data.get('name', 'Generated Theme')

        exported_files = []
        total_size = 0

        # Export based on format
        if format in ['shopify', 'all']:
            shopify_result = _export_shopify(variation_data, output_path, name, minify)
            exported_files.extend(shopify_result['files'])
            total_size += shopify_result['size']

        if format in ['static', 'all']:
            static_result = _export_static(variation_data, output_path, name, minify)
            exported_files.extend(static_result['files'])
            total_size += static_result['size']

        if format in ['tokens', 'all']:
            tokens_result = _export_tokens(variation_data, output_path, name)
            exported_files.extend(tokens_result['files'])
            total_size += tokens_result['size']

        # Save export metadata
        metadata = {
            'exported_at': datetime.now().isoformat(),
            'source': input_path,
            'format': format,
            'theme_name': name,
            'files': exported_files,
            'total_size': _format_size(total_size),
            'settings': {
                'minify': minify,
                'optimize_images': optimize_images
            }
        }

        with open(output_path / 'export_meta.json', 'w') as f:
            json.dump(metadata, f, indent=2)

        return {
            'success': True,
            'output_path': str(output_path),
            'file_count': len(exported_files),
            'total_size': _format_size(total_size),
            'files': exported_files
        }

    except Exception as e:
        logger.error(f"Export failed: {e}")
        return {
            'success': False,
            'error': str(e)
        }


def _load_variation(input_path: str) -> Optional[Dict]:
    """Load variation data from path."""
    path = Path(input_path)

    # Check for variation.json
    if path.is_dir():
        data_file = path / 'variation.json'
    else:
        data_file = path

    if not data_file.exists():
        logger.error(f"Variation file not found: {data_file}")
        return None

    with open(data_file) as f:
        return json.load(f)


def _export_shopify(variation: Dict, output_path: Path, name: str, minify: bool) -> Dict:
    """Export as Shopify theme."""
    try:
        from src.output import ShopifyExporter
        from src.generator.theme_generator import Theme
        from src.generator.color_palette import ColorPalette
        from src.generator.font_pairing import FontPairing

        # Reconstruct theme object
        colors = ColorPalette(**variation.get('colors', {}))
        fonts = FontPairing(**variation.get('typography', {}))
        theme = Theme(
            name=name,
            style=variation.get('style', 'contemporary'),
            industry=variation.get('industry', 'general'),
            colors=colors,
            fonts=fonts
        )

        # Export
        exporter = ShopifyExporter()
        shopify_path = output_path / 'shopify'
        result = exporter.export_theme(theme, {}, str(shopify_path), name)

        files = _get_all_files(shopify_path)
        size = sum(f.stat().st_size for f in shopify_path.rglob('*') if f.is_file())

        return {'files': files, 'size': size}

    except ImportError:
        logger.warning("Shopify exporter not available. Creating mock export.")
        return _mock_shopify_export(variation, output_path, name)


def _mock_shopify_export(variation: Dict, output_path: Path, name: str) -> Dict:
    """Create mock Shopify theme structure."""
    shopify_path = output_path / 'shopify'

    # Create directory structure
    dirs = ['assets', 'config', 'layout', 'locales', 'sections', 'snippets', 'templates']
    for d in dirs:
        (shopify_path / d).mkdir(parents=True, exist_ok=True)

    colors = variation.get('colors', {})
    fonts = variation.get('typography', {})

    # Create settings_schema.json
    settings_schema = [
        {
            "name": "theme_info",
            "theme_name": name,
            "theme_version": "1.0.0"
        },
        {
            "name": "Colors",
            "settings": [
                {"type": "color", "id": "color_primary", "label": "Primary", "default": colors.get('primary', '#1a1a1a')},
                {"type": "color", "id": "color_secondary", "label": "Secondary", "default": colors.get('secondary', '#6b7280')},
                {"type": "color", "id": "color_accent", "label": "Accent", "default": colors.get('accent', '#3b82f6')}
            ]
        }
    ]

    with open(shopify_path / 'config' / 'settings_schema.json', 'w') as f:
        json.dump(settings_schema, f, indent=2)

    # Create basic theme.liquid
    theme_liquid = f'''<!DOCTYPE html>
<html lang="{{{{ request.locale.iso_code }}}}">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width,initial-scale=1">
    <title>{{{{ page_title }}}} - {{{{ shop.name }}}}</title>
    {{{{ content_for_header }}}}
    {{{{ 'theme.css' | asset_url | stylesheet_tag }}}}
</head>
<body>
    {{% sections 'header-group' %}}
    <main id="MainContent">{{{{ content_for_layout }}}}</main>
    {{% sections 'footer-group' %}}
</body>
</html>'''

    with open(shopify_path / 'layout' / 'theme.liquid', 'w') as f:
        f.write(theme_liquid)

    # Create basic CSS
    theme_css = f''':root {{
    --color-primary: {colors.get('primary', '#1a1a1a')};
    --color-secondary: {colors.get('secondary', '#6b7280')};
    --color-accent: {colors.get('accent', '#3b82f6')};
    --color-background: {colors.get('background', '#ffffff')};
    --color-text: {colors.get('text', '#1f2937')};
    --font-heading: {fonts.get('heading', 'Inter')}, sans-serif;
    --font-body: {fonts.get('body', 'Inter')}, sans-serif;
}}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
body {{ font-family: var(--font-body); color: var(--color-text); background: var(--color-background); }}
'''

    with open(shopify_path / 'assets' / 'theme.css', 'w') as f:
        f.write(theme_css)

    # Create index template
    index_template = {"sections": {"main": {"type": "main-index"}}, "order": ["main"]}
    with open(shopify_path / 'templates' / 'index.json', 'w') as f:
        json.dump(index_template, f, indent=2)

    files = _get_all_files(shopify_path)
    size = sum(f.stat().st_size for f in shopify_path.rglob('*') if f.is_file())

    return {'files': files, 'size': size}


def _export_static(variation: Dict, output_path: Path, name: str, minify: bool) -> Dict:
    """Export as static HTML preview."""
    static_path = output_path / 'static'
    static_path.mkdir(parents=True, exist_ok=True)

    colors = variation.get('colors', {})
    fonts = variation.get('typography', {})

    # Create index.html
    index_html = f'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{name} - Preview</title>
    <link rel="stylesheet" href="theme.css">
</head>
<body>
    <header class="header">
        <div class="header__container">
            <a href="/" class="header__logo">{name}</a>
            <nav class="header__nav">
                <a href="/">Home</a>
                <a href="collection.html">Shop</a>
                <a href="about.html">About</a>
                <a href="contact.html">Contact</a>
            </nav>
        </div>
    </header>
    <main>
        <section class="hero">
            <h1>Welcome to {name}</h1>
            <p>Quality products for every need</p>
            <a href="collection.html" class="btn">Shop Now</a>
        </section>
        <section class="featured">
            <h2>Featured Products</h2>
            <div class="product-grid">
                <div class="product-card">
                    <div class="product-card__image"></div>
                    <h3>Product 1</h3>
                    <p>$49.99</p>
                </div>
                <div class="product-card">
                    <div class="product-card__image"></div>
                    <h3>Product 2</h3>
                    <p>$79.99</p>
                </div>
                <div class="product-card">
                    <div class="product-card__image"></div>
                    <h3>Product 3</h3>
                    <p>$99.99</p>
                </div>
            </div>
        </section>
    </main>
    <footer class="footer">
        <p>&copy; 2024 {name}. All rights reserved.</p>
    </footer>
</body>
</html>'''

    with open(static_path / 'index.html', 'w') as f:
        f.write(index_html)

    # Create theme.css
    theme_css = f''':root {{
    --color-primary: {colors.get('primary', '#1a1a1a')};
    --color-secondary: {colors.get('secondary', '#6b7280')};
    --color-accent: {colors.get('accent', '#3b82f6')};
    --color-background: {colors.get('background', '#ffffff')};
    --color-text: {colors.get('text', '#1f2937')};
    --font-heading: {fonts.get('heading', 'Inter')}, sans-serif;
    --font-body: {fonts.get('body', 'Inter')}, sans-serif;
}}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
body {{ font-family: var(--font-body); line-height: 1.6; color: var(--color-text); background: var(--color-background); }}
.header {{ background: var(--color-primary); color: white; padding: 1rem 2rem; }}
.header__container {{ max-width: 1200px; margin: 0 auto; display: flex; justify-content: space-between; align-items: center; }}
.header__logo {{ font-family: var(--font-heading); font-size: 1.5rem; font-weight: 700; color: white; text-decoration: none; }}
.header__nav {{ display: flex; gap: 2rem; }}
.header__nav a {{ color: rgba(255,255,255,0.9); text-decoration: none; }}
.hero {{ padding: 6rem 2rem; text-align: center; background: linear-gradient(135deg, var(--color-secondary)22, var(--color-accent)22); }}
.hero h1 {{ font-family: var(--font-heading); font-size: 3rem; margin-bottom: 1rem; color: var(--color-primary); }}
.hero p {{ font-size: 1.25rem; margin-bottom: 2rem; color: var(--color-secondary); }}
.btn {{ display: inline-block; padding: 1rem 2rem; background: var(--color-accent); color: white; text-decoration: none; border-radius: 0.5rem; font-weight: 600; }}
.featured {{ padding: 4rem 2rem; max-width: 1200px; margin: 0 auto; }}
.featured h2 {{ font-family: var(--font-heading); font-size: 2rem; text-align: center; margin-bottom: 2rem; }}
.product-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 2rem; }}
.product-card {{ background: white; border-radius: 0.5rem; overflow: hidden; box-shadow: 0 2px 8px rgba(0,0,0,0.1); }}
.product-card__image {{ height: 200px; background: var(--color-secondary)22; }}
.product-card h3, .product-card p {{ padding: 0 1rem; }}
.product-card h3 {{ padding-top: 1rem; font-family: var(--font-heading); }}
.product-card p {{ padding-bottom: 1rem; color: var(--color-accent); font-weight: 600; }}
.footer {{ background: var(--color-primary); color: white; padding: 2rem; text-align: center; margin-top: 4rem; }}
'''

    with open(static_path / 'theme.css', 'w') as f:
        f.write(theme_css)

    files = _get_all_files(static_path)
    size = sum(f.stat().st_size for f in static_path.rglob('*') if f.is_file())

    return {'files': files, 'size': size}


def _export_tokens(variation: Dict, output_path: Path, name: str) -> Dict:
    """Export design tokens."""
    tokens_path = output_path / 'tokens'
    tokens_path.mkdir(parents=True, exist_ok=True)

    colors = variation.get('colors', {})
    fonts = variation.get('typography', {})

    # JSON tokens
    tokens_json = {
        "$schema": "https://design-tokens.github.io/community-group/format/",
        "color": {
            "primary": {"$value": colors.get('primary', '#1a1a1a'), "$type": "color"},
            "secondary": {"$value": colors.get('secondary', '#6b7280'), "$type": "color"},
            "accent": {"$value": colors.get('accent', '#3b82f6'), "$type": "color"},
            "background": {"$value": colors.get('background', '#ffffff'), "$type": "color"},
            "text": {"$value": colors.get('text', '#1f2937'), "$type": "color"}
        },
        "typography": {
            "font-heading": {"$value": fonts.get('heading', 'Inter'), "$type": "fontFamily"},
            "font-body": {"$value": fonts.get('body', 'Inter'), "$type": "fontFamily"}
        }
    }

    with open(tokens_path / 'tokens.json', 'w') as f:
        json.dump(tokens_json, f, indent=2)

    # CSS tokens
    css_tokens = f''':root {{
    --color-primary: {colors.get('primary', '#1a1a1a')};
    --color-secondary: {colors.get('secondary', '#6b7280')};
    --color-accent: {colors.get('accent', '#3b82f6')};
    --color-background: {colors.get('background', '#ffffff')};
    --color-text: {colors.get('text', '#1f2937')};
    --font-heading: {fonts.get('heading', 'Inter')};
    --font-body: {fonts.get('body', 'Inter')};
}}'''

    with open(tokens_path / 'tokens.css', 'w') as f:
        f.write(css_tokens)

    # SCSS tokens
    scss_tokens = f'''$color-primary: {colors.get('primary', '#1a1a1a')};
$color-secondary: {colors.get('secondary', '#6b7280')};
$color-accent: {colors.get('accent', '#3b82f6')};
$color-background: {colors.get('background', '#ffffff')};
$color-text: {colors.get('text', '#1f2937')};
$font-heading: {fonts.get('heading', 'Inter')};
$font-body: {fonts.get('body', 'Inter')};'''

    with open(tokens_path / '_tokens.scss', 'w') as f:
        f.write(scss_tokens)

    files = _get_all_files(tokens_path)
    size = sum(f.stat().st_size for f in tokens_path.rglob('*') if f.is_file())

    return {'files': files, 'size': size}


def _get_all_files(path: Path) -> list:
    """Get all files in a directory recursively."""
    return [str(f.relative_to(path.parent)) for f in path.rglob('*') if f.is_file()]


def _format_size(size_bytes: int) -> str:
    """Format size in bytes to human readable."""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.1f} TB"

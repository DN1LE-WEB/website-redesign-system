"""
Export Packager Module
Website Redesign System

Creates complete export packages with:
- All design variations
- Export files (Shopify, static, tokens)
- Documentation and README
- Quality reports
"""

import json
import logging
import shutil
import zipfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Any
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class ExportPackage:
    """A complete export package."""
    name: str
    version: str = "1.0.0"
    output_path: str = ""
    variations: List[str] = field(default_factory=list)
    exports: Dict[str, List[str]] = field(default_factory=dict)
    documentation: List[str] = field(default_factory=list)
    total_size: int = 0


class ExportPackager:
    """
    Creates comprehensive export packages.

    Bundles all generated assets, exports, and documentation
    into a deliverable package for clients.
    """

    def __init__(self):
        self.package_structure = [
            'designs',
            'exports/shopify',
            'exports/static',
            'exports/tokens',
            'assets/images',
            'assets/fonts',
            'documentation'
        ]

    def create_package(
        self,
        project_path: str,
        output_path: str,
        include_designs: bool = True,
        include_shopify: bool = True,
        include_static: bool = True,
        include_tokens: bool = True,
        include_docs: bool = True,
        create_zip: bool = True
    ) -> ExportPackage:
        """
        Create a complete export package.

        Args:
            project_path: Path to project output directory
            output_path: Path for the package
            include_designs: Include design variation files
            include_shopify: Include Shopify theme exports
            include_static: Include static HTML previews
            include_tokens: Include design token files
            include_docs: Include documentation
            create_zip: Create a zip archive

        Returns:
            ExportPackage with package details
        """
        project = Path(project_path)
        output = Path(output_path)

        # Create package structure
        self._create_structure(output)

        package = ExportPackage(
            name=project.name,
            output_path=str(output)
        )

        # Copy designs
        if include_designs:
            designs_path = project / 'designs'
            if designs_path.exists():
                package.variations = self._copy_designs(designs_path, output / 'designs')

        # Copy exports
        exports_path = project / 'exports'
        if exports_path.exists():
            if include_shopify:
                shopify_exports = self._copy_exports(exports_path, output / 'exports' / 'shopify', 'shopify')
                package.exports['shopify'] = shopify_exports

            if include_static:
                static_exports = self._copy_exports(exports_path, output / 'exports' / 'static', 'static')
                package.exports['static'] = static_exports

            if include_tokens:
                token_exports = self._copy_exports(exports_path, output / 'exports' / 'tokens', 'tokens')
                package.exports['tokens'] = token_exports

        # Copy assets
        assets_path = project / 'crawled-data' / 'assets'
        if assets_path.exists():
            self._copy_assets(assets_path, output / 'assets')

        # Generate documentation
        if include_docs:
            package.documentation = self._generate_documentation(project, output / 'documentation', package)

        # Generate package manifest
        self._generate_manifest(output, package)

        # Calculate total size
        package.total_size = self._calculate_size(output)

        # Create zip archive
        if create_zip:
            zip_path = self._create_zip(output, package.name)
            logger.info(f"Created zip archive: {zip_path}")

        logger.info(f"Package created at {output}")
        return package

    def _create_structure(self, output: Path):
        """Create package directory structure."""
        for folder in self.package_structure:
            (output / folder).mkdir(parents=True, exist_ok=True)

    def _copy_designs(self, source: Path, dest: Path) -> List[str]:
        """Copy design variations."""
        variations = []

        for var_dir in source.iterdir():
            if var_dir.is_dir():
                target = dest / var_dir.name
                shutil.copytree(var_dir, target, dirs_exist_ok=True)
                variations.append(var_dir.name)
                logger.info(f"Copied design: {var_dir.name}")

        return variations

    def _copy_exports(self, source: Path, dest: Path, export_type: str) -> List[str]:
        """Copy exports of a specific type."""
        exports = []

        for export_dir in source.iterdir():
            if export_dir.is_dir():
                type_dir = export_dir / export_type
                if type_dir.exists():
                    target = dest / export_dir.name
                    shutil.copytree(type_dir, target, dirs_exist_ok=True)
                    exports.append(export_dir.name)
                    logger.info(f"Copied {export_type} export: {export_dir.name}")

        return exports

    def _copy_assets(self, source: Path, dest: Path):
        """Copy asset files."""
        # Copy images
        images_dest = dest / 'images'
        for ext in ['*.jpg', '*.jpeg', '*.png', '*.gif', '*.webp', '*.svg']:
            for img in source.rglob(ext):
                target = images_dest / img.name
                shutil.copy2(img, target)

        # Copy fonts
        fonts_dest = dest / 'fonts'
        for ext in ['*.woff', '*.woff2', '*.ttf', '*.otf', '*.eot']:
            for font in source.rglob(ext):
                target = fonts_dest / font.name
                shutil.copy2(font, target)

    def _generate_documentation(self, project: Path, dest: Path, package: ExportPackage) -> List[str]:
        """Generate package documentation."""
        docs = []

        # README
        readme_content = self._generate_readme(project, package)
        readme_path = dest / 'README.md'
        with open(readme_path, 'w') as f:
            f.write(readme_content)
        docs.append('README.md')

        # Installation guide
        install_guide = self._generate_install_guide(package)
        install_path = dest / 'INSTALLATION.md'
        with open(install_path, 'w') as f:
            f.write(install_guide)
        docs.append('INSTALLATION.md')

        # Customization guide
        custom_guide = self._generate_customization_guide(package)
        custom_path = dest / 'CUSTOMIZATION.md'
        with open(custom_path, 'w') as f:
            f.write(custom_guide)
        docs.append('CUSTOMIZATION.md')

        return docs

    def _generate_readme(self, project: Path, package: ExportPackage) -> str:
        """Generate README documentation."""
        return f'''# {package.name} - Website Redesign Package

## Overview

This package contains the redesigned e-commerce theme generated by the Website Redesign System.

**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M')}
**Version:** {package.version}

## Package Contents

### Designs ({len(package.variations)} variations)
{chr(10).join(f'- {v}' for v in package.variations) if package.variations else '- No design variations included'}

### Exports

#### Shopify Themes
{chr(10).join(f'- {e}' for e in package.exports.get('shopify', [])) or '- No Shopify exports'}

#### Static HTML Previews
{chr(10).join(f'- {e}' for e in package.exports.get('static', [])) or '- No static exports'}

#### Design Tokens
{chr(10).join(f'- {e}' for e in package.exports.get('tokens', [])) or '- No token exports'}

## Quick Start

### Shopify Theme

1. Navigate to your Shopify admin
2. Go to Online Store > Themes
3. Click "Upload theme"
4. Select the .zip file from `exports/shopify/`
5. Preview and publish

### Static Preview

1. Open `exports/static/*/index.html` in a browser
2. Navigate through the preview pages
3. Review design and functionality

### Design Tokens

Import tokens into your project:

```css
/* CSS */
@import 'tokens/tokens.css';
```

```scss
/* SCSS */
@import 'tokens/tokens';
```

```javascript
// JavaScript
import tokens from './tokens/tokens.js';
```

## Documentation

- [INSTALLATION.md](INSTALLATION.md) - Detailed installation guide
- [CUSTOMIZATION.md](CUSTOMIZATION.md) - Theme customization guide

## Support

For support or questions about this package, please contact the development team.

---

Generated by Website Redesign System v0.1.0
'''

    def _generate_install_guide(self, package: ExportPackage) -> str:
        """Generate installation guide."""
        return f'''# Installation Guide

## Shopify Theme Installation

### Prerequisites

- Shopify store with an active plan
- Admin access to your Shopify store
- Backup of your current theme (recommended)

### Installation Steps

1. **Download the Theme**
   - Locate the Shopify theme zip file in `exports/shopify/`

2. **Upload to Shopify**
   - Log in to your Shopify admin
   - Navigate to Online Store > Themes
   - Click "Add theme" > "Upload zip file"
   - Select the theme zip file

3. **Preview the Theme**
   - Click "Actions" > "Preview" on the uploaded theme
   - Review all pages and functionality

4. **Configure Theme Settings**
   - Click "Customize" on the theme
   - Update logo, colors, and fonts if needed
   - Configure sections and blocks

5. **Publish the Theme**
   - When satisfied, click "Actions" > "Publish"
   - Confirm the publication

### Post-Installation

- Update navigation menus
- Configure payment and shipping settings
- Test the checkout flow
- Set up analytics and tracking

## Static HTML Deployment

### Local Preview

1. Open `exports/static/*/index.html` in a web browser
2. Use a local server for full functionality:
   ```bash
   cd exports/static/
   python -m http.server 8000
   ```
3. Open http://localhost:8000 in your browser

### Web Hosting

1. Upload all files from `exports/static/` to your web server
2. Configure your domain to point to the uploaded files
3. Set up SSL/HTTPS if not already configured

## Troubleshooting

### Common Issues

**Theme won't upload:**
- Check file size (Shopify has a 50MB limit)
- Ensure zip file is not corrupted
- Try re-downloading the file

**Styles not loading:**
- Clear browser cache
- Check for JavaScript errors in console
- Verify all assets are uploaded

**Images not displaying:**
- Confirm image paths are correct
- Check image file formats
- Verify images are uploaded to Shopify

For additional help, consult the Shopify documentation or contact support.
'''

    def _generate_customization_guide(self, package: ExportPackage) -> str:
        """Generate customization guide."""
        return f'''# Customization Guide

## Theme Customization

### Colors

Colors can be customized through the Shopify theme editor:

1. Go to Online Store > Themes > Customize
2. Click "Theme settings" in the sidebar
3. Select "Colors" section
4. Adjust primary, secondary, and accent colors

Or edit directly in `assets/theme.css`:

```css
:root {{
  --color-primary: #your-color;
  --color-secondary: #your-color;
  --color-accent: #your-color;
}}
```

### Typography

Fonts can be changed through theme settings:

1. Go to Theme settings > Typography
2. Select heading and body fonts
3. Adjust font sizes as needed

### Layout

Section layouts can be customized:

1. Go to the theme customizer
2. Add, remove, or reorder sections
3. Configure section-specific settings

### Custom CSS

Add custom CSS in the theme customizer:

1. Go to Theme settings > Custom CSS
2. Add your CSS rules
3. Save and preview changes

## Advanced Customization

### Liquid Templates

Templates are located in the `templates/` directory:

- `index.json` - Homepage
- `collection.json` - Collection pages
- `product.json` - Product pages
- `cart.json` - Cart page

### Sections

Sections are modular components in `sections/`:

- `header.liquid` - Site header
- `footer.liquid` - Site footer
- `hero-banner.liquid` - Hero section
- `featured-collection.liquid` - Product grid

### Snippets

Reusable code in `snippets/`:

- `product-card.liquid` - Product display
- `pagination.liquid` - Page navigation
- `icon-*.liquid` - SVG icons

## Best Practices

1. **Always backup before changes**
2. **Test in preview before publishing**
3. **Keep customizations organized**
4. **Document your changes**
5. **Use CSS variables for consistency**

## Resources

- [Shopify Theme Development](https://shopify.dev/themes)
- [Liquid Documentation](https://shopify.github.io/liquid/)
- [Shopify CLI](https://shopify.dev/themes/tools/cli)
'''

    def _generate_manifest(self, output: Path, package: ExportPackage):
        """Generate package manifest."""
        manifest = {
            'name': package.name,
            'version': package.version,
            'generated_at': datetime.now().isoformat(),
            'generator': 'Website Redesign System v0.1.0',
            'contents': {
                'variations': package.variations,
                'exports': package.exports,
                'documentation': package.documentation
            }
        }

        with open(output / 'manifest.json', 'w') as f:
            json.dump(manifest, f, indent=2)

    def _calculate_size(self, path: Path) -> int:
        """Calculate total size of directory."""
        total = 0
        for f in path.rglob('*'):
            if f.is_file():
                total += f.stat().st_size
        return total

    def _create_zip(self, source: Path, name: str) -> str:
        """Create zip archive of package."""
        zip_path = source.parent / f'{name}.zip'

        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
            for file in source.rglob('*'):
                if file.is_file():
                    arcname = file.relative_to(source)
                    zf.write(file, arcname)

        return str(zip_path)


def create_export_package(
    project_path: str,
    output_path: str,
    formats: List[str] = None,
    create_zip: bool = True
) -> ExportPackage:
    """
    Convenience function to create an export package.

    Args:
        project_path: Path to project output
        output_path: Path for package
        formats: Export formats to include
        create_zip: Create zip archive

    Returns:
        ExportPackage details
    """
    formats = formats or ['shopify', 'static', 'tokens']

    packager = ExportPackager()
    return packager.create_package(
        project_path=project_path,
        output_path=output_path,
        include_shopify='shopify' in formats,
        include_static='static' in formats,
        include_tokens='tokens' in formats,
        create_zip=create_zip
    )

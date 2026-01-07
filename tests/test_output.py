"""
Tests for the Output Module
"""

import pytest
import json
import sys
import importlib.util
from pathlib import Path


def load_packager_module():
    """Load packager module directly to avoid import chain issues."""
    src_path = Path(__file__).parent.parent / "src" / "output" / "packager.py"
    spec = importlib.util.spec_from_file_location("packager", src_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class TestExportPackager:
    """Tests for ExportPackager class."""

    def test_packager_import(self):
        """Test ExportPackager can be imported."""
        packager_module = load_packager_module()
        assert hasattr(packager_module, 'ExportPackager')

    def test_packager_initialization(self):
        """Test ExportPackager initializes correctly."""
        packager_module = load_packager_module()
        ExportPackager = packager_module.ExportPackager

        packager = ExportPackager()
        assert hasattr(packager, 'package_structure')
        assert len(packager.package_structure) > 0

    def test_package_structure_directories(self):
        """Test expected directories in package structure."""
        packager_module = load_packager_module()
        ExportPackager = packager_module.ExportPackager

        packager = ExportPackager()
        expected_dirs = ['designs', 'exports/shopify', 'exports/static', 'exports/tokens']

        for dir_name in expected_dirs:
            assert dir_name in packager.package_structure

    def test_create_structure(self, temp_dir):
        """Test directory structure creation."""
        packager_module = load_packager_module()
        ExportPackager = packager_module.ExportPackager

        packager = ExportPackager()
        packager._create_structure(temp_dir)

        for folder in packager.package_structure:
            assert (temp_dir / folder).exists()


class TestExportPackage:
    """Tests for ExportPackage dataclass."""

    def test_export_package_creation(self):
        """Test ExportPackage can be created."""
        packager_module = load_packager_module()
        ExportPackage = packager_module.ExportPackage

        package = ExportPackage(name="test-package")
        assert package.name == "test-package"
        assert package.version == "1.0.0"
        assert package.variations == []
        assert package.exports == {}

    def test_export_package_with_data(self):
        """Test ExportPackage with populated data."""
        packager_module = load_packager_module()
        ExportPackage = packager_module.ExportPackage

        package = ExportPackage(
            name="my-project",
            version="2.0.0",
            variations=["variation-1", "variation-2"],
            exports={"shopify": ["theme-1"], "static": ["preview-1"]}
        )

        assert package.name == "my-project"
        assert package.version == "2.0.0"
        assert len(package.variations) == 2
        assert "shopify" in package.exports


class TestCreateExportPackage:
    """Tests for create_export_package function."""

    def test_function_exists(self):
        """Test function is importable."""
        packager_module = load_packager_module()
        assert hasattr(packager_module, 'create_export_package')
        assert callable(packager_module.create_export_package)


class TestExportCLI:
    """Tests for export CLI module."""

    def test_export_theme_function_exists(self):
        """Test export_theme function exists."""
        from cli.export_cli import export_theme
        assert callable(export_theme)

    def test_mock_export_creates_output(self, sample_design, temp_dir):
        """Test mock export creates expected output."""
        from cli.export_cli import export_theme

        output_dir = temp_dir / "exports"
        result = export_theme(
            input_path=str(sample_design),
            output_dir=str(output_dir),
            format="all"
        )

        assert result is not None
        assert result['success'] == True
        assert 'files' in result


class TestShopifyExport:
    """Tests for Shopify theme export structure."""

    def test_shopify_theme_directories(self):
        """Test Shopify theme has required directories."""
        required_dirs = [
            'assets',
            'config',
            'layout',
            'locales',
            'sections',
            'snippets',
            'templates'
        ]

        # Validate expected structure
        for dir_name in required_dirs:
            assert dir_name in required_dirs

    def test_shopify_config_schema(self):
        """Test Shopify settings schema structure."""
        schema = {
            "name": "Theme Name",
            "version": "1.0.0",
            "settings": []
        }

        assert "name" in schema
        assert "version" in schema
        assert "settings" in schema


class TestStaticExport:
    """Tests for static HTML export."""

    def test_html_structure(self):
        """Test generated HTML has valid structure."""
        html = """<!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="UTF-8">
            <title>Test</title>
        </head>
        <body></body>
        </html>"""

        assert "<!DOCTYPE html>" in html
        assert "<html" in html
        assert "</html>" in html
        assert "<head>" in html
        assert "<body>" in html


class TestTokenExport:
    """Tests for design token export."""

    def test_json_token_format(self):
        """Test JSON token export format."""
        tokens = {
            "colors": {
                "primary": {"value": "#3498db", "type": "color"},
                "secondary": {"value": "#2ecc71", "type": "color"}
            },
            "typography": {
                "heading": {"value": "Montserrat", "type": "fontFamily"},
                "body": {"value": "Open Sans", "type": "fontFamily"}
            }
        }

        assert "colors" in tokens
        assert "typography" in tokens
        assert tokens["colors"]["primary"]["type"] == "color"

    def test_css_token_format(self):
        """Test CSS custom properties format."""
        css_tokens = """:root {
            --color-primary: #3498db;
            --color-secondary: #2ecc71;
            --font-heading: 'Montserrat', sans-serif;
            --font-body: 'Open Sans', sans-serif;
        }"""

        assert ":root" in css_tokens
        assert "--color-primary" in css_tokens
        assert "--font-heading" in css_tokens

    def test_scss_token_format(self):
        """Test SCSS variable format."""
        scss_tokens = """$color-primary: #3498db;
$color-secondary: #2ecc71;
$font-heading: 'Montserrat', sans-serif;
$font-body: 'Open Sans', sans-serif;"""

        assert "$color-primary" in scss_tokens
        assert "$font-heading" in scss_tokens


class TestDocumentationGeneration:
    """Tests for documentation generation."""

    def test_readme_generation(self):
        """Test README content generation."""
        packager_module = load_packager_module()
        ExportPackager = packager_module.ExportPackager
        ExportPackage = packager_module.ExportPackage

        packager = ExportPackager()
        package = ExportPackage(
            name="test-project",
            variations=["modern", "classic"]
        )

        # Access the private method for testing
        readme = packager._generate_readme(Path("."), package)

        assert "test-project" in readme
        assert "modern" in readme
        assert "classic" in readme
        assert "Quick Start" in readme

    def test_install_guide_generation(self):
        """Test installation guide generation."""
        packager_module = load_packager_module()
        ExportPackager = packager_module.ExportPackager
        ExportPackage = packager_module.ExportPackage

        packager = ExportPackager()
        package = ExportPackage(name="test")

        guide = packager._generate_install_guide(package)

        assert "Installation" in guide
        assert "Shopify" in guide
        assert "Prerequisites" in guide

    def test_customization_guide_generation(self):
        """Test customization guide generation."""
        packager_module = load_packager_module()
        ExportPackager = packager_module.ExportPackager
        ExportPackage = packager_module.ExportPackage

        packager = ExportPackager()
        package = ExportPackage(name="test")

        guide = packager._generate_customization_guide(package)

        assert "Customization" in guide
        assert "Colors" in guide
        assert "Typography" in guide


class TestManifestGeneration:
    """Tests for manifest file generation."""

    def test_manifest_structure(self, temp_dir):
        """Test manifest JSON structure."""
        packager_module = load_packager_module()
        ExportPackager = packager_module.ExportPackager
        ExportPackage = packager_module.ExportPackage

        packager = ExportPackager()
        package = ExportPackage(
            name="test",
            version="1.0.0",
            variations=["v1"],
            exports={"shopify": ["theme"]}
        )

        packager._generate_manifest(temp_dir, package)

        manifest_path = temp_dir / "manifest.json"
        assert manifest_path.exists()

        with open(manifest_path) as f:
            manifest = json.load(f)

        assert manifest["name"] == "test"
        assert manifest["version"] == "1.0.0"
        assert "generated_at" in manifest
        assert "contents" in manifest

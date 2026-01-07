"""
Tests for the Generator Module
"""

import pytest
import json
from pathlib import Path


class TestDesignConfig:
    """Tests for design configuration structure."""

    def test_design_config_structure(self, sample_design):
        """Test design config has required fields."""
        config_path = sample_design / "config.json"

        with open(config_path) as f:
            config = json.load(f)

        assert 'name' in config
        assert 'style' in config
        assert 'colors' in config
        assert 'typography' in config

    def test_design_colors_structure(self, sample_design):
        """Test design colors have required properties."""
        config_path = sample_design / "config.json"

        with open(config_path) as f:
            config = json.load(f)

        colors = config['colors']
        required_colors = ['primary', 'secondary', 'background', 'text']

        for color in required_colors:
            assert color in colors
            assert colors[color].startswith('#')

    def test_typography_structure(self, sample_design):
        """Test typography configuration."""
        config_path = sample_design / "config.json"

        with open(config_path) as f:
            config = json.load(f)

        typography = config['typography']
        assert 'heading' in typography
        assert 'body' in typography


class TestGeneratorCLI:
    """Tests for generator CLI module."""

    def test_generate_designs_function_exists(self):
        """Test that generate_designs function is importable."""
        from cli.generator_cli import generate_designs
        assert callable(generate_designs)

    def test_mock_generate_creates_variations(self, sample_crawled_data, temp_dir):
        """Test that mock generate creates design variations."""
        from cli.generator_cli import generate_designs

        output_dir = temp_dir / "designs"
        result = generate_designs(
            input_path=str(sample_crawled_data),
            output_dir=str(output_dir),
            variations=3
        )

        assert result is not None
        assert 'variations' in result
        assert len(result['variations']) == 3

    def test_variation_styles(self, sample_crawled_data, temp_dir):
        """Test different variation styles are generated."""
        from cli.generator_cli import generate_designs

        output_dir = temp_dir / "designs"
        result = generate_designs(
            input_path=str(sample_crawled_data),
            output_dir=str(output_dir),
            variations=5
        )

        styles = [v['style'] for v in result['variations']]
        # Should have different styles
        assert len(set(styles)) > 1


class TestColorGeneration:
    """Tests for color generation utilities."""

    def test_hex_to_rgb(self):
        """Test hex to RGB conversion."""
        def hex_to_rgb(hex_color):
            hex_color = hex_color.lstrip('#')
            return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))

        assert hex_to_rgb('#ffffff') == (255, 255, 255)
        assert hex_to_rgb('#000000') == (0, 0, 0)
        assert hex_to_rgb('#3498db') == (52, 152, 219)

    def test_rgb_to_hex(self):
        """Test RGB to hex conversion."""
        def rgb_to_hex(r, g, b):
            return '#{:02x}{:02x}{:02x}'.format(r, g, b)

        assert rgb_to_hex(255, 255, 255) == '#ffffff'
        assert rgb_to_hex(0, 0, 0) == '#000000'
        assert rgb_to_hex(52, 152, 219) == '#3498db'

    def test_color_contrast(self):
        """Test color contrast calculation."""
        def luminance(r, g, b):
            """Calculate relative luminance."""
            def adjust(c):
                c = c / 255
                return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
            return 0.2126 * adjust(r) + 0.7152 * adjust(g) + 0.0722 * adjust(b)

        def contrast_ratio(color1, color2):
            l1 = luminance(*color1)
            l2 = luminance(*color2)
            lighter = max(l1, l2)
            darker = min(l1, l2)
            return (lighter + 0.05) / (darker + 0.05)

        # White on black should have high contrast
        white = (255, 255, 255)
        black = (0, 0, 0)
        ratio = contrast_ratio(white, black)
        assert ratio >= 21  # Maximum contrast ratio


class TestLayoutGeneration:
    """Tests for layout generation."""

    def test_grid_calculation(self):
        """Test grid column calculation."""
        def calculate_columns(container_width, column_count, gutter):
            total_gutters = (column_count - 1) * gutter
            column_width = (container_width - total_gutters) / column_count
            return column_width

        # 12-column grid with 1200px container and 24px gutter
        col_width = calculate_columns(1200, 12, 24)
        assert col_width == 78  # (1200 - 11*24) / 12 = 78

    def test_responsive_breakpoints(self):
        """Test responsive breakpoint definitions."""
        breakpoints = {
            'xs': 0,
            'sm': 576,
            'md': 768,
            'lg': 992,
            'xl': 1200,
            'xxl': 1400
        }

        # Breakpoints should be in ascending order
        values = list(breakpoints.values())
        assert values == sorted(values)

        # Common mobile breakpoint
        assert breakpoints['md'] == 768


class TestTemplateGeneration:
    """Tests for template generation."""

    def test_template_exists(self, sample_design):
        """Test that templates are generated."""
        templates_dir = sample_design / "templates"
        assert templates_dir.exists()
        assert (templates_dir / "index.html").exists()

    def test_template_contains_placeholders(self, sample_design):
        """Test templates have dynamic placeholders."""
        template_path = sample_design / "templates" / "index.html"

        with open(template_path) as f:
            content = f.read()

        # Should have Jinja/Liquid style placeholders
        assert '{{' in content or '{%' in content

    def test_css_file_exists(self, sample_design):
        """Test that CSS assets are generated."""
        assets_dir = sample_design / "assets"
        assert assets_dir.exists()
        assert (assets_dir / "theme.css").exists()

    def test_css_has_variables(self, sample_design):
        """Test CSS contains CSS variables."""
        css_path = sample_design / "assets" / "theme.css"

        with open(css_path) as f:
            content = f.read()

        assert '--color-primary' in content or ':root' in content

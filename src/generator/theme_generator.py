"""
Theme Generator Module
Website Redesign System

Main orchestrator for generating cohesive design themes:
- Combines industry detection, brand analysis, and preferences
- Generates complete design systems
- Produces multiple variations
- Exports to various formats
"""

import json
import logging
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import List, Optional, Dict, Any

from .theme_selector import ThemeSelector, ThemeRecommendation, StylePreferences
from .color_palette import ColorPaletteGenerator, ColorPalette
from .font_pairing import FontPairingEngine, FontPairing

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class Theme:
    """A complete design theme."""
    name: str
    version: str = "1.0"
    industry: str = ""
    style: str = "contemporary"

    # Colors
    colors: ColorPalette = field(default_factory=ColorPalette)
    dark_mode_colors: Optional[ColorPalette] = None

    # Typography
    fonts: FontPairing = field(default_factory=FontPairing)
    typography_scale: dict = field(default_factory=dict)

    # Layout
    layout: dict = field(default_factory=dict)

    # Components
    components: dict = field(default_factory=dict)

    # Metadata
    metadata: dict = field(default_factory=dict)


@dataclass
class ThemeGeneratorConfig:
    """Configuration for theme generation."""
    themes_config_path: Optional[str] = None
    generate_dark_mode: bool = True
    generate_variations: int = 3
    output_format: str = "css"  # css, json, scss


class ThemeGenerator:
    """
    Main theme generator that orchestrates all design generation.

    This is the primary interface for generating complete design themes
    from crawl data and user preferences.
    """

    def __init__(self, config: Optional[ThemeGeneratorConfig] = None):
        self.config = config or ThemeGeneratorConfig()
        self.theme_selector = ThemeSelector(self.config.themes_config_path)
        self.color_generator = ColorPaletteGenerator()
        self.font_engine = FontPairingEngine()

    def generate_theme(
        self,
        industry: str,
        brand_data: dict,
        preferences: Optional[StylePreferences] = None
    ) -> Theme:
        """
        Generate a complete design theme.

        Args:
            industry: Detected or selected industry
            brand_data: Extracted brand data (colors, fonts, etc.)
            preferences: User style preferences

        Returns:
            Complete Theme object
        """
        preferences = preferences or StylePreferences()

        logger.info(f"Generating theme for {industry} with {preferences.style} style")

        # Get theme recommendation
        recommendation = self.theme_selector.select_theme(
            industry=industry,
            brand_data=brand_data,
            preferences=preferences
        )

        # Create base theme
        theme = Theme(
            name=recommendation.name,
            industry=industry,
            style=preferences.style
        )

        # Generate colors
        brand_colors = brand_data.get('colors', {}).get('primary', [])
        theme.colors = self.color_generator.generate_for_industry(
            industry=industry,
            style=preferences.style,
            brand_colors=brand_colors
        )

        # Generate dark mode if enabled
        if self.config.generate_dark_mode or preferences.dark_mode:
            theme.dark_mode_colors = self.color_generator.generate_dark_mode(theme.colors)

        # Get font pairing
        font_pairings = self.font_engine.get_pairings_for_industry(industry, count=1)
        if font_pairings:
            theme.fonts = font_pairings[0]

        # Get typography scale
        theme.typography_scale = self.font_engine.get_typography_scale(
            base_size=16,
            scale_name=self._get_scale_for_style(preferences.style)
        )

        # Generate layout config
        theme.layout = self._generate_layout(industry, preferences)

        # Generate component styles
        theme.components = self._generate_component_styles(
            theme.colors,
            theme.fonts,
            preferences.style
        )

        # Add metadata
        theme.metadata = {
            'industry': industry,
            'style': preferences.style,
            'mobile_first': preferences.mobile_first,
            'dark_mode': preferences.dark_mode,
            'recommendation_confidence': recommendation.confidence,
            'reasoning': recommendation.reasoning
        }

        return theme

    def generate_variations(
        self,
        base_theme: Theme,
        count: Optional[int] = None
    ) -> List[Theme]:
        """
        Generate variations of a base theme.

        Args:
            base_theme: The base theme to create variations from
            count: Number of variations (defaults to config)

        Returns:
            List of theme variations
        """
        count = count or self.config.generate_variations
        variations = []

        styles = ['classic', 'contemporary', 'bold', 'elegant']
        other_styles = [s for s in styles if s != base_theme.style]

        for i, style in enumerate(other_styles[:count]):
            variation = Theme(
                name=f"{base_theme.industry}_{style}_v{i+1}",
                industry=base_theme.industry,
                style=style
            )

            # Vary colors
            if base_theme.colors:
                h, s, l = self.color_generator._hex_to_hsl(base_theme.colors.primary)
                # Shift hue slightly for variation
                new_h = (h + (20 * (i + 1))) % 360
                variation.colors = self.color_generator.generate_from_brand_color(
                    self.color_generator._hsl_to_hex(new_h, s, l),
                    style
                )
                variation.colors.name = f"{variation.name}_colors"

            # Generate dark mode
            if self.config.generate_dark_mode:
                variation.dark_mode_colors = self.color_generator.generate_dark_mode(
                    variation.colors
                )

            # Get different font pairing
            all_pairings = self.font_engine.get_pairings_for_industry(
                base_theme.industry,
                count=count + 1
            )
            if len(all_pairings) > i:
                variation.fonts = all_pairings[i]
            else:
                variation.fonts = base_theme.fonts

            # Typography scale
            variation.typography_scale = self.font_engine.get_typography_scale(
                base_size=16,
                scale_name=self._get_scale_for_style(style)
            )

            # Layout
            variation.layout = self._generate_layout(
                base_theme.industry,
                StylePreferences(style=style)
            )

            # Components
            variation.components = self._generate_component_styles(
                variation.colors,
                variation.fonts,
                style
            )

            # Metadata
            variation.metadata = {
                'industry': base_theme.industry,
                'style': style,
                'variation_number': i + 1,
                'based_on': base_theme.name
            }

            variations.append(variation)

        return variations

    def _get_scale_for_style(self, style: str) -> str:
        """Get typography scale name for a style."""
        scale_map = {
            'classic': 'major-second',
            'contemporary': 'major-third',
            'bold': 'perfect-fourth',
            'elegant': 'minor-third'
        }
        return scale_map.get(style, 'major-third')

    def _generate_layout(
        self,
        industry: str,
        preferences: StylePreferences
    ) -> dict:
        """Generate layout configuration."""
        layout = {
            'container': {
                'max_width': '1280px',
                'padding': '1rem'
            },
            'grid': {
                'desktop_columns': 4,
                'tablet_columns': 3,
                'mobile_columns': 2,
                'gap': '1.5rem'
            },
            'spacing': self._get_spacing_scale(preferences.style),
            'border_radius': self._get_border_radius(preferences.style),
            'shadows': self._get_shadows(preferences.style),
            'breakpoints': {
                'sm': '640px',
                'md': '768px',
                'lg': '1024px',
                'xl': '1280px',
                '2xl': '1536px'
            }
        }

        # Industry-specific adjustments
        if industry in ['fashion_apparel', 'jewelry_accessories']:
            layout['grid']['desktop_columns'] = 3
            layout['container']['max_width'] = '1400px'
        elif industry in ['electronics_tech']:
            layout['grid']['desktop_columns'] = 4
        elif industry in ['health_beauty']:
            layout['container']['max_width'] = '1200px'
            layout['grid']['gap'] = '2rem'

        # Mobile-first adjustments
        if preferences.mobile_first:
            layout['grid']['mobile_columns'] = 1
            layout['container']['padding'] = '1.5rem'

        return layout

    def _get_spacing_scale(self, style: str) -> dict:
        """Get spacing scale for a style."""
        base = 4  # Base unit in pixels

        if style == 'bold':
            multiplier = 1.0
        elif style == 'elegant':
            multiplier = 1.25
        else:
            multiplier = 1.0

        return {
            '0': '0',
            '1': f'{int(base * 1 * multiplier)}px',
            '2': f'{int(base * 2 * multiplier)}px',
            '3': f'{int(base * 3 * multiplier)}px',
            '4': f'{int(base * 4 * multiplier)}px',
            '5': f'{int(base * 5 * multiplier)}px',
            '6': f'{int(base * 6 * multiplier)}px',
            '8': f'{int(base * 8 * multiplier)}px',
            '10': f'{int(base * 10 * multiplier)}px',
            '12': f'{int(base * 12 * multiplier)}px',
            '16': f'{int(base * 16 * multiplier)}px',
            '20': f'{int(base * 20 * multiplier)}px',
            '24': f'{int(base * 24 * multiplier)}px'
        }

    def _get_border_radius(self, style: str) -> dict:
        """Get border radius values for a style."""
        radius_configs = {
            'classic': {
                'none': '0',
                'sm': '2px',
                'default': '4px',
                'md': '6px',
                'lg': '8px',
                'xl': '12px',
                'full': '9999px'
            },
            'contemporary': {
                'none': '0',
                'sm': '4px',
                'default': '8px',
                'md': '12px',
                'lg': '16px',
                'xl': '24px',
                'full': '9999px'
            },
            'bold': {
                'none': '0',
                'sm': '0',
                'default': '2px',
                'md': '4px',
                'lg': '6px',
                'xl': '8px',
                'full': '9999px'
            },
            'elegant': {
                'none': '0',
                'sm': '2px',
                'default': '4px',
                'md': '6px',
                'lg': '8px',
                'xl': '12px',
                'full': '9999px'
            }
        }
        return radius_configs.get(style, radius_configs['contemporary'])

    def _get_shadows(self, style: str) -> dict:
        """Get shadow values for a style."""
        shadow_configs = {
            'classic': {
                'sm': '0 1px 2px rgba(0, 0, 0, 0.05)',
                'default': '0 1px 3px rgba(0, 0, 0, 0.1)',
                'md': '0 4px 6px rgba(0, 0, 0, 0.1)',
                'lg': '0 10px 15px rgba(0, 0, 0, 0.1)',
                'xl': '0 20px 25px rgba(0, 0, 0, 0.1)'
            },
            'contemporary': {
                'sm': '0 1px 2px rgba(0, 0, 0, 0.04)',
                'default': '0 2px 4px rgba(0, 0, 0, 0.06)',
                'md': '0 4px 8px rgba(0, 0, 0, 0.08)',
                'lg': '0 8px 16px rgba(0, 0, 0, 0.1)',
                'xl': '0 16px 32px rgba(0, 0, 0, 0.12)'
            },
            'bold': {
                'sm': '0 2px 4px rgba(0, 0, 0, 0.1)',
                'default': '0 4px 8px rgba(0, 0, 0, 0.15)',
                'md': '0 8px 16px rgba(0, 0, 0, 0.2)',
                'lg': '0 16px 32px rgba(0, 0, 0, 0.25)',
                'xl': '0 24px 48px rgba(0, 0, 0, 0.3)'
            },
            'elegant': {
                'sm': 'none',
                'default': '0 1px 2px rgba(0, 0, 0, 0.03)',
                'md': '0 2px 4px rgba(0, 0, 0, 0.04)',
                'lg': '0 4px 8px rgba(0, 0, 0, 0.05)',
                'xl': '0 8px 16px rgba(0, 0, 0, 0.06)'
            }
        }
        return shadow_configs.get(style, shadow_configs['contemporary'])

    def _generate_component_styles(
        self,
        colors: ColorPalette,
        fonts: FontPairing,
        style: str
    ) -> dict:
        """Generate component-specific styles."""
        border_radius = self._get_border_radius(style)
        shadows = self._get_shadows(style)

        return {
            'button': {
                'primary': {
                    'background': colors.primary,
                    'color': '#ffffff',
                    'border': 'none',
                    'border_radius': border_radius['default'],
                    'padding': '0.75rem 1.5rem',
                    'font_weight': '600',
                    'hover_background': colors.primary_dark
                },
                'secondary': {
                    'background': 'transparent',
                    'color': colors.primary,
                    'border': f'1px solid {colors.primary}',
                    'border_radius': border_radius['default'],
                    'padding': '0.75rem 1.5rem',
                    'font_weight': '600',
                    'hover_background': colors.neutral_100
                },
                'accent': {
                    'background': colors.accent,
                    'color': '#ffffff',
                    'border': 'none',
                    'border_radius': border_radius['default'],
                    'padding': '0.75rem 1.5rem',
                    'font_weight': '600',
                    'hover_background': colors.accent_dark
                }
            },
            'card': {
                'background': colors.surface,
                'border': f'1px solid {colors.border}',
                'border_radius': border_radius['lg'],
                'shadow': shadows['md'],
                'padding': '1.5rem'
            },
            'input': {
                'background': colors.background,
                'border': f'1px solid {colors.border}',
                'border_radius': border_radius['default'],
                'padding': '0.75rem 1rem',
                'focus_border': colors.accent,
                'placeholder_color': colors.text_muted
            },
            'nav': {
                'background': colors.background,
                'border_bottom': f'1px solid {colors.border}',
                'link_color': colors.text,
                'link_hover_color': colors.primary,
                'active_color': colors.accent
            },
            'footer': {
                'background': colors.neutral_900,
                'text_color': colors.neutral_300,
                'heading_color': colors.neutral_100,
                'link_color': colors.neutral_400,
                'link_hover_color': colors.neutral_100
            }
        }

    def export_theme(self, theme: Theme, output_dir: str, formats: List[str] = None):
        """
        Export theme to various formats.

        Args:
            theme: Theme to export
            output_dir: Output directory
            formats: List of formats (css, json, scss)
        """
        formats = formats or [self.config.output_format]
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        for fmt in formats:
            if fmt == 'css':
                self._export_css(theme, output_path)
            elif fmt == 'json':
                self._export_json(theme, output_path)
            elif fmt == 'scss':
                self._export_scss(theme, output_path)

        logger.info(f"Theme exported to {output_path}")

    def _export_css(self, theme: Theme, output_path: Path):
        """Export theme as CSS."""
        css_content = []

        # Add Google Fonts import
        if theme.fonts and theme.fonts.google_fonts_url:
            css_content.append(f"@import url('{theme.fonts.google_fonts_url}');")
            css_content.append("")

        # Add color variables
        css_content.append(self.color_generator.generate_css_variables(theme.colors))

        # Add typography
        if theme.fonts:
            css_content.append(self.font_engine.generate_css(
                theme.fonts,
                theme.typography_scale.get('ratio_name', 'major-third')
            ))

        # Add layout variables
        css_content.append(self._generate_layout_css(theme.layout))

        # Add component styles
        css_content.append(self._generate_component_css(theme.components))

        # Dark mode
        if theme.dark_mode_colors:
            css_content.append("\n/* Dark Mode */")
            css_content.append("@media (prefers-color-scheme: dark) {")
            css_content.append(self.color_generator.generate_css_variables(
                theme.dark_mode_colors
            ).replace(':root', '  :root'))
            css_content.append("}")

        # Write file
        css_file = output_path / f"{theme.name}.css"
        with open(css_file, 'w') as f:
            f.write('\n'.join(css_content))

    def _export_json(self, theme: Theme, output_path: Path):
        """Export theme as JSON design tokens."""
        tokens = {
            'name': theme.name,
            'version': theme.version,
            'metadata': theme.metadata,
            'colors': asdict(theme.colors) if theme.colors else {},
            'typography': {
                'fonts': {
                    'heading': theme.fonts.heading if theme.fonts else '',
                    'body': theme.fonts.body if theme.fonts else ''
                },
                'scale': theme.typography_scale
            },
            'layout': theme.layout,
            'components': theme.components
        }

        if theme.dark_mode_colors:
            tokens['dark_mode'] = asdict(theme.dark_mode_colors)

        json_file = output_path / f"{theme.name}.json"
        with open(json_file, 'w') as f:
            json.dump(tokens, f, indent=2)

    def _export_scss(self, theme: Theme, output_path: Path):
        """Export theme as SCSS variables."""
        scss_content = []

        # Colors
        scss_content.append("// Colors")
        if theme.colors:
            for key, value in asdict(theme.colors).items():
                if isinstance(value, str) and value.startswith('#'):
                    scss_content.append(f"${key.replace('_', '-')}: {value};")

        scss_content.append("")
        scss_content.append("// Typography")
        if theme.fonts:
            scss_content.append(f"$font-heading: '{theme.fonts.heading}';")
            scss_content.append(f"$font-body: '{theme.fonts.body}';")

        scss_content.append("")
        scss_content.append("// Spacing")
        for key, value in theme.layout.get('spacing', {}).items():
            scss_content.append(f"$space-{key}: {value};")

        scss_file = output_path / f"{theme.name}.scss"
        with open(scss_file, 'w') as f:
            f.write('\n'.join(scss_content))

    def _generate_layout_css(self, layout: dict) -> str:
        """Generate CSS for layout configuration."""
        css = "\n/* Layout */\n:root {\n"

        # Container
        container = layout.get('container', {})
        css += f"  --container-max-width: {container.get('max_width', '1280px')};\n"
        css += f"  --container-padding: {container.get('padding', '1rem')};\n"

        # Grid
        grid = layout.get('grid', {})
        css += f"  --grid-gap: {grid.get('gap', '1.5rem')};\n"

        # Spacing
        for key, value in layout.get('spacing', {}).items():
            css += f"  --space-{key}: {value};\n"

        # Border radius
        for key, value in layout.get('border_radius', {}).items():
            css += f"  --radius-{key}: {value};\n"

        # Shadows
        for key, value in layout.get('shadows', {}).items():
            css += f"  --shadow-{key}: {value};\n"

        # Breakpoints
        for key, value in layout.get('breakpoints', {}).items():
            css += f"  --breakpoint-{key}: {value};\n"

        css += "}\n"
        return css

    def _generate_component_css(self, components: dict) -> str:
        """Generate CSS for component styles."""
        css = "\n/* Components */\n"

        # Buttons
        buttons = components.get('button', {})
        for variant, styles in buttons.items():
            css += f"\n.btn-{variant} {{\n"
            for prop, value in styles.items():
                css_prop = prop.replace('_', '-')
                if prop != 'hover_background':
                    css += f"  {css_prop}: {value};\n"
            css += "}\n"

            # Hover state
            if 'hover_background' in styles:
                css += f".btn-{variant}:hover {{\n"
                css += f"  background: {styles['hover_background']};\n"
                css += "}\n"

        return css

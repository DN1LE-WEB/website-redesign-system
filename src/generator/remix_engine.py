"""
Remix Engine Module
Website Redesign System

Generates design variations by modifying:
- Color schemes
- Typography pairings
- Layout styles
- UI component styles

Produces 2-3 distinct design options that maintain
brand recognition while offering different aesthetics.
"""

import logging
from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from copy import deepcopy

from .theme_generator import Theme, ThemeGenerator
from .color_palette import ColorPaletteGenerator, ColorPalette
from .font_pairing import FontPairingEngine, FontPairing
from .layout_engine import LayoutEngine, PageLayout, PageType
from .theme_selector import StylePreferences

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class DesignVariation:
    """A complete design variation."""
    id: str
    name: str
    description: str
    theme: Theme
    layouts: Dict[PageType, PageLayout] = field(default_factory=dict)
    preview_settings: Dict[str, Any] = field(default_factory=dict)
    variation_type: str = ""  # 'color', 'typography', 'layout', 'style'


@dataclass
class RemixConfig:
    """Configuration for the remix engine."""
    variation_count: int = 3
    vary_colors: bool = True
    vary_typography: bool = True
    vary_layout: bool = True
    maintain_brand_colors: bool = True
    generate_dark_mode: bool = True


class RemixEngine:
    """
    Generates design variations from a base theme.

    Creates distinct design options by systematically
    varying colors, typography, and layout while
    maintaining brand consistency.
    """

    # Variation strategies
    VARIATION_STRATEGIES = {
        'faithful': {
            'description': 'Faithful to original brand',
            'color_shift': 0,
            'typography_change': False,
            'layout_style': 'classic'
        },
        'enhanced': {
            'description': 'Enhanced palette with better contrast',
            'color_shift': 15,
            'typography_change': False,
            'layout_style': 'contemporary'
        },
        'modern': {
            'description': 'Modern interpretation with fresh palette',
            'color_shift': 30,
            'typography_change': True,
            'layout_style': 'contemporary'
        },
        'bold': {
            'description': 'Bold and dynamic design',
            'color_shift': 45,
            'typography_change': True,
            'layout_style': 'bold'
        },
        'elegant': {
            'description': 'Elegant and refined aesthetic',
            'color_shift': -15,
            'typography_change': True,
            'layout_style': 'elegant'
        }
    }

    def __init__(self, config: Optional[RemixConfig] = None):
        self.config = config or RemixConfig()
        self.theme_generator = ThemeGenerator()
        self.color_generator = ColorPaletteGenerator()
        self.font_engine = FontPairingEngine()
        self.layout_engine = LayoutEngine()

    def generate_variations(
        self,
        base_theme: Theme,
        brand_data: Dict,
        count: Optional[int] = None
    ) -> List[DesignVariation]:
        """
        Generate design variations from a base theme.

        Args:
            base_theme: The original theme to create variations from
            brand_data: Original brand data for reference
            count: Number of variations (defaults to config)

        Returns:
            List of DesignVariation objects
        """
        count = count or self.config.variation_count
        variations = []

        # Define variation strategies to use
        strategies = self._select_strategies(base_theme.style, count)

        for i, strategy_name in enumerate(strategies):
            strategy = self.VARIATION_STRATEGIES[strategy_name]

            variation = self._create_variation(
                base_theme=base_theme,
                brand_data=brand_data,
                strategy=strategy,
                strategy_name=strategy_name,
                index=i
            )
            variations.append(variation)

        logger.info(f"Generated {len(variations)} design variations")
        return variations

    def _select_strategies(self, base_style: str, count: int) -> List[str]:
        """Select which strategies to use based on base style."""
        # Order strategies by relevance to base style
        if base_style == 'classic':
            order = ['faithful', 'enhanced', 'modern', 'elegant', 'bold']
        elif base_style == 'contemporary':
            order = ['enhanced', 'modern', 'bold', 'elegant', 'faithful']
        elif base_style == 'bold':
            order = ['bold', 'modern', 'enhanced', 'contemporary', 'faithful']
        elif base_style == 'elegant':
            order = ['elegant', 'enhanced', 'faithful', 'modern', 'bold']
        else:
            order = ['enhanced', 'modern', 'bold', 'elegant', 'faithful']

        return order[:count]

    def _create_variation(
        self,
        base_theme: Theme,
        brand_data: Dict,
        strategy: Dict,
        strategy_name: str,
        index: int
    ) -> DesignVariation:
        """Create a single design variation."""
        variation_id = f"variation_{index + 1}"
        style = strategy['layout_style']

        # Create variation theme
        theme = Theme(
            name=f"{base_theme.industry}_{strategy_name}",
            industry=base_theme.industry,
            style=style
        )

        # Generate colors
        if self.config.vary_colors:
            theme.colors = self._vary_colors(
                base_theme.colors,
                strategy['color_shift'],
                style
            )
        else:
            theme.colors = deepcopy(base_theme.colors)

        # Generate dark mode
        if self.config.generate_dark_mode:
            theme.dark_mode_colors = self.color_generator.generate_dark_mode(theme.colors)

        # Generate typography
        if self.config.vary_typography and strategy['typography_change']:
            theme.fonts = self._vary_typography(
                base_theme.fonts,
                base_theme.industry,
                style
            )
        else:
            theme.fonts = base_theme.fonts

        # Generate typography scale
        theme.typography_scale = self.font_engine.get_typography_scale(
            base_size=16,
            scale_name=self._get_scale_for_style(style)
        )

        # Generate layout
        theme.layout = self._generate_layout_config(style)

        # Generate component styles
        theme.components = self._generate_component_styles(
            theme.colors,
            theme.fonts,
            style
        )

        # Add metadata
        theme.metadata = {
            'variation_type': strategy_name,
            'description': strategy['description'],
            'base_theme': base_theme.name,
            'style': style
        }

        # Generate page layouts
        layouts = {}
        if self.config.vary_layout:
            for page_type in [PageType.HOMEPAGE, PageType.COLLECTION, PageType.PRODUCT]:
                layouts[page_type] = self.layout_engine.generate_layout(
                    page_type=page_type,
                    industry=base_theme.industry,
                    style=style
                )

        # Create variation object
        variation = DesignVariation(
            id=variation_id,
            name=f"Option {index + 1}: {strategy_name.title()}",
            description=strategy['description'],
            theme=theme,
            layouts=layouts,
            variation_type=strategy_name,
            preview_settings={
                'primary_color': theme.colors.primary,
                'font_heading': theme.fonts.heading if theme.fonts else 'Inter',
                'style': style
            }
        )

        return variation

    def _vary_colors(
        self,
        base_colors: ColorPalette,
        hue_shift: float,
        style: str
    ) -> ColorPalette:
        """Create a color variation."""
        if self.config.maintain_brand_colors and hue_shift == 0:
            return deepcopy(base_colors)

        # Get base primary color and shift it
        h, s, l = self.color_generator._hex_to_hsl(base_colors.primary)
        new_h = (h + hue_shift) % 360

        # Adjust saturation and lightness based on style
        if style == 'bold':
            s = min(s * 1.2, 1.0)
            l = max(l - 0.05, 0.15)
        elif style == 'elegant':
            s = s * 0.8
            l = min(l + 0.05, 0.45)

        new_primary = self.color_generator._hsl_to_hex(new_h, s, l)

        # Generate new palette from varied primary
        new_palette = self.color_generator.generate_from_brand_color(
            new_primary,
            style
        )

        # Optionally maintain some original brand colors
        if self.config.maintain_brand_colors:
            # Keep accent closer to original
            new_palette.accent = base_colors.accent

        return new_palette

    def _vary_typography(
        self,
        base_fonts: FontPairing,
        industry: str,
        style: str
    ) -> FontPairing:
        """Create a typography variation."""
        # Get alternative font pairings for the industry
        all_pairings = self.font_engine.get_pairings_for_industry(industry, count=5)

        # Find a different pairing from the base
        for pairing in all_pairings:
            if base_fonts and pairing.heading != base_fonts.heading:
                return pairing

        # If no different pairing found, use mood-based selection
        mood_map = {
            'classic': 'professional',
            'contemporary': 'modern',
            'bold': 'bold',
            'elegant': 'elegant'
        }
        mood = mood_map.get(style, 'modern')
        mood_pairings = self.font_engine.get_pairings_by_mood(mood, count=1)

        return mood_pairings[0] if mood_pairings else base_fonts

    def _get_scale_for_style(self, style: str) -> str:
        """Get typography scale for style."""
        scale_map = {
            'classic': 'major-second',
            'contemporary': 'major-third',
            'bold': 'perfect-fourth',
            'elegant': 'minor-third'
        }
        return scale_map.get(style, 'major-third')

    def _generate_layout_config(self, style: str) -> Dict:
        """Generate layout configuration for a style."""
        base_layout = {
            'container': {'max_width': '1280px', 'padding': '1rem'},
            'grid': {
                'desktop_columns': 4,
                'tablet_columns': 3,
                'mobile_columns': 2,
                'gap': '1.5rem'
            },
            'breakpoints': {
                'sm': '640px',
                'md': '768px',
                'lg': '1024px',
                'xl': '1280px'
            }
        }

        # Style-specific adjustments
        if style == 'bold':
            base_layout['grid']['gap'] = '1rem'
            base_layout['spacing'] = 'tight'
        elif style == 'elegant':
            base_layout['grid']['gap'] = '2rem'
            base_layout['spacing'] = 'generous'
            base_layout['container']['max_width'] = '1200px'
        elif style == 'contemporary':
            base_layout['grid']['gap'] = '1.5rem'
            base_layout['spacing'] = 'normal'

        # Add border radius config
        radius_configs = {
            'classic': {'sm': '4px', 'default': '6px', 'lg': '8px'},
            'contemporary': {'sm': '6px', 'default': '10px', 'lg': '16px'},
            'bold': {'sm': '0', 'default': '4px', 'lg': '8px'},
            'elegant': {'sm': '2px', 'default': '4px', 'lg': '6px'}
        }
        base_layout['border_radius'] = radius_configs.get(style, radius_configs['contemporary'])

        # Add shadow config
        shadow_configs = {
            'classic': {'sm': '0 1px 3px rgba(0,0,0,0.1)', 'md': '0 4px 6px rgba(0,0,0,0.1)'},
            'contemporary': {'sm': '0 2px 4px rgba(0,0,0,0.06)', 'md': '0 8px 16px rgba(0,0,0,0.08)'},
            'bold': {'sm': '0 4px 8px rgba(0,0,0,0.15)', 'md': '0 16px 32px rgba(0,0,0,0.2)'},
            'elegant': {'sm': 'none', 'md': '0 2px 4px rgba(0,0,0,0.04)'}
        }
        base_layout['shadows'] = shadow_configs.get(style, shadow_configs['contemporary'])

        return base_layout

    def _generate_component_styles(
        self,
        colors: ColorPalette,
        fonts: FontPairing,
        style: str
    ) -> Dict:
        """Generate component styles for a variation."""
        border_radius = self._generate_layout_config(style)['border_radius']

        return {
            'button': {
                'primary': {
                    'background': colors.primary,
                    'color': '#ffffff',
                    'border_radius': border_radius['default'],
                    'font_weight': '600' if style != 'elegant' else '500'
                },
                'secondary': {
                    'background': 'transparent',
                    'color': colors.primary,
                    'border': f'1px solid {colors.primary}',
                    'border_radius': border_radius['default']
                }
            },
            'card': {
                'background': colors.surface,
                'border': f'1px solid {colors.border}',
                'border_radius': border_radius['lg']
            },
            'input': {
                'border': f'1px solid {colors.border}',
                'border_radius': border_radius['default'],
                'focus_color': colors.accent
            }
        }

    def compare_variations(self, variations: List[DesignVariation]) -> Dict:
        """Generate a comparison summary of variations."""
        comparison = {
            'count': len(variations),
            'variations': []
        }

        for var in variations:
            summary = {
                'id': var.id,
                'name': var.name,
                'description': var.description,
                'style': var.theme.style,
                'primary_color': var.theme.colors.primary if var.theme.colors else '',
                'heading_font': var.theme.fonts.heading if var.theme.fonts else '',
                'body_font': var.theme.fonts.body if var.theme.fonts else '',
                'key_differences': self._identify_differences(var)
            }
            comparison['variations'].append(summary)

        return comparison

    def _identify_differences(self, variation: DesignVariation) -> List[str]:
        """Identify key differences in a variation."""
        differences = []

        strategy = self.VARIATION_STRATEGIES.get(variation.variation_type, {})

        if strategy.get('color_shift', 0) != 0:
            differences.append('Modified color palette')

        if strategy.get('typography_change'):
            differences.append('Alternative typography')

        style = strategy.get('layout_style', '')
        if style == 'bold':
            differences.append('Bolder visual style')
        elif style == 'elegant':
            differences.append('Refined elegant aesthetic')
        elif style == 'contemporary':
            differences.append('Modern contemporary layout')

        return differences

    def export_variations(
        self,
        variations: List[DesignVariation],
        output_dir: str
    ):
        """Export all variations to files."""
        from pathlib import Path
        import json

        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        for var in variations:
            var_dir = output_path / var.id
            var_dir.mkdir(exist_ok=True)

            # Export theme
            self.theme_generator.export_theme(
                var.theme,
                str(var_dir),
                formats=['css', 'json']
            )

            # Export layouts
            layouts_data = {}
            for page_type, layout in var.layouts.items():
                layouts_data[page_type.value] = self.layout_engine.to_dict(layout)

            layouts_file = var_dir / 'layouts.json'
            with open(layouts_file, 'w') as f:
                json.dump(layouts_data, f, indent=2)

            # Export variation metadata
            meta_file = var_dir / 'variation.json'
            with open(meta_file, 'w') as f:
                json.dump({
                    'id': var.id,
                    'name': var.name,
                    'description': var.description,
                    'variation_type': var.variation_type,
                    'preview_settings': var.preview_settings
                }, f, indent=2)

        # Export comparison
        comparison = self.compare_variations(variations)
        comparison_file = output_path / 'comparison.json'
        with open(comparison_file, 'w') as f:
            json.dump(comparison, f, indent=2)

        logger.info(f"Exported {len(variations)} variations to {output_path}")


def generate_design_options(
    industry: str,
    brand_data: Dict,
    style_preference: str = 'contemporary',
    count: int = 3
) -> List[DesignVariation]:
    """
    Convenience function to generate design options.

    Args:
        industry: Industry identifier
        brand_data: Brand data from crawler
        style_preference: Preferred style
        count: Number of variations

    Returns:
        List of design variations
    """
    # Create base theme
    generator = ThemeGenerator()
    base_theme = generator.generate_theme(
        industry=industry,
        brand_data=brand_data,
        preferences=StylePreferences(style=style_preference)
    )

    # Generate variations
    remix = RemixEngine(RemixConfig(variation_count=count))
    variations = remix.generate_variations(base_theme, brand_data, count)

    return variations

"""
Theme Selector Module
Website Redesign System

Selects appropriate design themes based on:
- Detected industry
- Extracted brand data
- User preferences
- Design style choices
"""

import logging
from dataclasses import dataclass, field
from typing import Optional, List
import yaml

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class ThemeRecommendation:
    """A recommended theme configuration."""
    name: str
    industry: str
    aesthetic: str
    confidence: float
    typography: dict = field(default_factory=dict)
    colors: dict = field(default_factory=dict)
    layout: dict = field(default_factory=dict)
    reasoning: str = ""


@dataclass
class StylePreferences:
    """User style preferences."""
    style: str = "contemporary"  # classic, contemporary, bold, elegant
    mobile_first: bool = False
    dark_mode: bool = False


class ThemeSelector:
    """
    Selects and recommends design themes.

    Uses industry detection, brand analysis, and user
    preferences to recommend appropriate themes.
    """

    # Default theme configurations by style
    STYLE_MODIFIERS = {
        'classic': {
            'border_radius': 'subtle',
            'shadows': 'subtle',
            'spacing': 'comfortable',
            'typography_scale': 1.0,
            'image_treatment': 'standard',
            'layout_density': 'standard'
        },
        'contemporary': {
            'border_radius': 'rounded',
            'shadows': 'medium',
            'spacing': 'generous',
            'typography_scale': 1.1,
            'image_treatment': 'rounded',
            'layout_density': 'spacious'
        },
        'bold': {
            'border_radius': 'sharp',
            'shadows': 'dramatic',
            'spacing': 'tight',
            'typography_scale': 1.25,
            'image_treatment': 'full-bleed',
            'layout_density': 'compact'
        },
        'elegant': {
            'border_radius': 'subtle',
            'shadows': 'none',
            'spacing': 'generous',
            'typography_scale': 1.15,
            'image_treatment': 'framed',
            'layout_density': 'spacious'
        }
    }

    # Industry-specific aesthetic guidelines
    INDUSTRY_AESTHETICS = {
        'fashion_apparel': {
            'aesthetic': 'editorial, high-contrast, image-forward',
            'key_features': ['large imagery', 'minimal text', 'strong typography'],
            'avoid': ['cluttered layouts', 'small product images', 'heavy borders'],
            'hero_style': 'full-bleed lifestyle imagery',
            'product_display': 'editorial grid with hover effects'
        },
        'outdoor_apparel': {
            'aesthetic': 'rugged, natural, adventure-inspired',
            'key_features': ['nature imagery', 'earth tones', 'bold headlines'],
            'avoid': ['overly polished', 'delicate elements', 'pastels'],
            'hero_style': 'panoramic outdoor scenes',
            'product_display': 'action-focused product shots'
        },
        'food_beverage': {
            'aesthetic': 'warm, appetizing, artisanal',
            'key_features': ['warm photography', 'texture', 'organic shapes'],
            'avoid': ['cold colors', 'sterile layouts', 'generic stock'],
            'hero_style': 'appetizing close-ups',
            'product_display': 'lifestyle context shots'
        },
        'health_beauty': {
            'aesthetic': 'clean, luxurious, minimal',
            'key_features': ['whitespace', 'soft colors', 'elegant typography'],
            'avoid': ['busy layouts', 'harsh colors', 'heavy elements'],
            'hero_style': 'clean product photography',
            'product_display': 'minimalist grid with details'
        },
        'electronics_tech': {
            'aesthetic': 'sleek, modern, precise',
            'key_features': ['clean lines', 'technical details', 'dark themes'],
            'avoid': ['soft elements', 'warm colors', 'organic shapes'],
            'hero_style': 'product-focused with specs',
            'product_display': 'feature-rich cards'
        },
        'home_garden': {
            'aesthetic': 'warm, inviting, lifestyle-focused',
            'key_features': ['room settings', 'lifestyle context', 'warmth'],
            'avoid': ['isolated products', 'cold colors', 'technical'],
            'hero_style': 'aspirational room scenes',
            'product_display': 'contextual lifestyle shots'
        },
        'promotional_products': {
            'aesthetic': 'professional, trustworthy, clean',
            'key_features': ['clear pricing', 'bulk options', 'customization UI'],
            'avoid': ['overly creative', 'unclear pricing', 'hidden options'],
            'hero_style': 'branded product showcase',
            'product_display': 'clear grid with customization'
        },
        'sports_outdoors': {
            'aesthetic': 'dynamic, energetic, performance-focused',
            'key_features': ['action shots', 'bold colors', 'energy'],
            'avoid': ['static imagery', 'muted colors', 'slow layouts'],
            'hero_style': 'action/lifestyle imagery',
            'product_display': 'performance-focused details'
        },
        'pets': {
            'aesthetic': 'friendly, playful, trustworthy',
            'key_features': ['pet photography', 'friendly colors', 'warmth'],
            'avoid': ['clinical', 'cold', 'overly serious'],
            'hero_style': 'happy pets and owners',
            'product_display': 'friendly product cards'
        },
        'jewelry_accessories': {
            'aesthetic': 'luxurious, elegant, refined',
            'key_features': ['high-quality closeups', 'minimal design', 'luxury feel'],
            'avoid': ['busy backgrounds', 'cheap elements', 'cluttered'],
            'hero_style': 'artistic product photography',
            'product_display': 'gallery-style presentation'
        }
    }

    def __init__(self, themes_config_path: Optional[str] = None):
        """
        Initialize the theme selector.

        Args:
            themes_config_path: Path to industry-themes.yaml
        """
        self.themes_config = {}
        if themes_config_path:
            try:
                with open(themes_config_path, 'r') as f:
                    self.themes_config = yaml.safe_load(f)
            except Exception as e:
                logger.warning(f"Could not load themes config: {e}")

    def select_theme(
        self,
        industry: str,
        brand_data: dict,
        preferences: Optional[StylePreferences] = None
    ) -> ThemeRecommendation:
        """
        Select the best theme based on inputs.

        Args:
            industry: Detected industry
            brand_data: Extracted brand data (colors, fonts, etc.)
            preferences: User style preferences

        Returns:
            ThemeRecommendation with selected theme
        """
        preferences = preferences or StylePreferences()

        # Get industry configuration
        industry_config = self._get_industry_config(industry)
        aesthetic_config = self.INDUSTRY_AESTHETICS.get(industry, {})
        style_modifiers = self.STYLE_MODIFIERS.get(preferences.style, {})

        # Build theme recommendation
        theme = ThemeRecommendation(
            name=f"{industry}_{preferences.style}",
            industry=industry,
            aesthetic=aesthetic_config.get('aesthetic', 'clean, professional'),
            confidence=0.85
        )

        # Typography selection
        theme.typography = self._select_typography(
            industry_config,
            brand_data.get('typography', {}),
            preferences.style
        )

        # Color selection
        theme.colors = self._select_colors(
            industry_config,
            brand_data.get('colors', {}),
            preferences.style,
            preferences.dark_mode
        )

        # Layout configuration
        theme.layout = self._select_layout(
            industry_config,
            aesthetic_config,
            style_modifiers,
            preferences.mobile_first
        )

        # Generate reasoning
        theme.reasoning = self._generate_reasoning(
            industry,
            preferences.style,
            aesthetic_config
        )

        return theme

    def _get_industry_config(self, industry: str) -> dict:
        """Get industry configuration from themes config."""
        if self.themes_config and 'industries' in self.themes_config:
            return self.themes_config['industries'].get(
                industry,
                self.themes_config.get('default', {})
            )
        return {}

    def _select_typography(
        self,
        industry_config: dict,
        brand_typography: dict,
        style: str
    ) -> dict:
        """Select typography based on industry and brand."""
        typography = {
            'heading_font': '',
            'body_font': '',
            'heading_weight': '700',
            'body_weight': '400',
            'scale': 'major-third',  # 1.25 ratio
            'line_height': {
                'heading': 1.2,
                'body': 1.6
            }
        }

        # Try to use brand fonts if available and suitable
        brand_heading = brand_typography.get('primary_heading_font', '')
        brand_body = brand_typography.get('primary_body_font', '')

        # Get industry recommendations
        industry_typography = industry_config.get('typography', {})
        recommended_fonts = industry_typography.get('recommended_fonts', [])

        if recommended_fonts:
            # Use first recommended pairing
            first_pairing = recommended_fonts[0]
            typography['heading_font'] = first_pairing.get('heading', 'Inter')
            typography['body_font'] = first_pairing.get('body', 'Inter')

        # Override with brand fonts if they exist
        if brand_heading and self._is_valid_font(brand_heading):
            typography['heading_font'] = brand_heading

        if brand_body and self._is_valid_font(brand_body):
            typography['body_font'] = brand_body

        # Adjust scale based on style
        if style == 'bold':
            typography['scale'] = 'perfect-fourth'  # 1.333 ratio
            typography['heading_weight'] = '800'
        elif style == 'elegant':
            typography['scale'] = 'minor-third'  # 1.2 ratio
            typography['heading_weight'] = '600'
            typography['line_height']['body'] = 1.7

        return typography

    def _is_valid_font(self, font_name: str) -> bool:
        """Check if font name is valid (not a system font)."""
        system_fonts = [
            'arial', 'helvetica', 'times', 'times new roman',
            'courier', 'verdana', 'georgia', 'sans-serif', 'serif'
        ]
        return font_name.lower() not in system_fonts

    def _select_colors(
        self,
        industry_config: dict,
        brand_colors: dict,
        style: str,
        dark_mode: bool
    ) -> dict:
        """Select color palette based on industry and brand."""
        colors = {
            'primary': '#1f2937',
            'secondary': '#4b5563',
            'accent': '#3b82f6',
            'background': '#ffffff',
            'surface': '#f9fafb',
            'text': '#1f2937',
            'text_secondary': '#6b7280',
            'border': '#e5e7eb',
            'success': '#059669',
            'warning': '#d97706',
            'error': '#dc2626'
        }

        # Get industry color recommendations
        industry_colors = industry_config.get('colors', {})
        typical_primary = industry_colors.get('typical_primary', [])
        typical_accent = industry_colors.get('typical_accent', [])

        # Use brand colors if available
        brand_primary = brand_colors.get('primary', [])
        brand_accent = brand_colors.get('accent', [])

        if brand_primary:
            colors['primary'] = brand_primary[0]
        elif typical_primary:
            colors['primary'] = typical_primary[0]

        if brand_accent:
            colors['accent'] = brand_accent[0]
        elif typical_accent:
            colors['accent'] = typical_accent[0]

        # Adjust for style
        if style == 'bold':
            # Higher contrast
            colors['text'] = '#000000'
            colors['background'] = '#ffffff'
        elif style == 'elegant':
            # Softer contrast
            colors['text'] = '#2d2d2d'
            colors['background'] = '#fafafa'
            colors['surface'] = '#f5f5f5'

        # Dark mode adjustments
        if dark_mode:
            colors = self._apply_dark_mode(colors)

        return colors

    def _apply_dark_mode(self, colors: dict) -> dict:
        """Apply dark mode to color palette."""
        dark_colors = colors.copy()
        dark_colors.update({
            'background': '#0f0f0f',
            'surface': '#1a1a1a',
            'text': '#f5f5f5',
            'text_secondary': '#a0a0a0',
            'border': '#2d2d2d'
        })
        return dark_colors

    def _select_layout(
        self,
        industry_config: dict,
        aesthetic_config: dict,
        style_modifiers: dict,
        mobile_first: bool
    ) -> dict:
        """Select layout configuration."""
        layout = {
            'product_grid': {
                'desktop_columns': 4,
                'tablet_columns': 3,
                'mobile_columns': 2
            },
            'image_ratio': '1:1',
            'border_radius': style_modifiers.get('border_radius', 'subtle'),
            'shadows': style_modifiers.get('shadows', 'subtle'),
            'spacing': style_modifiers.get('spacing', 'comfortable'),
            'container_width': '1280px',
            'hero_style': aesthetic_config.get('hero_style', 'standard'),
            'navigation': 'horizontal'
        }

        # Industry-specific layout
        industry_layout = industry_config.get('layout', {})
        if industry_layout:
            layout['product_grid']['desktop_columns'] = int(
                industry_layout.get('product_grid', '4').split('-')[-1]
            )
            layout['image_ratio'] = industry_layout.get('image_ratio', '1:1')

        # Mobile-first adjustments
        if mobile_first:
            layout['navigation'] = 'hamburger'
            layout['hero_style'] = 'mobile-optimized'

        return layout

    def _generate_reasoning(
        self,
        industry: str,
        style: str,
        aesthetic_config: dict
    ) -> str:
        """Generate explanation for theme selection."""
        key_features = aesthetic_config.get('key_features', [])
        avoid = aesthetic_config.get('avoid', [])

        reasoning = f"Selected {style} theme for {industry.replace('_', ' ')} industry. "
        if key_features:
            reasoning += f"Key design features: {', '.join(key_features[:3])}. "
        if avoid:
            reasoning += f"Avoiding: {', '.join(avoid[:2])}."

        return reasoning

    def get_theme_variations(
        self,
        base_theme: ThemeRecommendation,
        count: int = 3
    ) -> List[ThemeRecommendation]:
        """
        Generate variations of a base theme.

        Args:
            base_theme: The base theme to create variations from
            count: Number of variations to generate

        Returns:
            List of theme variations
        """
        variations = []
        styles = ['classic', 'contemporary', 'bold', 'elegant']

        # Get current style and rotate through others
        current_style = base_theme.name.split('_')[-1]
        other_styles = [s for s in styles if s != current_style]

        for i, style in enumerate(other_styles[:count]):
            variation = ThemeRecommendation(
                name=f"{base_theme.industry}_{style}",
                industry=base_theme.industry,
                aesthetic=base_theme.aesthetic,
                confidence=base_theme.confidence - (0.1 * (i + 1)),
                typography=self._vary_typography(base_theme.typography, style),
                colors=self._vary_colors(base_theme.colors, style),
                layout=self._vary_layout(base_theme.layout, style),
                reasoning=f"Variation {i + 1}: {style.capitalize()} interpretation"
            )
            variations.append(variation)

        return variations

    def _vary_typography(self, base: dict, style: str) -> dict:
        """Create typography variation."""
        varied = base.copy()
        if style == 'bold':
            varied['heading_weight'] = '800'
            varied['scale'] = 'perfect-fourth'
        elif style == 'elegant':
            varied['heading_weight'] = '500'
            varied['line_height'] = {'heading': 1.3, 'body': 1.75}
        return varied

    def _vary_colors(self, base: dict, style: str) -> dict:
        """Create color variation."""
        varied = base.copy()
        # Colors would be adjusted based on style
        # This is simplified - real implementation would shift hues/saturation
        return varied

    def _vary_layout(self, base: dict, style: str) -> dict:
        """Create layout variation."""
        varied = base.copy()
        style_modifiers = self.STYLE_MODIFIERS.get(style, {})
        varied['border_radius'] = style_modifiers.get('border_radius', 'subtle')
        varied['shadows'] = style_modifiers.get('shadows', 'subtle')
        varied['spacing'] = style_modifiers.get('spacing', 'comfortable')
        return varied

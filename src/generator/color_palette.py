"""
Color Palette Generator
Website Redesign System

Generates harmonious color palettes:
- From brand colors
- Industry-appropriate schemes
- Accessible color combinations
- Light/dark mode variants
"""

import colorsys
import logging
import math
from dataclasses import dataclass, field
from typing import List, Tuple, Optional

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class ColorPalette:
    """A complete color palette."""
    name: str = ""
    primary: str = "#1f2937"
    primary_light: str = "#374151"
    primary_dark: str = "#111827"
    secondary: str = "#4b5563"
    secondary_light: str = "#6b7280"
    secondary_dark: str = "#374151"
    accent: str = "#3b82f6"
    accent_light: str = "#60a5fa"
    accent_dark: str = "#2563eb"
    background: str = "#ffffff"
    surface: str = "#f9fafb"
    text: str = "#1f2937"
    text_secondary: str = "#6b7280"
    text_muted: str = "#9ca3af"
    border: str = "#e5e7eb"
    success: str = "#059669"
    warning: str = "#d97706"
    error: str = "#dc2626"
    info: str = "#0284c7"
    # Neutral scale
    neutral_50: str = "#f9fafb"
    neutral_100: str = "#f3f4f6"
    neutral_200: str = "#e5e7eb"
    neutral_300: str = "#d1d5db"
    neutral_400: str = "#9ca3af"
    neutral_500: str = "#6b7280"
    neutral_600: str = "#4b5563"
    neutral_700: str = "#374151"
    neutral_800: str = "#1f2937"
    neutral_900: str = "#111827"


class ColorPaletteGenerator:
    """
    Generates harmonious and accessible color palettes.

    Features:
    - Generate from single brand color
    - Industry-specific palettes
    - Accessibility contrast checking
    - Light/dark mode generation
    - Color harmony algorithms
    """

    # Industry color associations
    INDUSTRY_COLORS = {
        'fashion_apparel': {
            'primary_hues': [0, 30, 330],  # Black, warm neutrals, rose
            'accent_hues': [45, 350, 200],  # Gold, red, teal
            'saturation': 'low',
            'brightness': 'high-contrast'
        },
        'outdoor_apparel': {
            'primary_hues': [120, 90, 30],  # Forest, olive, brown
            'accent_hues': [40, 20, 180],  # Tan, rust, teal
            'saturation': 'medium',
            'brightness': 'natural'
        },
        'food_beverage': {
            'primary_hues': [20, 30, 350],  # Brown, warm, berry
            'accent_hues': [45, 120, 35],  # Gold, herb, cream
            'saturation': 'rich',
            'brightness': 'warm'
        },
        'health_beauty': {
            'primary_hues': [330, 280, 200],  # Rose, lavender, soft blue
            'accent_hues': [45, 150, 350],  # Gold, sage, blush
            'saturation': 'soft',
            'brightness': 'light'
        },
        'electronics_tech': {
            'primary_hues': [220, 250, 180],  # Blue, purple, teal
            'accent_hues': [170, 140, 0],  # Cyan, green, white
            'saturation': 'high',
            'brightness': 'cool'
        },
        'home_garden': {
            'primary_hues': [30, 120, 200],  # Warm brown, sage, slate
            'accent_hues': [45, 90, 350],  # Gold, olive, terracotta
            'saturation': 'medium',
            'brightness': 'warm'
        },
        'promotional_products': {
            'primary_hues': [220, 210, 0],  # Navy, blue, neutral
            'accent_hues': [0, 120, 45],  # Red, green, gold
            'saturation': 'medium',
            'brightness': 'professional'
        },
        'sports_outdoors': {
            'primary_hues': [0, 220, 120],  # Red, blue, green
            'accent_hues': [45, 30, 280],  # Yellow, orange, purple
            'saturation': 'high',
            'brightness': 'vibrant'
        },
        'pets': {
            'primary_hues': [200, 150, 30],  # Blue, teal, warm
            'accent_hues': [35, 350, 120],  # Orange, coral, green
            'saturation': 'friendly',
            'brightness': 'warm'
        },
        'jewelry_accessories': {
            'primary_hues': [0, 30, 280],  # Black, gold, deep purple
            'accent_hues': [45, 350, 200],  # Gold, rose, silver
            'saturation': 'luxe',
            'brightness': 'rich'
        }
    }

    def __init__(self):
        pass

    def generate_from_brand_color(
        self,
        brand_color: str,
        style: str = 'contemporary'
    ) -> ColorPalette:
        """
        Generate a full palette from a single brand color.

        Args:
            brand_color: Hex color string (e.g., '#3b82f6')
            style: Design style (classic, contemporary, bold, elegant)

        Returns:
            Complete ColorPalette
        """
        # Parse the brand color
        h, s, l = self._hex_to_hsl(brand_color)

        palette = ColorPalette(name=f"brand_{brand_color[1:7]}")

        # Primary colors from brand
        palette.primary = brand_color
        palette.primary_light = self._adjust_lightness(brand_color, 0.15)
        palette.primary_dark = self._adjust_lightness(brand_color, -0.15)

        # Generate complementary/secondary
        secondary_h = (h + 30) % 360  # Analogous
        palette.secondary = self._hsl_to_hex(secondary_h, s * 0.7, l)
        palette.secondary_light = self._adjust_lightness(palette.secondary, 0.15)
        palette.secondary_dark = self._adjust_lightness(palette.secondary, -0.15)

        # Generate accent (complementary or triadic)
        if style in ['bold', 'contemporary']:
            accent_h = (h + 180) % 360  # Complementary
        else:
            accent_h = (h + 120) % 360  # Triadic

        accent_s = min(s * 1.2, 1.0)  # Slightly more saturated
        palette.accent = self._hsl_to_hex(accent_h, accent_s, 0.5)
        palette.accent_light = self._adjust_lightness(palette.accent, 0.15)
        palette.accent_dark = self._adjust_lightness(palette.accent, -0.15)

        # Background and surface
        if style == 'elegant':
            palette.background = '#fafafa'
            palette.surface = '#f5f5f5'
        elif style == 'bold':
            palette.background = '#ffffff'
            palette.surface = '#f8f8f8'
        else:
            palette.background = '#ffffff'
            palette.surface = '#f9fafb'

        # Text colors - derive from primary
        palette.text = self._get_readable_text(palette.background)
        palette.text_secondary = '#6b7280'
        palette.text_muted = '#9ca3af'

        # Border
        palette.border = '#e5e7eb'

        # Generate neutral scale
        palette = self._generate_neutral_scale(palette)

        return palette

    def generate_for_industry(
        self,
        industry: str,
        style: str = 'contemporary',
        brand_colors: Optional[List[str]] = None
    ) -> ColorPalette:
        """
        Generate an industry-appropriate palette.

        Args:
            industry: Industry identifier
            style: Design style
            brand_colors: Optional existing brand colors to incorporate

        Returns:
            ColorPalette tailored to the industry
        """
        industry_config = self.INDUSTRY_COLORS.get(industry, {})
        primary_hues = industry_config.get('primary_hues', [220, 0, 0])
        accent_hues = industry_config.get('accent_hues', [180, 45, 0])
        saturation_style = industry_config.get('saturation', 'medium')
        brightness_style = industry_config.get('brightness', 'natural')

        # Determine saturation based on industry
        saturation_map = {
            'low': 0.15,
            'soft': 0.25,
            'friendly': 0.45,
            'medium': 0.5,
            'rich': 0.6,
            'high': 0.7,
            'luxe': 0.4
        }
        base_saturation = saturation_map.get(saturation_style, 0.5)

        # Determine lightness based on brightness style
        brightness_map = {
            'light': 0.65,
            'warm': 0.45,
            'natural': 0.4,
            'professional': 0.35,
            'high-contrast': 0.15,
            'cool': 0.4,
            'vibrant': 0.5,
            'rich': 0.35
        }
        base_lightness = brightness_map.get(brightness_style, 0.4)

        palette = ColorPalette(name=f"{industry}_{style}")

        # Use brand color if provided, otherwise use industry default
        if brand_colors and len(brand_colors) > 0:
            palette.primary = brand_colors[0]
            if len(brand_colors) > 1:
                palette.accent = brand_colors[1]
            else:
                # Generate accent from primary
                h, s, l = self._hex_to_hsl(brand_colors[0])
                accent_h = accent_hues[0]
                palette.accent = self._hsl_to_hex(accent_h, base_saturation * 1.2, 0.5)
        else:
            # Generate from industry hues
            primary_hue = primary_hues[0]
            accent_hue = accent_hues[0]

            palette.primary = self._hsl_to_hex(primary_hue, base_saturation, base_lightness)
            palette.accent = self._hsl_to_hex(accent_hue, base_saturation * 1.2, 0.5)

        # Generate variations
        palette.primary_light = self._adjust_lightness(palette.primary, 0.15)
        palette.primary_dark = self._adjust_lightness(palette.primary, -0.15)

        h, s, l = self._hex_to_hsl(palette.primary)
        secondary_h = (h + 30) % 360
        palette.secondary = self._hsl_to_hex(secondary_h, s * 0.7, l + 0.1)
        palette.secondary_light = self._adjust_lightness(palette.secondary, 0.15)
        palette.secondary_dark = self._adjust_lightness(palette.secondary, -0.15)

        palette.accent_light = self._adjust_lightness(palette.accent, 0.15)
        palette.accent_dark = self._adjust_lightness(palette.accent, -0.15)

        # Background based on industry style
        if brightness_style == 'light':
            palette.background = '#fefefe'
            palette.surface = '#fafafa'
        elif brightness_style in ['warm', 'natural']:
            palette.background = '#fffdf9'
            palette.surface = '#faf8f5'
        else:
            palette.background = '#ffffff'
            palette.surface = '#f9fafb'

        # Text
        palette.text = self._get_readable_text(palette.background)

        # Generate neutral scale
        palette = self._generate_neutral_scale(palette)

        return palette

    def generate_dark_mode(self, palette: ColorPalette) -> ColorPalette:
        """
        Generate dark mode variant of a palette.

        Args:
            palette: Light mode palette

        Returns:
            Dark mode ColorPalette
        """
        dark = ColorPalette(name=f"{palette.name}_dark")

        # Keep brand colors but adjust for dark backgrounds
        dark.primary = self._adjust_lightness(palette.primary, 0.1)
        dark.primary_light = self._adjust_lightness(palette.primary, 0.2)
        dark.primary_dark = palette.primary

        dark.secondary = self._adjust_lightness(palette.secondary, 0.1)
        dark.secondary_light = self._adjust_lightness(palette.secondary, 0.2)
        dark.secondary_dark = palette.secondary

        # Accent stays vibrant
        dark.accent = palette.accent
        dark.accent_light = self._adjust_lightness(palette.accent, 0.15)
        dark.accent_dark = self._adjust_lightness(palette.accent, -0.1)

        # Dark backgrounds
        dark.background = '#0a0a0a'
        dark.surface = '#141414'

        # Light text
        dark.text = '#f5f5f5'
        dark.text_secondary = '#a0a0a0'
        dark.text_muted = '#6b6b6b'

        # Border
        dark.border = '#2d2d2d'

        # Status colors - slightly adjusted for dark mode
        dark.success = '#10b981'
        dark.warning = '#f59e0b'
        dark.error = '#ef4444'
        dark.info = '#0ea5e9'

        # Dark neutral scale
        dark.neutral_50 = '#171717'
        dark.neutral_100 = '#1f1f1f'
        dark.neutral_200 = '#292929'
        dark.neutral_300 = '#3d3d3d'
        dark.neutral_400 = '#525252'
        dark.neutral_500 = '#737373'
        dark.neutral_600 = '#a0a0a0'
        dark.neutral_700 = '#c4c4c4'
        dark.neutral_800 = '#e5e5e5'
        dark.neutral_900 = '#f5f5f5'

        return dark

    def check_contrast(self, foreground: str, background: str) -> Tuple[float, str]:
        """
        Check contrast ratio between two colors.

        Args:
            foreground: Foreground color hex
            background: Background color hex

        Returns:
            Tuple of (contrast ratio, WCAG level)
        """
        lum1 = self._get_luminance(foreground)
        lum2 = self._get_luminance(background)

        lighter = max(lum1, lum2)
        darker = min(lum1, lum2)

        ratio = (lighter + 0.05) / (darker + 0.05)

        if ratio >= 7:
            level = 'AAA'
        elif ratio >= 4.5:
            level = 'AA'
        elif ratio >= 3:
            level = 'AA-large'
        else:
            level = 'Fail'

        return (round(ratio, 2), level)

    def _hex_to_hsl(self, hex_color: str) -> Tuple[float, float, float]:
        """Convert hex to HSL."""
        hex_color = hex_color.lstrip('#')
        r, g, b = tuple(int(hex_color[i:i+2], 16) / 255 for i in (0, 2, 4))
        h, l, s = colorsys.rgb_to_hls(r, g, b)
        return (h * 360, s, l)

    def _hsl_to_hex(self, h: float, s: float, l: float) -> str:
        """Convert HSL to hex."""
        h = h / 360
        s = max(0, min(1, s))
        l = max(0, min(1, l))
        r, g, b = colorsys.hls_to_rgb(h, l, s)
        return '#{:02x}{:02x}{:02x}'.format(
            int(r * 255), int(g * 255), int(b * 255)
        )

    def _adjust_lightness(self, hex_color: str, amount: float) -> str:
        """Adjust the lightness of a color."""
        h, s, l = self._hex_to_hsl(hex_color)
        new_l = max(0, min(1, l + amount))
        return self._hsl_to_hex(h, s, new_l)

    def _get_luminance(self, hex_color: str) -> float:
        """Calculate relative luminance."""
        hex_color = hex_color.lstrip('#')
        r, g, b = tuple(int(hex_color[i:i+2], 16) / 255 for i in (0, 2, 4))

        def adjust(c):
            if c <= 0.03928:
                return c / 12.92
            return ((c + 0.055) / 1.055) ** 2.4

        return 0.2126 * adjust(r) + 0.7152 * adjust(g) + 0.0722 * adjust(b)

    def _get_readable_text(self, background: str) -> str:
        """Get readable text color for a background."""
        luminance = self._get_luminance(background)
        if luminance > 0.5:
            return '#1f2937'  # Dark text
        return '#f9fafb'  # Light text

    def _generate_neutral_scale(self, palette: ColorPalette) -> ColorPalette:
        """Generate neutral color scale."""
        # Derive neutral from primary hue
        h, s, l = self._hex_to_hsl(palette.primary)

        # Very subtle saturation for neutrals
        neutral_s = min(s * 0.1, 0.05)

        palette.neutral_50 = self._hsl_to_hex(h, neutral_s, 0.98)
        palette.neutral_100 = self._hsl_to_hex(h, neutral_s, 0.96)
        palette.neutral_200 = self._hsl_to_hex(h, neutral_s, 0.90)
        palette.neutral_300 = self._hsl_to_hex(h, neutral_s, 0.82)
        palette.neutral_400 = self._hsl_to_hex(h, neutral_s, 0.64)
        palette.neutral_500 = self._hsl_to_hex(h, neutral_s, 0.46)
        palette.neutral_600 = self._hsl_to_hex(h, neutral_s, 0.34)
        palette.neutral_700 = self._hsl_to_hex(h, neutral_s, 0.26)
        palette.neutral_800 = self._hsl_to_hex(h, neutral_s, 0.18)
        palette.neutral_900 = self._hsl_to_hex(h, neutral_s, 0.10)

        return palette

    def generate_css_variables(self, palette: ColorPalette) -> str:
        """Generate CSS custom properties from palette."""
        css = f"""/* Color Palette - {palette.name} */
:root {{
  /* Primary */
  --color-primary: {palette.primary};
  --color-primary-light: {palette.primary_light};
  --color-primary-dark: {palette.primary_dark};

  /* Secondary */
  --color-secondary: {palette.secondary};
  --color-secondary-light: {palette.secondary_light};
  --color-secondary-dark: {palette.secondary_dark};

  /* Accent */
  --color-accent: {palette.accent};
  --color-accent-light: {palette.accent_light};
  --color-accent-dark: {palette.accent_dark};

  /* Background & Surface */
  --color-background: {palette.background};
  --color-surface: {palette.surface};

  /* Text */
  --color-text: {palette.text};
  --color-text-secondary: {palette.text_secondary};
  --color-text-muted: {palette.text_muted};

  /* Border */
  --color-border: {palette.border};

  /* Status */
  --color-success: {palette.success};
  --color-warning: {palette.warning};
  --color-error: {palette.error};
  --color-info: {palette.info};

  /* Neutral Scale */
  --color-neutral-50: {palette.neutral_50};
  --color-neutral-100: {palette.neutral_100};
  --color-neutral-200: {palette.neutral_200};
  --color-neutral-300: {palette.neutral_300};
  --color-neutral-400: {palette.neutral_400};
  --color-neutral-500: {palette.neutral_500};
  --color-neutral-600: {palette.neutral_600};
  --color-neutral-700: {palette.neutral_700};
  --color-neutral-800: {palette.neutral_800};
  --color-neutral-900: {palette.neutral_900};
}}
"""
        return css

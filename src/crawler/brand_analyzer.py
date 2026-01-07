"""
Brand Analyzer Module
Website Redesign System

Detects and extracts brand elements:
- Color palette (primary, secondary, accent, background, text)
- Typography (headings, body, special fonts)
- Visual style (border radius, shadows, spacing)
- Logo detection
- Voice and tone analysis
"""

import colorsys
import logging
import re
from collections import Counter
from dataclasses import dataclass, field
from typing import Optional

from bs4 import BeautifulSoup

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class ColorPalette:
    """Extracted color palette."""
    primary: list = field(default_factory=list)
    secondary: list = field(default_factory=list)
    accent: list = field(default_factory=list)
    background: list = field(default_factory=list)
    text: list = field(default_factory=list)
    all_colors: list = field(default_factory=list)


@dataclass
class Typography:
    """Extracted typography information."""
    heading_fonts: list = field(default_factory=list)
    body_fonts: list = field(default_factory=list)
    font_sizes: dict = field(default_factory=dict)
    line_heights: list = field(default_factory=list)
    font_weights: list = field(default_factory=list)


@dataclass
class VisualStyle:
    """Extracted visual style patterns."""
    border_radius: str = "subtle"  # sharp, subtle, rounded, pill
    shadow_style: str = "subtle"   # none, subtle, medium, dramatic
    spacing_scale: list = field(default_factory=list)
    button_style: dict = field(default_factory=dict)


@dataclass
class LogoInfo:
    """Detected logo information."""
    url: str = ""
    alt_text: str = ""
    width: int = 0
    height: int = 0
    is_svg: bool = False


@dataclass
class VoiceTone:
    """Analyzed voice and tone."""
    formality: str = "neutral"  # formal, casual, professional, playful
    headline_style: list = field(default_factory=list)
    cta_patterns: list = field(default_factory=list)
    common_words: list = field(default_factory=list)


class BrandAnalyzer:
    """
    Analyzes web pages to extract brand elements.

    Extracts:
    - Color palette with categorization
    - Typography patterns
    - Visual style elements
    - Logo detection
    - Voice and tone analysis
    """

    def __init__(self):
        self.color_categories = {
            'primary': [],
            'secondary': [],
            'accent': [],
            'background': [],
            'text': []
        }

    async def analyze(self, pages: list) -> dict:
        """
        Analyze pages to extract brand data.

        Args:
            pages: List of PageData objects

        Returns:
            Dictionary with brand analysis results
        """
        brand_data = {
            'colors': {},
            'typography': {},
            'visual_style': {},
            'logo': {},
            'voice_tone': {}
        }

        if not pages:
            return brand_data

        try:
            # Analyze colors
            brand_data['colors'] = self._analyze_colors(pages)

            # Analyze typography
            brand_data['typography'] = self._analyze_typography(pages)

            # Analyze visual style
            brand_data['visual_style'] = self._analyze_visual_style(pages)

            # Detect logo
            brand_data['logo'] = self._detect_logo(pages)

            # Analyze voice and tone
            brand_data['voice_tone'] = self._analyze_voice_tone(pages)

        except Exception as e:
            logger.error(f"Error analyzing brand: {e}")

        return brand_data

    def _analyze_colors(self, pages: list) -> dict:
        """Extract and categorize colors from pages."""
        all_colors = []
        color_contexts = {
            'background': [],
            'text': [],
            'button': [],
            'link': [],
            'border': []
        }

        for page in pages:
            html = page.html

            # Extract colors from inline styles
            style_colors = self._extract_colors_from_styles(html)
            all_colors.extend(style_colors)

            # Extract from CSS variables
            css_var_colors = self._extract_css_variables(html)
            all_colors.extend(css_var_colors)

            # Categorize by context
            soup = BeautifulSoup(html, 'html.parser')
            self._categorize_colors_by_context(soup, color_contexts)

        # Process and deduplicate colors
        color_counts = Counter(all_colors)
        top_colors = [color for color, _ in color_counts.most_common(20)]

        # Categorize colors
        categorized = self._categorize_colors(top_colors, color_contexts)

        return {
            'palette': categorized,
            'all_colors': top_colors[:10],
            'primary': categorized.get('primary', [])[:3],
            'secondary': categorized.get('secondary', [])[:3],
            'accent': categorized.get('accent', [])[:2],
            'background': categorized.get('background', [])[:3],
            'text': categorized.get('text', [])[:3]
        }

    def _extract_colors_from_styles(self, html: str) -> list:
        """Extract color values from inline styles and style tags."""
        colors = []

        # Hex colors
        hex_pattern = r'#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b'
        for match in re.finditer(hex_pattern, html):
            color = '#' + match.group(1).lower()
            # Expand 3-char hex to 6-char
            if len(color) == 4:
                color = '#' + ''.join(c * 2 for c in color[1:])
            colors.append(color)

        # RGB/RGBA colors
        rgb_pattern = r'rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)'
        for match in re.finditer(rgb_pattern, html):
            r, g, b = int(match.group(1)), int(match.group(2)), int(match.group(3))
            hex_color = '#{:02x}{:02x}{:02x}'.format(r, g, b)
            colors.append(hex_color)

        # HSL colors
        hsl_pattern = r'hsla?\(\s*(\d+)\s*,\s*(\d+)%\s*,\s*(\d+)%'
        for match in re.finditer(hsl_pattern, html):
            h, s, l = int(match.group(1)), int(match.group(2)), int(match.group(3))
            # Convert HSL to RGB to Hex
            r, g, b = colorsys.hls_to_rgb(h / 360, l / 100, s / 100)
            hex_color = '#{:02x}{:02x}{:02x}'.format(int(r * 255), int(g * 255), int(b * 255))
            colors.append(hex_color)

        return colors

    def _extract_css_variables(self, html: str) -> list:
        """Extract colors from CSS custom properties."""
        colors = []

        # Look for :root or CSS variable definitions
        var_pattern = r'--[\w-]+:\s*(#[0-9a-fA-F]{3,6}|rgba?\([^)]+\)|hsla?\([^)]+\))'
        for match in re.finditer(var_pattern, html):
            value = match.group(1)
            if value.startswith('#'):
                colors.append(value.lower())

        return colors

    def _categorize_colors_by_context(self, soup: BeautifulSoup, contexts: dict):
        """Categorize colors based on their usage context."""
        # Background colors
        for el in soup.find_all(style=re.compile(r'background')):
            style = el.get('style', '')
            colors = self._extract_colors_from_styles(style)
            contexts['background'].extend(colors)

        # Text colors
        for el in soup.find_all(['p', 'span', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6']):
            style = el.get('style', '')
            if 'color' in style:
                colors = self._extract_colors_from_styles(style)
                contexts['text'].extend(colors)

        # Button colors
        for el in soup.find_all(['button', 'a'], class_=re.compile(r'btn|button', re.I)):
            style = el.get('style', '')
            colors = self._extract_colors_from_styles(style)
            contexts['button'].extend(colors)

    def _categorize_colors(self, colors: list, contexts: dict) -> dict:
        """Categorize colors into primary, secondary, accent, etc."""
        categorized = {
            'primary': [],
            'secondary': [],
            'accent': [],
            'background': [],
            'text': []
        }

        for color in colors:
            luminance = self._get_luminance(color)
            saturation = self._get_saturation(color)

            # Very light colors -> background
            if luminance > 0.9:
                categorized['background'].append(color)
            # Very dark colors -> text
            elif luminance < 0.15:
                categorized['text'].append(color)
            # Highly saturated -> accent
            elif saturation > 0.7:
                categorized['accent'].append(color)
            # Medium luminance, some saturation -> primary/secondary
            elif saturation > 0.3:
                if not categorized['primary']:
                    categorized['primary'].append(color)
                else:
                    categorized['secondary'].append(color)
            else:
                # Neutral colors
                if luminance > 0.5:
                    categorized['background'].append(color)
                else:
                    categorized['text'].append(color)

        # Use context hints to refine
        if contexts.get('button'):
            # Most common button color is likely primary/accent
            button_colors = Counter(contexts['button']).most_common(1)
            if button_colors:
                top_button = button_colors[0][0]
                if top_button not in categorized['primary']:
                    categorized['accent'].insert(0, top_button)

        return categorized

    def _get_luminance(self, hex_color: str) -> float:
        """Calculate relative luminance of a color."""
        hex_color = hex_color.lstrip('#')
        if len(hex_color) == 3:
            hex_color = ''.join(c * 2 for c in hex_color)
        r, g, b = tuple(int(hex_color[i:i + 2], 16) / 255 for i in (0, 2, 4))
        return 0.299 * r + 0.587 * g + 0.114 * b

    def _get_saturation(self, hex_color: str) -> float:
        """Calculate saturation of a color."""
        hex_color = hex_color.lstrip('#')
        if len(hex_color) == 3:
            hex_color = ''.join(c * 2 for c in hex_color)
        r, g, b = tuple(int(hex_color[i:i + 2], 16) / 255 for i in (0, 2, 4))
        max_c = max(r, g, b)
        min_c = min(r, g, b)
        if max_c == 0:
            return 0
        return (max_c - min_c) / max_c

    def _analyze_typography(self, pages: list) -> dict:
        """Extract typography patterns from pages."""
        fonts = {
            'heading': [],
            'body': []
        }
        sizes = []
        weights = []

        for page in pages:
            html = page.html
            soup = BeautifulSoup(html, 'html.parser')

            # Extract font-family declarations
            font_pattern = r'font-family:\s*([^;}"]+)'
            for match in re.finditer(font_pattern, html, re.I):
                font_stack = match.group(1).strip()
                # Get first font in stack
                first_font = font_stack.split(',')[0].strip().strip('"\'')
                if first_font:
                    fonts['body'].append(first_font)

            # Heading fonts
            for tag in ['h1', 'h2', 'h3']:
                for el in soup.find_all(tag):
                    style = el.get('style', '')
                    font_match = re.search(r'font-family:\s*([^;]+)', style)
                    if font_match:
                        font = font_match.group(1).split(',')[0].strip().strip('"\'')
                        fonts['heading'].append(font)

            # Font sizes
            size_pattern = r'font-size:\s*(\d+(?:\.\d+)?)(px|rem|em)'
            for match in re.finditer(size_pattern, html):
                size = float(match.group(1))
                unit = match.group(2)
                # Normalize to px (rough conversion)
                if unit == 'rem':
                    size *= 16
                elif unit == 'em':
                    size *= 16
                sizes.append(int(size))

            # Font weights
            weight_pattern = r'font-weight:\s*(\d+|bold|normal|light)'
            for match in re.finditer(weight_pattern, html):
                weight = match.group(1)
                if weight == 'bold':
                    weight = '700'
                elif weight == 'normal':
                    weight = '400'
                elif weight == 'light':
                    weight = '300'
                weights.append(weight)

        # Process results
        heading_fonts = Counter(fonts['heading']).most_common(3)
        body_fonts = Counter(fonts['body']).most_common(3)
        common_weights = Counter(weights).most_common(5)

        # Build size scale
        size_counts = Counter(sizes)
        size_scale = sorted([s for s, c in size_counts.most_common(10)])

        return {
            'heading_fonts': [f[0] for f in heading_fonts],
            'body_fonts': [f[0] for f in body_fonts],
            'primary_heading_font': heading_fonts[0][0] if heading_fonts else '',
            'primary_body_font': body_fonts[0][0] if body_fonts else '',
            'size_scale': size_scale,
            'weights_used': [w[0] for w in common_weights]
        }

    def _analyze_visual_style(self, pages: list) -> dict:
        """Analyze visual style patterns."""
        border_radii = []
        shadows = []
        paddings = []

        for page in pages:
            html = page.html

            # Border radius
            radius_pattern = r'border-radius:\s*(\d+)px'
            for match in re.finditer(radius_pattern, html):
                border_radii.append(int(match.group(1)))

            # Box shadows
            shadow_pattern = r'box-shadow:\s*([^;}"]+)'
            for match in re.finditer(shadow_pattern, html):
                shadow = match.group(1)
                if 'none' not in shadow.lower():
                    # Extract blur radius
                    blur_match = re.search(r'\d+px\s+\d+px\s+(\d+)px', shadow)
                    if blur_match:
                        shadows.append(int(blur_match.group(1)))

            # Padding patterns
            padding_pattern = r'padding:\s*(\d+)px'
            for match in re.finditer(padding_pattern, html):
                paddings.append(int(match.group(1)))

        # Classify border radius style
        avg_radius = sum(border_radii) / len(border_radii) if border_radii else 4
        if avg_radius <= 2:
            radius_style = 'sharp'
        elif avg_radius <= 8:
            radius_style = 'subtle'
        elif avg_radius <= 16:
            radius_style = 'rounded'
        else:
            radius_style = 'pill'

        # Classify shadow style
        avg_shadow = sum(shadows) / len(shadows) if shadows else 4
        if avg_shadow == 0 or not shadows:
            shadow_style = 'none'
        elif avg_shadow <= 4:
            shadow_style = 'subtle'
        elif avg_shadow <= 16:
            shadow_style = 'medium'
        else:
            shadow_style = 'dramatic'

        # Detect spacing scale
        padding_counts = Counter(paddings)
        spacing_scale = sorted([p for p, _ in padding_counts.most_common(8)])

        return {
            'border_radius': radius_style,
            'border_radius_values': sorted(set(border_radii))[:5],
            'shadow_style': shadow_style,
            'spacing_scale': spacing_scale,
            'common_padding': padding_counts.most_common(3)
        }

    def _detect_logo(self, pages: list) -> dict:
        """Detect logo from pages."""
        logo_candidates = []

        # Logo selectors to try
        logo_selectors = [
            'header a[href="/"] img',
            'header .logo img',
            '.site-logo img',
            '[class*="logo"] img',
            'header svg',
            'a.logo img',
            '#logo img'
        ]

        for page in pages[:3]:  # Focus on first few pages
            soup = BeautifulSoup(page.html, 'html.parser')

            for selector in logo_selectors:
                try:
                    elements = soup.select(selector)
                    for el in elements:
                        if el.name == 'img':
                            logo_candidates.append({
                                'url': el.get('src', ''),
                                'alt': el.get('alt', ''),
                                'is_svg': '.svg' in el.get('src', '').lower()
                            })
                        elif el.name == 'svg':
                            # SVG inline
                            logo_candidates.append({
                                'url': '',
                                'alt': el.get('aria-label', ''),
                                'is_svg': True,
                                'inline': True
                            })
                except Exception:
                    continue

        # Return best candidate
        if logo_candidates:
            # Prefer SVG logos
            svg_logos = [l for l in logo_candidates if l.get('is_svg')]
            if svg_logos:
                return svg_logos[0]
            return logo_candidates[0]

        return {}

    def _analyze_voice_tone(self, pages: list) -> dict:
        """Analyze voice and tone from content."""
        headlines = []
        ctas = []
        all_text = []

        formality_scores = {
            'formal': 0,
            'casual': 0,
            'professional': 0,
            'playful': 0
        }

        formal_words = ['discover', 'explore', 'experience', 'premium', 'exclusive', 'curated', 'exceptional']
        casual_words = ['hey', 'awesome', 'cool', 'check out', 'grab', 'get', "let's", 'love']
        professional_words = ['solutions', 'services', 'expertise', 'quality', 'professional', 'trusted']
        playful_words = ['fun', 'amazing', 'wow', 'yay', 'excited', '!']

        for page in pages:
            soup = BeautifulSoup(page.html, 'html.parser')

            # Extract headlines
            for tag in ['h1', 'h2']:
                for el in soup.find_all(tag):
                    text = el.get_text(strip=True)
                    if text:
                        headlines.append(text)

            # Extract CTAs
            for el in soup.find_all(['a', 'button'], class_=re.compile(r'btn|cta|button', re.I)):
                text = el.get_text(strip=True)
                if text and len(text) < 50:
                    ctas.append(text)

            # Get body text
            text = page.text_content.lower() if hasattr(page, 'text_content') else ''
            all_text.append(text)

        # Analyze formality
        combined_text = ' '.join(all_text).lower()

        for word in formal_words:
            if word in combined_text:
                formality_scores['formal'] += 1

        for word in casual_words:
            if word in combined_text:
                formality_scores['casual'] += 1

        for word in professional_words:
            if word in combined_text:
                formality_scores['professional'] += 1

        for word in playful_words:
            if word in combined_text:
                formality_scores['playful'] += 1

        # Determine dominant tone
        dominant_tone = max(formality_scores, key=formality_scores.get)
        if formality_scores[dominant_tone] == 0:
            dominant_tone = 'neutral'

        # Extract common CTA patterns
        cta_patterns = Counter(ctas).most_common(5)

        return {
            'formality': dominant_tone,
            'formality_scores': formality_scores,
            'sample_headlines': headlines[:5],
            'cta_patterns': [c[0] for c in cta_patterns],
            'headline_count': len(headlines)
        }


async def main():
    """Test the brand analyzer."""
    import argparse
    import json

    parser = argparse.ArgumentParser(description='Analyze brand from crawl data')
    parser.add_argument('--input', '-i', required=True, help='Path to crawl_result.json')
    parser.add_argument('--output', '-o', help='Output file for brand analysis')

    args = parser.parse_args()

    # Load crawl data
    with open(args.input) as f:
        crawl_data = json.load(f)

    # Create mock page objects
    class MockPage:
        def __init__(self, data):
            self.html = data.get('html', '')
            self.text_content = data.get('text_content', '')

    # Note: This requires full HTML which may not be in summary JSON
    print("Brand analyzer ready. Use with full crawl data that includes HTML.")


if __name__ == '__main__':
    import asyncio
    asyncio.run(main())

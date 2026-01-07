"""
Font Pairing Engine
Website Redesign System

Provides intelligent font pairing recommendations:
- Complementary heading/body combinations
- Industry-appropriate selections
- Google Fonts integration
- Fallback stacks
"""

import logging
from dataclasses import dataclass, field
from typing import List, Optional, Tuple

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class FontPairing:
    """A font pairing recommendation."""
    heading: str
    body: str
    heading_weights: List[str] = field(default_factory=lambda: ['600', '700'])
    body_weights: List[str] = field(default_factory=lambda: ['400', '500', '600'])
    category: str = ""  # serif, sans-serif, display, etc.
    mood: str = ""  # elegant, modern, friendly, etc.
    google_fonts_url: str = ""
    fallback_stack: dict = field(default_factory=dict)


class FontPairingEngine:
    """
    Recommends complementary font pairings.

    Features:
    - Curated pairing database
    - Industry-specific recommendations
    - Style-based filtering
    - Google Fonts URL generation
    """

    # Curated font pairings organized by mood/style
    FONT_PAIRINGS = {
        'elegant': [
            {
                'heading': 'Playfair Display',
                'body': 'Source Sans Pro',
                'heading_weights': ['400', '600', '700'],
                'body_weights': ['400', '600'],
                'category': 'serif-sans',
                'mood': 'elegant',
                'description': 'Classic elegance with modern readability'
            },
            {
                'heading': 'Cormorant Garamond',
                'body': 'Proza Libre',
                'heading_weights': ['400', '500', '600'],
                'body_weights': ['400', '500'],
                'category': 'serif-sans',
                'mood': 'elegant',
                'description': 'Refined and sophisticated'
            },
            {
                'heading': 'Libre Baskerville',
                'body': 'Montserrat',
                'heading_weights': ['400', '700'],
                'body_weights': ['400', '500', '600'],
                'category': 'serif-sans',
                'mood': 'elegant',
                'description': 'Timeless with geometric body'
            },
            {
                'heading': 'DM Serif Display',
                'body': 'DM Sans',
                'heading_weights': ['400'],
                'body_weights': ['400', '500', '700'],
                'category': 'serif-sans',
                'mood': 'elegant',
                'description': 'Cohesive DM family pairing'
            }
        ],
        'modern': [
            {
                'heading': 'Inter',
                'body': 'Inter',
                'heading_weights': ['600', '700', '800'],
                'body_weights': ['400', '500'],
                'category': 'sans-sans',
                'mood': 'modern',
                'description': 'Clean, versatile, highly readable'
            },
            {
                'heading': 'Space Grotesk',
                'body': 'Inter',
                'heading_weights': ['500', '600', '700'],
                'body_weights': ['400', '500'],
                'category': 'sans-sans',
                'mood': 'modern',
                'description': 'Geometric modern with readable body'
            },
            {
                'heading': 'Outfit',
                'body': 'Work Sans',
                'heading_weights': ['500', '600', '700'],
                'body_weights': ['400', '500'],
                'category': 'sans-sans',
                'mood': 'modern',
                'description': 'Fresh and contemporary'
            },
            {
                'heading': 'Plus Jakarta Sans',
                'body': 'Plus Jakarta Sans',
                'heading_weights': ['600', '700', '800'],
                'body_weights': ['400', '500'],
                'category': 'sans-sans',
                'mood': 'modern',
                'description': 'Geometric with personality'
            }
        ],
        'bold': [
            {
                'heading': 'Bebas Neue',
                'body': 'Open Sans',
                'heading_weights': ['400'],
                'body_weights': ['400', '600'],
                'category': 'display-sans',
                'mood': 'bold',
                'description': 'Strong headlines with neutral body'
            },
            {
                'heading': 'Oswald',
                'body': 'Source Sans Pro',
                'heading_weights': ['500', '600', '700'],
                'body_weights': ['400', '600'],
                'category': 'condensed-sans',
                'mood': 'bold',
                'description': 'Condensed impact with clarity'
            },
            {
                'heading': 'Anton',
                'body': 'Roboto',
                'heading_weights': ['400'],
                'body_weights': ['400', '500'],
                'category': 'display-sans',
                'mood': 'bold',
                'description': 'Maximum impact headlines'
            },
            {
                'heading': 'Barlow Condensed',
                'body': 'Barlow',
                'heading_weights': ['600', '700', '800'],
                'body_weights': ['400', '500'],
                'category': 'condensed-sans',
                'mood': 'bold',
                'description': 'Athletic and dynamic'
            }
        ],
        'friendly': [
            {
                'heading': 'Nunito',
                'body': 'Nunito Sans',
                'heading_weights': ['600', '700', '800'],
                'body_weights': ['400', '600'],
                'category': 'rounded-sans',
                'mood': 'friendly',
                'description': 'Warm and approachable'
            },
            {
                'heading': 'Quicksand',
                'body': 'Open Sans',
                'heading_weights': ['500', '600', '700'],
                'body_weights': ['400', '600'],
                'category': 'rounded-sans',
                'mood': 'friendly',
                'description': 'Soft and welcoming'
            },
            {
                'heading': 'Poppins',
                'body': 'Inter',
                'heading_weights': ['500', '600', '700'],
                'body_weights': ['400', '500'],
                'category': 'geometric-sans',
                'mood': 'friendly',
                'description': 'Modern friendly'
            },
            {
                'heading': 'Comfortaa',
                'body': 'Lato',
                'heading_weights': ['500', '600', '700'],
                'body_weights': ['400'],
                'category': 'rounded-sans',
                'mood': 'friendly',
                'description': 'Playful and readable'
            }
        ],
        'professional': [
            {
                'heading': 'Raleway',
                'body': 'Open Sans',
                'heading_weights': ['500', '600', '700'],
                'body_weights': ['400', '600'],
                'category': 'sans-sans',
                'mood': 'professional',
                'description': 'Corporate elegance'
            },
            {
                'heading': 'Montserrat',
                'body': 'Source Sans Pro',
                'heading_weights': ['500', '600', '700'],
                'body_weights': ['400', '600'],
                'category': 'geometric-sans',
                'mood': 'professional',
                'description': 'Versatile professional'
            },
            {
                'heading': 'IBM Plex Sans',
                'body': 'IBM Plex Sans',
                'heading_weights': ['500', '600', '700'],
                'body_weights': ['400', '500'],
                'category': 'sans-sans',
                'mood': 'professional',
                'description': 'Technical and precise'
            },
            {
                'heading': 'Rubik',
                'body': 'Roboto',
                'heading_weights': ['500', '600', '700'],
                'body_weights': ['400', '500'],
                'category': 'sans-sans',
                'mood': 'professional',
                'description': 'Slightly rounded professional'
            }
        ],
        'luxury': [
            {
                'heading': 'Bodoni Moda',
                'body': 'Jost',
                'heading_weights': ['400', '500', '600'],
                'body_weights': ['400', '500'],
                'category': 'serif-sans',
                'mood': 'luxury',
                'description': 'High fashion editorial'
            },
            {
                'heading': 'Tenor Sans',
                'body': 'DM Sans',
                'heading_weights': ['400'],
                'body_weights': ['400', '500'],
                'category': 'sans-sans',
                'mood': 'luxury',
                'description': 'Understated luxury'
            },
            {
                'heading': 'Cormorant',
                'body': 'Fira Sans',
                'heading_weights': ['400', '500', '600'],
                'body_weights': ['400', '500'],
                'category': 'serif-sans',
                'mood': 'luxury',
                'description': 'French elegance'
            },
            {
                'heading': 'Fraunces',
                'body': 'Commissioner',
                'heading_weights': ['400', '500', '600'],
                'body_weights': ['400', '500'],
                'category': 'serif-sans',
                'mood': 'luxury',
                'description': 'Contemporary luxury'
            }
        ]
    }

    # Industry to mood mapping
    INDUSTRY_MOODS = {
        'fashion_apparel': ['elegant', 'luxury', 'bold'],
        'outdoor_apparel': ['bold', 'professional'],
        'food_beverage': ['friendly', 'elegant'],
        'health_beauty': ['elegant', 'luxury', 'modern'],
        'electronics_tech': ['modern', 'professional'],
        'home_garden': ['friendly', 'elegant', 'professional'],
        'promotional_products': ['professional', 'friendly'],
        'sports_outdoors': ['bold', 'professional'],
        'pets': ['friendly'],
        'jewelry_accessories': ['luxury', 'elegant']
    }

    def __init__(self):
        self.all_pairings = self._flatten_pairings()

    def _flatten_pairings(self) -> List[dict]:
        """Flatten all pairings into a single list."""
        pairings = []
        for mood, items in self.FONT_PAIRINGS.items():
            for item in items:
                pairing = item.copy()
                pairing['mood'] = mood
                pairings.append(pairing)
        return pairings

    def get_pairings_for_industry(
        self,
        industry: str,
        count: int = 3
    ) -> List[FontPairing]:
        """
        Get font pairings suitable for an industry.

        Args:
            industry: Industry identifier
            count: Number of pairings to return

        Returns:
            List of FontPairing objects
        """
        moods = self.INDUSTRY_MOODS.get(industry, ['modern', 'professional'])
        pairings = []

        for mood in moods:
            mood_pairings = self.FONT_PAIRINGS.get(mood, [])
            for p in mood_pairings:
                if len(pairings) >= count:
                    break
                pairings.append(self._create_font_pairing(p))

            if len(pairings) >= count:
                break

        # Fill with modern fallbacks if needed
        if len(pairings) < count:
            modern = self.FONT_PAIRINGS.get('modern', [])
            for p in modern:
                if len(pairings) >= count:
                    break
                fp = self._create_font_pairing(p)
                if fp not in pairings:
                    pairings.append(fp)

        return pairings[:count]

    def get_pairings_by_mood(
        self,
        mood: str,
        count: int = 3
    ) -> List[FontPairing]:
        """
        Get font pairings by mood/style.

        Args:
            mood: Mood identifier (elegant, modern, bold, etc.)
            count: Number of pairings to return

        Returns:
            List of FontPairing objects
        """
        mood_pairings = self.FONT_PAIRINGS.get(mood, [])
        return [self._create_font_pairing(p) for p in mood_pairings[:count]]

    def _create_font_pairing(self, data: dict) -> FontPairing:
        """Create a FontPairing object from dictionary data."""
        pairing = FontPairing(
            heading=data['heading'],
            body=data['body'],
            heading_weights=data.get('heading_weights', ['600', '700']),
            body_weights=data.get('body_weights', ['400', '500']),
            category=data.get('category', ''),
            mood=data.get('mood', '')
        )

        # Generate Google Fonts URL
        pairing.google_fonts_url = self._generate_google_fonts_url(pairing)

        # Generate fallback stacks
        pairing.fallback_stack = self._generate_fallback_stack(pairing)

        return pairing

    def _generate_google_fonts_url(self, pairing: FontPairing) -> str:
        """Generate Google Fonts embed URL."""
        base_url = "https://fonts.googleapis.com/css2"

        # Format font family strings
        families = []

        # Heading font
        heading_weights = ':wght@' + ';'.join(pairing.heading_weights)
        heading_family = pairing.heading.replace(' ', '+') + heading_weights
        families.append(f"family={heading_family}")

        # Body font (if different)
        if pairing.body != pairing.heading:
            body_weights = ':wght@' + ';'.join(pairing.body_weights)
            body_family = pairing.body.replace(' ', '+') + body_weights
            families.append(f"family={body_family}")

        url = f"{base_url}?{'&'.join(families)}&display=swap"
        return url

    def _generate_fallback_stack(self, pairing: FontPairing) -> dict:
        """Generate CSS fallback font stacks."""
        # Determine category for fallbacks
        serif_fonts = ['Playfair Display', 'Cormorant', 'Libre Baskerville',
                       'DM Serif Display', 'Bodoni Moda', 'Fraunces', 'Lora',
                       'Merriweather']

        heading_fallback = (
            "Georgia, 'Times New Roman', serif"
            if pairing.heading in serif_fonts
            else "-apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif"
        )

        body_fallback = (
            "Georgia, 'Times New Roman', serif"
            if pairing.body in serif_fonts
            else "-apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif"
        )

        return {
            'heading': f"'{pairing.heading}', {heading_fallback}",
            'body': f"'{pairing.body}', {body_fallback}"
        }

    def suggest_pairing_for_brand(
        self,
        existing_font: str,
        font_type: str = 'heading'
    ) -> List[FontPairing]:
        """
        Suggest complementary fonts for an existing brand font.

        Args:
            existing_font: The font already in use
            font_type: Whether it's a 'heading' or 'body' font

        Returns:
            List of suggested pairings
        """
        suggestions = []

        # Find pairings that use this font
        for pairing_data in self.all_pairings:
            if font_type == 'heading':
                if pairing_data['heading'].lower() == existing_font.lower():
                    suggestions.append(self._create_font_pairing(pairing_data))
            else:
                if pairing_data['body'].lower() == existing_font.lower():
                    suggestions.append(self._create_font_pairing(pairing_data))

        # If no direct matches, suggest based on style similarity
        if not suggestions:
            # Default to modern professional pairings
            suggestions = self.get_pairings_by_mood('modern', 3)

        return suggestions[:3]

    def get_typography_scale(
        self,
        base_size: int = 16,
        scale_name: str = 'major-third'
    ) -> dict:
        """
        Generate a typography scale.

        Args:
            base_size: Base font size in pixels
            scale_name: Scale ratio name

        Returns:
            Dictionary with size scale
        """
        scales = {
            'minor-second': 1.067,
            'major-second': 1.125,
            'minor-third': 1.2,
            'major-third': 1.25,
            'perfect-fourth': 1.333,
            'augmented-fourth': 1.414,
            'perfect-fifth': 1.5,
            'golden-ratio': 1.618
        }

        ratio = scales.get(scale_name, 1.25)

        # Generate scale
        scale = {
            'xs': round(base_size / (ratio ** 2)),
            'sm': round(base_size / ratio),
            'base': base_size,
            'lg': round(base_size * ratio),
            'xl': round(base_size * (ratio ** 2)),
            '2xl': round(base_size * (ratio ** 3)),
            '3xl': round(base_size * (ratio ** 4)),
            '4xl': round(base_size * (ratio ** 5)),
            '5xl': round(base_size * (ratio ** 6))
        }

        return {
            'scale': scale,
            'ratio': ratio,
            'ratio_name': scale_name,
            'base_size': base_size
        }

    def generate_css(self, pairing: FontPairing, scale_name: str = 'major-third') -> str:
        """
        Generate CSS for a font pairing.

        Args:
            pairing: FontPairing object
            scale_name: Typography scale to use

        Returns:
            CSS string
        """
        scale = self.get_typography_scale(16, scale_name)

        css = f"""/* Typography - {pairing.heading} + {pairing.body} */
@import url('{pairing.google_fonts_url}');

:root {{
  /* Font Families */
  --font-heading: {pairing.fallback_stack['heading']};
  --font-body: {pairing.fallback_stack['body']};

  /* Font Sizes */
  --text-xs: {scale['scale']['xs']}px;
  --text-sm: {scale['scale']['sm']}px;
  --text-base: {scale['scale']['base']}px;
  --text-lg: {scale['scale']['lg']}px;
  --text-xl: {scale['scale']['xl']}px;
  --text-2xl: {scale['scale']['2xl']}px;
  --text-3xl: {scale['scale']['3xl']}px;
  --text-4xl: {scale['scale']['4xl']}px;
  --text-5xl: {scale['scale']['5xl']}px;

  /* Font Weights */
  --font-normal: 400;
  --font-medium: 500;
  --font-semibold: 600;
  --font-bold: 700;

  /* Line Heights */
  --leading-tight: 1.2;
  --leading-normal: 1.5;
  --leading-relaxed: 1.625;
  --leading-loose: 1.75;
}}

body {{
  font-family: var(--font-body);
  font-size: var(--text-base);
  line-height: var(--leading-relaxed);
  font-weight: var(--font-normal);
}}

h1, h2, h3, h4, h5, h6 {{
  font-family: var(--font-heading);
  line-height: var(--leading-tight);
  font-weight: var(--font-bold);
}}

h1 {{ font-size: var(--text-4xl); }}
h2 {{ font-size: var(--text-3xl); }}
h3 {{ font-size: var(--text-2xl); }}
h4 {{ font-size: var(--text-xl); }}
h5 {{ font-size: var(--text-lg); }}
h6 {{ font-size: var(--text-base); font-weight: var(--font-semibold); }}
"""
        return css

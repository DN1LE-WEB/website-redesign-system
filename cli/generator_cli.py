"""
Generator CLI Module
Website Redesign System

Command-line interface for design generation.
"""

import json
import logging
from pathlib import Path
from typing import Dict, Any, Optional, List
from datetime import datetime
import uuid

logger = logging.getLogger(__name__)


def generate_designs(
    input_path: str,
    output_dir: str,
    variations: int = 3,
    style: Optional[str] = None,
    mobile_first: bool = True,
    dark_mode: bool = False,
    industry: Optional[str] = None
) -> Dict[str, Any]:
    """
    Generate design variations from crawled data.

    Args:
        input_path: Path to crawled data
        output_dir: Output directory for designs
        variations: Number of variations to generate
        style: Design style preference
        mobile_first: Prioritize mobile-first design
        dark_mode: Include dark mode variant
        industry: Override detected industry

    Returns:
        Result dictionary with generated variations
    """
    try:
        # Load crawl data
        input_data = _load_crawl_data(input_path)

        if not input_data:
            return {
                'success': False,
                'error': f'Could not load data from {input_path}'
            }

        # Create output directory
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        # Detect or use provided industry
        detected_industry = industry or input_data.get('industry') or _detect_industry(input_data)

        # Get brand data
        brand_data = input_data.get('brand', {})

        # Generate variations
        generated_variations = []

        try:
            from src.generator import RemixEngine, ThemeGenerator, LayoutEngine

            remix_engine = RemixEngine()
            theme_generator = ThemeGenerator()
            layout_engine = LayoutEngine()

            for i in range(variations):
                var_id = f"variation-{uuid.uuid4().hex[:8]}"
                var_path = output_path / var_id

                # Generate theme variation
                theme = theme_generator.generate(
                    brand_data=brand_data,
                    industry=detected_industry,
                    style=style or _get_style_for_variation(i),
                    variation_index=i
                )

                # Generate layouts
                layouts = layout_engine.generate_all_layouts(
                    theme=theme,
                    mobile_first=mobile_first
                )

                # Create variation
                variation = remix_engine.create_variation(
                    theme=theme,
                    layouts=layouts,
                    content=input_data.get('content', {}),
                    products=input_data.get('products', [])
                )

                # Save variation
                var_path.mkdir(parents=True, exist_ok=True)
                _save_variation(variation, var_path)

                generated_variations.append({
                    'id': var_id,
                    'name': variation.name,
                    'style': variation.theme.style,
                    'path': str(var_path)
                })

        except ImportError:
            logger.warning("Generator modules not available. Using mock generation.")
            generated_variations = _mock_generate(
                input_data, output_path, variations, style, detected_industry
            )

        # Save generation metadata
        metadata = {
            'generated_at': datetime.now().isoformat(),
            'source': input_path,
            'industry': detected_industry,
            'variations_count': len(generated_variations),
            'variations': generated_variations,
            'settings': {
                'style': style,
                'mobile_first': mobile_first,
                'dark_mode': dark_mode
            }
        }

        with open(output_path / 'generation_meta.json', 'w') as f:
            json.dump(metadata, f, indent=2)

        return {
            'success': True,
            'output_path': str(output_path),
            'variations': generated_variations,
            'industry': detected_industry
        }

    except Exception as e:
        logger.error(f"Generation failed: {e}")
        return {
            'success': False,
            'error': str(e)
        }


def _load_crawl_data(input_path: str) -> Optional[Dict]:
    """Load crawl data from path."""
    path = Path(input_path)

    # Check for crawl_data.json
    if path.is_dir():
        data_file = path / 'crawl_data.json'
    else:
        data_file = path

    if not data_file.exists():
        logger.error(f"Data file not found: {data_file}")
        return None

    with open(data_file) as f:
        return json.load(f)


def _detect_industry(data: Dict) -> str:
    """Detect industry from crawl data."""
    content = json.dumps(data).lower()

    industry_keywords = {
        'fashion': ['clothing', 'apparel', 'fashion', 'wear', 'style', 'outfit'],
        'outdoor': ['outdoor', 'hiking', 'camping', 'adventure', 'trail', 'mountain'],
        'food_beverage': ['food', 'coffee', 'tea', 'beverage', 'restaurant', 'organic'],
        'beauty': ['beauty', 'skincare', 'cosmetic', 'makeup', 'wellness'],
        'electronics': ['electronic', 'tech', 'gadget', 'device', 'computer'],
        'home': ['home', 'furniture', 'decor', 'interior', 'living'],
        'promotional': ['promotional', 'custom', 'branded', 'corporate', 'logo']
    }

    scores = {}
    for industry, keywords in industry_keywords.items():
        score = sum(1 for kw in keywords if kw in content)
        scores[industry] = score

    if max(scores.values()) > 0:
        return max(scores, key=scores.get)

    return 'general'


def _get_style_for_variation(index: int) -> str:
    """Get style for variation index."""
    styles = ['contemporary', 'classic', 'bold', 'elegant', 'minimal']
    return styles[index % len(styles)]


def _save_variation(variation, path: Path):
    """Save variation data to path."""
    # Save variation metadata
    var_data = {
        'id': variation.id,
        'name': variation.name,
        'description': variation.description,
        'theme': {
            'name': variation.theme.name,
            'style': variation.theme.style,
            'industry': variation.theme.industry,
            'colors': variation.theme.colors.__dict__ if variation.theme.colors else {},
            'fonts': variation.theme.fonts.__dict__ if variation.theme.fonts else {}
        },
        'preview_settings': variation.preview_settings
    }

    with open(path / 'variation.json', 'w') as f:
        json.dump(var_data, f, indent=2, default=str)


def _mock_generate(
    input_data: Dict,
    output_path: Path,
    count: int,
    style: Optional[str],
    industry: str
) -> List[Dict]:
    """Generate mock variations when modules aren't available."""
    brand = input_data.get('brand', {})
    colors = brand.get('colors', {})

    variation_configs = [
        {
            'name': 'Modern Professional',
            'style': 'Contemporary',
            'colors': {
                'primary': colors.get('primary', '#1a1a1a'),
                'secondary': colors.get('secondary', '#6b7280'),
                'accent': '#3b82f6',
                'background': '#ffffff',
                'text': '#1f2937'
            }
        },
        {
            'name': 'Bold & Dynamic',
            'style': 'Bold',
            'colors': {
                'primary': '#dc2626',
                'secondary': '#1f2937',
                'accent': '#f59e0b',
                'background': '#ffffff',
                'text': '#1f2937'
            }
        },
        {
            'name': 'Classic Elegance',
            'style': 'Classic',
            'colors': {
                'primary': '#1e3a5f',
                'secondary': '#94a3b8',
                'accent': '#c9a959',
                'background': '#faf8f5',
                'text': '#1e3a5f'
            }
        },
        {
            'name': 'Minimal Clean',
            'style': 'Minimal',
            'colors': {
                'primary': '#111827',
                'secondary': '#9ca3af',
                'accent': '#10b981',
                'background': '#f9fafb',
                'text': '#111827'
            }
        },
        {
            'name': 'Warm & Inviting',
            'style': 'Elegant',
            'colors': {
                'primary': '#78350f',
                'secondary': '#a16207',
                'accent': '#d97706',
                'background': '#fffbeb',
                'text': '#451a03'
            }
        }
    ]

    generated = []

    for i in range(min(count, len(variation_configs))):
        var_id = f"variation-{uuid.uuid4().hex[:8]}"
        var_path = output_path / var_id
        var_path.mkdir(parents=True, exist_ok=True)

        config = variation_configs[i]

        # Create variation data
        var_data = {
            'id': var_id,
            'name': config['name'],
            'description': f"A {config['style'].lower()} design variation for {industry} industry",
            'style': config['style'],
            'industry': industry,
            'colors': config['colors'],
            'typography': {
                'heading': 'Inter',
                'body': 'Inter'
            },
            'created_at': datetime.now().isoformat()
        }

        # Save variation
        with open(var_path / 'variation.json', 'w') as f:
            json.dump(var_data, f, indent=2)

        generated.append({
            'id': var_id,
            'name': config['name'],
            'style': config['style'],
            'path': str(var_path)
        })

        logger.info(f"Generated variation: {config['name']}")

    return generated

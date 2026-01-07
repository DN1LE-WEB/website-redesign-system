"""
Industry Detector Module
Website Redesign System

Analyzes website content to determine the business industry
and select appropriate design themes.
"""

import logging
import re
from collections import Counter
from dataclasses import dataclass, field
from typing import Optional

import yaml

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class IndustryMatch:
    """Result of industry detection."""
    industry: str
    confidence: float
    matched_keywords: list = field(default_factory=list)
    theme_recommendations: dict = field(default_factory=dict)


class IndustryDetector:
    """
    Detects business industry from website content.

    Uses keyword analysis, product categorization,
    and content patterns to identify the industry.
    """

    # Industry keyword mappings
    INDUSTRY_KEYWORDS = {
        'fashion_apparel': {
            'keywords': [
                'clothing', 'fashion', 'apparel', 'dress', 'shirt', 'pants',
                'jeans', 'shoes', 'boots', 'sneakers', 'accessories', 'jewelry',
                'handbag', 'purse', 'watch', 'sunglasses', 'outfit', 'style',
                'wear', 'wardrobe', 'collection', 'designer', 'boutique',
                'mens', 'womens', 'kids', 'size', 'fit', 'cotton', 'silk',
                'leather', 'denim', 'casual', 'formal'
            ],
            'weight': 1.0
        },
        'outdoor_apparel': {
            'keywords': [
                'outdoor', 'camping', 'hiking', 'adventure', 'gear', 'trail',
                'wilderness', 'backpack', 'tent', 'sleeping bag', 'jacket',
                'waterproof', 'breathable', 'gore-tex', 'fleece', 'layering',
                'expedition', 'climbing', 'mountaineering', 'trekking',
                'nature', 'explore', 'rugged', 'durable', 'weather'
            ],
            'weight': 1.2
        },
        'food_beverage': {
            'keywords': [
                'food', 'coffee', 'tea', 'restaurant', 'bakery', 'gourmet',
                'organic', 'fresh', 'ingredients', 'recipe', 'taste', 'flavor',
                'artisan', 'handcrafted', 'roasted', 'brewed', 'chocolate',
                'snack', 'meal', 'drink', 'beverage', 'wine', 'beer', 'spirits',
                'farm', 'local', 'sustainable', 'vegan', 'gluten-free'
            ],
            'weight': 1.0
        },
        'health_beauty': {
            'keywords': [
                'skincare', 'beauty', 'cosmetics', 'wellness', 'spa', 'natural',
                'organic', 'serum', 'moisturizer', 'cleanser', 'mask', 'cream',
                'makeup', 'lipstick', 'foundation', 'mascara', 'hair', 'shampoo',
                'conditioner', 'fragrance', 'perfume', 'self-care', 'glow',
                'radiant', 'anti-aging', 'hydrating', 'nourishing'
            ],
            'weight': 1.0
        },
        'electronics_tech': {
            'keywords': [
                'electronics', 'tech', 'technology', 'gadget', 'computer', 'phone',
                'device', 'smart', 'wireless', 'bluetooth', 'usb', 'charger',
                'battery', 'screen', 'display', 'speaker', 'headphones', 'camera',
                'laptop', 'tablet', 'gaming', 'console', 'accessories', 'cable',
                'adapter', 'digital', 'innovation', 'specs', 'performance'
            ],
            'weight': 1.0
        },
        'home_garden': {
            'keywords': [
                'home', 'furniture', 'decor', 'garden', 'interior', 'living',
                'kitchen', 'bedroom', 'bathroom', 'outdoor', 'patio', 'plants',
                'lighting', 'rug', 'curtain', 'pillow', 'blanket', 'sofa',
                'chair', 'table', 'storage', 'organization', 'cozy', 'modern',
                'minimalist', 'farmhouse', 'contemporary', 'rustic'
            ],
            'weight': 1.0
        },
        'promotional_products': {
            'keywords': [
                'custom', 'promotional', 'branded', 'corporate', 'logo',
                'merchandise', 'swag', 'giveaway', 'imprint', 'personalized',
                'bulk', 'wholesale', 'marketing', 'trade show', 'event',
                'pen', 'mug', 'tshirt', 'bag', 'lanyard', 'keychain',
                'business', 'company', 'brand', 'identity', 'gift'
            ],
            'weight': 1.1
        },
        'sports_outdoors': {
            'keywords': [
                'sports', 'fitness', 'athletic', 'gym', 'training', 'workout',
                'equipment', 'running', 'cycling', 'swimming', 'yoga', 'exercise',
                'performance', 'endurance', 'strength', 'cardio', 'active',
                'team', 'league', 'competition', 'champion', 'victory', 'goal'
            ],
            'weight': 1.0
        },
        'pets': {
            'keywords': [
                'pet', 'dog', 'cat', 'animal', 'puppy', 'kitten', 'treats',
                'toys', 'food', 'collar', 'leash', 'bed', 'crate', 'grooming',
                'veterinary', 'health', 'breed', 'adoption', 'rescue', 'furry',
                'companion', 'paw', 'tail', 'bark', 'meow'
            ],
            'weight': 1.0
        },
        'jewelry_accessories': {
            'keywords': [
                'jewelry', 'watches', 'rings', 'necklace', 'bracelet', 'earrings',
                'luxury', 'gold', 'silver', 'diamond', 'gemstone', 'precious',
                'fine jewelry', 'handcrafted', 'artisan', 'elegant', 'timeless',
                'statement', 'delicate', 'vintage', 'modern', 'gift'
            ],
            'weight': 1.1
        },
        'automotive': {
            'keywords': [
                'car', 'auto', 'vehicle', 'automotive', 'truck', 'suv', 'parts',
                'accessories', 'performance', 'engine', 'tire', 'wheel', 'brake',
                'oil', 'filter', 'exhaust', 'suspension', 'lighting', 'interior',
                'exterior', 'detailing', 'maintenance', 'repair'
            ],
            'weight': 1.0
        },
        'arts_crafts': {
            'keywords': [
                'art', 'craft', 'handmade', 'diy', 'creative', 'supplies',
                'paint', 'brush', 'canvas', 'yarn', 'fabric', 'sewing',
                'knitting', 'scrapbook', 'paper', 'stamp', 'beads', 'clay',
                'pottery', 'woodwork', 'maker', 'artisan', 'studio'
            ],
            'weight': 1.0
        },
        'b2b_industrial': {
            'keywords': [
                'industrial', 'commercial', 'business', 'enterprise', 'wholesale',
                'manufacturing', 'supply', 'equipment', 'machinery', 'tools',
                'safety', 'professional', 'contractor', 'construction', 'facility',
                'warehouse', 'fleet', 'bulk', 'volume', 'specifications'
            ],
            'weight': 1.0
        }
    }

    def __init__(self, themes_config_path: Optional[str] = None):
        """
        Initialize the industry detector.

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

    def detect(self, pages: list, products: list = None) -> IndustryMatch:
        """
        Detect industry from crawled pages and products.

        Args:
            pages: List of PageData objects
            products: Optional list of product data

        Returns:
            IndustryMatch with detected industry and confidence
        """
        # Collect all text content
        all_text = []
        for page in pages:
            if hasattr(page, 'text_content'):
                all_text.append(page.text_content.lower())
            if hasattr(page, 'title'):
                all_text.append(page.title.lower())
            if hasattr(page, 'meta_description'):
                all_text.append(page.meta_description.lower())

        # Add product data
        if products:
            for product in products:
                if isinstance(product, dict):
                    all_text.append(product.get('name', '').lower())
                    all_text.append(product.get('description', '').lower())
                    all_text.append(product.get('category', '').lower())

        combined_text = ' '.join(all_text)

        # Score each industry
        scores = {}
        matched_keywords = {}

        for industry, config in self.INDUSTRY_KEYWORDS.items():
            keywords = config['keywords']
            weight = config.get('weight', 1.0)
            matches = []

            for keyword in keywords:
                # Count occurrences
                count = len(re.findall(r'\b' + re.escape(keyword) + r'\b', combined_text))
                if count > 0:
                    matches.append({'keyword': keyword, 'count': count})

            if matches:
                # Calculate score based on unique keywords and total matches
                unique_matches = len(matches)
                total_matches = sum(m['count'] for m in matches)
                score = (unique_matches * 2 + total_matches) * weight
                scores[industry] = score
                matched_keywords[industry] = sorted(matches, key=lambda x: -x['count'])[:10]

        # Find best match
        if not scores:
            return IndustryMatch(
                industry='general',
                confidence=0.0,
                matched_keywords=[],
                theme_recommendations=self._get_theme_recommendations('default')
            )

        best_industry = max(scores, key=scores.get)
        best_score = scores[best_industry]

        # Calculate confidence (0-1)
        # Based on score relative to possible maximum and gap to second place
        sorted_scores = sorted(scores.values(), reverse=True)
        second_score = sorted_scores[1] if len(sorted_scores) > 1 else 0

        # Confidence factors:
        # 1. Absolute score (more matches = higher confidence)
        # 2. Gap to second place (larger gap = higher confidence)
        score_confidence = min(best_score / 100, 1.0)  # Cap at 1.0
        gap_confidence = (best_score - second_score) / (best_score + 1) if best_score > 0 else 0

        confidence = (score_confidence * 0.6 + gap_confidence * 0.4)
        confidence = min(max(confidence, 0.1), 0.99)  # Keep between 0.1 and 0.99

        return IndustryMatch(
            industry=best_industry,
            confidence=round(confidence, 2),
            matched_keywords=matched_keywords.get(best_industry, []),
            theme_recommendations=self._get_theme_recommendations(best_industry)
        )

    def _get_theme_recommendations(self, industry: str) -> dict:
        """Get theme recommendations for an industry."""
        if self.themes_config and 'industries' in self.themes_config:
            industry_config = self.themes_config['industries'].get(
                industry,
                self.themes_config.get('default', {})
            )
            return industry_config

        # Fallback recommendations
        return {
            'aesthetic': 'clean, professional',
            'typography': {
                'heading': 'modern sans-serif',
                'body': 'readable sans-serif'
            },
            'colors': {
                'palette_style': 'neutral and adaptable'
            }
        }

    def get_all_industries(self) -> list:
        """Get list of all detectable industries."""
        return list(self.INDUSTRY_KEYWORDS.keys())

    def analyze_product_categories(self, products: list) -> dict:
        """
        Analyze product categories to refine industry detection.

        Args:
            products: List of product dictionaries

        Returns:
            Category analysis results
        """
        categories = Counter()
        brands = Counter()

        for product in products:
            if isinstance(product, dict):
                category = product.get('category', '')
                if category:
                    categories[category.lower()] += 1

                brand = product.get('brand', '')
                if brand:
                    brands[brand] += 1

        return {
            'top_categories': categories.most_common(10),
            'top_brands': brands.most_common(10),
            'total_products': len(products),
            'unique_categories': len(categories)
        }


def main():
    """Test industry detection."""
    import argparse
    import json

    parser = argparse.ArgumentParser(description='Detect industry from crawl data')
    parser.add_argument('--input', '-i', required=True, help='Path to crawl_result.json')
    parser.add_argument('--themes', '-t', help='Path to industry-themes.yaml')

    args = parser.parse_args()

    # Load crawl data
    with open(args.input) as f:
        crawl_data = json.load(f)

    # Create mock pages
    class MockPage:
        def __init__(self, data):
            self.text_content = data.get('text_content', '')
            self.title = data.get('title', '')
            self.meta_description = data.get('meta_description', '')

    pages = [MockPage(p) for p in crawl_data.get('pages', [])]
    products = crawl_data.get('products', [])

    # Detect industry
    detector = IndustryDetector(args.themes)
    result = detector.detect(pages, products)

    print(f"\nIndustry Detection Results:")
    print(f"  Industry: {result.industry}")
    print(f"  Confidence: {result.confidence:.0%}")
    print(f"\nTop Matched Keywords:")
    for kw in result.matched_keywords[:5]:
        print(f"  - {kw['keyword']} ({kw['count']} matches)")

    if result.theme_recommendations:
        print(f"\nTheme Recommendations:")
        print(f"  Aesthetic: {result.theme_recommendations.get('aesthetic', 'N/A')}")


if __name__ == '__main__':
    main()

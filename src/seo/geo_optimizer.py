"""
GEO (Generative Engine Optimization) Module
Website Redesign System

Optimizes content for AI search engines and LLM-powered search:
- Content structure for entity recognition
- Citation-worthy content formatting
- Clear factual information presentation
- Comprehensive product specifications
- FAQ optimization
- Trust signal integration
"""

import logging
import re
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Tuple
from collections import Counter

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class GEOScore:
    """GEO optimization score breakdown."""
    overall: float = 0.0
    content_structure: float = 0.0
    entity_clarity: float = 0.0
    citation_worthiness: float = 0.0
    content_depth: float = 0.0
    trust_signals: float = 0.0
    technical_quality: float = 0.0


@dataclass
class ContentOptimization:
    """Suggested content optimization."""
    category: str
    priority: str  # high, medium, low
    issue: str
    suggestion: str
    example: str = ""


@dataclass
class GEOAnalysis:
    """Complete GEO analysis for a page."""
    url: str
    page_type: str
    score: GEOScore
    optimizations: List[ContentOptimization] = field(default_factory=list)
    entities_detected: List[str] = field(default_factory=list)
    key_facts: List[str] = field(default_factory=list)
    missing_elements: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return {
            'url': self.url,
            'page_type': self.page_type,
            'score': {
                'overall': self.score.overall,
                'content_structure': self.score.content_structure,
                'entity_clarity': self.score.entity_clarity,
                'citation_worthiness': self.score.citation_worthiness,
                'content_depth': self.score.content_depth,
                'trust_signals': self.score.trust_signals,
                'technical_quality': self.score.technical_quality
            },
            'optimizations': [
                {
                    'category': o.category,
                    'priority': o.priority,
                    'issue': o.issue,
                    'suggestion': o.suggestion,
                    'example': o.example
                }
                for o in self.optimizations
            ],
            'entities_detected': self.entities_detected,
            'key_facts': self.key_facts,
            'missing_elements': self.missing_elements
        }


class GEOOptimizer:
    """
    Optimizes content for AI search engines.

    Features:
    - Content structure analysis
    - Entity clarity scoring
    - Citation worthiness evaluation
    - Content depth assessment
    - Trust signal detection
    - Optimization suggestions
    """

    # Required elements by page type
    REQUIRED_ELEMENTS = {
        'product': [
            'product_name',
            'price',
            'description',
            'specifications',
            'images',
            'availability',
            'brand',
            'reviews',
            'shipping_info'
        ],
        'collection': [
            'collection_name',
            'description',
            'product_count',
            'filter_options',
            'sort_options'
        ],
        'homepage': [
            'business_name',
            'value_proposition',
            'featured_products',
            'trust_signals',
            'contact_info'
        ],
        'about': [
            'company_story',
            'founding_info',
            'team_info',
            'mission_statement',
            'contact_info'
        ],
        'faq': [
            'questions',
            'structured_answers',
            'categories',
            'search_functionality'
        ]
    }

    # Trust signal keywords
    TRUST_SIGNALS = [
        'guarantee', 'warranty', 'certified', 'official',
        'authentic', 'secure', 'trusted', 'verified',
        'free shipping', 'free returns', 'money back',
        'customer service', 'years of experience',
        'satisfaction', 'quality', 'premium'
    ]

    # Specification attributes for products
    PRODUCT_SPECS = [
        'material', 'dimensions', 'weight', 'color',
        'size', 'capacity', 'power', 'compatibility',
        'ingredients', 'origin', 'warranty', 'certification'
    ]

    def __init__(self, site_name: str, industry: str = ""):
        self.site_name = site_name
        self.industry = industry

    def analyze_product_page(
        self,
        product: Dict,
        content_html: str = ""
    ) -> GEOAnalysis:
        """
        Analyze a product page for GEO optimization.

        Args:
            product: Product data dictionary
            content_html: Raw HTML content

        Returns:
            GEOAnalysis with scores and suggestions
        """
        analysis = GEOAnalysis(
            url=product.get('url', f"/products/{product.get('handle', '')}"),
            page_type='product',
            score=GEOScore()
        )

        # Analyze content structure
        structure_score, structure_opts = self._analyze_product_structure(product)
        analysis.score.content_structure = structure_score
        analysis.optimizations.extend(structure_opts)

        # Analyze entity clarity
        entity_score, entities = self._analyze_product_entities(product)
        analysis.score.entity_clarity = entity_score
        analysis.entities_detected = entities

        # Analyze citation worthiness
        citation_score, citation_opts = self._analyze_citation_worthiness(product)
        analysis.score.citation_worthiness = citation_score
        analysis.optimizations.extend(citation_opts)

        # Analyze content depth
        depth_score, key_facts, depth_opts = self._analyze_content_depth(product)
        analysis.score.content_depth = depth_score
        analysis.key_facts = key_facts
        analysis.optimizations.extend(depth_opts)

        # Analyze trust signals
        trust_score, trust_opts = self._analyze_trust_signals(product, content_html)
        analysis.score.trust_signals = trust_score
        analysis.optimizations.extend(trust_opts)

        # Technical quality
        tech_score = self._analyze_technical_quality(product)
        analysis.score.technical_quality = tech_score

        # Calculate overall score
        analysis.score.overall = self._calculate_overall_score(analysis.score)

        # Identify missing elements
        analysis.missing_elements = self._identify_missing_elements(product, 'product')

        return analysis

    def analyze_collection_page(
        self,
        collection: Dict,
        products: List[Dict] = None
    ) -> GEOAnalysis:
        """
        Analyze a collection page for GEO optimization.

        Args:
            collection: Collection data dictionary
            products: Products in collection

        Returns:
            GEOAnalysis with scores and suggestions
        """
        analysis = GEOAnalysis(
            url=collection.get('url', f"/collections/{collection.get('handle', '')}"),
            page_type='collection',
            score=GEOScore()
        )

        # Content structure
        structure_score = 0.0
        opts = []

        if collection.get('title'):
            structure_score += 0.2
        else:
            opts.append(ContentOptimization(
                category='content_structure',
                priority='high',
                issue='Missing collection title',
                suggestion='Add a clear, descriptive collection title'
            ))

        if collection.get('description') and len(collection['description']) > 100:
            structure_score += 0.3
        else:
            opts.append(ContentOptimization(
                category='content_structure',
                priority='high',
                issue='Missing or thin collection description',
                suggestion='Add a comprehensive description (150-300 words) explaining the collection',
                example='Our [Collection Name] features premium [product type] designed for [use case]. Browse our selection of [key features] perfect for [target audience].'
            ))

        if products and len(products) >= 4:
            structure_score += 0.3

        if collection.get('image'):
            structure_score += 0.2

        analysis.score.content_structure = min(structure_score, 1.0)
        analysis.optimizations.extend(opts)

        # Entity clarity
        entities = []
        if collection.get('title'):
            entities.append(f"Collection: {collection['title']}")
        if products:
            entities.append(f"Product count: {len(products)}")

        analysis.entities_detected = entities
        analysis.score.entity_clarity = 0.7 if entities else 0.3

        # Content depth
        analysis.score.content_depth = 0.5
        if collection.get('description') and len(collection['description']) > 200:
            analysis.score.content_depth = 0.7

        # Trust signals
        analysis.score.trust_signals = 0.5

        # Technical
        analysis.score.technical_quality = 0.8 if collection.get('handle') else 0.5

        # Overall
        analysis.score.overall = self._calculate_overall_score(analysis.score)

        return analysis

    def analyze_faq_page(self, faqs: List[Dict]) -> GEOAnalysis:
        """
        Analyze FAQ page for GEO optimization.

        Args:
            faqs: List of FAQ items with question and answer

        Returns:
            GEOAnalysis with scores and suggestions
        """
        analysis = GEOAnalysis(
            url='/faq',
            page_type='faq',
            score=GEOScore()
        )

        opts = []

        # Content structure
        if len(faqs) >= 10:
            analysis.score.content_structure = 0.9
        elif len(faqs) >= 5:
            analysis.score.content_structure = 0.7
        else:
            analysis.score.content_structure = 0.4
            opts.append(ContentOptimization(
                category='content_structure',
                priority='medium',
                issue=f'Only {len(faqs)} FAQs',
                suggestion='Add more FAQs (aim for 10-20 questions covering common topics)'
            ))

        # Check answer quality
        well_formatted = 0
        for faq in faqs:
            answer = faq.get('answer', '')
            if len(answer) >= 50 and len(answer) <= 500:
                well_formatted += 1

        if faqs:
            quality_ratio = well_formatted / len(faqs)
            analysis.score.content_depth = quality_ratio
        else:
            analysis.score.content_depth = 0.0

        if quality_ratio < 0.7:
            opts.append(ContentOptimization(
                category='content_depth',
                priority='medium',
                issue='Some FAQ answers are too short or too long',
                suggestion='Aim for answers between 50-500 characters that directly answer the question'
            ))

        # Entity clarity - extract key topics
        topics = []
        for faq in faqs:
            question = faq.get('question', '').lower()
            for topic in ['shipping', 'returns', 'payment', 'sizing', 'warranty', 'delivery']:
                if topic in question and topic not in topics:
                    topics.append(topic)

        analysis.entities_detected = topics
        analysis.score.entity_clarity = min(len(topics) / 5, 1.0)

        # Citation worthiness
        analysis.score.citation_worthiness = 0.8  # FAQs are inherently citation-worthy

        # Trust signals
        analysis.score.trust_signals = 0.7

        # Technical
        analysis.score.technical_quality = 0.9  # FAQ pages are usually well-structured

        analysis.score.overall = self._calculate_overall_score(analysis.score)
        analysis.optimizations.extend(opts)

        return analysis

    def _analyze_product_structure(
        self,
        product: Dict
    ) -> Tuple[float, List[ContentOptimization]]:
        """Analyze product content structure."""
        score = 0.0
        opts = []

        # Title
        title = product.get('title', '')
        if title:
            score += 0.15
            if len(title) < 20:
                opts.append(ContentOptimization(
                    category='content_structure',
                    priority='medium',
                    issue='Product title is short',
                    suggestion='Expand title to include key attributes',
                    example=f'{title} - [Size/Color] [Material] [Key Feature]'
                ))
        else:
            opts.append(ContentOptimization(
                category='content_structure',
                priority='high',
                issue='Missing product title',
                suggestion='Add a descriptive product title'
            ))

        # Description
        desc = product.get('description', '')
        desc_clean = re.sub(r'<[^>]+>', '', desc)
        word_count = len(desc_clean.split())

        if word_count >= 150:
            score += 0.25
        elif word_count >= 75:
            score += 0.15
            opts.append(ContentOptimization(
                category='content_structure',
                priority='medium',
                issue='Product description could be longer',
                suggestion='Expand description to 150-300 words with features, benefits, and use cases'
            ))
        else:
            opts.append(ContentOptimization(
                category='content_structure',
                priority='high',
                issue='Product description is too short',
                suggestion='Add a comprehensive description (150+ words) covering features, benefits, materials, and use cases'
            ))

        # Images
        images = product.get('images', [])
        if len(images) >= 4:
            score += 0.2
        elif len(images) >= 2:
            score += 0.1
            opts.append(ContentOptimization(
                category='content_structure',
                priority='medium',
                issue='Limited product images',
                suggestion='Add more product images (4-6 recommended) showing different angles and details'
            ))
        else:
            opts.append(ContentOptimization(
                category='content_structure',
                priority='high',
                issue='Insufficient product images',
                suggestion='Add at least 4 high-quality images showing product from multiple angles'
            ))

        # Variants
        variants = product.get('variants', [])
        if variants and len(variants) > 1:
            score += 0.1

        # Price
        if variants and variants[0].get('price'):
            score += 0.15

        # Vendor/Brand
        if product.get('vendor'):
            score += 0.1

        # Product type
        if product.get('product_type'):
            score += 0.05

        return min(score, 1.0), opts

    def _analyze_product_entities(self, product: Dict) -> Tuple[float, List[str]]:
        """Analyze entity clarity in product."""
        entities = []
        score = 0.0

        # Product entity
        if product.get('title'):
            entities.append(f"Product: {product['title']}")
            score += 0.3

        # Brand entity
        if product.get('vendor'):
            entities.append(f"Brand: {product['vendor']}")
            score += 0.2

        # Category entity
        if product.get('product_type'):
            entities.append(f"Category: {product['product_type']}")
            score += 0.2

        # Price point
        variants = product.get('variants', [])
        if variants and variants[0].get('price'):
            entities.append(f"Price: ${variants[0]['price']}")
            score += 0.15

        # SKU
        if variants and variants[0].get('sku'):
            entities.append(f"SKU: {variants[0]['sku']}")
            score += 0.1

        # Tags as entities
        tags = product.get('tags', [])
        if isinstance(tags, str):
            tags = [t.strip() for t in tags.split(',')]
        for tag in tags[:3]:
            if tag:
                entities.append(f"Tag: {tag}")
        if tags:
            score += 0.05

        return min(score, 1.0), entities

    def _analyze_citation_worthiness(
        self,
        product: Dict
    ) -> Tuple[float, List[ContentOptimization]]:
        """Analyze citation worthiness of content."""
        score = 0.0
        opts = []

        desc = product.get('description', '')
        desc_clean = re.sub(r'<[^>]+>', '', desc)

        # Specific facts and figures
        has_numbers = bool(re.search(r'\d+', desc_clean))
        if has_numbers:
            score += 0.2

        # Specific attributes
        spec_count = 0
        for spec in self.PRODUCT_SPECS:
            if spec.lower() in desc_clean.lower():
                spec_count += 1

        if spec_count >= 3:
            score += 0.3
        elif spec_count >= 1:
            score += 0.15
        else:
            opts.append(ContentOptimization(
                category='citation_worthiness',
                priority='high',
                issue='No specific product specifications in description',
                suggestion='Include specific attributes like dimensions, materials, weight, etc.',
                example='Made from 100% organic cotton. Dimensions: 12" x 8" x 4". Weight: 2.5 lbs.'
            ))

        # Unique value proposition
        value_words = ['unique', 'exclusive', 'only', 'first', 'best', 'original', 'handmade', 'handcrafted']
        has_value_prop = any(word in desc_clean.lower() for word in value_words)
        if has_value_prop:
            score += 0.2

        # Comparative statements
        has_comparison = bool(re.search(r'(compared to|unlike|better than|more than)', desc_clean.lower()))
        if has_comparison:
            score += 0.15

        # Expert/authority claims
        authority_words = ['certified', 'tested', 'approved', 'recommended', 'professional']
        has_authority = any(word in desc_clean.lower() for word in authority_words)
        if has_authority:
            score += 0.15

        if score < 0.5:
            opts.append(ContentOptimization(
                category='citation_worthiness',
                priority='medium',
                issue='Content lacks citation-worthy elements',
                suggestion='Add specific facts, figures, certifications, or unique claims that AI can reference'
            ))

        return min(score, 1.0), opts

    def _analyze_content_depth(
        self,
        product: Dict
    ) -> Tuple[float, List[str], List[ContentOptimization]]:
        """Analyze content depth and extract key facts."""
        score = 0.0
        key_facts = []
        opts = []

        desc = product.get('description', '')
        desc_clean = re.sub(r'<[^>]+>', '', desc)

        # Word count
        word_count = len(desc_clean.split())
        if word_count >= 200:
            score += 0.3
        elif word_count >= 100:
            score += 0.2
        elif word_count >= 50:
            score += 0.1

        # Extract key facts
        # Price
        variants = product.get('variants', [])
        if variants and variants[0].get('price'):
            key_facts.append(f"Price: ${variants[0]['price']}")

        # Brand
        if product.get('vendor'):
            key_facts.append(f"Brand: {product['vendor']}")

        # Category
        if product.get('product_type'):
            key_facts.append(f"Category: {product['product_type']}")

        # Extract dimensions from description
        dim_match = re.search(r'(\d+(?:\.\d+)?)\s*[x×]\s*(\d+(?:\.\d+)?)\s*(?:[x×]\s*(\d+(?:\.\d+)?))?', desc_clean)
        if dim_match:
            key_facts.append(f"Dimensions: {dim_match.group(0)}")
            score += 0.1

        # Extract weight
        weight_match = re.search(r'(\d+(?:\.\d+)?)\s*(oz|lb|lbs|g|kg|gram|pound)', desc_clean, re.IGNORECASE)
        if weight_match:
            key_facts.append(f"Weight: {weight_match.group(0)}")
            score += 0.1

        # Extract material
        material_match = re.search(r'(made (?:of|from)|material[:\s]+)([^.]+)', desc_clean, re.IGNORECASE)
        if material_match:
            key_facts.append(f"Material: {material_match.group(2).strip()}")
            score += 0.1

        # Check for feature lists
        has_features = bool(re.search(r'(?:features?|includes?|comes with)[:\s]', desc_clean, re.IGNORECASE))
        if has_features:
            score += 0.15
        else:
            opts.append(ContentOptimization(
                category='content_depth',
                priority='medium',
                issue='No clear feature list in description',
                suggestion='Add a bulleted list of key features',
                example='Features:\n• Feature 1\n• Feature 2\n• Feature 3'
            ))

        # Check for use cases
        use_words = ['perfect for', 'ideal for', 'great for', 'use for', 'designed for']
        has_use_cases = any(word in desc_clean.lower() for word in use_words)
        if has_use_cases:
            score += 0.15
        else:
            opts.append(ContentOptimization(
                category='content_depth',
                priority='low',
                issue='No clear use cases mentioned',
                suggestion='Describe who the product is for and how it can be used'
            ))

        return min(score, 1.0), key_facts, opts

    def _analyze_trust_signals(
        self,
        product: Dict,
        content_html: str = ""
    ) -> Tuple[float, List[ContentOptimization]]:
        """Analyze trust signals in content."""
        score = 0.0
        opts = []

        content = product.get('description', '') + ' ' + content_html

        # Count trust signal mentions
        signal_count = 0
        for signal in self.TRUST_SIGNALS:
            if signal.lower() in content.lower():
                signal_count += 1

        if signal_count >= 3:
            score += 0.4
        elif signal_count >= 1:
            score += 0.2
        else:
            opts.append(ContentOptimization(
                category='trust_signals',
                priority='medium',
                issue='No trust signals detected',
                suggestion='Add trust signals like warranties, guarantees, or quality certifications'
            ))

        # Reviews
        if product.get('reviews') or product.get('rating'):
            score += 0.3

        # Vendor/Brand
        if product.get('vendor'):
            score += 0.15

        # Images (trust through transparency)
        if len(product.get('images', [])) >= 3:
            score += 0.15

        return min(score, 1.0), opts

    def _analyze_technical_quality(self, product: Dict) -> float:
        """Analyze technical SEO quality."""
        score = 0.0

        # Handle (URL slug)
        if product.get('handle'):
            score += 0.3

        # SEO title
        if product.get('seo_title') or product.get('title'):
            score += 0.2

        # SEO description
        if product.get('seo_description'):
            score += 0.2

        # Alt text on images
        images = product.get('images', [])
        if images:
            with_alt = sum(1 for img in images if img.get('alt'))
            if with_alt == len(images):
                score += 0.3
            elif with_alt > 0:
                score += 0.15

        return min(score, 1.0)

    def _calculate_overall_score(self, score: GEOScore) -> float:
        """Calculate weighted overall score."""
        weights = {
            'content_structure': 0.25,
            'entity_clarity': 0.15,
            'citation_worthiness': 0.20,
            'content_depth': 0.20,
            'trust_signals': 0.10,
            'technical_quality': 0.10
        }

        total = (
            score.content_structure * weights['content_structure'] +
            score.entity_clarity * weights['entity_clarity'] +
            score.citation_worthiness * weights['citation_worthiness'] +
            score.content_depth * weights['content_depth'] +
            score.trust_signals * weights['trust_signals'] +
            score.technical_quality * weights['technical_quality']
        )

        return round(total, 2)

    def _identify_missing_elements(
        self,
        data: Dict,
        page_type: str
    ) -> List[str]:
        """Identify missing required elements."""
        required = self.REQUIRED_ELEMENTS.get(page_type, [])
        missing = []

        element_mapping = {
            'product_name': 'title',
            'price': lambda d: d.get('variants', [{}])[0].get('price'),
            'description': 'description',
            'images': 'images',
            'availability': lambda d: d.get('variants', [{}])[0].get('inventory_quantity'),
            'brand': 'vendor',
            'collection_name': 'title',
            'business_name': 'name'
        }

        for element in required:
            mapping = element_mapping.get(element, element)

            if callable(mapping):
                value = mapping(data)
            else:
                value = data.get(mapping)

            if not value:
                missing.append(element)

        return missing

    def generate_optimization_report(
        self,
        analyses: List[GEOAnalysis]
    ) -> Dict:
        """
        Generate comprehensive optimization report.

        Args:
            analyses: List of GEOAnalysis objects

        Returns:
            Report dictionary
        """
        if not analyses:
            return {'error': 'No analyses provided'}

        # Aggregate scores
        avg_scores = {
            'overall': 0.0,
            'content_structure': 0.0,
            'entity_clarity': 0.0,
            'citation_worthiness': 0.0,
            'content_depth': 0.0,
            'trust_signals': 0.0,
            'technical_quality': 0.0
        }

        for analysis in analyses:
            avg_scores['overall'] += analysis.score.overall
            avg_scores['content_structure'] += analysis.score.content_structure
            avg_scores['entity_clarity'] += analysis.score.entity_clarity
            avg_scores['citation_worthiness'] += analysis.score.citation_worthiness
            avg_scores['content_depth'] += analysis.score.content_depth
            avg_scores['trust_signals'] += analysis.score.trust_signals
            avg_scores['technical_quality'] += analysis.score.technical_quality

        for key in avg_scores:
            avg_scores[key] = round(avg_scores[key] / len(analyses), 2)

        # Aggregate optimizations by priority
        high_priority = []
        medium_priority = []
        low_priority = []

        for analysis in analyses:
            for opt in analysis.optimizations:
                item = {
                    'url': analysis.url,
                    'category': opt.category,
                    'issue': opt.issue,
                    'suggestion': opt.suggestion
                }
                if opt.priority == 'high':
                    high_priority.append(item)
                elif opt.priority == 'medium':
                    medium_priority.append(item)
                else:
                    low_priority.append(item)

        # Find common issues
        issue_counts = Counter()
        for analysis in analyses:
            for opt in analysis.optimizations:
                issue_counts[opt.issue] += 1

        common_issues = [
            {'issue': issue, 'count': count}
            for issue, count in issue_counts.most_common(10)
        ]

        return {
            'summary': {
                'pages_analyzed': len(analyses),
                'average_scores': avg_scores,
                'pages_above_70': sum(1 for a in analyses if a.score.overall >= 0.7),
                'pages_below_50': sum(1 for a in analyses if a.score.overall < 0.5)
            },
            'optimizations': {
                'high_priority': high_priority[:20],
                'medium_priority': medium_priority[:20],
                'low_priority': low_priority[:10]
            },
            'common_issues': common_issues,
            'recommendations': self._generate_recommendations(avg_scores, common_issues)
        }

    def _generate_recommendations(
        self,
        avg_scores: Dict,
        common_issues: List[Dict]
    ) -> List[str]:
        """Generate actionable recommendations."""
        recommendations = []

        if avg_scores['content_structure'] < 0.6:
            recommendations.append(
                "Focus on improving content structure: add longer descriptions, "
                "more images, and clear product attributes."
            )

        if avg_scores['citation_worthiness'] < 0.6:
            recommendations.append(
                "Add more specific facts and figures to make content citable: "
                "include dimensions, materials, certifications, and unique claims."
            )

        if avg_scores['content_depth'] < 0.6:
            recommendations.append(
                "Increase content depth: add feature lists, use cases, "
                "and detailed specifications to help AI understand products."
            )

        if avg_scores['trust_signals'] < 0.6:
            recommendations.append(
                "Add more trust signals: warranties, guarantees, reviews, "
                "and certifications to build credibility."
            )

        if avg_scores['entity_clarity'] < 0.6:
            recommendations.append(
                "Improve entity clarity: clearly identify brand, category, "
                "and product attributes for better AI recognition."
            )

        return recommendations

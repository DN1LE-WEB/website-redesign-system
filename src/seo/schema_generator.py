"""
Schema Generator Module
Website Redesign System

Generates Schema.org structured data (JSON-LD):
- Product schema with offers, reviews, availability
- Organization schema
- BreadcrumbList for navigation
- LocalBusiness schema
- FAQPage schema
- Article/BlogPosting schema
- WebSite schema with search action
- CollectionPage schema
"""

import json
import logging
from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from typing import Dict, List, Optional, Any, Union

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class ProductSchema:
    """Product structured data."""
    name: str
    description: str
    sku: str = ""
    mpn: str = ""
    gtin: str = ""
    brand: str = ""
    image: List[str] = field(default_factory=list)
    url: str = ""
    price: str = ""
    currency: str = "USD"
    availability: str = "InStock"  # InStock, OutOfStock, PreOrder
    condition: str = "NewCondition"  # NewCondition, UsedCondition, RefurbishedCondition
    category: str = ""

    # Review data
    review_count: int = 0
    rating_value: float = 0.0
    rating_count: int = 0

    # Offer details
    price_valid_until: str = ""
    seller_name: str = ""

    def to_json_ld(self) -> Dict:
        """Generate JSON-LD for product."""
        schema = {
            "@context": "https://schema.org",
            "@type": "Product",
            "name": self.name,
            "description": self.description
        }

        if self.sku:
            schema["sku"] = self.sku
        if self.mpn:
            schema["mpn"] = self.mpn
        if self.gtin:
            schema["gtin"] = self.gtin
        if self.image:
            schema["image"] = self.image if len(self.image) > 1 else self.image[0]
        if self.url:
            schema["url"] = self.url
        if self.category:
            schema["category"] = self.category

        if self.brand:
            schema["brand"] = {
                "@type": "Brand",
                "name": self.brand
            }

        # Offers
        if self.price:
            offer = {
                "@type": "Offer",
                "price": self.price,
                "priceCurrency": self.currency,
                "availability": f"https://schema.org/{self.availability}",
                "itemCondition": f"https://schema.org/{self.condition}"
            }

            if self.url:
                offer["url"] = self.url
            if self.price_valid_until:
                offer["priceValidUntil"] = self.price_valid_until
            if self.seller_name:
                offer["seller"] = {
                    "@type": "Organization",
                    "name": self.seller_name
                }

            schema["offers"] = offer

        # Aggregate rating
        if self.rating_value > 0 and self.rating_count > 0:
            schema["aggregateRating"] = {
                "@type": "AggregateRating",
                "ratingValue": str(self.rating_value),
                "reviewCount": str(self.review_count or self.rating_count),
                "ratingCount": str(self.rating_count),
                "bestRating": "5",
                "worstRating": "1"
            }

        return schema


@dataclass
class OrganizationSchema:
    """Organization structured data."""
    name: str
    url: str
    logo: str = ""
    description: str = ""
    email: str = ""
    phone: str = ""
    address: Dict = field(default_factory=dict)
    social_profiles: List[str] = field(default_factory=list)
    founding_date: str = ""
    founders: List[str] = field(default_factory=list)

    def to_json_ld(self) -> Dict:
        """Generate JSON-LD for organization."""
        schema = {
            "@context": "https://schema.org",
            "@type": "Organization",
            "name": self.name,
            "url": self.url
        }

        if self.logo:
            schema["logo"] = self.logo
        if self.description:
            schema["description"] = self.description
        if self.email:
            schema["email"] = self.email
        if self.phone:
            schema["telephone"] = self.phone
        if self.founding_date:
            schema["foundingDate"] = self.founding_date

        if self.address:
            schema["address"] = {
                "@type": "PostalAddress",
                "streetAddress": self.address.get("street", ""),
                "addressLocality": self.address.get("city", ""),
                "addressRegion": self.address.get("state", ""),
                "postalCode": self.address.get("postal_code", ""),
                "addressCountry": self.address.get("country", "US")
            }

        if self.social_profiles:
            schema["sameAs"] = self.social_profiles

        if self.founders:
            schema["founder"] = [
                {"@type": "Person", "name": name}
                for name in self.founders
            ]

        # Contact point for customer service
        if self.phone or self.email:
            schema["contactPoint"] = {
                "@type": "ContactPoint",
                "contactType": "customer service",
                "telephone": self.phone,
                "email": self.email
            }

        return schema


@dataclass
class LocalBusinessSchema:
    """Local business structured data."""
    name: str
    url: str
    address: Dict
    phone: str = ""
    email: str = ""
    image: str = ""
    description: str = ""
    price_range: str = ""  # $, $$, $$$, $$$$
    opening_hours: List[str] = field(default_factory=list)  # ["Mo-Fr 09:00-17:00", "Sa 10:00-16:00"]
    geo: Dict = field(default_factory=dict)  # {"lat": 40.7128, "lng": -74.0060}
    business_type: str = "LocalBusiness"  # Store, Restaurant, etc.

    def to_json_ld(self) -> Dict:
        """Generate JSON-LD for local business."""
        schema = {
            "@context": "https://schema.org",
            "@type": self.business_type,
            "name": self.name,
            "url": self.url,
            "address": {
                "@type": "PostalAddress",
                "streetAddress": self.address.get("street", ""),
                "addressLocality": self.address.get("city", ""),
                "addressRegion": self.address.get("state", ""),
                "postalCode": self.address.get("postal_code", ""),
                "addressCountry": self.address.get("country", "US")
            }
        }

        if self.phone:
            schema["telephone"] = self.phone
        if self.email:
            schema["email"] = self.email
        if self.image:
            schema["image"] = self.image
        if self.description:
            schema["description"] = self.description
        if self.price_range:
            schema["priceRange"] = self.price_range

        if self.opening_hours:
            schema["openingHours"] = self.opening_hours

        if self.geo:
            schema["geo"] = {
                "@type": "GeoCoordinates",
                "latitude": self.geo.get("lat"),
                "longitude": self.geo.get("lng")
            }

        return schema


@dataclass
class BreadcrumbItem:
    """Single breadcrumb item."""
    name: str
    url: str
    position: int


@dataclass
class FAQItem:
    """Single FAQ item."""
    question: str
    answer: str


class SchemaGenerator:
    """
    Generates Schema.org structured data.

    Features:
    - Product schema with full e-commerce support
    - Organization and LocalBusiness schemas
    - BreadcrumbList navigation
    - FAQPage for FAQ sections
    - Article/BlogPosting for content
    - WebSite with search action
    """

    def __init__(
        self,
        site_name: str,
        site_url: str,
        organization: Optional[OrganizationSchema] = None
    ):
        self.site_name = site_name
        self.site_url = site_url.rstrip('/')
        self.organization = organization

    def generate_product_schema(
        self,
        product: Dict,
        reviews: List[Dict] = None
    ) -> str:
        """
        Generate product schema from product data.

        Args:
            product: Product dictionary
            reviews: Optional list of review dictionaries

        Returns:
            JSON-LD script tag
        """
        # Calculate aggregate rating from reviews
        rating_value = 0.0
        rating_count = 0
        review_count = 0

        if reviews:
            ratings = [r.get('rating', 0) for r in reviews if r.get('rating')]
            if ratings:
                rating_value = sum(ratings) / len(ratings)
                rating_count = len(ratings)
                review_count = len(reviews)

        # Get first variant price
        price = ""
        if product.get('variants'):
            price = str(product['variants'][0].get('price', ''))

        # Determine availability
        availability = "InStock"
        if product.get('variants'):
            total_inventory = sum(
                v.get('inventory_quantity', 0) for v in product['variants']
            )
            if total_inventory <= 0:
                availability = "OutOfStock"

        schema = ProductSchema(
            name=product.get('title', ''),
            description=self._clean_description(product.get('description', '')),
            sku=product.get('variants', [{}])[0].get('sku', ''),
            gtin=product.get('variants', [{}])[0].get('barcode', ''),
            brand=product.get('vendor', self.site_name),
            image=[img.get('src', '') for img in product.get('images', [])],
            url=f"{self.site_url}/products/{product.get('handle', '')}",
            price=price,
            availability=availability,
            category=product.get('product_type', ''),
            rating_value=round(rating_value, 1),
            rating_count=rating_count,
            review_count=review_count,
            seller_name=self.site_name
        )

        return self._to_script_tag(schema.to_json_ld())

    def generate_product_with_reviews(
        self,
        product: Dict,
        reviews: List[Dict]
    ) -> str:
        """
        Generate product schema with individual reviews.

        Args:
            product: Product dictionary
            reviews: List of review dictionaries

        Returns:
            JSON-LD script tag
        """
        product_schema = self._product_dict_to_schema(product)
        json_ld = product_schema.to_json_ld()

        # Add individual reviews
        if reviews:
            json_ld["review"] = [
                {
                    "@type": "Review",
                    "reviewRating": {
                        "@type": "Rating",
                        "ratingValue": str(review.get('rating', 5)),
                        "bestRating": "5"
                    },
                    "author": {
                        "@type": "Person",
                        "name": review.get('author', 'Anonymous')
                    },
                    "reviewBody": review.get('body', ''),
                    "datePublished": review.get('created_at', '')
                }
                for review in reviews[:10]  # Limit to 10 reviews
            ]

        return self._to_script_tag(json_ld)

    def generate_breadcrumbs(self, items: List[BreadcrumbItem]) -> str:
        """
        Generate BreadcrumbList schema.

        Args:
            items: List of breadcrumb items

        Returns:
            JSON-LD script tag
        """
        schema = {
            "@context": "https://schema.org",
            "@type": "BreadcrumbList",
            "itemListElement": [
                {
                    "@type": "ListItem",
                    "position": item.position,
                    "name": item.name,
                    "item": item.url if item.url else None
                }
                for item in items
            ]
        }

        # Remove None items (last breadcrumb typically has no URL)
        for element in schema["itemListElement"]:
            if element["item"] is None:
                del element["item"]

        return self._to_script_tag(schema)

    def generate_breadcrumbs_from_path(
        self,
        path: str,
        labels: Dict[str, str] = None
    ) -> str:
        """
        Generate breadcrumbs from URL path.

        Args:
            path: URL path (e.g., "/collections/shoes/products/sneakers")
            labels: Optional custom labels for path segments

        Returns:
            JSON-LD script tag
        """
        labels = labels or {}
        parts = [p for p in path.split('/') if p]

        items = [
            BreadcrumbItem(name="Home", url=self.site_url, position=1)
        ]

        current_path = ""
        for i, part in enumerate(parts):
            current_path += f"/{part}"
            label = labels.get(part, part.replace('-', ' ').title())
            items.append(BreadcrumbItem(
                name=label,
                url=f"{self.site_url}{current_path}" if i < len(parts) - 1 else "",
                position=i + 2
            ))

        return self.generate_breadcrumbs(items)

    def generate_faq_schema(self, faqs: List[FAQItem]) -> str:
        """
        Generate FAQPage schema.

        Args:
            faqs: List of FAQ items

        Returns:
            JSON-LD script tag
        """
        schema = {
            "@context": "https://schema.org",
            "@type": "FAQPage",
            "mainEntity": [
                {
                    "@type": "Question",
                    "name": faq.question,
                    "acceptedAnswer": {
                        "@type": "Answer",
                        "text": faq.answer
                    }
                }
                for faq in faqs
            ]
        }

        return self._to_script_tag(schema)

    def generate_article_schema(
        self,
        article: Dict,
        article_type: str = "Article"
    ) -> str:
        """
        Generate Article or BlogPosting schema.

        Args:
            article: Article dictionary
            article_type: "Article" or "BlogPosting"

        Returns:
            JSON-LD script tag
        """
        schema = {
            "@context": "https://schema.org",
            "@type": article_type,
            "headline": article.get('title', ''),
            "description": self._generate_excerpt(article.get('content', '')),
            "author": {
                "@type": "Person",
                "name": article.get('author', self.site_name)
            },
            "publisher": {
                "@type": "Organization",
                "name": self.site_name,
                "url": self.site_url
            },
            "datePublished": article.get('published_at', ''),
            "dateModified": article.get('updated_at', article.get('published_at', '')),
            "mainEntityOfPage": {
                "@type": "WebPage",
                "@id": f"{self.site_url}/blog/{article.get('handle', '')}"
            }
        }

        if article.get('image'):
            schema["image"] = article['image']

        if self.organization and self.organization.logo:
            schema["publisher"]["logo"] = {
                "@type": "ImageObject",
                "url": self.organization.logo
            }

        return self._to_script_tag(schema)

    def generate_website_schema(
        self,
        search_url_template: str = ""
    ) -> str:
        """
        Generate WebSite schema with search action.

        Args:
            search_url_template: Search URL template (e.g., "/search?q={search_term_string}")

        Returns:
            JSON-LD script tag
        """
        schema = {
            "@context": "https://schema.org",
            "@type": "WebSite",
            "name": self.site_name,
            "url": self.site_url
        }

        if search_url_template:
            schema["potentialAction"] = {
                "@type": "SearchAction",
                "target": {
                    "@type": "EntryPoint",
                    "urlTemplate": f"{self.site_url}{search_url_template}"
                },
                "query-input": "required name=search_term_string"
            }

        return self._to_script_tag(schema)

    def generate_collection_schema(
        self,
        collection: Dict,
        products: List[Dict] = None
    ) -> str:
        """
        Generate CollectionPage schema.

        Args:
            collection: Collection dictionary
            products: Optional list of products in collection

        Returns:
            JSON-LD script tag
        """
        schema = {
            "@context": "https://schema.org",
            "@type": "CollectionPage",
            "name": collection.get('title', ''),
            "description": self._clean_description(collection.get('description', '')),
            "url": f"{self.site_url}/collections/{collection.get('handle', '')}"
        }

        if collection.get('image'):
            schema["image"] = collection['image'].get('src', '')

        # Add products as items in collection
        if products:
            schema["mainEntity"] = {
                "@type": "ItemList",
                "itemListElement": [
                    {
                        "@type": "ListItem",
                        "position": i + 1,
                        "item": {
                            "@type": "Product",
                            "name": p.get('title', ''),
                            "url": f"{self.site_url}/products/{p.get('handle', '')}"
                        }
                    }
                    for i, p in enumerate(products[:50])  # Limit to 50 products
                ]
            }

        return self._to_script_tag(schema)

    def generate_organization_schema(self) -> str:
        """
        Generate Organization schema.

        Returns:
            JSON-LD script tag
        """
        if self.organization:
            return self._to_script_tag(self.organization.to_json_ld())

        # Generate basic organization schema
        schema = {
            "@context": "https://schema.org",
            "@type": "Organization",
            "name": self.site_name,
            "url": self.site_url
        }

        return self._to_script_tag(schema)

    def generate_local_business_schema(
        self,
        business: LocalBusinessSchema
    ) -> str:
        """
        Generate LocalBusiness schema.

        Args:
            business: LocalBusinessSchema object

        Returns:
            JSON-LD script tag
        """
        return self._to_script_tag(business.to_json_ld())

    def generate_page_schemas(
        self,
        page_type: str,
        data: Dict,
        include_breadcrumbs: bool = True,
        include_organization: bool = True
    ) -> str:
        """
        Generate all relevant schemas for a page.

        Args:
            page_type: Type of page (product, collection, article, faq)
            data: Page data
            include_breadcrumbs: Whether to include breadcrumbs
            include_organization: Whether to include organization schema

        Returns:
            Combined JSON-LD script tags
        """
        schemas = []

        # Add page-specific schema
        if page_type == 'product':
            schemas.append(self.generate_product_schema(data))
            if include_breadcrumbs:
                schemas.append(self.generate_breadcrumbs_from_path(
                    f"/products/{data.get('handle', '')}",
                    {data.get('handle', ''): data.get('title', '')}
                ))

        elif page_type == 'collection':
            schemas.append(self.generate_collection_schema(data))
            if include_breadcrumbs:
                schemas.append(self.generate_breadcrumbs_from_path(
                    f"/collections/{data.get('handle', '')}",
                    {data.get('handle', ''): data.get('title', '')}
                ))

        elif page_type == 'article':
            schemas.append(self.generate_article_schema(data, 'BlogPosting'))
            if include_breadcrumbs:
                schemas.append(self.generate_breadcrumbs_from_path(
                    f"/blog/{data.get('handle', '')}",
                    {'blog': 'Blog', data.get('handle', ''): data.get('title', '')}
                ))

        elif page_type == 'faq':
            faqs = [FAQItem(q['question'], q['answer']) for q in data.get('faqs', [])]
            schemas.append(self.generate_faq_schema(faqs))

        elif page_type == 'homepage':
            schemas.append(self.generate_website_schema('/search?q={search_term_string}'))

        # Add organization schema
        if include_organization:
            schemas.append(self.generate_organization_schema())

        return '\n'.join(schemas)

    def _product_dict_to_schema(self, product: Dict) -> ProductSchema:
        """Convert product dictionary to ProductSchema."""
        price = ""
        if product.get('variants'):
            price = str(product['variants'][0].get('price', ''))

        return ProductSchema(
            name=product.get('title', ''),
            description=self._clean_description(product.get('description', '')),
            sku=product.get('variants', [{}])[0].get('sku', ''),
            brand=product.get('vendor', self.site_name),
            image=[img.get('src', '') for img in product.get('images', [])],
            url=f"{self.site_url}/products/{product.get('handle', '')}",
            price=price,
            seller_name=self.site_name
        )

    def _clean_description(self, text: str) -> str:
        """Clean HTML from description."""
        import re
        clean = re.sub(r'<[^>]+>', '', text)
        clean = re.sub(r'\s+', ' ', clean)
        return clean.strip()[:500]  # Limit length

    def _generate_excerpt(self, content: str, max_length: int = 200) -> str:
        """Generate excerpt from content."""
        clean = self._clean_description(content)
        if len(clean) <= max_length:
            return clean
        return clean[:max_length].rsplit(' ', 1)[0] + '...'

    def _to_script_tag(self, schema: Dict) -> str:
        """Wrap schema in script tag."""
        json_str = json.dumps(schema, indent=2, ensure_ascii=False)
        return f'<script type="application/ld+json">\n{json_str}\n</script>'

    def validate_schema(self, schema: Dict) -> List[str]:
        """
        Validate schema for common issues.

        Args:
            schema: Schema dictionary

        Returns:
            List of validation issues
        """
        issues = []

        if not schema.get('@context'):
            issues.append("Missing @context")

        if not schema.get('@type'):
            issues.append("Missing @type")

        schema_type = schema.get('@type', '')

        if schema_type == 'Product':
            if not schema.get('name'):
                issues.append("Product: Missing name")
            if not schema.get('offers'):
                issues.append("Product: Missing offers (price)")
            if not schema.get('image'):
                issues.append("Product: Missing image")

        elif schema_type == 'Organization':
            if not schema.get('name'):
                issues.append("Organization: Missing name")
            if not schema.get('url'):
                issues.append("Organization: Missing url")

        elif schema_type == 'BreadcrumbList':
            if not schema.get('itemListElement'):
                issues.append("BreadcrumbList: Missing items")

        return issues

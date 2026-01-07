"""
Product Migrator Module
Website Redesign System

Handles product data migration:
- Import from various e-commerce platforms
- Data transformation and validation
- Image migration
- Variant handling
- Inventory sync
"""

import csv
import json
import logging
import re
from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from enum import Enum
from pathlib import Path
from typing import Dict, List, Optional, Any, Callable, Generator
from uuid import uuid4

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SourcePlatform(Enum):
    """Source e-commerce platforms."""
    SHOPIFY = "shopify"
    WOOCOMMERCE = "woocommerce"
    BIGCOMMERCE = "bigcommerce"
    MAGENTO = "magento"
    SQUARESPACE = "squarespace"
    WIX = "wix"
    CUSTOM = "custom"
    CSV = "csv"


class MigrationStatus(Enum):
    """Migration statuses."""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    PARTIAL = "partial"


@dataclass
class ProductVariant:
    """A product variant."""
    id: str = ""
    sku: str = ""
    title: str = ""
    price: Decimal = Decimal("0")
    compare_at_price: Optional[Decimal] = None
    inventory_quantity: int = 0
    weight: Decimal = Decimal("0")
    weight_unit: str = "lb"
    barcode: str = ""
    option1: str = ""
    option2: str = ""
    option3: str = ""
    image_url: str = ""
    requires_shipping: bool = True
    taxable: bool = True

    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return {
            'id': self.id,
            'sku': self.sku,
            'title': self.title,
            'price': str(self.price),
            'compare_at_price': str(self.compare_at_price) if self.compare_at_price else None,
            'inventory_quantity': self.inventory_quantity,
            'weight': str(self.weight),
            'weight_unit': self.weight_unit,
            'barcode': self.barcode,
            'option1': self.option1,
            'option2': self.option2,
            'option3': self.option3,
            'image_url': self.image_url,
            'requires_shipping': self.requires_shipping,
            'taxable': self.taxable
        }


@dataclass
class ProductImage:
    """A product image."""
    id: str = ""
    src: str = ""
    alt: str = ""
    position: int = 0
    variant_ids: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return {
            'id': self.id,
            'src': self.src,
            'alt': self.alt,
            'position': self.position,
            'variant_ids': self.variant_ids
        }


@dataclass
class Product:
    """A product to migrate."""
    id: str = ""
    title: str = ""
    handle: str = ""
    description: str = ""
    vendor: str = ""
    product_type: str = ""
    tags: List[str] = field(default_factory=list)
    variants: List[ProductVariant] = field(default_factory=list)
    images: List[ProductImage] = field(default_factory=list)
    options: List[Dict] = field(default_factory=list)
    status: str = "active"
    published_at: Optional[datetime] = None
    seo_title: str = ""
    seo_description: str = ""
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    metadata: Dict = field(default_factory=dict)

    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return {
            'id': self.id,
            'title': self.title,
            'handle': self.handle,
            'description': self.description,
            'vendor': self.vendor,
            'product_type': self.product_type,
            'tags': self.tags,
            'variants': [v.to_dict() for v in self.variants],
            'images': [i.to_dict() for i in self.images],
            'options': self.options,
            'status': self.status,
            'published_at': self.published_at.isoformat() if self.published_at else None,
            'seo_title': self.seo_title,
            'seo_description': self.seo_description,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
            'metadata': self.metadata
        }

    @property
    def price_range(self) -> tuple:
        """Get price range across variants."""
        if not self.variants:
            return (Decimal("0"), Decimal("0"))
        prices = [v.price for v in self.variants]
        return (min(prices), max(prices))

    @property
    def total_inventory(self) -> int:
        """Get total inventory across variants."""
        return sum(v.inventory_quantity for v in self.variants)

    def generate_handle(self) -> str:
        """Generate URL-safe handle from title."""
        handle = self.title.lower()
        handle = re.sub(r'[^a-z0-9]+', '-', handle)
        handle = handle.strip('-')
        return handle


@dataclass
class Collection:
    """A product collection/category."""
    id: str = ""
    title: str = ""
    handle: str = ""
    description: str = ""
    image_url: str = ""
    product_ids: List[str] = field(default_factory=list)
    sort_order: str = "manual"
    published: bool = True
    seo_title: str = ""
    seo_description: str = ""

    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return {
            'id': self.id,
            'title': self.title,
            'handle': self.handle,
            'description': self.description,
            'image_url': self.image_url,
            'product_ids': self.product_ids,
            'sort_order': self.sort_order,
            'published': self.published,
            'seo_title': self.seo_title,
            'seo_description': self.seo_description
        }


@dataclass
class MigrationResult:
    """Result of a migration operation."""
    status: MigrationStatus
    products_migrated: int = 0
    products_failed: int = 0
    collections_migrated: int = 0
    images_migrated: int = 0
    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    duration_seconds: float = 0
    output_path: str = ""

    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return {
            'status': self.status.value,
            'products_migrated': self.products_migrated,
            'products_failed': self.products_failed,
            'collections_migrated': self.collections_migrated,
            'images_migrated': self.images_migrated,
            'errors': self.errors,
            'warnings': self.warnings,
            'duration_seconds': self.duration_seconds,
            'output_path': self.output_path
        }


class ProductMigrator:
    """
    Product data migration system.

    Handles:
    - Import from multiple platforms
    - Data transformation
    - Validation
    - Image download
    - Export to target format
    """

    # Platform-specific field mappings
    FIELD_MAPPINGS = {
        SourcePlatform.SHOPIFY: {
            'id': 'id',
            'title': 'title',
            'body_html': 'description',
            'vendor': 'vendor',
            'product_type': 'product_type',
            'handle': 'handle',
            'tags': 'tags',
            'status': 'status'
        },
        SourcePlatform.WOOCOMMERCE: {
            'id': 'id',
            'name': 'title',
            'description': 'description',
            'short_description': 'excerpt',
            'slug': 'handle',
            'status': 'status',
            'categories': 'product_type'
        },
        SourcePlatform.CSV: {
            'Handle': 'handle',
            'Title': 'title',
            'Body (HTML)': 'description',
            'Vendor': 'vendor',
            'Type': 'product_type',
            'Tags': 'tags',
            'Published': 'status'
        }
    }

    def __init__(self):
        self.products: List[Product] = []
        self.collections: List[Collection] = []
        self.validation_rules: List[Callable[[Product], List[str]]] = []

        # Add default validation rules
        self._add_default_validations()

        # Progress callback
        self.on_progress: Optional[Callable[[int, int, str], None]] = None

    def _add_default_validations(self):
        """Add default validation rules."""
        # Title required
        def validate_title(product: Product) -> List[str]:
            if not product.title:
                return ["Product title is required"]
            return []
        self.validation_rules.append(validate_title)

        # At least one variant
        def validate_variants(product: Product) -> List[str]:
            if not product.variants:
                return ["Product must have at least one variant"]
            return []
        self.validation_rules.append(validate_variants)

        # Valid prices
        def validate_prices(product: Product) -> List[str]:
            errors = []
            for i, variant in enumerate(product.variants):
                if variant.price < 0:
                    errors.append(f"Variant {i+1}: Price cannot be negative")
            return errors
        self.validation_rules.append(validate_prices)

    def import_from_shopify(self, data: List[Dict]) -> List[Product]:
        """Import products from Shopify JSON export."""
        products = []

        for item in data:
            product = Product(
                id=str(item.get('id', uuid4())),
                title=item.get('title', ''),
                handle=item.get('handle', ''),
                description=item.get('body_html', ''),
                vendor=item.get('vendor', ''),
                product_type=item.get('product_type', ''),
                tags=item.get('tags', '').split(', ') if isinstance(item.get('tags'), str) else item.get('tags', []),
                status='active' if item.get('status') == 'active' else 'draft'
            )

            # Import variants
            for var_data in item.get('variants', []):
                variant = ProductVariant(
                    id=str(var_data.get('id', uuid4())),
                    sku=var_data.get('sku', ''),
                    title=var_data.get('title', 'Default'),
                    price=Decimal(str(var_data.get('price', 0))),
                    compare_at_price=Decimal(str(var_data['compare_at_price']))
                        if var_data.get('compare_at_price') else None,
                    inventory_quantity=var_data.get('inventory_quantity', 0),
                    weight=Decimal(str(var_data.get('weight', 0))),
                    weight_unit=var_data.get('weight_unit', 'lb'),
                    barcode=var_data.get('barcode', ''),
                    option1=var_data.get('option1', ''),
                    option2=var_data.get('option2', ''),
                    option3=var_data.get('option3', ''),
                    requires_shipping=var_data.get('requires_shipping', True),
                    taxable=var_data.get('taxable', True)
                )
                product.variants.append(variant)

            # Import images
            for img_data in item.get('images', []):
                image = ProductImage(
                    id=str(img_data.get('id', uuid4())),
                    src=img_data.get('src', ''),
                    alt=img_data.get('alt', ''),
                    position=img_data.get('position', 0),
                    variant_ids=[str(v) for v in img_data.get('variant_ids', [])]
                )
                product.images.append(image)

            # Import options
            product.options = item.get('options', [])

            # SEO
            if item.get('metafields_global_title_tag'):
                product.seo_title = item['metafields_global_title_tag']
            if item.get('metafields_global_description_tag'):
                product.seo_description = item['metafields_global_description_tag']

            products.append(product)

        self.products.extend(products)
        logger.info(f"Imported {len(products)} products from Shopify")
        return products

    def import_from_woocommerce(self, data: List[Dict]) -> List[Product]:
        """Import products from WooCommerce JSON export."""
        products = []

        for item in data:
            product = Product(
                id=str(item.get('id', uuid4())),
                title=item.get('name', ''),
                handle=item.get('slug', ''),
                description=item.get('description', ''),
                vendor='',
                product_type=item.get('categories', [{}])[0].get('name', '') if item.get('categories') else '',
                tags=[t.get('name', '') for t in item.get('tags', [])],
                status='active' if item.get('status') == 'publish' else 'draft'
            )

            # Handle simple vs variable products
            if item.get('type') == 'variable':
                for var_data in item.get('variations', []):
                    variant = self._woo_variant_to_variant(var_data, item)
                    product.variants.append(variant)
            else:
                # Simple product - single variant
                variant = ProductVariant(
                    id=str(item.get('id', uuid4())),
                    sku=item.get('sku', ''),
                    title='Default',
                    price=Decimal(str(item.get('price', 0))),
                    compare_at_price=Decimal(str(item['regular_price']))
                        if item.get('regular_price') and item.get('sale_price') else None,
                    inventory_quantity=item.get('stock_quantity', 0) or 0,
                    weight=Decimal(str(item.get('weight', 0) or 0))
                )
                product.variants.append(variant)

            # Import images
            for i, img_data in enumerate(item.get('images', [])):
                image = ProductImage(
                    id=str(img_data.get('id', uuid4())),
                    src=img_data.get('src', ''),
                    alt=img_data.get('alt', ''),
                    position=i
                )
                product.images.append(image)

            # SEO from Yoast or similar
            if item.get('yoast_head_json'):
                yoast = item['yoast_head_json']
                product.seo_title = yoast.get('title', '')
                product.seo_description = yoast.get('description', '')

            products.append(product)

        self.products.extend(products)
        logger.info(f"Imported {len(products)} products from WooCommerce")
        return products

    def _woo_variant_to_variant(self, var_data: Dict, parent: Dict) -> ProductVariant:
        """Convert WooCommerce variation to ProductVariant."""
        # Get option values from attributes
        options = []
        for attr in var_data.get('attributes', []):
            options.append(attr.get('option', ''))

        return ProductVariant(
            id=str(var_data.get('id', uuid4())),
            sku=var_data.get('sku', ''),
            title=' / '.join(options) if options else 'Default',
            price=Decimal(str(var_data.get('price', 0))),
            compare_at_price=Decimal(str(var_data['regular_price']))
                if var_data.get('regular_price') and var_data.get('sale_price') else None,
            inventory_quantity=var_data.get('stock_quantity', 0) or 0,
            weight=Decimal(str(var_data.get('weight', 0) or 0)),
            option1=options[0] if len(options) > 0 else '',
            option2=options[1] if len(options) > 1 else '',
            option3=options[2] if len(options) > 2 else '',
            image_url=var_data.get('image', {}).get('src', '')
        )

    def import_from_csv(self, file_path: str) -> List[Product]:
        """Import products from CSV file (Shopify format)."""
        products = []
        current_product = None

        with open(file_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)

            for row in reader:
                handle = row.get('Handle', '')

                # New product
                if handle and (not current_product or current_product.handle != handle):
                    if current_product:
                        products.append(current_product)

                    current_product = Product(
                        id=str(uuid4()),
                        handle=handle,
                        title=row.get('Title', ''),
                        description=row.get('Body (HTML)', ''),
                        vendor=row.get('Vendor', ''),
                        product_type=row.get('Type', ''),
                        tags=row.get('Tags', '').split(', ') if row.get('Tags') else [],
                        status='active' if row.get('Published', '').lower() == 'true' else 'draft',
                        seo_title=row.get('SEO Title', ''),
                        seo_description=row.get('SEO Description', '')
                    )

                    # Extract options from header
                    option_names = []
                    for i in range(1, 4):
                        opt_name = row.get(f'Option{i} Name')
                        if opt_name:
                            option_names.append({'name': opt_name, 'values': []})
                    current_product.options = option_names

                # Add variant
                if current_product:
                    variant = ProductVariant(
                        id=str(uuid4()),
                        sku=row.get('Variant SKU', ''),
                        title=self._build_variant_title(row),
                        price=Decimal(row.get('Variant Price', '0') or '0'),
                        compare_at_price=Decimal(row['Variant Compare At Price'])
                            if row.get('Variant Compare At Price') else None,
                        inventory_quantity=int(row.get('Variant Inventory Qty', '0') or '0'),
                        weight=Decimal(row.get('Variant Grams', '0') or '0') / 1000,
                        weight_unit='kg',
                        barcode=row.get('Variant Barcode', ''),
                        option1=row.get('Option1 Value', ''),
                        option2=row.get('Option2 Value', ''),
                        option3=row.get('Option3 Value', ''),
                        requires_shipping=row.get('Variant Requires Shipping', '').lower() == 'true',
                        taxable=row.get('Variant Taxable', '').lower() == 'true'
                    )
                    current_product.variants.append(variant)

                    # Collect option values
                    for i, opt in enumerate(current_product.options):
                        val = row.get(f'Option{i+1} Value', '')
                        if val and val not in opt['values']:
                            opt['values'].append(val)

                    # Add image if present
                    if row.get('Image Src'):
                        image = ProductImage(
                            id=str(uuid4()),
                            src=row['Image Src'],
                            alt=row.get('Image Alt Text', ''),
                            position=len(current_product.images)
                        )
                        current_product.images.append(image)

            # Don't forget the last product
            if current_product:
                products.append(current_product)

        self.products.extend(products)
        logger.info(f"Imported {len(products)} products from CSV")
        return products

    def _build_variant_title(self, row: Dict) -> str:
        """Build variant title from option values."""
        parts = []
        for i in range(1, 4):
            val = row.get(f'Option{i} Value', '')
            if val:
                parts.append(val)
        return ' / '.join(parts) if parts else 'Default'

    def import_from_crawled_data(self, crawl_data: Dict) -> List[Product]:
        """Import products from crawler output."""
        products = []

        for item in crawl_data.get('products', []):
            product = Product(
                id=str(uuid4()),
                title=item.get('name', ''),
                handle=self._generate_handle(item.get('name', '')),
                description=item.get('description', ''),
                product_type=item.get('category', ''),
                status='active'
            )

            # Create variant from price info
            variant = ProductVariant(
                id=str(uuid4()),
                sku=item.get('sku', ''),
                title='Default',
                price=Decimal(str(item.get('price', 0))),
                compare_at_price=Decimal(str(item['original_price']))
                    if item.get('original_price') else None
            )
            product.variants.append(variant)

            # Add images
            for i, img_url in enumerate(item.get('images', [])):
                image = ProductImage(
                    id=str(uuid4()),
                    src=img_url,
                    position=i
                )
                product.images.append(image)

            products.append(product)

        self.products.extend(products)
        logger.info(f"Imported {len(products)} products from crawled data")
        return products

    def _generate_handle(self, title: str) -> str:
        """Generate URL-safe handle from title."""
        handle = title.lower()
        handle = re.sub(r'[^a-z0-9]+', '-', handle)
        handle = handle.strip('-')
        return handle

    def validate_products(self) -> Dict[str, List[str]]:
        """Validate all products."""
        results = {}

        for product in self.products:
            errors = []
            for rule in self.validation_rules:
                errors.extend(rule(product))

            if errors:
                results[product.id] = errors

        logger.info(f"Validated {len(self.products)} products, {len(results)} have errors")
        return results

    def transform_products(
        self,
        transformations: List[Callable[[Product], Product]]
    ) -> List[Product]:
        """Apply transformations to all products."""
        transformed = []

        for product in self.products:
            for transform in transformations:
                product = transform(product)
            transformed.append(product)

        self.products = transformed
        logger.info(f"Applied {len(transformations)} transformations to {len(self.products)} products")
        return transformed

    def filter_products(self, predicate: Callable[[Product], bool]) -> List[Product]:
        """Filter products by predicate."""
        filtered = [p for p in self.products if predicate(p)]
        logger.info(f"Filtered {len(self.products)} products to {len(filtered)}")
        return filtered

    def export_to_shopify(self, output_path: str) -> str:
        """Export products to Shopify-compatible JSON."""
        data = {
            'products': [self._product_to_shopify(p) for p in self.products]
        }

        output_file = Path(output_path) / 'products.json'
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, default=str)

        logger.info(f"Exported {len(self.products)} products to {output_file}")
        return str(output_file)

    def _product_to_shopify(self, product: Product) -> Dict:
        """Convert product to Shopify format."""
        return {
            'title': product.title,
            'body_html': product.description,
            'vendor': product.vendor,
            'product_type': product.product_type,
            'handle': product.handle or product.generate_handle(),
            'tags': ', '.join(product.tags),
            'status': product.status,
            'variants': [
                {
                    'title': v.title,
                    'price': str(v.price),
                    'compare_at_price': str(v.compare_at_price) if v.compare_at_price else None,
                    'sku': v.sku,
                    'barcode': v.barcode,
                    'inventory_quantity': v.inventory_quantity,
                    'weight': float(v.weight),
                    'weight_unit': v.weight_unit,
                    'option1': v.option1 or None,
                    'option2': v.option2 or None,
                    'option3': v.option3 or None,
                    'requires_shipping': v.requires_shipping,
                    'taxable': v.taxable
                }
                for v in product.variants
            ],
            'images': [
                {
                    'src': img.src,
                    'alt': img.alt,
                    'position': img.position
                }
                for img in product.images
            ],
            'options': product.options,
            'metafields_global_title_tag': product.seo_title,
            'metafields_global_description_tag': product.seo_description
        }

    def export_to_csv(self, output_path: str) -> str:
        """Export products to Shopify CSV format."""
        output_file = Path(output_path) / 'products.csv'

        fieldnames = [
            'Handle', 'Title', 'Body (HTML)', 'Vendor', 'Type', 'Tags', 'Published',
            'Option1 Name', 'Option1 Value', 'Option2 Name', 'Option2 Value',
            'Option3 Name', 'Option3 Value', 'Variant SKU', 'Variant Grams',
            'Variant Inventory Qty', 'Variant Price', 'Variant Compare At Price',
            'Variant Requires Shipping', 'Variant Taxable', 'Variant Barcode',
            'Image Src', 'Image Alt Text', 'SEO Title', 'SEO Description'
        ]

        with open(output_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()

            for product in self.products:
                # First row with product info and first variant
                for i, variant in enumerate(product.variants):
                    row = {
                        'Handle': product.handle or product.generate_handle(),
                        'Title': product.title if i == 0 else '',
                        'Body (HTML)': product.description if i == 0 else '',
                        'Vendor': product.vendor if i == 0 else '',
                        'Type': product.product_type if i == 0 else '',
                        'Tags': ', '.join(product.tags) if i == 0 else '',
                        'Published': 'TRUE' if product.status == 'active' else 'FALSE',
                        'Option1 Name': product.options[0]['name'] if product.options else '',
                        'Option1 Value': variant.option1,
                        'Option2 Name': product.options[1]['name'] if len(product.options) > 1 else '',
                        'Option2 Value': variant.option2,
                        'Option3 Name': product.options[2]['name'] if len(product.options) > 2 else '',
                        'Option3 Value': variant.option3,
                        'Variant SKU': variant.sku,
                        'Variant Grams': int(variant.weight * 1000),
                        'Variant Inventory Qty': variant.inventory_quantity,
                        'Variant Price': str(variant.price),
                        'Variant Compare At Price': str(variant.compare_at_price) if variant.compare_at_price else '',
                        'Variant Requires Shipping': 'TRUE' if variant.requires_shipping else 'FALSE',
                        'Variant Taxable': 'TRUE' if variant.taxable else 'FALSE',
                        'Variant Barcode': variant.barcode,
                        'Image Src': product.images[i].src if i < len(product.images) else '',
                        'Image Alt Text': product.images[i].alt if i < len(product.images) else '',
                        'SEO Title': product.seo_title if i == 0 else '',
                        'SEO Description': product.seo_description if i == 0 else ''
                    }
                    writer.writerow(row)

        logger.info(f"Exported {len(self.products)} products to {output_file}")
        return str(output_file)

    def export_to_woocommerce(self, output_path: str) -> str:
        """Export products to WooCommerce-compatible JSON."""
        data = [self._product_to_woocommerce(p) for p in self.products]

        output_file = Path(output_path) / 'woocommerce_products.json'
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, default=str)

        logger.info(f"Exported {len(self.products)} products to {output_file}")
        return str(output_file)

    def _product_to_woocommerce(self, product: Product) -> Dict:
        """Convert product to WooCommerce format."""
        is_variable = len(product.variants) > 1

        base = {
            'name': product.title,
            'slug': product.handle or product.generate_handle(),
            'type': 'variable' if is_variable else 'simple',
            'status': 'publish' if product.status == 'active' else 'draft',
            'description': product.description,
            'tags': [{'name': tag} for tag in product.tags],
            'images': [
                {'src': img.src, 'alt': img.alt}
                for img in product.images
            ]
        }

        if is_variable:
            # Variable product
            base['attributes'] = [
                {
                    'name': opt['name'],
                    'options': opt['values'],
                    'variation': True,
                    'visible': True
                }
                for opt in product.options
            ]
            base['variations'] = [
                {
                    'sku': v.sku,
                    'regular_price': str(v.compare_at_price or v.price),
                    'sale_price': str(v.price) if v.compare_at_price else '',
                    'stock_quantity': v.inventory_quantity,
                    'weight': str(v.weight),
                    'attributes': [
                        {'name': product.options[i]['name'], 'option': getattr(v, f'option{i+1}')}
                        for i in range(len(product.options))
                        if getattr(v, f'option{i+1}')
                    ]
                }
                for v in product.variants
            ]
        else:
            # Simple product
            v = product.variants[0] if product.variants else ProductVariant()
            base['sku'] = v.sku
            base['regular_price'] = str(v.compare_at_price or v.price)
            base['sale_price'] = str(v.price) if v.compare_at_price else ''
            base['stock_quantity'] = v.inventory_quantity
            base['weight'] = str(v.weight)

        return base

    def migrate(
        self,
        source: SourcePlatform,
        source_data: Any,
        output_path: str,
        target_format: str = 'shopify'
    ) -> MigrationResult:
        """
        Run complete migration.

        Args:
            source: Source platform
            source_data: Data from source (file path or dict)
            output_path: Output directory
            target_format: Target format (shopify, woocommerce, csv)

        Returns:
            MigrationResult with details
        """
        start_time = datetime.now()
        result = MigrationResult(status=MigrationStatus.IN_PROGRESS)

        try:
            # Import
            if source == SourcePlatform.SHOPIFY:
                if isinstance(source_data, str):
                    with open(source_data) as f:
                        data = json.load(f)
                    self.import_from_shopify(data.get('products', data))
                else:
                    self.import_from_shopify(source_data)

            elif source == SourcePlatform.WOOCOMMERCE:
                if isinstance(source_data, str):
                    with open(source_data) as f:
                        data = json.load(f)
                    self.import_from_woocommerce(data)
                else:
                    self.import_from_woocommerce(source_data)

            elif source == SourcePlatform.CSV:
                self.import_from_csv(source_data)

            elif source == SourcePlatform.CUSTOM:
                self.import_from_crawled_data(source_data)

            # Validate
            validation_errors = self.validate_products()
            for product_id, errors in validation_errors.items():
                result.warnings.extend([f"Product {product_id}: {e}" for e in errors])

            # Export
            output_dir = Path(output_path)
            output_dir.mkdir(parents=True, exist_ok=True)

            if target_format == 'shopify':
                result.output_path = self.export_to_shopify(str(output_dir))
            elif target_format == 'woocommerce':
                result.output_path = self.export_to_woocommerce(str(output_dir))
            elif target_format == 'csv':
                result.output_path = self.export_to_csv(str(output_dir))

            result.products_migrated = len(self.products)
            result.images_migrated = sum(len(p.images) for p in self.products)
            result.status = MigrationStatus.COMPLETED

        except Exception as e:
            result.status = MigrationStatus.FAILED
            result.errors.append(str(e))
            logger.error(f"Migration failed: {e}")

        result.duration_seconds = (datetime.now() - start_time).total_seconds()
        return result

    def get_summary(self) -> Dict:
        """Get summary of loaded products."""
        total_variants = sum(len(p.variants) for p in self.products)
        total_images = sum(len(p.images) for p in self.products)

        prices = []
        for p in self.products:
            for v in p.variants:
                prices.append(v.price)

        return {
            'total_products': len(self.products),
            'total_variants': total_variants,
            'total_images': total_images,
            'price_range': {
                'min': str(min(prices)) if prices else '0',
                'max': str(max(prices)) if prices else '0',
                'avg': str(sum(prices) / len(prices)) if prices else '0'
            },
            'product_types': list(set(p.product_type for p in self.products if p.product_type)),
            'vendors': list(set(p.vendor for p in self.products if p.vendor))
        }

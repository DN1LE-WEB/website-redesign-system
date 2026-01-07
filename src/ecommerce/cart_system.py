"""
Cart System Module
Website Redesign System

Shopping cart functionality:
- Persistent cart (localStorage + server sync)
- Real-time inventory checking
- Quantity limits per item
- Automatic discount application
- Shipping estimate calculation
- Tax calculation
- Save for later functionality
- Cart abandonment recovery hooks
"""

import json
import logging
import hashlib
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from decimal import Decimal, ROUND_HALF_UP
from enum import Enum
from typing import Dict, List, Optional, Any, Callable
from uuid import uuid4

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DiscountType(Enum):
    """Types of discounts."""
    PERCENTAGE = "percentage"
    FIXED_AMOUNT = "fixed_amount"
    FREE_SHIPPING = "free_shipping"
    BUY_X_GET_Y = "buy_x_get_y"


class ShippingMethod(Enum):
    """Shipping methods."""
    STANDARD = "standard"
    EXPRESS = "express"
    OVERNIGHT = "overnight"
    PICKUP = "pickup"
    FREE = "free"


@dataclass
class CartDiscount:
    """A discount applied to the cart."""
    code: str
    type: DiscountType
    value: Decimal
    description: str
    min_purchase: Decimal = Decimal("0")
    max_uses: int = 0
    expires_at: Optional[datetime] = None
    applicable_products: List[str] = field(default_factory=list)
    applicable_categories: List[str] = field(default_factory=list)

    def is_valid(self, cart_total: Decimal) -> bool:
        """Check if discount is valid for given cart total."""
        if self.expires_at and datetime.now() > self.expires_at:
            return False
        if cart_total < self.min_purchase:
            return False
        return True

    def calculate_discount(self, subtotal: Decimal) -> Decimal:
        """Calculate discount amount."""
        if self.type == DiscountType.PERCENTAGE:
            return (subtotal * self.value / 100).quantize(
                Decimal("0.01"), rounding=ROUND_HALF_UP
            )
        elif self.type == DiscountType.FIXED_AMOUNT:
            return min(self.value, subtotal)
        return Decimal("0")


@dataclass
class CartItem:
    """An item in the shopping cart."""
    id: str
    product_id: str
    variant_id: Optional[str]
    name: str
    price: Decimal
    compare_at_price: Optional[Decimal] = None
    quantity: int = 1
    max_quantity: int = 99
    image_url: str = ""
    variant_title: str = ""
    sku: str = ""
    weight: Decimal = Decimal("0")
    requires_shipping: bool = True
    taxable: bool = True
    properties: Dict[str, Any] = field(default_factory=dict)
    saved_for_later: bool = False

    @property
    def line_total(self) -> Decimal:
        """Calculate line total."""
        return (self.price * self.quantity).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        )

    @property
    def savings(self) -> Decimal:
        """Calculate savings from compare at price."""
        if self.compare_at_price and self.compare_at_price > self.price:
            return ((self.compare_at_price - self.price) * self.quantity).quantize(
                Decimal("0.01"), rounding=ROUND_HALF_UP
            )
        return Decimal("0")

    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return {
            'id': self.id,
            'product_id': self.product_id,
            'variant_id': self.variant_id,
            'name': self.name,
            'price': str(self.price),
            'compare_at_price': str(self.compare_at_price) if self.compare_at_price else None,
            'quantity': self.quantity,
            'max_quantity': self.max_quantity,
            'image_url': self.image_url,
            'variant_title': self.variant_title,
            'sku': self.sku,
            'weight': str(self.weight),
            'requires_shipping': self.requires_shipping,
            'taxable': self.taxable,
            'properties': self.properties,
            'saved_for_later': self.saved_for_later,
            'line_total': str(self.line_total),
            'savings': str(self.savings)
        }

    @classmethod
    def from_dict(cls, data: Dict) -> 'CartItem':
        """Create from dictionary."""
        return cls(
            id=data['id'],
            product_id=data['product_id'],
            variant_id=data.get('variant_id'),
            name=data['name'],
            price=Decimal(data['price']),
            compare_at_price=Decimal(data['compare_at_price']) if data.get('compare_at_price') else None,
            quantity=data.get('quantity', 1),
            max_quantity=data.get('max_quantity', 99),
            image_url=data.get('image_url', ''),
            variant_title=data.get('variant_title', ''),
            sku=data.get('sku', ''),
            weight=Decimal(data.get('weight', '0')),
            requires_shipping=data.get('requires_shipping', True),
            taxable=data.get('taxable', True),
            properties=data.get('properties', {}),
            saved_for_later=data.get('saved_for_later', False)
        )


@dataclass
class ShippingRate:
    """A shipping rate option."""
    id: str
    method: ShippingMethod
    name: str
    price: Decimal
    description: str = ""
    estimated_days: str = ""
    carrier: str = ""


@dataclass
class TaxLine:
    """A tax line item."""
    title: str
    rate: Decimal
    amount: Decimal


@dataclass
class Cart:
    """Shopping cart with all items and calculations."""
    id: str
    items: List[CartItem] = field(default_factory=list)
    discounts: List[CartDiscount] = field(default_factory=list)
    shipping_rate: Optional[ShippingRate] = None
    tax_lines: List[TaxLine] = field(default_factory=list)
    note: str = ""
    email: str = ""
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    abandoned_at: Optional[datetime] = None
    recovered: bool = False
    currency: str = "USD"
    locale: str = "en-US"

    @property
    def active_items(self) -> List[CartItem]:
        """Get items not saved for later."""
        return [item for item in self.items if not item.saved_for_later]

    @property
    def saved_items(self) -> List[CartItem]:
        """Get items saved for later."""
        return [item for item in self.items if item.saved_for_later]

    @property
    def item_count(self) -> int:
        """Total number of active items."""
        return sum(item.quantity for item in self.active_items)

    @property
    def subtotal(self) -> Decimal:
        """Calculate subtotal before discounts."""
        return sum(item.line_total for item in self.active_items)

    @property
    def total_discount(self) -> Decimal:
        """Calculate total discount amount."""
        total = Decimal("0")
        for discount in self.discounts:
            if discount.is_valid(self.subtotal):
                total += discount.calculate_discount(self.subtotal)
        return total.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    @property
    def shipping_total(self) -> Decimal:
        """Get shipping total."""
        if not self.shipping_rate:
            return Decimal("0")
        # Check for free shipping discount
        for discount in self.discounts:
            if discount.type == DiscountType.FREE_SHIPPING and discount.is_valid(self.subtotal):
                return Decimal("0")
        return self.shipping_rate.price

    @property
    def tax_total(self) -> Decimal:
        """Calculate total tax."""
        return sum(tax.amount for tax in self.tax_lines)

    @property
    def total(self) -> Decimal:
        """Calculate cart total."""
        return (
            self.subtotal - self.total_discount + self.shipping_total + self.tax_total
        ).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    @property
    def total_savings(self) -> Decimal:
        """Calculate total savings (compare_at + discounts)."""
        item_savings = sum(item.savings for item in self.active_items)
        return item_savings + self.total_discount

    @property
    def requires_shipping(self) -> bool:
        """Check if cart requires shipping."""
        return any(item.requires_shipping for item in self.active_items)

    @property
    def total_weight(self) -> Decimal:
        """Calculate total weight."""
        return sum(item.weight * item.quantity for item in self.active_items)

    def to_dict(self) -> Dict:
        """Convert cart to dictionary."""
        return {
            'id': self.id,
            'items': [item.to_dict() for item in self.items],
            'discounts': [
                {
                    'code': d.code,
                    'type': d.type.value,
                    'value': str(d.value),
                    'description': d.description
                }
                for d in self.discounts
            ],
            'shipping_rate': {
                'id': self.shipping_rate.id,
                'method': self.shipping_rate.method.value,
                'name': self.shipping_rate.name,
                'price': str(self.shipping_rate.price),
                'estimated_days': self.shipping_rate.estimated_days
            } if self.shipping_rate else None,
            'tax_lines': [
                {'title': t.title, 'rate': str(t.rate), 'amount': str(t.amount)}
                for t in self.tax_lines
            ],
            'note': self.note,
            'email': self.email,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
            'currency': self.currency,
            'locale': self.locale,
            'item_count': self.item_count,
            'subtotal': str(self.subtotal),
            'total_discount': str(self.total_discount),
            'shipping_total': str(self.shipping_total),
            'tax_total': str(self.tax_total),
            'total': str(self.total),
            'total_savings': str(self.total_savings),
            'requires_shipping': self.requires_shipping,
            'total_weight': str(self.total_weight)
        }


class CartSystem:
    """
    Shopping cart management system.

    Features:
    - Add/remove/update items
    - Apply discount codes
    - Calculate shipping and taxes
    - Cart persistence
    - Inventory validation
    - Abandonment tracking
    """

    def __init__(
        self,
        inventory_checker: Optional[Callable[[str, int], bool]] = None,
        tax_calculator: Optional[Callable[[Decimal, str], List[TaxLine]]] = None,
        shipping_calculator: Optional[Callable[[Cart, str], List[ShippingRate]]] = None
    ):
        self.carts: Dict[str, Cart] = {}
        self.discount_codes: Dict[str, CartDiscount] = {}
        self.inventory_checker = inventory_checker
        self.tax_calculator = tax_calculator
        self.shipping_calculator = shipping_calculator

        # Event hooks
        self.on_cart_updated: List[Callable[[Cart], None]] = []
        self.on_cart_abandoned: List[Callable[[Cart], None]] = []
        self.on_discount_applied: List[Callable[[Cart, CartDiscount], None]] = []

    def create_cart(self, cart_id: Optional[str] = None) -> Cart:
        """Create a new cart."""
        cart_id = cart_id or str(uuid4())
        cart = Cart(id=cart_id)
        self.carts[cart_id] = cart
        logger.info(f"Created cart: {cart_id}")
        return cart

    def get_cart(self, cart_id: str) -> Optional[Cart]:
        """Get cart by ID."""
        return self.carts.get(cart_id)

    def add_item(
        self,
        cart_id: str,
        product_id: str,
        variant_id: Optional[str] = None,
        quantity: int = 1,
        properties: Optional[Dict] = None,
        **item_data
    ) -> Cart:
        """
        Add an item to the cart.

        Args:
            cart_id: Cart identifier
            product_id: Product identifier
            variant_id: Variant identifier (optional)
            quantity: Quantity to add
            properties: Custom properties
            **item_data: Additional item data (name, price, etc.)

        Returns:
            Updated cart
        """
        cart = self.get_cart(cart_id)
        if not cart:
            cart = self.create_cart(cart_id)

        # Check inventory if checker is available
        if self.inventory_checker:
            item_key = f"{product_id}:{variant_id}" if variant_id else product_id
            if not self.inventory_checker(item_key, quantity):
                raise ValueError(f"Insufficient inventory for {item_key}")

        # Check if item already exists
        existing_item = self._find_item(cart, product_id, variant_id, properties)

        if existing_item:
            new_quantity = existing_item.quantity + quantity
            if new_quantity > existing_item.max_quantity:
                raise ValueError(
                    f"Cannot add more than {existing_item.max_quantity} of this item"
                )
            existing_item.quantity = new_quantity
        else:
            # Create new item
            item = CartItem(
                id=str(uuid4()),
                product_id=product_id,
                variant_id=variant_id,
                name=item_data.get('name', 'Product'),
                price=Decimal(str(item_data.get('price', 0))),
                compare_at_price=Decimal(str(item_data['compare_at_price']))
                    if item_data.get('compare_at_price') else None,
                quantity=quantity,
                max_quantity=item_data.get('max_quantity', 99),
                image_url=item_data.get('image_url', ''),
                variant_title=item_data.get('variant_title', ''),
                sku=item_data.get('sku', ''),
                weight=Decimal(str(item_data.get('weight', 0))),
                requires_shipping=item_data.get('requires_shipping', True),
                taxable=item_data.get('taxable', True),
                properties=properties or {}
            )
            cart.items.append(item)

        cart.updated_at = datetime.now()
        self._trigger_cart_updated(cart)
        return cart

    def update_item(
        self,
        cart_id: str,
        item_id: str,
        quantity: Optional[int] = None,
        properties: Optional[Dict] = None
    ) -> Cart:
        """Update an item in the cart."""
        cart = self.get_cart(cart_id)
        if not cart:
            raise ValueError(f"Cart not found: {cart_id}")

        item = next((i for i in cart.items if i.id == item_id), None)
        if not item:
            raise ValueError(f"Item not found: {item_id}")

        if quantity is not None:
            if quantity <= 0:
                return self.remove_item(cart_id, item_id)
            if quantity > item.max_quantity:
                raise ValueError(f"Maximum quantity is {item.max_quantity}")

            # Check inventory
            if self.inventory_checker:
                item_key = f"{item.product_id}:{item.variant_id}" if item.variant_id else item.product_id
                if not self.inventory_checker(item_key, quantity):
                    raise ValueError("Insufficient inventory")

            item.quantity = quantity

        if properties is not None:
            item.properties = properties

        cart.updated_at = datetime.now()
        self._trigger_cart_updated(cart)
        return cart

    def remove_item(self, cart_id: str, item_id: str) -> Cart:
        """Remove an item from the cart."""
        cart = self.get_cart(cart_id)
        if not cart:
            raise ValueError(f"Cart not found: {cart_id}")

        cart.items = [i for i in cart.items if i.id != item_id]
        cart.updated_at = datetime.now()
        self._trigger_cart_updated(cart)
        return cart

    def clear_cart(self, cart_id: str) -> Cart:
        """Remove all items from cart."""
        cart = self.get_cart(cart_id)
        if not cart:
            raise ValueError(f"Cart not found: {cart_id}")

        cart.items = []
        cart.discounts = []
        cart.shipping_rate = None
        cart.tax_lines = []
        cart.updated_at = datetime.now()
        self._trigger_cart_updated(cart)
        return cart

    def save_for_later(self, cart_id: str, item_id: str) -> Cart:
        """Move item to saved for later."""
        cart = self.get_cart(cart_id)
        if not cart:
            raise ValueError(f"Cart not found: {cart_id}")

        item = next((i for i in cart.items if i.id == item_id), None)
        if not item:
            raise ValueError(f"Item not found: {item_id}")

        item.saved_for_later = True
        cart.updated_at = datetime.now()
        self._trigger_cart_updated(cart)
        return cart

    def move_to_cart(self, cart_id: str, item_id: str) -> Cart:
        """Move saved item back to cart."""
        cart = self.get_cart(cart_id)
        if not cart:
            raise ValueError(f"Cart not found: {cart_id}")

        item = next((i for i in cart.items if i.id == item_id), None)
        if not item:
            raise ValueError(f"Item not found: {item_id}")

        item.saved_for_later = False
        cart.updated_at = datetime.now()
        self._trigger_cart_updated(cart)
        return cart

    def apply_discount(self, cart_id: str, code: str) -> Cart:
        """Apply a discount code to the cart."""
        cart = self.get_cart(cart_id)
        if not cart:
            raise ValueError(f"Cart not found: {cart_id}")

        # Check if already applied
        if any(d.code.upper() == code.upper() for d in cart.discounts):
            raise ValueError("Discount code already applied")

        # Look up discount
        discount = self.discount_codes.get(code.upper())
        if not discount:
            raise ValueError("Invalid discount code")

        # Validate discount
        if not discount.is_valid(cart.subtotal):
            if discount.expires_at and datetime.now() > discount.expires_at:
                raise ValueError("Discount code has expired")
            if cart.subtotal < discount.min_purchase:
                raise ValueError(
                    f"Minimum purchase of ${discount.min_purchase} required"
                )

        cart.discounts.append(discount)
        cart.updated_at = datetime.now()

        # Trigger event
        for callback in self.on_discount_applied:
            callback(cart, discount)

        self._trigger_cart_updated(cart)
        return cart

    def remove_discount(self, cart_id: str, code: str) -> Cart:
        """Remove a discount code from the cart."""
        cart = self.get_cart(cart_id)
        if not cart:
            raise ValueError(f"Cart not found: {cart_id}")

        cart.discounts = [d for d in cart.discounts if d.code.upper() != code.upper()]
        cart.updated_at = datetime.now()
        self._trigger_cart_updated(cart)
        return cart

    def register_discount(self, discount: CartDiscount):
        """Register a discount code in the system."""
        self.discount_codes[discount.code.upper()] = discount
        logger.info(f"Registered discount: {discount.code}")

    def get_shipping_rates(self, cart_id: str, address: Dict) -> List[ShippingRate]:
        """Get available shipping rates for cart."""
        cart = self.get_cart(cart_id)
        if not cart:
            raise ValueError(f"Cart not found: {cart_id}")

        if not cart.requires_shipping:
            return []

        if self.shipping_calculator:
            return self.shipping_calculator(cart, address.get('country', 'US'))

        # Default shipping rates
        return self._default_shipping_rates(cart)

    def set_shipping_rate(self, cart_id: str, rate_id: str) -> Cart:
        """Set the shipping rate for cart."""
        cart = self.get_cart(cart_id)
        if not cart:
            raise ValueError(f"Cart not found: {cart_id}")

        rates = self._default_shipping_rates(cart)
        rate = next((r for r in rates if r.id == rate_id), None)

        if not rate:
            raise ValueError(f"Invalid shipping rate: {rate_id}")

        cart.shipping_rate = rate
        cart.updated_at = datetime.now()
        self._trigger_cart_updated(cart)
        return cart

    def calculate_taxes(self, cart_id: str, address: Dict) -> Cart:
        """Calculate taxes for cart."""
        cart = self.get_cart(cart_id)
        if not cart:
            raise ValueError(f"Cart not found: {cart_id}")

        if self.tax_calculator:
            taxable_amount = sum(
                item.line_total for item in cart.active_items if item.taxable
            )
            cart.tax_lines = self.tax_calculator(
                taxable_amount, address.get('state', '')
            )
        else:
            # Default tax calculation (example rate)
            cart.tax_lines = self._default_tax_calculation(cart, address)

        cart.updated_at = datetime.now()
        return cart

    def set_email(self, cart_id: str, email: str) -> Cart:
        """Set email for cart (for abandonment recovery)."""
        cart = self.get_cart(cart_id)
        if not cart:
            raise ValueError(f"Cart not found: {cart_id}")

        cart.email = email
        cart.updated_at = datetime.now()
        return cart

    def set_note(self, cart_id: str, note: str) -> Cart:
        """Set order note for cart."""
        cart = self.get_cart(cart_id)
        if not cart:
            raise ValueError(f"Cart not found: {cart_id}")

        cart.note = note
        cart.updated_at = datetime.now()
        return cart

    def mark_abandoned(self, cart_id: str):
        """Mark cart as abandoned."""
        cart = self.get_cart(cart_id)
        if not cart:
            return

        cart.abandoned_at = datetime.now()

        for callback in self.on_cart_abandoned:
            callback(cart)

    def check_abandoned_carts(self, threshold_minutes: int = 30):
        """Check for abandoned carts."""
        threshold = datetime.now() - timedelta(minutes=threshold_minutes)

        for cart in self.carts.values():
            if (
                cart.item_count > 0
                and cart.updated_at < threshold
                and not cart.abandoned_at
                and cart.email
            ):
                self.mark_abandoned(cart.id)

    def export_cart(self, cart_id: str) -> str:
        """Export cart as JSON string."""
        cart = self.get_cart(cart_id)
        if not cart:
            raise ValueError(f"Cart not found: {cart_id}")

        return json.dumps(cart.to_dict(), indent=2)

    def import_cart(self, cart_id: str, data: str) -> Cart:
        """Import cart from JSON string."""
        cart_data = json.loads(data)

        cart = self.get_cart(cart_id)
        if not cart:
            cart = self.create_cart(cart_id)

        # Restore items
        cart.items = [CartItem.from_dict(item) for item in cart_data.get('items', [])]
        cart.note = cart_data.get('note', '')
        cart.email = cart_data.get('email', '')

        return cart

    def _find_item(
        self,
        cart: Cart,
        product_id: str,
        variant_id: Optional[str],
        properties: Optional[Dict]
    ) -> Optional[CartItem]:
        """Find existing item in cart."""
        for item in cart.items:
            if (
                item.product_id == product_id
                and item.variant_id == variant_id
                and item.properties == (properties or {})
                and not item.saved_for_later
            ):
                return item
        return None

    def _default_shipping_rates(self, cart: Cart) -> List[ShippingRate]:
        """Generate default shipping rates."""
        subtotal = cart.subtotal

        rates = [
            ShippingRate(
                id="standard",
                method=ShippingMethod.STANDARD,
                name="Standard Shipping",
                price=Decimal("5.99") if subtotal < 50 else Decimal("0"),
                description="5-7 business days",
                estimated_days="5-7 business days",
                carrier="USPS"
            ),
            ShippingRate(
                id="express",
                method=ShippingMethod.EXPRESS,
                name="Express Shipping",
                price=Decimal("12.99"),
                description="2-3 business days",
                estimated_days="2-3 business days",
                carrier="UPS"
            ),
            ShippingRate(
                id="overnight",
                method=ShippingMethod.OVERNIGHT,
                name="Overnight Shipping",
                price=Decimal("24.99"),
                description="Next business day",
                estimated_days="1 business day",
                carrier="FedEx"
            )
        ]

        # Add free shipping if subtotal qualifies
        if subtotal >= 50:
            rates[0].description += " (FREE over $50)"

        return rates

    def _default_tax_calculation(self, cart: Cart, address: Dict) -> List[TaxLine]:
        """Default tax calculation."""
        state = address.get('state', '').upper()

        # Example tax rates by state
        tax_rates = {
            'CA': Decimal('0.0725'),
            'NY': Decimal('0.08'),
            'TX': Decimal('0.0625'),
            'FL': Decimal('0.06'),
            'WA': Decimal('0.065')
        }

        rate = tax_rates.get(state, Decimal('0'))
        if rate == 0:
            return []

        taxable_amount = sum(
            item.line_total for item in cart.active_items if item.taxable
        )

        tax_amount = (taxable_amount * rate).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        )

        return [
            TaxLine(
                title=f"Sales Tax ({state})",
                rate=rate,
                amount=tax_amount
            )
        ]

    def _trigger_cart_updated(self, cart: Cart):
        """Trigger cart updated callbacks."""
        for callback in self.on_cart_updated:
            callback(cart)

    def generate_client_js(self) -> str:
        """Generate JavaScript for client-side cart functionality."""
        return '''
// Cart System Client-Side JavaScript
class CartClient {
    constructor(apiBase = '/api/cart') {
        this.apiBase = apiBase;
        this.cartId = this.getCartId();
        this.listeners = [];
    }

    getCartId() {
        let cartId = localStorage.getItem('cart_id');
        if (!cartId) {
            cartId = 'cart_' + Math.random().toString(36).substr(2, 9);
            localStorage.setItem('cart_id', cartId);
        }
        return cartId;
    }

    async getCart() {
        const response = await fetch(`${this.apiBase}/${this.cartId}`);
        const cart = await response.json();
        this.notifyListeners(cart);
        return cart;
    }

    async addItem(productId, variantId, quantity = 1, properties = {}) {
        const response = await fetch(`${this.apiBase}/${this.cartId}/items`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ productId, variantId, quantity, properties })
        });
        const cart = await response.json();
        this.notifyListeners(cart);
        this.showNotification('Item added to cart');
        return cart;
    }

    async updateItem(itemId, quantity) {
        const response = await fetch(`${this.apiBase}/${this.cartId}/items/${itemId}`, {
            method: 'PATCH',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ quantity })
        });
        const cart = await response.json();
        this.notifyListeners(cart);
        return cart;
    }

    async removeItem(itemId) {
        const response = await fetch(`${this.apiBase}/${this.cartId}/items/${itemId}`, {
            method: 'DELETE'
        });
        const cart = await response.json();
        this.notifyListeners(cart);
        return cart;
    }

    async applyDiscount(code) {
        const response = await fetch(`${this.apiBase}/${this.cartId}/discounts`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ code })
        });
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.message);
        }
        const cart = await response.json();
        this.notifyListeners(cart);
        this.showNotification('Discount applied');
        return cart;
    }

    async removeDiscount(code) {
        const response = await fetch(`${this.apiBase}/${this.cartId}/discounts/${code}`, {
            method: 'DELETE'
        });
        const cart = await response.json();
        this.notifyListeners(cart);
        return cart;
    }

    async setShipping(rateId) {
        const response = await fetch(`${this.apiBase}/${this.cartId}/shipping`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ rateId })
        });
        const cart = await response.json();
        this.notifyListeners(cart);
        return cart;
    }

    subscribe(listener) {
        this.listeners.push(listener);
        return () => {
            this.listeners = this.listeners.filter(l => l !== listener);
        };
    }

    notifyListeners(cart) {
        this.listeners.forEach(listener => listener(cart));
        this.updateCartBadge(cart.item_count);
    }

    updateCartBadge(count) {
        const badges = document.querySelectorAll('.cart-count');
        badges.forEach(badge => {
            badge.textContent = count;
            badge.style.display = count > 0 ? 'inline-flex' : 'none';
        });
    }

    showNotification(message) {
        const notification = document.createElement('div');
        notification.className = 'cart-notification';
        notification.textContent = message;
        document.body.appendChild(notification);
        setTimeout(() => notification.classList.add('show'), 10);
        setTimeout(() => {
            notification.classList.remove('show');
            setTimeout(() => notification.remove(), 300);
        }, 2000);
    }

    saveForLater(itemId) {
        return fetch(`${this.apiBase}/${this.cartId}/items/${itemId}/save`, {
            method: 'POST'
        }).then(r => r.json()).then(cart => {
            this.notifyListeners(cart);
            return cart;
        });
    }

    moveToCart(itemId) {
        return fetch(`${this.apiBase}/${this.cartId}/items/${itemId}/restore`, {
            method: 'POST'
        }).then(r => r.json()).then(cart => {
            this.notifyListeners(cart);
            return cart;
        });
    }
}

// Initialize cart client
window.cart = new CartClient();

// Add notification styles
const style = document.createElement('style');
style.textContent = `
.cart-notification {
    position: fixed;
    bottom: 20px;
    right: 20px;
    background: #1f2937;
    color: white;
    padding: 1rem 1.5rem;
    border-radius: 8px;
    opacity: 0;
    transform: translateY(20px);
    transition: all 0.3s ease;
    z-index: 1000;
}
.cart-notification.show {
    opacity: 1;
    transform: translateY(0);
}
`;
document.head.appendChild(style);
'''

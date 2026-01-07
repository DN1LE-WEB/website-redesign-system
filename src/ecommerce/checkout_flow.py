"""
Checkout Flow Module
Website Redesign System

Multi-step checkout process:
- Contact information
- Shipping address
- Shipping method selection
- Payment method selection
- Order review and confirmation
- Guest checkout support
"""

import json
import logging
import re
from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from enum import Enum
from typing import Dict, List, Optional, Any, Callable
from uuid import uuid4

from .cart_system import Cart, CartSystem, ShippingRate

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class CheckoutStep(Enum):
    """Checkout steps."""
    CONTACT = "contact"
    SHIPPING_ADDRESS = "shipping_address"
    SHIPPING_METHOD = "shipping_method"
    PAYMENT = "payment"
    REVIEW = "review"
    CONFIRMATION = "confirmation"


class OrderStatus(Enum):
    """Order statuses."""
    PENDING = "pending"
    PROCESSING = "processing"
    PAID = "paid"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"
    REFUNDED = "refunded"


@dataclass
class Address:
    """Shipping/billing address."""
    first_name: str = ""
    last_name: str = ""
    company: str = ""
    address1: str = ""
    address2: str = ""
    city: str = ""
    state: str = ""
    postal_code: str = ""
    country: str = "US"
    phone: str = ""

    @property
    def full_name(self) -> str:
        """Get full name."""
        return f"{self.first_name} {self.last_name}".strip()

    @property
    def formatted(self) -> str:
        """Get formatted address."""
        lines = [self.full_name]
        if self.company:
            lines.append(self.company)
        lines.append(self.address1)
        if self.address2:
            lines.append(self.address2)
        lines.append(f"{self.city}, {self.state} {self.postal_code}")
        lines.append(self.country)
        return "\n".join(lines)

    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return {
            'first_name': self.first_name,
            'last_name': self.last_name,
            'company': self.company,
            'address1': self.address1,
            'address2': self.address2,
            'city': self.city,
            'state': self.state,
            'postal_code': self.postal_code,
            'country': self.country,
            'phone': self.phone
        }

    @classmethod
    def from_dict(cls, data: Dict) -> 'Address':
        """Create from dictionary."""
        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})

    def validate(self) -> List[str]:
        """Validate address fields."""
        errors = []
        if not self.first_name:
            errors.append("First name is required")
        if not self.last_name:
            errors.append("Last name is required")
        if not self.address1:
            errors.append("Address is required")
        if not self.city:
            errors.append("City is required")
        if not self.state:
            errors.append("State/Province is required")
        if not self.postal_code:
            errors.append("Postal code is required")
        if not self.country:
            errors.append("Country is required")
        return errors


@dataclass
class OrderLine:
    """Order line item."""
    product_id: str
    variant_id: Optional[str]
    name: str
    sku: str
    price: Decimal
    quantity: int
    image_url: str = ""
    variant_title: str = ""
    properties: Dict = field(default_factory=dict)

    @property
    def line_total(self) -> Decimal:
        return self.price * self.quantity


@dataclass
class Order:
    """A completed order."""
    id: str
    order_number: str
    email: str
    status: OrderStatus
    shipping_address: Address
    billing_address: Address
    lines: List[OrderLine]
    subtotal: Decimal
    discount_total: Decimal
    shipping_total: Decimal
    tax_total: Decimal
    total: Decimal
    shipping_method: str = ""
    payment_method: str = ""
    payment_id: str = ""
    note: str = ""
    discount_codes: List[str] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)
    paid_at: Optional[datetime] = None
    shipped_at: Optional[datetime] = None
    cancelled_at: Optional[datetime] = None
    tracking_number: str = ""
    tracking_url: str = ""
    currency: str = "USD"

    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return {
            'id': self.id,
            'order_number': self.order_number,
            'email': self.email,
            'status': self.status.value,
            'shipping_address': self.shipping_address.to_dict(),
            'billing_address': self.billing_address.to_dict(),
            'lines': [
                {
                    'product_id': line.product_id,
                    'variant_id': line.variant_id,
                    'name': line.name,
                    'sku': line.sku,
                    'price': str(line.price),
                    'quantity': line.quantity,
                    'image_url': line.image_url,
                    'variant_title': line.variant_title,
                    'line_total': str(line.line_total)
                }
                for line in self.lines
            ],
            'subtotal': str(self.subtotal),
            'discount_total': str(self.discount_total),
            'shipping_total': str(self.shipping_total),
            'tax_total': str(self.tax_total),
            'total': str(self.total),
            'shipping_method': self.shipping_method,
            'payment_method': self.payment_method,
            'note': self.note,
            'discount_codes': self.discount_codes,
            'created_at': self.created_at.isoformat(),
            'paid_at': self.paid_at.isoformat() if self.paid_at else None,
            'tracking_number': self.tracking_number,
            'tracking_url': self.tracking_url,
            'currency': self.currency
        }


@dataclass
class CheckoutSession:
    """A checkout session."""
    id: str
    cart_id: str
    current_step: CheckoutStep = CheckoutStep.CONTACT
    email: str = ""
    phone: str = ""
    shipping_address: Optional[Address] = None
    billing_address: Optional[Address] = None
    same_as_shipping: bool = True
    selected_shipping_rate: Optional[ShippingRate] = None
    payment_method: str = ""
    payment_token: str = ""
    accepts_marketing: bool = False
    order_note: str = ""
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None
    order_id: Optional[str] = None
    errors: List[str] = field(default_factory=list)
    guest_checkout: bool = True

    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return {
            'id': self.id,
            'cart_id': self.cart_id,
            'current_step': self.current_step.value,
            'email': self.email,
            'phone': self.phone,
            'shipping_address': self.shipping_address.to_dict() if self.shipping_address else None,
            'billing_address': self.billing_address.to_dict() if self.billing_address else None,
            'same_as_shipping': self.same_as_shipping,
            'selected_shipping_rate': {
                'id': self.selected_shipping_rate.id,
                'name': self.selected_shipping_rate.name,
                'price': str(self.selected_shipping_rate.price)
            } if self.selected_shipping_rate else None,
            'payment_method': self.payment_method,
            'accepts_marketing': self.accepts_marketing,
            'order_note': self.order_note,
            'created_at': self.created_at.isoformat(),
            'completed_at': self.completed_at.isoformat() if self.completed_at else None,
            'order_id': self.order_id,
            'errors': self.errors,
            'guest_checkout': self.guest_checkout
        }


class CheckoutFlow:
    """
    Multi-step checkout flow manager.

    Handles:
    - Step validation and progression
    - Address collection and validation
    - Shipping rate selection
    - Payment processing integration
    - Order creation
    """

    STEP_ORDER = [
        CheckoutStep.CONTACT,
        CheckoutStep.SHIPPING_ADDRESS,
        CheckoutStep.SHIPPING_METHOD,
        CheckoutStep.PAYMENT,
        CheckoutStep.REVIEW,
        CheckoutStep.CONFIRMATION
    ]

    def __init__(
        self,
        cart_system: CartSystem,
        payment_processor: Optional[Callable] = None,
        order_number_generator: Optional[Callable] = None
    ):
        self.cart_system = cart_system
        self.payment_processor = payment_processor
        self.order_number_generator = order_number_generator or self._default_order_number
        self.sessions: Dict[str, CheckoutSession] = {}
        self.orders: Dict[str, Order] = {}

        # Event hooks
        self.on_order_created: List[Callable[[Order], None]] = []
        self.on_step_completed: List[Callable[[CheckoutSession, CheckoutStep], None]] = []

        # Order counter
        self._order_counter = 1000

    def create_session(self, cart_id: str) -> CheckoutSession:
        """Create a new checkout session."""
        cart = self.cart_system.get_cart(cart_id)
        if not cart:
            raise ValueError(f"Cart not found: {cart_id}")

        if cart.item_count == 0:
            raise ValueError("Cannot checkout with empty cart")

        session = CheckoutSession(
            id=str(uuid4()),
            cart_id=cart_id
        )
        self.sessions[session.id] = session

        logger.info(f"Created checkout session: {session.id} for cart: {cart_id}")
        return session

    def get_session(self, session_id: str) -> Optional[CheckoutSession]:
        """Get checkout session by ID."""
        return self.sessions.get(session_id)

    def get_cart_for_session(self, session_id: str) -> Optional[Cart]:
        """Get the cart associated with a checkout session."""
        session = self.get_session(session_id)
        if not session:
            return None
        return self.cart_system.get_cart(session.cart_id)

    def set_contact(
        self,
        session_id: str,
        email: str,
        phone: str = "",
        accepts_marketing: bool = False
    ) -> CheckoutSession:
        """Set contact information."""
        session = self._get_session_or_error(session_id)

        # Validate email
        if not self._validate_email(email):
            session.errors = ["Please enter a valid email address"]
            return session

        session.email = email
        session.phone = phone
        session.accepts_marketing = accepts_marketing
        session.errors = []
        session.updated_at = datetime.now()

        # Update cart email for abandonment recovery
        self.cart_system.set_email(session.cart_id, email)

        return session

    def set_shipping_address(
        self,
        session_id: str,
        address: Dict
    ) -> CheckoutSession:
        """Set shipping address."""
        session = self._get_session_or_error(session_id)

        shipping_address = Address.from_dict(address)
        errors = shipping_address.validate()

        if errors:
            session.errors = errors
            return session

        session.shipping_address = shipping_address
        session.errors = []
        session.updated_at = datetime.now()

        # Calculate taxes based on address
        cart = self.cart_system.get_cart(session.cart_id)
        if cart:
            self.cart_system.calculate_taxes(session.cart_id, address)

        return session

    def set_billing_address(
        self,
        session_id: str,
        address: Dict,
        same_as_shipping: bool = False
    ) -> CheckoutSession:
        """Set billing address."""
        session = self._get_session_or_error(session_id)

        session.same_as_shipping = same_as_shipping

        if same_as_shipping:
            session.billing_address = session.shipping_address
        else:
            billing_address = Address.from_dict(address)
            errors = billing_address.validate()

            if errors:
                session.errors = errors
                return session

            session.billing_address = billing_address

        session.errors = []
        session.updated_at = datetime.now()
        return session

    def get_shipping_rates(self, session_id: str) -> List[ShippingRate]:
        """Get available shipping rates for session."""
        session = self._get_session_or_error(session_id)

        if not session.shipping_address:
            return []

        return self.cart_system.get_shipping_rates(
            session.cart_id,
            session.shipping_address.to_dict()
        )

    def set_shipping_rate(
        self,
        session_id: str,
        rate_id: str
    ) -> CheckoutSession:
        """Set selected shipping rate."""
        session = self._get_session_or_error(session_id)

        rates = self.get_shipping_rates(session_id)
        rate = next((r for r in rates if r.id == rate_id), None)

        if not rate:
            session.errors = ["Invalid shipping method selected"]
            return session

        session.selected_shipping_rate = rate
        self.cart_system.set_shipping_rate(session.cart_id, rate_id)

        session.errors = []
        session.updated_at = datetime.now()
        return session

    def set_payment_method(
        self,
        session_id: str,
        payment_method: str,
        payment_token: str = ""
    ) -> CheckoutSession:
        """Set payment method."""
        session = self._get_session_or_error(session_id)

        session.payment_method = payment_method
        session.payment_token = payment_token
        session.errors = []
        session.updated_at = datetime.now()
        return session

    def set_order_note(self, session_id: str, note: str) -> CheckoutSession:
        """Set order note."""
        session = self._get_session_or_error(session_id)
        session.order_note = note
        session.updated_at = datetime.now()
        return session

    def advance_step(self, session_id: str) -> CheckoutSession:
        """Advance to next checkout step."""
        session = self._get_session_or_error(session_id)

        # Validate current step before advancing
        errors = self._validate_step(session)
        if errors:
            session.errors = errors
            return session

        current_index = self.STEP_ORDER.index(session.current_step)
        if current_index < len(self.STEP_ORDER) - 1:
            next_step = self.STEP_ORDER[current_index + 1]
            session.current_step = next_step
            session.errors = []

            # Trigger step completed hook
            for callback in self.on_step_completed:
                callback(session, self.STEP_ORDER[current_index])

        session.updated_at = datetime.now()
        return session

    def go_to_step(self, session_id: str, step: CheckoutStep) -> CheckoutSession:
        """Go to a specific step (can only go back)."""
        session = self._get_session_or_error(session_id)

        current_index = self.STEP_ORDER.index(session.current_step)
        target_index = self.STEP_ORDER.index(step)

        # Can only go back, not forward
        if target_index <= current_index:
            session.current_step = step
            session.errors = []

        session.updated_at = datetime.now()
        return session

    def complete_checkout(self, session_id: str) -> Order:
        """Complete the checkout and create an order."""
        session = self._get_session_or_error(session_id)

        # Validate all steps
        errors = self._validate_all_steps(session)
        if errors:
            session.errors = errors
            raise ValueError("Checkout validation failed: " + ", ".join(errors))

        cart = self.cart_system.get_cart(session.cart_id)
        if not cart:
            raise ValueError("Cart not found")

        # Process payment
        if self.payment_processor:
            payment_result = self.payment_processor(
                amount=cart.total,
                currency=cart.currency,
                payment_method=session.payment_method,
                payment_token=session.payment_token,
                billing_address=session.billing_address.to_dict()
                    if session.billing_address else None
            )
            if not payment_result.get('success'):
                raise ValueError(payment_result.get('error', 'Payment failed'))
            payment_id = payment_result.get('payment_id', '')
        else:
            payment_id = f"test_{uuid4().hex[:8]}"

        # Create order
        order = self._create_order(session, cart, payment_id)
        self.orders[order.id] = order

        # Update session
        session.completed_at = datetime.now()
        session.order_id = order.id
        session.current_step = CheckoutStep.CONFIRMATION

        # Clear cart
        self.cart_system.clear_cart(session.cart_id)

        # Trigger order created hook
        for callback in self.on_order_created:
            callback(order)

        logger.info(f"Order created: {order.order_number}")
        return order

    def get_order(self, order_id: str) -> Optional[Order]:
        """Get order by ID."""
        return self.orders.get(order_id)

    def get_order_by_number(self, order_number: str) -> Optional[Order]:
        """Get order by order number."""
        for order in self.orders.values():
            if order.order_number == order_number:
                return order
        return None

    def _get_session_or_error(self, session_id: str) -> CheckoutSession:
        """Get session or raise error."""
        session = self.get_session(session_id)
        if not session:
            raise ValueError(f"Checkout session not found: {session_id}")
        return session

    def _validate_email(self, email: str) -> bool:
        """Validate email format."""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, email))

    def _validate_step(self, session: CheckoutSession) -> List[str]:
        """Validate current step."""
        errors = []

        if session.current_step == CheckoutStep.CONTACT:
            if not session.email:
                errors.append("Email is required")
            elif not self._validate_email(session.email):
                errors.append("Invalid email format")

        elif session.current_step == CheckoutStep.SHIPPING_ADDRESS:
            if not session.shipping_address:
                errors.append("Shipping address is required")
            else:
                errors.extend(session.shipping_address.validate())

        elif session.current_step == CheckoutStep.SHIPPING_METHOD:
            cart = self.cart_system.get_cart(session.cart_id)
            if cart and cart.requires_shipping and not session.selected_shipping_rate:
                errors.append("Please select a shipping method")

        elif session.current_step == CheckoutStep.PAYMENT:
            if not session.payment_method:
                errors.append("Please select a payment method")

        return errors

    def _validate_all_steps(self, session: CheckoutSession) -> List[str]:
        """Validate all checkout steps."""
        errors = []

        # Contact
        if not session.email:
            errors.append("Email is required")

        # Shipping address
        cart = self.cart_system.get_cart(session.cart_id)
        if cart and cart.requires_shipping:
            if not session.shipping_address:
                errors.append("Shipping address is required")
            else:
                errors.extend(session.shipping_address.validate())

            if not session.selected_shipping_rate:
                errors.append("Shipping method is required")

        # Billing address
        if not session.billing_address and not session.same_as_shipping:
            errors.append("Billing address is required")

        # Payment
        if not session.payment_method:
            errors.append("Payment method is required")

        return errors

    def _create_order(
        self,
        session: CheckoutSession,
        cart: Cart,
        payment_id: str
    ) -> Order:
        """Create order from checkout session."""
        order_number = self.order_number_generator()

        # Create order lines from cart items
        lines = [
            OrderLine(
                product_id=item.product_id,
                variant_id=item.variant_id,
                name=item.name,
                sku=item.sku,
                price=item.price,
                quantity=item.quantity,
                image_url=item.image_url,
                variant_title=item.variant_title,
                properties=item.properties
            )
            for item in cart.active_items
        ]

        # Get billing address
        billing = session.billing_address
        if session.same_as_shipping:
            billing = session.shipping_address

        order = Order(
            id=str(uuid4()),
            order_number=order_number,
            email=session.email,
            status=OrderStatus.PAID,
            shipping_address=session.shipping_address,
            billing_address=billing,
            lines=lines,
            subtotal=cart.subtotal,
            discount_total=cart.total_discount,
            shipping_total=cart.shipping_total,
            tax_total=cart.tax_total,
            total=cart.total,
            shipping_method=session.selected_shipping_rate.name
                if session.selected_shipping_rate else "",
            payment_method=session.payment_method,
            payment_id=payment_id,
            note=session.order_note,
            discount_codes=[d.code for d in cart.discounts],
            paid_at=datetime.now(),
            currency=cart.currency
        )

        return order

    def _default_order_number(self) -> str:
        """Generate default order number."""
        self._order_counter += 1
        return f"ORD-{self._order_counter}"

    def generate_checkout_html(self, session: CheckoutSession, cart: Cart) -> str:
        """Generate checkout page HTML."""
        steps_html = self._generate_steps_indicator(session)
        content_html = self._generate_step_content(session, cart)
        summary_html = self._generate_order_summary(cart)

        return f'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Checkout</title>
    <style>
        * {{ box-sizing: border-box; }}
        body {{
            margin: 0;
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            line-height: 1.6;
            color: #1f2937;
            background: #f9fafb;
        }}
        .checkout {{
            display: grid;
            grid-template-columns: 1fr 400px;
            min-height: 100vh;
        }}
        @media (max-width: 1024px) {{
            .checkout {{
                grid-template-columns: 1fr;
            }}
        }}
        .checkout__main {{
            padding: 2rem;
            max-width: 600px;
            margin: 0 auto;
            width: 100%;
        }}
        .checkout__sidebar {{
            background: #fff;
            border-left: 1px solid #e5e7eb;
            padding: 2rem;
        }}
        @media (max-width: 1024px) {{
            .checkout__sidebar {{
                order: -1;
                border-left: none;
                border-bottom: 1px solid #e5e7eb;
            }}
        }}
        .checkout__logo {{
            font-size: 1.5rem;
            font-weight: 700;
            margin-bottom: 2rem;
        }}
        .steps {{
            display: flex;
            gap: 0.5rem;
            margin-bottom: 2rem;
            font-size: 0.875rem;
        }}
        .steps__item {{
            display: flex;
            align-items: center;
            gap: 0.5rem;
            color: #9ca3af;
        }}
        .steps__item--active {{
            color: #1f2937;
            font-weight: 500;
        }}
        .steps__item--completed {{
            color: #10b981;
        }}
        .steps__separator {{
            color: #d1d5db;
        }}
        .form-section {{
            background: #fff;
            border: 1px solid #e5e7eb;
            border-radius: 8px;
            padding: 1.5rem;
            margin-bottom: 1.5rem;
        }}
        .form-section__title {{
            font-size: 1.125rem;
            font-weight: 600;
            margin: 0 0 1rem;
        }}
        .form-group {{
            margin-bottom: 1rem;
        }}
        .form-group label {{
            display: block;
            font-size: 0.875rem;
            font-weight: 500;
            margin-bottom: 0.5rem;
        }}
        .form-group input,
        .form-group select {{
            width: 100%;
            padding: 0.75rem;
            border: 1px solid #d1d5db;
            border-radius: 6px;
            font-size: 1rem;
        }}
        .form-group input:focus,
        .form-group select:focus {{
            outline: none;
            border-color: #3b82f6;
            box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
        }}
        .form-row {{
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 1rem;
        }}
        .checkbox-group {{
            display: flex;
            align-items: center;
            gap: 0.5rem;
        }}
        .checkbox-group input {{
            width: auto;
        }}
        .btn {{
            display: inline-flex;
            align-items: center;
            justify-content: center;
            padding: 0.875rem 1.5rem;
            font-size: 1rem;
            font-weight: 600;
            border: none;
            border-radius: 6px;
            cursor: pointer;
            transition: all 0.2s;
        }}
        .btn--primary {{
            background: #1f2937;
            color: #fff;
        }}
        .btn--primary:hover {{
            background: #111827;
        }}
        .btn--secondary {{
            background: transparent;
            color: #3b82f6;
        }}
        .btn--full {{
            width: 100%;
        }}
        .shipping-option {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 1rem;
            border: 1px solid #e5e7eb;
            border-radius: 6px;
            margin-bottom: 0.5rem;
            cursor: pointer;
        }}
        .shipping-option:hover {{
            border-color: #3b82f6;
        }}
        .shipping-option--selected {{
            border-color: #3b82f6;
            background: #eff6ff;
        }}
        .summary__title {{
            font-size: 1.125rem;
            font-weight: 600;
            margin: 0 0 1.5rem;
        }}
        .summary__item {{
            display: flex;
            gap: 1rem;
            margin-bottom: 1rem;
            padding-bottom: 1rem;
            border-bottom: 1px solid #e5e7eb;
        }}
        .summary__item-image {{
            width: 64px;
            height: 64px;
            object-fit: cover;
            border-radius: 6px;
            background: #f3f4f6;
        }}
        .summary__item-details {{
            flex: 1;
        }}
        .summary__item-name {{
            font-weight: 500;
            margin-bottom: 0.25rem;
        }}
        .summary__item-variant {{
            font-size: 0.875rem;
            color: #6b7280;
        }}
        .summary__item-price {{
            font-weight: 500;
        }}
        .summary__totals {{
            margin-top: 1.5rem;
        }}
        .summary__row {{
            display: flex;
            justify-content: space-between;
            margin-bottom: 0.5rem;
        }}
        .summary__row--total {{
            font-size: 1.125rem;
            font-weight: 600;
            margin-top: 1rem;
            padding-top: 1rem;
            border-top: 1px solid #e5e7eb;
        }}
        .error-message {{
            background: #fef2f2;
            border: 1px solid #fecaca;
            color: #dc2626;
            padding: 0.75rem 1rem;
            border-radius: 6px;
            margin-bottom: 1rem;
            font-size: 0.875rem;
        }}
    </style>
</head>
<body>
    <div class="checkout">
        <div class="checkout__main">
            <div class="checkout__logo">Checkout</div>
            {steps_html}
            {content_html}
        </div>
        <div class="checkout__sidebar">
            {summary_html}
        </div>
    </div>
</body>
</html>'''

    def _generate_steps_indicator(self, session: CheckoutSession) -> str:
        """Generate steps indicator HTML."""
        steps = [
            (CheckoutStep.CONTACT, "Contact"),
            (CheckoutStep.SHIPPING_ADDRESS, "Shipping"),
            (CheckoutStep.SHIPPING_METHOD, "Delivery"),
            (CheckoutStep.PAYMENT, "Payment")
        ]

        current_index = self.STEP_ORDER.index(session.current_step)
        html_parts = []

        for i, (step, label) in enumerate(steps):
            step_index = self.STEP_ORDER.index(step)

            if step_index < current_index:
                cls = "steps__item steps__item--completed"
                icon = "&#10003;"
            elif step_index == current_index:
                cls = "steps__item steps__item--active"
                icon = str(i + 1)
            else:
                cls = "steps__item"
                icon = str(i + 1)

            html_parts.append(f'<div class="{cls}"><span>{icon}</span> {label}</div>')

            if i < len(steps) - 1:
                html_parts.append('<span class="steps__separator">&gt;</span>')

        return f'<div class="steps">{"".join(html_parts)}</div>'

    def _generate_step_content(self, session: CheckoutSession, cart: Cart) -> str:
        """Generate step content HTML."""
        if session.current_step == CheckoutStep.CONTACT:
            return self._generate_contact_form(session)
        elif session.current_step == CheckoutStep.SHIPPING_ADDRESS:
            return self._generate_shipping_form(session)
        elif session.current_step == CheckoutStep.SHIPPING_METHOD:
            return self._generate_shipping_method_form(session)
        elif session.current_step == CheckoutStep.PAYMENT:
            return self._generate_payment_form(session)
        elif session.current_step == CheckoutStep.REVIEW:
            return self._generate_review(session, cart)
        else:
            return self._generate_confirmation(session)

    def _generate_contact_form(self, session: CheckoutSession) -> str:
        """Generate contact form HTML."""
        errors_html = self._generate_errors(session.errors)
        return f'''
{errors_html}
<div class="form-section">
    <h2 class="form-section__title">Contact Information</h2>
    <div class="form-group">
        <label for="email">Email</label>
        <input type="email" id="email" name="email" value="{session.email}"
               placeholder="your@email.com" required>
    </div>
    <div class="form-group">
        <label for="phone">Phone (optional)</label>
        <input type="tel" id="phone" name="phone" value="{session.phone}"
               placeholder="(555) 555-5555">
    </div>
    <div class="form-group checkbox-group">
        <input type="checkbox" id="marketing" name="accepts_marketing"
               {'checked' if session.accepts_marketing else ''}>
        <label for="marketing">Email me with news and offers</label>
    </div>
</div>
<button type="submit" class="btn btn--primary btn--full">Continue to Shipping</button>
'''

    def _generate_shipping_form(self, session: CheckoutSession) -> str:
        """Generate shipping address form HTML."""
        addr = session.shipping_address or Address()
        errors_html = self._generate_errors(session.errors)

        return f'''
{errors_html}
<div class="form-section">
    <h2 class="form-section__title">Shipping Address</h2>
    <div class="form-row">
        <div class="form-group">
            <label for="first_name">First name</label>
            <input type="text" id="first_name" name="first_name" value="{addr.first_name}" required>
        </div>
        <div class="form-group">
            <label for="last_name">Last name</label>
            <input type="text" id="last_name" name="last_name" value="{addr.last_name}" required>
        </div>
    </div>
    <div class="form-group">
        <label for="company">Company (optional)</label>
        <input type="text" id="company" name="company" value="{addr.company}">
    </div>
    <div class="form-group">
        <label for="address1">Address</label>
        <input type="text" id="address1" name="address1" value="{addr.address1}" required>
    </div>
    <div class="form-group">
        <label for="address2">Apartment, suite, etc. (optional)</label>
        <input type="text" id="address2" name="address2" value="{addr.address2}">
    </div>
    <div class="form-row">
        <div class="form-group">
            <label for="city">City</label>
            <input type="text" id="city" name="city" value="{addr.city}" required>
        </div>
        <div class="form-group">
            <label for="state">State</label>
            <input type="text" id="state" name="state" value="{addr.state}" required>
        </div>
    </div>
    <div class="form-row">
        <div class="form-group">
            <label for="postal_code">ZIP code</label>
            <input type="text" id="postal_code" name="postal_code" value="{addr.postal_code}" required>
        </div>
        <div class="form-group">
            <label for="country">Country</label>
            <select id="country" name="country">
                <option value="US" {'selected' if addr.country == 'US' else ''}>United States</option>
                <option value="CA" {'selected' if addr.country == 'CA' else ''}>Canada</option>
                <option value="GB" {'selected' if addr.country == 'GB' else ''}>United Kingdom</option>
            </select>
        </div>
    </div>
    <div class="form-group">
        <label for="phone">Phone</label>
        <input type="tel" id="phone" name="phone" value="{addr.phone}">
    </div>
</div>
<div style="display: flex; gap: 1rem;">
    <button type="button" class="btn btn--secondary" onclick="goBack()">Back</button>
    <button type="submit" class="btn btn--primary" style="flex: 1;">Continue to Delivery</button>
</div>
'''

    def _generate_shipping_method_form(self, session: CheckoutSession) -> str:
        """Generate shipping method selection HTML."""
        rates = self.get_shipping_rates(session.id)
        errors_html = self._generate_errors(session.errors)

        options_html = ""
        for rate in rates:
            selected = session.selected_shipping_rate and session.selected_shipping_rate.id == rate.id
            selected_class = "shipping-option--selected" if selected else ""
            options_html += f'''
<label class="shipping-option {selected_class}">
    <div>
        <input type="radio" name="shipping_rate" value="{rate.id}" {'checked' if selected else ''}>
        <strong>{rate.name}</strong>
        <div style="font-size: 0.875rem; color: #6b7280;">{rate.estimated_days}</div>
    </div>
    <div style="font-weight: 600;">
        {'Free' if rate.price == 0 else f'${rate.price}'}
    </div>
</label>
'''

        return f'''
{errors_html}
<div class="form-section">
    <h2 class="form-section__title">Delivery Method</h2>
    {options_html}
</div>
<div style="display: flex; gap: 1rem;">
    <button type="button" class="btn btn--secondary" onclick="goBack()">Back</button>
    <button type="submit" class="btn btn--primary" style="flex: 1;">Continue to Payment</button>
</div>
'''

    def _generate_payment_form(self, session: CheckoutSession) -> str:
        """Generate payment form HTML."""
        errors_html = self._generate_errors(session.errors)

        return f'''
{errors_html}
<div class="form-section">
    <h2 class="form-section__title">Payment</h2>
    <p style="color: #6b7280; margin-bottom: 1rem;">
        All transactions are secure and encrypted.
    </p>
    <div id="payment-element">
        <!-- Payment provider element will be mounted here -->
        <div style="padding: 1rem; background: #f3f4f6; border-radius: 6px; text-align: center;">
            Payment form placeholder<br>
            <small>Integrate with Stripe, Square, or other payment provider</small>
        </div>
    </div>
</div>
<div class="form-section">
    <h2 class="form-section__title">Billing Address</h2>
    <div class="form-group checkbox-group">
        <input type="checkbox" id="same_as_shipping" name="same_as_shipping"
               checked onchange="toggleBilling()">
        <label for="same_as_shipping">Same as shipping address</label>
    </div>
    <div id="billing-fields" style="display: none;">
        <!-- Billing address fields (same as shipping) -->
    </div>
</div>
<div style="display: flex; gap: 1rem;">
    <button type="button" class="btn btn--secondary" onclick="goBack()">Back</button>
    <button type="submit" class="btn btn--primary" style="flex: 1;">Complete Order</button>
</div>
'''

    def _generate_review(self, session: CheckoutSession, cart: Cart) -> str:
        """Generate order review HTML."""
        return '''
<div class="form-section">
    <h2 class="form-section__title">Review Your Order</h2>
    <p>Please review your order details before completing your purchase.</p>
</div>
<button type="submit" class="btn btn--primary btn--full">Place Order</button>
'''

    def _generate_confirmation(self, session: CheckoutSession) -> str:
        """Generate order confirmation HTML."""
        return f'''
<div style="text-align: center; padding: 3rem;">
    <div style="font-size: 4rem; margin-bottom: 1rem;">&#10003;</div>
    <h1 style="margin-bottom: 0.5rem;">Thank you for your order!</h1>
    <p style="color: #6b7280; margin-bottom: 2rem;">
        Order {session.order_id}<br>
        A confirmation email has been sent to {session.email}
    </p>
    <a href="/" class="btn btn--primary">Continue Shopping</a>
</div>
'''

    def _generate_order_summary(self, cart: Cart) -> str:
        """Generate order summary HTML."""
        items_html = ""
        for item in cart.active_items:
            items_html += f'''
<div class="summary__item">
    <img src="{item.image_url or '/placeholder.jpg'}" alt="" class="summary__item-image">
    <div class="summary__item-details">
        <div class="summary__item-name">{item.name}</div>
        <div class="summary__item-variant">{item.variant_title}</div>
        <div>Qty: {item.quantity}</div>
    </div>
    <div class="summary__item-price">${item.line_total}</div>
</div>
'''

        return f'''
<h2 class="summary__title">Order Summary</h2>
{items_html}
<div class="summary__totals">
    <div class="summary__row">
        <span>Subtotal</span>
        <span>${cart.subtotal}</span>
    </div>
    <div class="summary__row">
        <span>Shipping</span>
        <span>{f'${cart.shipping_total}' if cart.shipping_total > 0 else 'Calculated at next step'}</span>
    </div>
    <div class="summary__row">
        <span>Tax</span>
        <span>{f'${cart.tax_total}' if cart.tax_total > 0 else 'Calculated at next step'}</span>
    </div>
    <div class="summary__row summary__row--total">
        <span>Total</span>
        <span>${cart.total}</span>
    </div>
</div>
'''

    def _generate_errors(self, errors: List[str]) -> str:
        """Generate error messages HTML."""
        if not errors:
            return ""

        error_items = "".join(f"<div>{error}</div>" for error in errors)
        return f'<div class="error-message">{error_items}</div>'

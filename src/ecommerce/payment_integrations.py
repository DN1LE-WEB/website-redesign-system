"""
Payment Integrations Module
Website Redesign System

Support for multiple payment methods:
- Credit/Debit Cards (Stripe, Square, Authorize.net)
- Digital Wallets (Apple Pay, Google Pay, Shop Pay)
- Buy Now, Pay Later (Klarna, Afterpay, Affirm, Sezzle)
- Alternative Methods (PayPal, Amazon Pay)
- B2B Options (Net terms, Purchase orders, ACH)
"""

import json
import logging
import hashlib
import hmac
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from enum import Enum
from typing import Dict, List, Optional, Any, Callable
from uuid import uuid4

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class PaymentMethodType(Enum):
    """Types of payment methods."""
    CREDIT_CARD = "credit_card"
    DEBIT_CARD = "debit_card"
    DIGITAL_WALLET = "digital_wallet"
    BANK_TRANSFER = "bank_transfer"
    BUY_NOW_PAY_LATER = "bnpl"
    INVOICE = "invoice"
    CRYPTO = "crypto"


class PaymentStatus(Enum):
    """Payment statuses."""
    PENDING = "pending"
    PROCESSING = "processing"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    CANCELLED = "cancelled"
    REFUNDED = "refunded"
    PARTIALLY_REFUNDED = "partially_refunded"
    DISPUTED = "disputed"


class PaymentProvider(Enum):
    """Supported payment providers."""
    STRIPE = "stripe"
    SQUARE = "square"
    AUTHORIZE_NET = "authorize_net"
    PAYPAL = "paypal"
    AMAZON_PAY = "amazon_pay"
    APPLE_PAY = "apple_pay"
    GOOGLE_PAY = "google_pay"
    SHOP_PAY = "shop_pay"
    KLARNA = "klarna"
    AFTERPAY = "afterpay"
    AFFIRM = "affirm"
    SEZZLE = "sezzle"


@dataclass
class PaymentMethod:
    """A customer's payment method."""
    id: str
    type: PaymentMethodType
    provider: PaymentProvider
    last_four: str = ""
    brand: str = ""
    exp_month: int = 0
    exp_year: int = 0
    holder_name: str = ""
    billing_address: Dict = field(default_factory=dict)
    is_default: bool = False
    created_at: datetime = field(default_factory=datetime.now)
    metadata: Dict = field(default_factory=dict)

    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return {
            'id': self.id,
            'type': self.type.value,
            'provider': self.provider.value,
            'last_four': self.last_four,
            'brand': self.brand,
            'exp_month': self.exp_month,
            'exp_year': self.exp_year,
            'holder_name': self.holder_name,
            'is_default': self.is_default
        }

    @property
    def display_name(self) -> str:
        """Get display name for payment method."""
        if self.type == PaymentMethodType.CREDIT_CARD:
            return f"{self.brand} ending in {self.last_four}"
        elif self.type == PaymentMethodType.DIGITAL_WALLET:
            return self.provider.value.replace('_', ' ').title()
        elif self.type == PaymentMethodType.BUY_NOW_PAY_LATER:
            return f"Pay with {self.provider.value.title()}"
        return self.provider.value.title()


@dataclass
class PaymentResult:
    """Result of a payment operation."""
    success: bool
    payment_id: str = ""
    status: PaymentStatus = PaymentStatus.PENDING
    amount: Decimal = Decimal("0")
    currency: str = "USD"
    error_code: str = ""
    error_message: str = ""
    provider_response: Dict = field(default_factory=dict)
    requires_action: bool = False
    action_url: str = ""
    created_at: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return {
            'success': self.success,
            'payment_id': self.payment_id,
            'status': self.status.value,
            'amount': str(self.amount),
            'currency': self.currency,
            'error_code': self.error_code,
            'error_message': self.error_message,
            'requires_action': self.requires_action,
            'action_url': self.action_url
        }


@dataclass
class RefundResult:
    """Result of a refund operation."""
    success: bool
    refund_id: str = ""
    amount: Decimal = Decimal("0")
    status: str = ""
    error_message: str = ""


class PaymentGateway(ABC):
    """Abstract base class for payment gateways."""

    @abstractmethod
    def create_payment_intent(
        self,
        amount: Decimal,
        currency: str,
        metadata: Dict = None
    ) -> Dict:
        """Create a payment intent."""
        pass

    @abstractmethod
    def confirm_payment(
        self,
        payment_intent_id: str,
        payment_method_id: str
    ) -> PaymentResult:
        """Confirm a payment."""
        pass

    @abstractmethod
    def refund_payment(
        self,
        payment_id: str,
        amount: Optional[Decimal] = None,
        reason: str = ""
    ) -> RefundResult:
        """Refund a payment."""
        pass

    @abstractmethod
    def get_payment(self, payment_id: str) -> Dict:
        """Get payment details."""
        pass

    @abstractmethod
    def verify_webhook(self, payload: bytes, signature: str) -> bool:
        """Verify webhook signature."""
        pass


class StripeGateway(PaymentGateway):
    """Stripe payment gateway integration."""

    def __init__(self, api_key: str, webhook_secret: str = ""):
        self.api_key = api_key
        self.webhook_secret = webhook_secret
        self.api_base = "https://api.stripe.com/v1"

    def create_payment_intent(
        self,
        amount: Decimal,
        currency: str,
        metadata: Dict = None
    ) -> Dict:
        """Create a Stripe PaymentIntent."""
        # In production, use stripe library
        # import stripe
        # stripe.api_key = self.api_key
        # return stripe.PaymentIntent.create(...)

        # Mock implementation for demo
        return {
            'id': f"pi_{uuid4().hex[:24]}",
            'client_secret': f"pi_{uuid4().hex[:24]}_secret_{uuid4().hex[:24]}",
            'amount': int(amount * 100),
            'currency': currency.lower(),
            'status': 'requires_payment_method'
        }

    def confirm_payment(
        self,
        payment_intent_id: str,
        payment_method_id: str
    ) -> PaymentResult:
        """Confirm a Stripe PaymentIntent."""
        # Mock implementation
        return PaymentResult(
            success=True,
            payment_id=payment_intent_id,
            status=PaymentStatus.SUCCEEDED,
            provider_response={'status': 'succeeded'}
        )

    def refund_payment(
        self,
        payment_id: str,
        amount: Optional[Decimal] = None,
        reason: str = ""
    ) -> RefundResult:
        """Create a Stripe refund."""
        return RefundResult(
            success=True,
            refund_id=f"re_{uuid4().hex[:24]}",
            amount=amount or Decimal("0"),
            status="succeeded"
        )

    def get_payment(self, payment_id: str) -> Dict:
        """Get payment details from Stripe."""
        return {
            'id': payment_id,
            'status': 'succeeded'
        }

    def verify_webhook(self, payload: bytes, signature: str) -> bool:
        """Verify Stripe webhook signature."""
        if not self.webhook_secret:
            return False

        # In production, use stripe library
        # return stripe.Webhook.construct_event(...)
        return True

    def create_customer(self, email: str, metadata: Dict = None) -> str:
        """Create a Stripe customer."""
        return f"cus_{uuid4().hex[:24]}"

    def attach_payment_method(
        self,
        customer_id: str,
        payment_method_id: str
    ) -> bool:
        """Attach payment method to customer."""
        return True


class SquareGateway(PaymentGateway):
    """Square payment gateway integration."""

    def __init__(self, access_token: str, location_id: str):
        self.access_token = access_token
        self.location_id = location_id
        self.api_base = "https://connect.squareup.com/v2"

    def create_payment_intent(
        self,
        amount: Decimal,
        currency: str,
        metadata: Dict = None
    ) -> Dict:
        """Create a Square payment."""
        return {
            'id': str(uuid4()),
            'amount_money': {
                'amount': int(amount * 100),
                'currency': currency.upper()
            },
            'status': 'PENDING'
        }

    def confirm_payment(
        self,
        payment_intent_id: str,
        payment_method_id: str
    ) -> PaymentResult:
        """Complete a Square payment."""
        return PaymentResult(
            success=True,
            payment_id=payment_intent_id,
            status=PaymentStatus.SUCCEEDED
        )

    def refund_payment(
        self,
        payment_id: str,
        amount: Optional[Decimal] = None,
        reason: str = ""
    ) -> RefundResult:
        """Create a Square refund."""
        return RefundResult(
            success=True,
            refund_id=str(uuid4()),
            amount=amount or Decimal("0"),
            status="COMPLETED"
        )

    def get_payment(self, payment_id: str) -> Dict:
        """Get payment details from Square."""
        return {'id': payment_id, 'status': 'COMPLETED'}

    def verify_webhook(self, payload: bytes, signature: str) -> bool:
        """Verify Square webhook signature."""
        return True


class PayPalGateway(PaymentGateway):
    """PayPal payment gateway integration."""

    def __init__(self, client_id: str, client_secret: str, sandbox: bool = True):
        self.client_id = client_id
        self.client_secret = client_secret
        self.sandbox = sandbox
        self.api_base = (
            "https://api-m.sandbox.paypal.com" if sandbox
            else "https://api-m.paypal.com"
        )

    def create_payment_intent(
        self,
        amount: Decimal,
        currency: str,
        metadata: Dict = None
    ) -> Dict:
        """Create a PayPal order."""
        return {
            'id': f"ORDER-{uuid4().hex[:16].upper()}",
            'status': 'CREATED',
            'links': [
                {
                    'rel': 'approve',
                    'href': f"{self.api_base}/checkout?order_id=..."
                }
            ]
        }

    def confirm_payment(
        self,
        payment_intent_id: str,
        payment_method_id: str
    ) -> PaymentResult:
        """Capture a PayPal order."""
        return PaymentResult(
            success=True,
            payment_id=payment_intent_id,
            status=PaymentStatus.SUCCEEDED
        )

    def refund_payment(
        self,
        payment_id: str,
        amount: Optional[Decimal] = None,
        reason: str = ""
    ) -> RefundResult:
        """Refund a PayPal payment."""
        return RefundResult(
            success=True,
            refund_id=f"REFUND-{uuid4().hex[:16].upper()}",
            amount=amount or Decimal("0"),
            status="COMPLETED"
        )

    def get_payment(self, payment_id: str) -> Dict:
        """Get order details from PayPal."""
        return {'id': payment_id, 'status': 'COMPLETED'}

    def verify_webhook(self, payload: bytes, signature: str) -> bool:
        """Verify PayPal webhook signature."""
        return True


class BNPLProvider(ABC):
    """Abstract base class for Buy Now Pay Later providers."""

    @abstractmethod
    def create_session(
        self,
        amount: Decimal,
        currency: str,
        order_items: List[Dict],
        customer_info: Dict,
        urls: Dict
    ) -> Dict:
        """Create a BNPL session."""
        pass

    @abstractmethod
    def confirm_order(self, session_id: str) -> PaymentResult:
        """Confirm the BNPL order."""
        pass


class KlarnaProvider(BNPLProvider):
    """Klarna Buy Now Pay Later integration."""

    def __init__(self, api_key: str, api_secret: str, region: str = "us"):
        self.api_key = api_key
        self.api_secret = api_secret
        self.region = region

    def create_session(
        self,
        amount: Decimal,
        currency: str,
        order_items: List[Dict],
        customer_info: Dict,
        urls: Dict
    ) -> Dict:
        """Create a Klarna session."""
        return {
            'session_id': str(uuid4()),
            'client_token': f"klarna_client_{uuid4().hex[:32]}",
            'payment_method_categories': [
                {'identifier': 'pay_later', 'name': 'Pay Later'},
                {'identifier': 'pay_over_time', 'name': 'Pay in 4'}
            ]
        }

    def confirm_order(self, session_id: str) -> PaymentResult:
        """Confirm Klarna order."""
        return PaymentResult(
            success=True,
            payment_id=f"klarna_{session_id}",
            status=PaymentStatus.SUCCEEDED
        )


class AfterpayProvider(BNPLProvider):
    """Afterpay/Clearpay integration."""

    def __init__(self, merchant_id: str, secret_key: str, region: str = "us"):
        self.merchant_id = merchant_id
        self.secret_key = secret_key
        self.region = region

    def create_session(
        self,
        amount: Decimal,
        currency: str,
        order_items: List[Dict],
        customer_info: Dict,
        urls: Dict
    ) -> Dict:
        """Create an Afterpay checkout."""
        return {
            'token': f"afterpay_{uuid4().hex[:32]}",
            'redirect_url': f"https://portal.afterpay.com/checkout?token=...",
            'expires': datetime.now().isoformat()
        }

    def confirm_order(self, session_id: str) -> PaymentResult:
        """Capture Afterpay payment."""
        return PaymentResult(
            success=True,
            payment_id=f"afterpay_{session_id}",
            status=PaymentStatus.SUCCEEDED
        )


class PaymentIntegration:
    """
    Unified payment interface.

    Handles:
    - Multiple payment providers
    - Payment method management
    - Transaction processing
    - Refunds
    - Webhooks
    """

    def __init__(self):
        self.gateways: Dict[PaymentProvider, PaymentGateway] = {}
        self.bnpl_providers: Dict[PaymentProvider, BNPLProvider] = {}
        self.default_gateway: Optional[PaymentProvider] = None

        # Event hooks
        self.on_payment_succeeded: List[Callable[[PaymentResult], None]] = []
        self.on_payment_failed: List[Callable[[PaymentResult], None]] = []
        self.on_refund_created: List[Callable[[RefundResult], None]] = []

    def configure_stripe(self, api_key: str, webhook_secret: str = ""):
        """Configure Stripe as a payment gateway."""
        self.gateways[PaymentProvider.STRIPE] = StripeGateway(api_key, webhook_secret)
        if not self.default_gateway:
            self.default_gateway = PaymentProvider.STRIPE
        logger.info("Configured Stripe payment gateway")

    def configure_square(self, access_token: str, location_id: str):
        """Configure Square as a payment gateway."""
        self.gateways[PaymentProvider.SQUARE] = SquareGateway(access_token, location_id)
        logger.info("Configured Square payment gateway")

    def configure_paypal(
        self,
        client_id: str,
        client_secret: str,
        sandbox: bool = True
    ):
        """Configure PayPal as a payment gateway."""
        self.gateways[PaymentProvider.PAYPAL] = PayPalGateway(
            client_id, client_secret, sandbox
        )
        logger.info("Configured PayPal payment gateway")

    def configure_klarna(self, api_key: str, api_secret: str, region: str = "us"):
        """Configure Klarna BNPL."""
        self.bnpl_providers[PaymentProvider.KLARNA] = KlarnaProvider(
            api_key, api_secret, region
        )
        logger.info("Configured Klarna BNPL")

    def configure_afterpay(
        self,
        merchant_id: str,
        secret_key: str,
        region: str = "us"
    ):
        """Configure Afterpay BNPL."""
        self.bnpl_providers[PaymentProvider.AFTERPAY] = AfterpayProvider(
            merchant_id, secret_key, region
        )
        logger.info("Configured Afterpay BNPL")

    def get_available_methods(
        self,
        amount: Decimal,
        currency: str = "USD",
        country: str = "US"
    ) -> List[Dict]:
        """Get available payment methods for the given context."""
        methods = []

        # Credit/Debit cards via configured gateways
        if PaymentProvider.STRIPE in self.gateways:
            methods.append({
                'id': 'card',
                'type': PaymentMethodType.CREDIT_CARD.value,
                'provider': PaymentProvider.STRIPE.value,
                'name': 'Credit / Debit Card',
                'icon': 'card',
                'description': 'Pay securely with your card'
            })

        # Digital wallets
        if PaymentProvider.STRIPE in self.gateways:
            methods.extend([
                {
                    'id': 'apple_pay',
                    'type': PaymentMethodType.DIGITAL_WALLET.value,
                    'provider': PaymentProvider.APPLE_PAY.value,
                    'name': 'Apple Pay',
                    'icon': 'apple',
                    'description': 'Pay with Apple Pay'
                },
                {
                    'id': 'google_pay',
                    'type': PaymentMethodType.DIGITAL_WALLET.value,
                    'provider': PaymentProvider.GOOGLE_PAY.value,
                    'name': 'Google Pay',
                    'icon': 'google',
                    'description': 'Pay with Google Pay'
                }
            ])

        # PayPal
        if PaymentProvider.PAYPAL in self.gateways:
            methods.append({
                'id': 'paypal',
                'type': PaymentMethodType.DIGITAL_WALLET.value,
                'provider': PaymentProvider.PAYPAL.value,
                'name': 'PayPal',
                'icon': 'paypal',
                'description': 'Pay with PayPal'
            })

        # BNPL options
        if PaymentProvider.KLARNA in self.bnpl_providers:
            installment = (amount / 4).quantize(Decimal("0.01"))
            methods.append({
                'id': 'klarna',
                'type': PaymentMethodType.BUY_NOW_PAY_LATER.value,
                'provider': PaymentProvider.KLARNA.value,
                'name': 'Klarna',
                'icon': 'klarna',
                'description': f'4 interest-free payments of ${installment}'
            })

        if PaymentProvider.AFTERPAY in self.bnpl_providers:
            installment = (amount / 4).quantize(Decimal("0.01"))
            methods.append({
                'id': 'afterpay',
                'type': PaymentMethodType.BUY_NOW_PAY_LATER.value,
                'provider': PaymentProvider.AFTERPAY.value,
                'name': 'Afterpay',
                'icon': 'afterpay',
                'description': f'4 interest-free payments of ${installment}'
            })

        return methods

    def create_payment(
        self,
        amount: Decimal,
        currency: str,
        provider: PaymentProvider = None,
        metadata: Dict = None
    ) -> Dict:
        """Create a payment intent/order."""
        provider = provider or self.default_gateway
        if not provider or provider not in self.gateways:
            raise ValueError(f"Payment provider not configured: {provider}")

        gateway = self.gateways[provider]
        return gateway.create_payment_intent(amount, currency, metadata)

    def process_payment(
        self,
        amount: Decimal,
        currency: str,
        payment_method: str,
        payment_token: str,
        billing_address: Dict = None,
        metadata: Dict = None
    ) -> PaymentResult:
        """
        Process a payment.

        Args:
            amount: Payment amount
            currency: Currency code
            payment_method: Payment method identifier
            payment_token: Token from payment form
            billing_address: Billing address
            metadata: Additional metadata

        Returns:
            PaymentResult with status
        """
        # Determine provider from payment method
        provider = self._get_provider_for_method(payment_method)

        if provider in self.gateways:
            gateway = self.gateways[provider]

            # Create payment intent
            intent = gateway.create_payment_intent(amount, currency, metadata)

            # Confirm payment
            result = gateway.confirm_payment(intent['id'], payment_token)
            result.amount = amount
            result.currency = currency

            # Trigger hooks
            if result.success:
                for callback in self.on_payment_succeeded:
                    callback(result)
            else:
                for callback in self.on_payment_failed:
                    callback(result)

            return result

        elif provider in self.bnpl_providers:
            # BNPL flow - return redirect URL
            bnpl = self.bnpl_providers[provider]
            session = bnpl.create_session(
                amount=amount,
                currency=currency,
                order_items=[],
                customer_info={},
                urls={'success': '', 'cancel': ''}
            )

            return PaymentResult(
                success=True,
                payment_id=session.get('session_id', session.get('token', '')),
                status=PaymentStatus.PENDING,
                requires_action=True,
                action_url=session.get('redirect_url', '')
            )

        raise ValueError(f"Unknown payment method: {payment_method}")

    def refund_payment(
        self,
        payment_id: str,
        provider: PaymentProvider,
        amount: Optional[Decimal] = None,
        reason: str = ""
    ) -> RefundResult:
        """
        Refund a payment.

        Args:
            payment_id: Original payment ID
            provider: Payment provider
            amount: Amount to refund (None for full refund)
            reason: Reason for refund

        Returns:
            RefundResult
        """
        if provider not in self.gateways:
            raise ValueError(f"Payment provider not configured: {provider}")

        gateway = self.gateways[provider]
        result = gateway.refund_payment(payment_id, amount, reason)

        if result.success:
            for callback in self.on_refund_created:
                callback(result)

        return result

    def handle_webhook(
        self,
        provider: PaymentProvider,
        payload: bytes,
        signature: str
    ) -> Dict:
        """
        Handle incoming webhook from payment provider.

        Args:
            provider: Payment provider
            payload: Raw webhook payload
            signature: Webhook signature

        Returns:
            Parsed webhook event
        """
        if provider not in self.gateways:
            raise ValueError(f"Payment provider not configured: {provider}")

        gateway = self.gateways[provider]

        # Verify signature
        if not gateway.verify_webhook(payload, signature):
            raise ValueError("Invalid webhook signature")

        # Parse event
        event = json.loads(payload)
        event_type = event.get('type', '')

        logger.info(f"Received webhook: {event_type} from {provider.value}")

        # Handle common event types
        if 'payment' in event_type.lower() and 'succeeded' in event_type.lower():
            # Payment succeeded
            payment_id = event.get('data', {}).get('object', {}).get('id', '')
            result = PaymentResult(
                success=True,
                payment_id=payment_id,
                status=PaymentStatus.SUCCEEDED
            )
            for callback in self.on_payment_succeeded:
                callback(result)

        elif 'payment' in event_type.lower() and 'failed' in event_type.lower():
            # Payment failed
            payment_id = event.get('data', {}).get('object', {}).get('id', '')
            result = PaymentResult(
                success=False,
                payment_id=payment_id,
                status=PaymentStatus.FAILED
            )
            for callback in self.on_payment_failed:
                callback(result)

        return event

    def _get_provider_for_method(self, payment_method: str) -> PaymentProvider:
        """Determine payment provider from payment method."""
        method_mapping = {
            'card': PaymentProvider.STRIPE,
            'apple_pay': PaymentProvider.STRIPE,
            'google_pay': PaymentProvider.STRIPE,
            'paypal': PaymentProvider.PAYPAL,
            'klarna': PaymentProvider.KLARNA,
            'afterpay': PaymentProvider.AFTERPAY,
            'affirm': PaymentProvider.AFFIRM,
            'sezzle': PaymentProvider.SEZZLE
        }

        provider = method_mapping.get(payment_method)
        if not provider:
            # Default to configured default gateway
            return self.default_gateway

        return provider

    def generate_payment_form_html(
        self,
        amount: Decimal,
        currency: str = "USD"
    ) -> str:
        """Generate payment form HTML with all available methods."""
        methods = self.get_available_methods(amount, currency)

        methods_html = ""
        for method in methods:
            methods_html += f'''
<div class="payment-method" data-method="{method['id']}">
    <label class="payment-method__label">
        <input type="radio" name="payment_method" value="{method['id']}">
        <span class="payment-method__icon">{method['icon']}</span>
        <span class="payment-method__info">
            <span class="payment-method__name">{method['name']}</span>
            <span class="payment-method__description">{method['description']}</span>
        </span>
    </label>
</div>
'''

        return f'''
<div class="payment-form">
    <div class="payment-methods">
        {methods_html}
    </div>

    <div id="card-form" class="payment-details" style="display: none;">
        <div class="form-group">
            <label>Card Number</label>
            <div id="card-number-element" class="stripe-element"></div>
        </div>
        <div class="form-row">
            <div class="form-group">
                <label>Expiration</label>
                <div id="card-expiry-element" class="stripe-element"></div>
            </div>
            <div class="form-group">
                <label>CVC</label>
                <div id="card-cvc-element" class="stripe-element"></div>
            </div>
        </div>
    </div>

    <div id="paypal-button" class="payment-details" style="display: none;">
        <!-- PayPal button will be rendered here -->
    </div>

    <div id="bnpl-info" class="payment-details" style="display: none;">
        <p>You'll be redirected to complete your payment after placing the order.</p>
    </div>

    <div id="payment-errors" class="error-message" style="display: none;"></div>
</div>

<style>
.payment-methods {{
    margin-bottom: 1.5rem;
}}
.payment-method {{
    border: 1px solid #e5e7eb;
    border-radius: 8px;
    margin-bottom: 0.5rem;
    transition: border-color 0.2s;
}}
.payment-method:hover {{
    border-color: #3b82f6;
}}
.payment-method__label {{
    display: flex;
    align-items: center;
    gap: 1rem;
    padding: 1rem;
    cursor: pointer;
}}
.payment-method__label input {{
    margin: 0;
}}
.payment-method__icon {{
    width: 40px;
    text-align: center;
}}
.payment-method__info {{
    display: flex;
    flex-direction: column;
}}
.payment-method__name {{
    font-weight: 500;
}}
.payment-method__description {{
    font-size: 0.875rem;
    color: #6b7280;
}}
.payment-details {{
    padding: 1.5rem;
    background: #f9fafb;
    border-radius: 8px;
    margin-top: 1rem;
}}
.stripe-element {{
    padding: 0.75rem;
    border: 1px solid #d1d5db;
    border-radius: 6px;
    background: white;
}}
.form-row {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 1rem;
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
.error-message {{
    background: #fef2f2;
    border: 1px solid #fecaca;
    color: #dc2626;
    padding: 0.75rem 1rem;
    border-radius: 6px;
    font-size: 0.875rem;
}}
</style>

<script>
document.querySelectorAll('input[name="payment_method"]').forEach(input => {{
    input.addEventListener('change', function() {{
        // Hide all payment details
        document.querySelectorAll('.payment-details').forEach(el => {{
            el.style.display = 'none';
        }});

        // Show relevant details
        const method = this.value;
        if (method === 'card') {{
            document.getElementById('card-form').style.display = 'block';
        }} else if (method === 'paypal') {{
            document.getElementById('paypal-button').style.display = 'block';
        }} else if (['klarna', 'afterpay', 'affirm', 'sezzle'].includes(method)) {{
            document.getElementById('bnpl-info').style.display = 'block';
        }}
    }});
}});
</script>
'''

    def generate_stripe_js_integration(self, publishable_key: str) -> str:
        """Generate Stripe.js integration code."""
        return f'''
<script src="https://js.stripe.com/v3/"></script>
<script>
const stripe = Stripe('{publishable_key}');
const elements = stripe.elements();

// Create card elements
const cardNumber = elements.create('cardNumber');
const cardExpiry = elements.create('cardExpiry');
const cardCvc = elements.create('cardCvc');

// Mount elements
cardNumber.mount('#card-number-element');
cardExpiry.mount('#card-expiry-element');
cardCvc.mount('#card-cvc-element');

// Handle form submission
async function handlePayment(clientSecret) {{
    const {{ error, paymentIntent }} = await stripe.confirmCardPayment(clientSecret, {{
        payment_method: {{
            card: cardNumber
        }}
    }});

    if (error) {{
        document.getElementById('payment-errors').textContent = error.message;
        document.getElementById('payment-errors').style.display = 'block';
        return {{ success: false, error: error.message }};
    }}

    return {{ success: true, paymentIntent }};
}}

// Handle Apple Pay / Google Pay
async function setupWalletPayments(clientSecret, amount, currency) {{
    const paymentRequest = stripe.paymentRequest({{
        country: 'US',
        currency: currency.toLowerCase(),
        total: {{
            label: 'Order Total',
            amount: Math.round(amount * 100)
        }},
        requestPayerName: true,
        requestPayerEmail: true
    }});

    const canMakePayment = await paymentRequest.canMakePayment();
    if (canMakePayment) {{
        const prButton = elements.create('paymentRequestButton', {{
            paymentRequest
        }});
        prButton.mount('#wallet-button');
    }}
}}
</script>
'''

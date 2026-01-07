"""
Component Library Module
Website Redesign System

Reusable UI components for e-commerce websites:
- Navigation components
- Product cards and grids
- Form elements
- Buttons and CTAs
- Cards and containers
- Modals and drawers
"""

import logging
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional
from enum import Enum

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ComponentType(Enum):
    """Types of UI components."""
    # Navigation
    HEADER = "header"
    NAV_MENU = "nav_menu"
    MOBILE_MENU = "mobile_menu"
    BREADCRUMB = "breadcrumb"
    FOOTER = "footer"

    # Products
    PRODUCT_CARD = "product_card"
    PRODUCT_GRID = "product_grid"
    PRODUCT_GALLERY = "product_gallery"
    PRODUCT_INFO = "product_info"
    VARIANT_SELECTOR = "variant_selector"
    QUANTITY_SELECTOR = "quantity_selector"
    ADD_TO_CART = "add_to_cart"
    PRICE_DISPLAY = "price_display"

    # Content
    HERO = "hero"
    SECTION_HEADER = "section_header"
    CARD = "card"
    TESTIMONIAL_CARD = "testimonial_card"
    FEATURE_CARD = "feature_card"
    CATEGORY_CARD = "category_card"

    # Forms
    INPUT = "input"
    SELECT = "select"
    CHECKBOX = "checkbox"
    RADIO = "radio"
    TEXTAREA = "textarea"
    FORM_GROUP = "form_group"

    # Buttons
    BUTTON = "button"
    ICON_BUTTON = "icon_button"
    BUTTON_GROUP = "button_group"

    # Feedback
    BADGE = "badge"
    TAG = "tag"
    ALERT = "alert"
    TOAST = "toast"
    MODAL = "modal"
    DRAWER = "drawer"

    # Cart
    CART_ITEM = "cart_item"
    CART_SUMMARY = "cart_summary"
    CART_ICON = "cart_icon"

    # Misc
    RATING = "rating"
    PAGINATION = "pagination"
    ACCORDION = "accordion"
    TABS = "tabs"
    CAROUSEL = "carousel"
    IMAGE = "image"
    ICON = "icon"
    LOADING = "loading"
    SKELETON = "skeleton"


@dataclass
class Component:
    """A UI component definition."""
    type: ComponentType
    name: str
    html: str
    css: str
    variants: Dict[str, str] = field(default_factory=dict)
    props: Dict[str, Any] = field(default_factory=dict)
    slots: List[str] = field(default_factory=list)


class ComponentLibrary:
    """
    Library of reusable UI components.

    Provides HTML/CSS for common e-commerce components
    with support for theming and variations.
    """

    def __init__(self, theme=None):
        """
        Initialize the component library.

        Args:
            theme: Optional Theme object for styling
        """
        self.theme = theme
        self.components: Dict[ComponentType, Component] = {}
        self._register_components()

    def _register_components(self):
        """Register all components."""
        self._register_buttons()
        self._register_cards()
        self._register_forms()
        self._register_navigation()
        self._register_products()
        self._register_feedback()
        self._register_layout()

    def _register_buttons(self):
        """Register button components."""
        # Primary Button
        self.components[ComponentType.BUTTON] = Component(
            type=ComponentType.BUTTON,
            name="Button",
            html='''<button class="btn btn--{variant}" type="{type}">
  {icon_left}
  <span class="btn__text">{text}</span>
  {icon_right}
</button>''',
            css='''.btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: var(--space-2);
  padding: var(--space-3) var(--space-5);
  font-family: var(--font-body);
  font-size: var(--text-sm);
  font-weight: 600;
  line-height: 1;
  border: none;
  border-radius: var(--radius-default);
  cursor: pointer;
  transition: var(--transition-fast);
  text-decoration: none;
}

.btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.btn--primary {
  background: var(--color-primary);
  color: white;
}

.btn--primary:hover:not(:disabled) {
  background: var(--color-primary-dark);
}

.btn--secondary {
  background: transparent;
  color: var(--color-primary);
  border: 1px solid var(--color-primary);
}

.btn--secondary:hover:not(:disabled) {
  background: var(--color-neutral-100);
}

.btn--accent {
  background: var(--color-accent);
  color: white;
}

.btn--accent:hover:not(:disabled) {
  background: var(--color-accent-dark);
}

.btn--ghost {
  background: transparent;
  color: var(--color-text);
}

.btn--ghost:hover:not(:disabled) {
  background: var(--color-neutral-100);
}

.btn--sm {
  padding: var(--space-2) var(--space-3);
  font-size: var(--text-xs);
}

.btn--lg {
  padding: var(--space-4) var(--space-6);
  font-size: var(--text-base);
}

.btn--full {
  width: 100%;
}''',
            variants={
                'primary': 'btn--primary',
                'secondary': 'btn--secondary',
                'accent': 'btn--accent',
                'ghost': 'btn--ghost'
            },
            props={
                'variant': 'primary',
                'size': 'default',
                'type': 'button',
                'disabled': False
            }
        )

        # Icon Button
        self.components[ComponentType.ICON_BUTTON] = Component(
            type=ComponentType.ICON_BUTTON,
            name="Icon Button",
            html='''<button class="icon-btn icon-btn--{variant}" type="button" aria-label="{label}">
  {icon}
</button>''',
            css='''.icon-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 40px;
  height: 40px;
  padding: 0;
  border: none;
  border-radius: var(--radius-default);
  background: transparent;
  color: var(--color-text);
  cursor: pointer;
  transition: var(--transition-fast);
}

.icon-btn:hover {
  background: var(--color-neutral-100);
}

.icon-btn--sm {
  width: 32px;
  height: 32px;
}

.icon-btn--lg {
  width: 48px;
  height: 48px;
}''',
            variants={'default': '', 'sm': 'icon-btn--sm', 'lg': 'icon-btn--lg'},
            props={'label': '', 'icon': ''}
        )

    def _register_cards(self):
        """Register card components."""
        # Basic Card
        self.components[ComponentType.CARD] = Component(
            type=ComponentType.CARD,
            name="Card",
            html='''<div class="card card--{variant}">
  {header}
  <div class="card__body">
    {content}
  </div>
  {footer}
</div>''',
            css='''.card {
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-lg);
  overflow: hidden;
}

.card--elevated {
  box-shadow: var(--shadow-md);
  border: none;
}

.card--outlined {
  box-shadow: none;
}

.card__header {
  padding: var(--space-4) var(--space-5);
  border-bottom: 1px solid var(--color-border);
}

.card__body {
  padding: var(--space-5);
}

.card__footer {
  padding: var(--space-4) var(--space-5);
  border-top: 1px solid var(--color-border);
  background: var(--color-neutral-50);
}''',
            variants={'default': '', 'elevated': 'card--elevated', 'outlined': 'card--outlined'},
            props={},
            slots=['header', 'content', 'footer']
        )

        # Product Card
        self.components[ComponentType.PRODUCT_CARD] = Component(
            type=ComponentType.PRODUCT_CARD,
            name="Product Card",
            html='''<article class="product-card">
  <a href="{url}" class="product-card__link">
    <div class="product-card__image-wrapper">
      <img src="{image}" alt="{name}" class="product-card__image" loading="lazy">
      {badge}
      <div class="product-card__actions">
        <button class="product-card__quick-add" aria-label="Quick add">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M12 5v14M5 12h14"/>
          </svg>
        </button>
      </div>
    </div>
    <div class="product-card__info">
      <h3 class="product-card__name">{name}</h3>
      <div class="product-card__price">
        {compare_price}
        <span class="product-card__price-current">{price}</span>
      </div>
      {variants}
    </div>
  </a>
</article>''',
            css='''.product-card {
  position: relative;
}

.product-card__link {
  display: block;
  text-decoration: none;
  color: inherit;
}

.product-card__image-wrapper {
  position: relative;
  aspect-ratio: var(--product-image-ratio, 1);
  overflow: hidden;
  background: var(--color-neutral-100);
  border-radius: var(--radius-md);
}

.product-card__image {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform 0.3s ease;
}

.product-card:hover .product-card__image {
  transform: scale(1.05);
}

.product-card__badge {
  position: absolute;
  top: var(--space-3);
  left: var(--space-3);
  padding: var(--space-1) var(--space-2);
  background: var(--color-accent);
  color: white;
  font-size: var(--text-xs);
  font-weight: 600;
  border-radius: var(--radius-sm);
  text-transform: uppercase;
}

.product-card__badge--sale {
  background: var(--color-error);
}

.product-card__actions {
  position: absolute;
  bottom: var(--space-3);
  right: var(--space-3);
  opacity: 0;
  transform: translateY(8px);
  transition: var(--transition-fast);
}

.product-card:hover .product-card__actions {
  opacity: 1;
  transform: translateY(0);
}

.product-card__quick-add {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 40px;
  height: 40px;
  background: var(--color-background);
  border: none;
  border-radius: 50%;
  box-shadow: var(--shadow-md);
  cursor: pointer;
  transition: var(--transition-fast);
}

.product-card__quick-add:hover {
  background: var(--color-primary);
  color: white;
}

.product-card__info {
  padding: var(--space-3) 0;
}

.product-card__name {
  font-size: var(--text-sm);
  font-weight: 500;
  margin: 0 0 var(--space-2);
  line-height: 1.4;
}

.product-card__price {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  font-size: var(--text-sm);
}

.product-card__price-current {
  font-weight: 600;
  color: var(--color-text);
}

.product-card__price-compare {
  color: var(--color-text-muted);
  text-decoration: line-through;
}

.product-card__variants {
  display: flex;
  gap: var(--space-1);
  margin-top: var(--space-2);
}

.product-card__variant-swatch {
  width: 16px;
  height: 16px;
  border-radius: 50%;
  border: 1px solid var(--color-border);
}''',
            variants={},
            props={
                'name': '',
                'price': '',
                'compare_price': '',
                'image': '',
                'url': '',
                'badge': ''
            }
        )

        # Testimonial Card
        self.components[ComponentType.TESTIMONIAL_CARD] = Component(
            type=ComponentType.TESTIMONIAL_CARD,
            name="Testimonial Card",
            html='''<blockquote class="testimonial-card">
  <div class="testimonial-card__rating">{rating}</div>
  <p class="testimonial-card__text">{text}</p>
  <footer class="testimonial-card__footer">
    {avatar}
    <div class="testimonial-card__author">
      <cite class="testimonial-card__name">{name}</cite>
      <span class="testimonial-card__role">{role}</span>
    </div>
  </footer>
</blockquote>''',
            css='''.testimonial-card {
  padding: var(--space-6);
  background: var(--color-surface);
  border-radius: var(--radius-lg);
  border: 1px solid var(--color-border);
  margin: 0;
}

.testimonial-card__rating {
  display: flex;
  gap: var(--space-1);
  margin-bottom: var(--space-4);
  color: var(--color-warning);
}

.testimonial-card__text {
  font-size: var(--text-base);
  line-height: 1.7;
  color: var(--color-text);
  margin: 0 0 var(--space-4);
}

.testimonial-card__footer {
  display: flex;
  align-items: center;
  gap: var(--space-3);
}

.testimonial-card__avatar {
  width: 48px;
  height: 48px;
  border-radius: 50%;
  object-fit: cover;
}

.testimonial-card__author {
  display: flex;
  flex-direction: column;
}

.testimonial-card__name {
  font-style: normal;
  font-weight: 600;
  color: var(--color-text);
}

.testimonial-card__role {
  font-size: var(--text-sm);
  color: var(--color-text-secondary);
}''',
            variants={},
            props={'text': '', 'name': '', 'role': '', 'rating': 5}
        )

    def _register_forms(self):
        """Register form components."""
        # Input
        self.components[ComponentType.INPUT] = Component(
            type=ComponentType.INPUT,
            name="Input",
            html='''<div class="form-input {error_class}">
  <label for="{id}" class="form-input__label">{label}{required_mark}</label>
  <input
    type="{type}"
    id="{id}"
    name="{name}"
    class="form-input__field"
    placeholder="{placeholder}"
    {required}
    {disabled}
  >
  {error_message}
  {hint}
</div>''',
            css='''.form-input {
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
}

.form-input__label {
  font-size: var(--text-sm);
  font-weight: 500;
  color: var(--color-text);
}

.form-input__required {
  color: var(--color-error);
  margin-left: var(--space-1);
}

.form-input__field {
  padding: var(--space-3) var(--space-4);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-default);
  font-family: inherit;
  font-size: var(--text-base);
  color: var(--color-text);
  background: var(--color-background);
  transition: var(--transition-fast);
}

.form-input__field:focus {
  outline: none;
  border-color: var(--color-accent);
  box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
}

.form-input__field::placeholder {
  color: var(--color-text-muted);
}

.form-input__field:disabled {
  background: var(--color-neutral-100);
  cursor: not-allowed;
}

.form-input--error .form-input__field {
  border-color: var(--color-error);
}

.form-input__error {
  font-size: var(--text-sm);
  color: var(--color-error);
}

.form-input__hint {
  font-size: var(--text-sm);
  color: var(--color-text-muted);
}''',
            variants={},
            props={
                'type': 'text',
                'label': '',
                'placeholder': '',
                'required': False,
                'disabled': False,
                'error': ''
            }
        )

        # Select
        self.components[ComponentType.SELECT] = Component(
            type=ComponentType.SELECT,
            name="Select",
            html='''<div class="form-select">
  <label for="{id}" class="form-select__label">{label}</label>
  <select id="{id}" name="{name}" class="form-select__field">
    {options}
  </select>
</div>''',
            css='''.form-select {
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
}

.form-select__label {
  font-size: var(--text-sm);
  font-weight: 500;
  color: var(--color-text);
}

.form-select__field {
  padding: var(--space-3) var(--space-4);
  padding-right: var(--space-10);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-default);
  font-family: inherit;
  font-size: var(--text-base);
  color: var(--color-text);
  background: var(--color-background);
  cursor: pointer;
  appearance: none;
  background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='20' height='20' viewBox='0 0 24 24' fill='none' stroke='%236b7280' stroke-width='2'%3E%3Cpolyline points='6 9 12 15 18 9'/%3E%3C/svg%3E");
  background-repeat: no-repeat;
  background-position: right var(--space-3) center;
}

.form-select__field:focus {
  outline: none;
  border-color: var(--color-accent);
  box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
}''',
            variants={},
            props={'label': '', 'options': []}
        )

    def _register_navigation(self):
        """Register navigation components."""
        # Header
        self.components[ComponentType.HEADER] = Component(
            type=ComponentType.HEADER,
            name="Header",
            html='''<header class="header {sticky_class}">
  <div class="header__container">
    <div class="header__left">
      <button class="header__menu-toggle" aria-label="Menu">
        <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <line x1="3" y1="12" x2="21" y2="12"/>
          <line x1="3" y1="6" x2="21" y2="6"/>
          <line x1="3" y1="18" x2="21" y2="18"/>
        </svg>
      </button>
      <a href="/" class="header__logo">
        {logo}
      </a>
    </div>
    <nav class="header__nav">
      {nav_items}
    </nav>
    <div class="header__right">
      <button class="header__search" aria-label="Search">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <circle cx="11" cy="11" r="8"/>
          <line x1="21" y1="21" x2="16.65" y2="16.65"/>
        </svg>
      </button>
      <a href="/account" class="header__account" aria-label="Account">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/>
          <circle cx="12" cy="7" r="4"/>
        </svg>
      </a>
      <button class="header__cart" aria-label="Cart">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <path d="M6 2L3 6v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V6l-3-4z"/>
          <line x1="3" y1="6" x2="21" y2="6"/>
          <path d="M16 10a4 4 0 0 1-8 0"/>
        </svg>
        <span class="header__cart-count">{cart_count}</span>
      </button>
    </div>
  </div>
</header>''',
            css='''.header {
  position: relative;
  background: var(--color-background);
  border-bottom: 1px solid var(--color-border);
  z-index: var(--z-sticky);
}

.header--sticky {
  position: sticky;
  top: 0;
}

.header__container {
  display: flex;
  align-items: center;
  justify-content: space-between;
  max-width: var(--container-xl);
  margin: 0 auto;
  padding: var(--space-4) var(--space-4);
}

.header__left {
  display: flex;
  align-items: center;
  gap: var(--space-4);
}

.header__menu-toggle {
  display: none;
  background: none;
  border: none;
  padding: var(--space-2);
  cursor: pointer;
  color: var(--color-text);
}

@media (max-width: 768px) {
  .header__menu-toggle {
    display: flex;
  }
  .header__nav {
    display: none;
  }
}

.header__logo {
  display: flex;
  align-items: center;
}

.header__logo img {
  height: 32px;
  width: auto;
}

.header__nav {
  display: flex;
  align-items: center;
  gap: var(--space-6);
}

.header__nav-link {
  font-size: var(--text-sm);
  font-weight: 500;
  color: var(--color-text);
  text-decoration: none;
  transition: var(--transition-fast);
}

.header__nav-link:hover {
  color: var(--color-primary);
}

.header__right {
  display: flex;
  align-items: center;
  gap: var(--space-4);
}

.header__search,
.header__account,
.header__cart {
  display: flex;
  align-items: center;
  justify-content: center;
  background: none;
  border: none;
  padding: var(--space-2);
  color: var(--color-text);
  cursor: pointer;
  transition: var(--transition-fast);
}

.header__search:hover,
.header__account:hover,
.header__cart:hover {
  color: var(--color-primary);
}

.header__cart {
  position: relative;
}

.header__cart-count {
  position: absolute;
  top: 0;
  right: 0;
  min-width: 18px;
  height: 18px;
  padding: 0 var(--space-1);
  background: var(--color-accent);
  color: white;
  font-size: 10px;
  font-weight: 600;
  border-radius: 9px;
  display: flex;
  align-items: center;
  justify-content: center;
}''',
            variants={'sticky': 'header--sticky'},
            props={'logo': '', 'nav_items': '', 'cart_count': 0}
        )

        # Footer
        self.components[ComponentType.FOOTER] = Component(
            type=ComponentType.FOOTER,
            name="Footer",
            html='''<footer class="footer">
  <div class="footer__container">
    <div class="footer__grid">
      <div class="footer__brand">
        {logo}
        <p class="footer__description">{description}</p>
        <div class="footer__social">
          {social_links}
        </div>
      </div>
      {columns}
    </div>
    <div class="footer__bottom">
      <p class="footer__copyright">{copyright}</p>
      <div class="footer__payment">
        {payment_icons}
      </div>
    </div>
  </div>
</footer>''',
            css='''.footer {
  background: var(--color-neutral-900);
  color: var(--color-neutral-300);
  padding: var(--space-16) 0 var(--space-8);
}

.footer__container {
  max-width: var(--container-xl);
  margin: 0 auto;
  padding: 0 var(--space-4);
}

.footer__grid {
  display: grid;
  grid-template-columns: 2fr repeat(3, 1fr);
  gap: var(--space-10);
  margin-bottom: var(--space-10);
}

@media (max-width: 768px) {
  .footer__grid {
    grid-template-columns: 1fr;
    gap: var(--space-8);
  }
}

.footer__brand {
  display: flex;
  flex-direction: column;
  gap: var(--space-4);
}

.footer__logo {
  height: 32px;
  width: auto;
}

.footer__description {
  font-size: var(--text-sm);
  line-height: 1.6;
  margin: 0;
}

.footer__social {
  display: flex;
  gap: var(--space-3);
}

.footer__social-link {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 36px;
  height: 36px;
  background: var(--color-neutral-800);
  border-radius: 50%;
  color: var(--color-neutral-400);
  transition: var(--transition-fast);
}

.footer__social-link:hover {
  background: var(--color-neutral-700);
  color: white;
}

.footer__column-title {
  font-size: var(--text-sm);
  font-weight: 600;
  color: var(--color-neutral-100);
  margin: 0 0 var(--space-4);
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.footer__column-links {
  list-style: none;
  padding: 0;
  margin: 0;
  display: flex;
  flex-direction: column;
  gap: var(--space-3);
}

.footer__column-link {
  font-size: var(--text-sm);
  color: var(--color-neutral-400);
  text-decoration: none;
  transition: var(--transition-fast);
}

.footer__column-link:hover {
  color: white;
}

.footer__bottom {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-top: var(--space-8);
  border-top: 1px solid var(--color-neutral-800);
}

@media (max-width: 640px) {
  .footer__bottom {
    flex-direction: column;
    gap: var(--space-4);
    text-align: center;
  }
}

.footer__copyright {
  font-size: var(--text-sm);
  margin: 0;
}

.footer__payment {
  display: flex;
  gap: var(--space-2);
}

.footer__payment-icon {
  height: 24px;
  width: auto;
  opacity: 0.7;
}''',
            variants={},
            props={'logo': '', 'description': '', 'columns': '', 'copyright': ''}
        )

        # Breadcrumb
        self.components[ComponentType.BREADCRUMB] = Component(
            type=ComponentType.BREADCRUMB,
            name="Breadcrumb",
            html='''<nav class="breadcrumb" aria-label="Breadcrumb">
  <ol class="breadcrumb__list">
    {items}
  </ol>
</nav>''',
            css='''.breadcrumb {
  padding: var(--space-4) 0;
}

.breadcrumb__list {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: var(--space-2);
  list-style: none;
  padding: 0;
  margin: 0;
}

.breadcrumb__item {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  font-size: var(--text-sm);
  color: var(--color-text-secondary);
}

.breadcrumb__item::after {
  content: '/';
  color: var(--color-text-muted);
}

.breadcrumb__item:last-child::after {
  display: none;
}

.breadcrumb__link {
  color: var(--color-text-secondary);
  text-decoration: none;
  transition: var(--transition-fast);
}

.breadcrumb__link:hover {
  color: var(--color-primary);
}

.breadcrumb__current {
  color: var(--color-text);
  font-weight: 500;
}''',
            variants={},
            props={'items': []}
        )

    def _register_products(self):
        """Register product-related components."""
        # Product Gallery
        self.components[ComponentType.PRODUCT_GALLERY] = Component(
            type=ComponentType.PRODUCT_GALLERY,
            name="Product Gallery",
            html='''<div class="product-gallery">
  <div class="product-gallery__main">
    <img src="{main_image}" alt="{alt}" class="product-gallery__image" id="mainImage">
    <button class="product-gallery__zoom" aria-label="Zoom">
      <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
        <circle cx="11" cy="11" r="8"/>
        <line x1="21" y1="21" x2="16.65" y2="16.65"/>
        <line x1="11" y1="8" x2="11" y2="14"/>
        <line x1="8" y1="11" x2="14" y2="11"/>
      </svg>
    </button>
  </div>
  <div class="product-gallery__thumbs">
    {thumbnails}
  </div>
</div>''',
            css='''.product-gallery {
  display: flex;
  flex-direction: column;
  gap: var(--space-4);
}

.product-gallery__main {
  position: relative;
  aspect-ratio: 1;
  background: var(--color-neutral-100);
  border-radius: var(--radius-lg);
  overflow: hidden;
}

.product-gallery__image {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.product-gallery__zoom {
  position: absolute;
  bottom: var(--space-4);
  right: var(--space-4);
  display: flex;
  align-items: center;
  justify-content: center;
  width: 40px;
  height: 40px;
  background: var(--color-background);
  border: none;
  border-radius: 50%;
  box-shadow: var(--shadow-md);
  cursor: pointer;
  transition: var(--transition-fast);
}

.product-gallery__zoom:hover {
  background: var(--color-neutral-100);
}

.product-gallery__thumbs {
  display: flex;
  gap: var(--space-2);
  overflow-x: auto;
}

.product-gallery__thumb {
  flex-shrink: 0;
  width: 80px;
  height: 80px;
  border-radius: var(--radius-md);
  overflow: hidden;
  cursor: pointer;
  border: 2px solid transparent;
  transition: var(--transition-fast);
}

.product-gallery__thumb:hover,
.product-gallery__thumb--active {
  border-color: var(--color-primary);
}

.product-gallery__thumb img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}''',
            variants={},
            props={'main_image': '', 'thumbnails': '', 'alt': ''}
        )

        # Quantity Selector
        self.components[ComponentType.QUANTITY_SELECTOR] = Component(
            type=ComponentType.QUANTITY_SELECTOR,
            name="Quantity Selector",
            html='''<div class="quantity-selector">
  <button class="quantity-selector__btn" type="button" aria-label="Decrease">
    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
      <line x1="5" y1="12" x2="19" y2="12"/>
    </svg>
  </button>
  <input type="number" class="quantity-selector__input" value="{value}" min="{min}" max="{max}">
  <button class="quantity-selector__btn" type="button" aria-label="Increase">
    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
      <line x1="12" y1="5" x2="12" y2="19"/>
      <line x1="5" y1="12" x2="19" y2="12"/>
    </svg>
  </button>
</div>''',
            css='''.quantity-selector {
  display: inline-flex;
  align-items: center;
  border: 1px solid var(--color-border);
  border-radius: var(--radius-default);
}

.quantity-selector__btn {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 40px;
  height: 40px;
  background: none;
  border: none;
  color: var(--color-text);
  cursor: pointer;
  transition: var(--transition-fast);
}

.quantity-selector__btn:hover {
  background: var(--color-neutral-100);
}

.quantity-selector__input {
  width: 48px;
  height: 40px;
  border: none;
  border-left: 1px solid var(--color-border);
  border-right: 1px solid var(--color-border);
  text-align: center;
  font-family: inherit;
  font-size: var(--text-base);
  color: var(--color-text);
  -moz-appearance: textfield;
}

.quantity-selector__input::-webkit-outer-spin-button,
.quantity-selector__input::-webkit-inner-spin-button {
  -webkit-appearance: none;
  margin: 0;
}''',
            variants={},
            props={'value': 1, 'min': 1, 'max': 99}
        )

        # Add to Cart Button
        self.components[ComponentType.ADD_TO_CART] = Component(
            type=ComponentType.ADD_TO_CART,
            name="Add to Cart",
            html='''<button class="add-to-cart {variant_class}" type="button" {disabled}>
  <span class="add-to-cart__icon">
    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
      <path d="M6 2L3 6v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V6l-3-4z"/>
      <line x1="3" y1="6" x2="21" y2="6"/>
      <path d="M16 10a4 4 0 0 1-8 0"/>
    </svg>
  </span>
  <span class="add-to-cart__text">{text}</span>
</button>''',
            css='''.add-to-cart {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: var(--space-2);
  width: 100%;
  padding: var(--space-4) var(--space-6);
  background: var(--color-primary);
  color: white;
  border: none;
  border-radius: var(--radius-default);
  font-family: inherit;
  font-size: var(--text-base);
  font-weight: 600;
  cursor: pointer;
  transition: var(--transition-fast);
}

.add-to-cart:hover:not(:disabled) {
  background: var(--color-primary-dark);
}

.add-to-cart:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.add-to-cart--sold-out {
  background: var(--color-neutral-400);
}

.add-to-cart--loading .add-to-cart__text {
  opacity: 0;
}

.add-to-cart--loading::after {
  content: '';
  position: absolute;
  width: 20px;
  height: 20px;
  border: 2px solid white;
  border-top-color: transparent;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}''',
            variants={'sold_out': 'add-to-cart--sold-out'},
            props={'text': 'Add to Cart', 'disabled': False}
        )

    def _register_feedback(self):
        """Register feedback components."""
        # Badge
        self.components[ComponentType.BADGE] = Component(
            type=ComponentType.BADGE,
            name="Badge",
            html='''<span class="badge badge--{variant}">{text}</span>''',
            css='''.badge {
  display: inline-flex;
  align-items: center;
  padding: var(--space-1) var(--space-2);
  font-size: var(--text-xs);
  font-weight: 600;
  border-radius: var(--radius-sm);
  text-transform: uppercase;
  letter-spacing: 0.025em;
}

.badge--default {
  background: var(--color-neutral-200);
  color: var(--color-text);
}

.badge--primary {
  background: var(--color-primary);
  color: white;
}

.badge--success {
  background: var(--color-success);
  color: white;
}

.badge--warning {
  background: var(--color-warning);
  color: white;
}

.badge--error {
  background: var(--color-error);
  color: white;
}''',
            variants={
                'default': 'badge--default',
                'primary': 'badge--primary',
                'success': 'badge--success',
                'warning': 'badge--warning',
                'error': 'badge--error'
            },
            props={'text': '', 'variant': 'default'}
        )

        # Rating
        self.components[ComponentType.RATING] = Component(
            type=ComponentType.RATING,
            name="Rating",
            html='''<div class="rating" aria-label="{value} out of 5 stars">
  <div class="rating__stars">
    {stars}
  </div>
  {count}
</div>''',
            css='''.rating {
  display: flex;
  align-items: center;
  gap: var(--space-2);
}

.rating__stars {
  display: flex;
  gap: 2px;
  color: var(--color-warning);
}

.rating__star {
  width: 16px;
  height: 16px;
}

.rating__star--empty {
  color: var(--color-neutral-300);
}

.rating__count {
  font-size: var(--text-sm);
  color: var(--color-text-secondary);
}''',
            variants={},
            props={'value': 0, 'count': 0}
        )

    def _register_layout(self):
        """Register layout components."""
        # Hero Section
        self.components[ComponentType.HERO] = Component(
            type=ComponentType.HERO,
            name="Hero",
            html='''<section class="hero hero--{style} hero--{height}">
  <div class="hero__background">
    {background}
  </div>
  <div class="hero__overlay"></div>
  <div class="hero__container">
    <div class="hero__content hero__content--{text_position}">
      <h1 class="hero__title">{title}</h1>
      <p class="hero__subtitle">{subtitle}</p>
      <div class="hero__actions">
        {cta}
      </div>
    </div>
  </div>
</section>''',
            css='''.hero {
  position: relative;
  display: flex;
  align-items: center;
  overflow: hidden;
}

.hero--small { min-height: 300px; }
.hero--medium { min-height: 500px; }
.hero--large { min-height: 600px; }
.hero--full { min-height: 100vh; }

.hero__background {
  position: absolute;
  inset: 0;
}

.hero__background img,
.hero__background video {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.hero__overlay {
  position: absolute;
  inset: 0;
  background: linear-gradient(to right, rgba(0,0,0,0.5), transparent);
}

.hero--centered .hero__overlay {
  background: rgba(0,0,0,0.4);
}

.hero__container {
  position: relative;
  z-index: 1;
  width: 100%;
  max-width: var(--container-xl);
  margin: 0 auto;
  padding: var(--space-8) var(--space-4);
}

.hero__content {
  max-width: 600px;
  color: white;
}

.hero__content--center {
  margin: 0 auto;
  text-align: center;
}

.hero__content--right {
  margin-left: auto;
  text-align: right;
}

.hero__title {
  font-size: var(--text-4xl);
  font-weight: 700;
  line-height: 1.1;
  margin: 0 0 var(--space-4);
}

@media (min-width: 768px) {
  .hero__title {
    font-size: var(--text-5xl);
  }
}

.hero__subtitle {
  font-size: var(--text-lg);
  line-height: 1.6;
  margin: 0 0 var(--space-6);
  opacity: 0.9;
}

.hero__actions {
  display: flex;
  gap: var(--space-4);
}

.hero__content--center .hero__actions {
  justify-content: center;
}''',
            variants={
                'full-width': 'hero--full-width',
                'split': 'hero--split',
                'centered': 'hero--centered'
            },
            props={
                'title': '',
                'subtitle': '',
                'background': '',
                'cta': '',
                'style': 'full-width',
                'height': 'large',
                'text_position': 'left'
            }
        )

    def get_component(self, component_type: ComponentType) -> Optional[Component]:
        """Get a component by type."""
        return self.components.get(component_type)

    def get_all_components(self) -> Dict[ComponentType, Component]:
        """Get all registered components."""
        return self.components

    def render_component(
        self,
        component_type: ComponentType,
        props: Dict[str, Any] = None
    ) -> str:
        """Render a component with given props."""
        component = self.get_component(component_type)
        if not component:
            return ""

        html = component.html
        merged_props = {**component.props, **(props or {})}

        # Simple template replacement
        for key, value in merged_props.items():
            placeholder = "{" + key + "}"
            html = html.replace(placeholder, str(value) if value else "")

        return html

    def get_combined_css(self, component_types: List[ComponentType] = None) -> str:
        """Get combined CSS for components."""
        types = component_types or list(self.components.keys())
        css_parts = []

        for comp_type in types:
            component = self.components.get(comp_type)
            if component:
                css_parts.append(f"/* {component.name} */")
                css_parts.append(component.css)
                css_parts.append("")

        return "\n".join(css_parts)

    def export_library(self, output_dir: str):
        """Export the component library."""
        import json
        from pathlib import Path

        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        # Export combined CSS
        css_file = output_path / "components.css"
        with open(css_file, 'w') as f:
            f.write(self.get_combined_css())

        # Export component definitions as JSON
        components_data = {}
        for comp_type, component in self.components.items():
            components_data[comp_type.value] = {
                'name': component.name,
                'html': component.html,
                'variants': component.variants,
                'props': component.props,
                'slots': component.slots
            }

        json_file = output_path / "components.json"
        with open(json_file, 'w') as f:
            json.dump(components_data, f, indent=2)

        logger.info(f"Component library exported to {output_path}")

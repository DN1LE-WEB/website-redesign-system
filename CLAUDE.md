# Claude Code Prompt: E-Commerce Website Redesign System

## Project Overview

Build a comprehensive website redesign system that crawls existing customer websites, extracts content and brand elements, and generates 2-3 modern e-commerce design options. The system should produce professional, industry-appropriate designs that prioritize SEO, GEO (Generative Engine Optimization), and conversion optimization.

---

## Initial Setup Instructions

### Install Required Claude Skills

Before beginning, install and configure these skills for the project:

```bash
# Create project directory
mkdir -p ~/website-redesign-system
cd ~/website-redesign-system

# Create skills directory structure
mkdir -p skills/{frontend-design,theme-factory,brand-guidelines,canvas-design}
```

**Required Skills to Reference:**
1. **frontend-design** - For creating distinctive, production-grade interfaces
2. **theme-factory** - For applying professional font and color themes
3. **brand-guidelines** - For maintaining brand consistency across designs
4. **canvas-design** - For creating visual assets and design philosophies

---

## Project Structure

Create the following project structure:

```
website-redesign-system/
├── config/
│   ├── crawler-config.yaml       # Crawler settings
│   ├── brand-standards.yaml      # Brand extraction rules
│   └── industry-themes.yaml      # Industry-specific theme mappings
├── src/
│   ├── crawler/
│   │   ├── site-crawler.py       # Main crawling logic
│   │   ├── content-extractor.py  # Content parsing and extraction
│   │   ├── asset-downloader.py   # Images, fonts, media
│   │   └── brand-analyzer.py     # Color, typography, logo detection
│   ├── analyzer/
│   │   ├── seo-auditor.py        # Current SEO analysis
│   │   ├── industry-detector.py  # Detect business industry
│   │   └── competitor-analyzer.py # Optional competitor insights
│   ├── generator/
│   │   ├── theme-generator.py    # Generate design themes
│   │   ├── layout-engine.py      # Create page layouts
│   │   ├── component-library.py  # Reusable UI components
│   │   └── remix-engine.py       # Design variation generator
│   ├── ecommerce/
│   │   ├── product-migrator.py   # Product data migration
│   │   ├── cart-system.py        # Shopping cart functionality
│   │   ├── checkout-flow.py      # Multi-step checkout
│   │   └── payment-integrations.py # Payment gateway setup
│   └── output/
│       ├── static-generator.py   # Generate static preview
│       ├── export-shopify.py     # Shopify theme export
│       └── export-generic.py     # Generic e-commerce export
├── templates/
│   ├── base-layouts/             # Base HTML/CSS templates
│   ├── components/               # UI component templates
│   └── industry-specific/        # Industry-themed templates
├── assets/
│   ├── fonts/                    # Web fonts collection
│   ├── icons/                    # Icon libraries
│   └── patterns/                 # Background patterns/textures
├── output/
│   ├── crawled-data/             # Extracted site data
│   ├── designs/                  # Generated design options
│   └── exports/                  # Final export packages
├── web-interface/
│   ├── index.html                # Config page entry
│   ├── dashboard.jsx             # Main dashboard
│   └── preview.jsx               # Design preview component
└── README.md
```

---

## Phase 1: Configuration Interface

### Create the Config Page (web-interface/index.html)

Build a clean, professional configuration interface with these sections:

```
┌─────────────────────────────────────────────────────────────────┐
│  WEBSITE REDESIGN SYSTEM                                        │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  STEP 1: Enter Customer Website                                 │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │ https://                                                 │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                 │
│  STEP 2: Crawl Settings                                         │
│  ○ Full site crawl (recommended)                               │
│  ○ Homepage + key pages only                                   │
│  ○ Custom page selection                                       │
│                                                                 │
│  ☑ Extract product data                                        │
│  ☑ Download media assets                                       │
│  ☑ Analyze brand elements                                      │
│  ☑ Audit current SEO                                           │
│                                                                 │
│  STEP 3: Brand Guidelines (optional)                            │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │ Upload brand guide PDF or enter manually:               │   │
│  │ Primary Color: [________] Secondary: [________]         │   │
│  │ Font Family: [________________]                          │   │
│  │ Logo: [Upload]                                           │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                 │
│  STEP 4: Industry Selection                                     │
│  [▼ Auto-detect from website                              ]    │
│                                                                 │
│  STEP 5: Design Preferences                                     │
│  Style: ○ Classic  ○ Contemporary  ○ Bold  ○ Elegant          │
│  ☐ Prioritize mobile-first                                     │
│  ☐ Include dark mode variant                                   │
│                                                                 │
│  [START CRAWL & ANALYSIS]                                       │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

**Design Requirements for Config Page:**
- Clean, minimal interface with clear visual hierarchy
- No gradients, glows, or "AI aesthetic" elements
- Professional typography (consider: Source Sans Pro, DM Sans, or IBM Plex)
- Subtle shadows and borders for depth
- Industry-appropriate color scheme (neutral grays, muted accents)
- Progress indicators for multi-step process
- Form validation with helpful error messages

---

## Phase 2: Site Crawler Implementation

### Crawler Core (src/crawler/site-crawler.py)

Implement a robust crawler that:

```python
"""
Site Crawler Requirements:
1. Respect robots.txt
2. Rate limiting to avoid server overload
3. Handle JavaScript-rendered content (use Playwright/Puppeteer)
4. Extract structured data (JSON-LD, microdata, Open Graph)
5. Map site architecture and navigation hierarchy
6. Identify e-commerce platform (Shopify, WooCommerce, BigCommerce, etc.)
"""

class SiteCrawler:
    def __init__(self, config):
        # Initialize with crawl settings
        pass
    
    def crawl(self, url):
        """
        Returns:
        - Page content (text, HTML structure)
        - Product data (if e-commerce)
        - Media assets (images, videos)
        - Structured data (schema.org)
        - Navigation structure
        - Contact information
        - Social media links
        """
        pass
```

### Content Extraction (src/crawler/content-extractor.py)

Extract and categorize content:

```python
"""
Content Categories:
- Hero sections (headlines, CTAs, hero images)
- Product listings (name, price, description, images, variants)
- About/company information
- Testimonials and reviews
- Blog/article content
- Contact information
- Footer content
- FAQ sections
- Policies (shipping, returns, privacy)
"""
```

### Brand Analyzer (src/crawler/brand-analyzer.py)

Detect and extract brand elements:

```python
"""
Brand Elements to Extract:
1. Color Palette
   - Primary, secondary, accent colors
   - Background colors
   - Text colors
   - Button/CTA colors

2. Typography
   - Heading fonts (family, weight, size scale)
   - Body fonts
   - Special/accent fonts

3. Visual Style
   - Logo variations
   - Icon style (outlined, filled, etc.)
   - Image treatment (filters, shapes)
   - Spacing patterns
   - Border radius patterns

4. Voice & Tone
   - Headline style (formal, casual, etc.)
   - CTA language patterns
   - Product description tone
"""
```

---

## Phase 3: Industry Detection & Theme Selection

### Industry Detector (src/analyzer/industry-detector.py)

Analyze site content to determine industry:

```python
"""
Industry Categories:
- Fashion & Apparel
- Food & Beverage
- Health & Beauty
- Home & Garden
- Electronics & Tech
- Sports & Outdoors
- Automotive
- Pet Supplies
- Arts & Crafts
- B2B/Industrial
- Custom/Promotional (like The Hometown Co)
"""

INDUSTRY_THEME_MAPPINGS = {
    "fashion": {
        "aesthetic": "editorial, high-contrast, image-forward",
        "typography": "elegant serif headers, clean sans body",
        "colors": "neutral palette with seasonal accents",
        "layout": "asymmetric grids, large imagery"
    },
    "outdoor_apparel": {
        "aesthetic": "rugged, natural, adventure-inspired",
        "typography": "bold condensed headers, readable body",
        "colors": "earth tones, forest greens, warm neutrals",
        "layout": "full-bleed imagery, clear product focus"
    },
    "promotional_products": {
        "aesthetic": "professional, trustworthy, clean",
        "typography": "strong headers, highly legible body",
        "colors": "brand-forward, professional palette",
        "layout": "product-centric, clear customization options"
    }
    # ... additional industries
}
```

---

## Phase 4: Design Generation Engine

### Theme Generator (src/generator/theme-generator.py)

Generate design themes following these principles:

```python
"""
CRITICAL DESIGN PRINCIPLES:

1. NO AI AESTHETIC
   - Avoid: purple/blue gradients, glowing elements, floating particles
   - Avoid: overly rounded corners on everything
   - Avoid: excessive shadows or depth effects
   - Avoid: generic stock photo aesthetic

2. INDUSTRY AUTHENTICITY
   - Design should feel native to the industry
   - Reference successful competitors (not copy)
   - Match customer expectations for the vertical

3. MODERN BUT TIMELESS
   - Current design trends, not futuristic
   - Should age well over 3-5 years
   - Avoid gimmicky effects

4. CONVERSION FOCUSED
   - Clear visual hierarchy
   - Obvious CTAs without being obnoxious
   - Trust signals prominently placed
   - Fast-loading (optimize for performance)

5. TYPOGRAPHY HIERARCHY
   - Maximum 2-3 font families
   - Clear size scale (use modular scale)
   - Proper line height and letter spacing
   - Readable on all devices
"""

def generate_theme(brand_data, industry, style_preference):
    """
    Generate a cohesive theme that:
    1. Respects existing brand colors (if provided)
    2. Enhances weak brand elements
    3. Matches industry expectations
    4. Follows modern design best practices
    """
    pass
```

### Layout Engine (src/generator/layout-engine.py)

Create page layouts:

```python
"""
Page Types to Generate:
1. Homepage
   - Hero section with value proposition
   - Featured products/collections
   - Trust signals (reviews, badges, guarantees)
   - Newsletter signup
   - Footer with navigation

2. Collection/Category Pages
   - Filter sidebar (collapsible on mobile)
   - Product grid (2-4 columns responsive)
   - Sorting options
   - Pagination or infinite scroll

3. Product Detail Pages
   - Image gallery with zoom
   - Variant selector (color, size, etc.)
   - Add to cart with quantity
   - Product description tabs
   - Related products
   - Reviews section

4. Cart Page
   - Line items with edit/remove
   - Quantity adjusters
   - Subtotal calculation
   - Discount code field
   - Continue shopping / Checkout CTAs

5. Checkout Flow
   - Multi-step or single page
   - Guest checkout option
   - Address forms with autocomplete
   - Shipping method selection
   - Payment method selection
   - Order summary
   - Terms acceptance

6. Supporting Pages
   - About Us
   - Contact
   - FAQ
   - Policies (shipping, returns, privacy)
   - Blog (if applicable)
"""
```

---

## Phase 5: E-Commerce Functionality

### Payment Integrations (src/ecommerce/payment-integrations.py)

Support multiple payment options:

```python
"""
Payment Methods to Support:

1. Credit/Debit Cards
   - Stripe integration
   - Square integration
   - Authorize.net

2. Digital Wallets
   - Apple Pay
   - Google Pay
   - Shop Pay (Shopify)

3. Buy Now, Pay Later
   - Klarna
   - Afterpay/Clearpay
   - Affirm
   - Sezzle

4. Alternative Methods
   - PayPal
   - Amazon Pay
   - Venmo (via PayPal)

5. B2B Options
   - Net terms / Invoice
   - Purchase orders
   - ACH/Bank transfer

Implementation Notes:
- Use payment provider's hosted checkout when possible (PCI compliance)
- Implement proper error handling for declined payments
- Store payment method preferences for returning customers
- Support both test and production modes
"""

class PaymentIntegration:
    """
    Unified payment interface that:
    1. Detects available payment methods
    2. Renders appropriate payment UI
    3. Handles payment processing
    4. Manages webhooks for async events
    5. Provides order confirmation
    """
    pass
```

### Cart System (src/ecommerce/cart-system.py)

```python
"""
Cart Features:
- Persistent cart (localStorage + server sync)
- Real-time inventory checking
- Quantity limits per item
- Automatic discount application
- Shipping estimate calculation
- Tax calculation (consider TaxJar/Avalara)
- Save for later functionality
- Cart abandonment recovery hooks
"""
```

---

## Phase 6: SEO & GEO Optimization

### SEO Implementation

```python
"""
SEO Requirements:

1. Technical SEO
   - Semantic HTML5 structure
   - Proper heading hierarchy (single H1, logical H2-H6)
   - Schema.org markup (Product, Organization, BreadcrumbList)
   - XML sitemap generation
   - Robots.txt configuration
   - Canonical URLs
   - Hreflang for international
   - Core Web Vitals optimization

2. On-Page SEO
   - Dynamic meta titles (page-specific)
   - Dynamic meta descriptions
   - Open Graph tags
   - Twitter Card tags
   - Alt text for all images
   - Internal linking structure
   - Breadcrumb navigation

3. Content SEO
   - Keyword-optimized product titles
   - Unique product descriptions
   - Category page content
   - Blog/content integration

4. E-Commerce Specific
   - Product schema with price, availability, reviews
   - Collection/category structured data
   - FAQ schema where applicable
   - Local business schema (if applicable)
"""
```

### GEO (Generative Engine Optimization)

```python
"""
GEO Requirements for AI Search Visibility:

1. Content Structure
   - Clear, factual answers to common questions
   - Structured data for entity recognition
   - Comprehensive product specifications
   - Well-organized FAQ sections

2. Citation Worthiness
   - Authoritative product information
   - Unique value propositions clearly stated
   - Expert content where applicable
   - Original research/data when available

3. Entity Clarity
   - Clear brand identity signals
   - Product categorization
   - Industry/niche identification
   - Geographic relevance (if applicable)

4. Content Depth
   - Comprehensive product descriptions
   - Detailed specifications
   - Use case information
   - Comparison content

5. Trust Signals
   - Customer reviews integration
   - Expert endorsements
   - Certifications and badges
   - Clear contact information
"""
```

---

## Phase 7: Design Remix System

### Remix Engine (src/generator/remix-engine.py)

Generate 2-3 design variations:

```python
"""
Remix Approach:

Generate variations by modifying:
1. COLOR SCHEMES
   - Option A: Extracted brand colors (faithful to original)
   - Option B: Enhanced palette (same hue family, better contrast)
   - Option C: Modern interpretation (maintain brand feel, fresher palette)

2. TYPOGRAPHY PAIRINGS
   - Option A: Similar to original (updated weights/sizes)
   - Option B: Contemporary pairing (maintain readability)
   - Option C: Bold statement pairing (distinctive but professional)

3. LAYOUT STYLES
   - Option A: Clean & Traditional (safe, proven layouts)
   - Option B: Modern Grid (asymmetric, editorial feel)
   - Option C: Bold & Dynamic (larger imagery, more white space)

4. UI COMPONENT STYLES
   - Option A: Subtle (minimal borders, light shadows)
   - Option B: Defined (clear borders, structured)
   - Option C: Cards (elevated, distinct sections)

Each variation should:
- Maintain brand recognition
- Be fully functional
- Meet accessibility standards
- Work responsively
"""

def generate_variations(base_theme, brand_data, count=3):
    """
    Returns list of design variations with:
    - Preview images
    - CSS custom properties
    - Component style overrides
    - Typography scales
    - Color palettes
    """
    pass
```

### Preview System

```jsx
// web-interface/preview.jsx
/**
 * Design Preview Component
 * 
 * Features:
 * - Side-by-side comparison of variations
 * - Device preview (desktop, tablet, mobile)
 * - Interactive elements demo
 * - Quick switch between variations
 * - Export selected design
 */
```

---

## Phase 8: Output & Export

### Static Preview Generator

Generate standalone HTML previews for client review:

```python
"""
Preview Package Contents:
- index.html (homepage)
- collection.html (category page)
- product.html (product detail)
- cart.html (shopping cart)
- All CSS/JS bundled
- Sample images included
- README with implementation notes
"""
```

### Shopify Theme Export

```python
"""
Shopify Theme Structure:
theme/
├── assets/
│   ├── theme.css
│   ├── theme.js
│   └── [images]
├── config/
│   └── settings_schema.json
├── layout/
│   └── theme.liquid
├── sections/
│   ├── header.liquid
│   ├── footer.liquid
│   ├── hero.liquid
│   └── [other sections]
├── snippets/
│   ├── product-card.liquid
│   └── [other snippets]
├── templates/
│   ├── index.json
│   ├── collection.json
│   ├── product.json
│   └── [other templates]
└── locales/
    └── en.default.json
"""
```

---

## Design Quality Checklist

Before presenting design options, verify:

### Visual Design
- [ ] No AI aesthetic (gradients, glows, particles)
- [ ] Industry-appropriate styling
- [ ] Consistent spacing system
- [ ] Proper color contrast (WCAG AA minimum)
- [ ] Typography hierarchy is clear
- [ ] Images are optimized and properly sized
- [ ] Icons are consistent in style

### Functionality
- [ ] All links work
- [ ] Forms validate properly
- [ ] Cart functions correctly
- [ ] Checkout flow is complete
- [ ] Payment methods display correctly
- [ ] Mobile navigation works

### SEO/GEO
- [ ] All pages have unique meta titles
- [ ] Meta descriptions are compelling
- [ ] Schema markup is valid
- [ ] Images have alt text
- [ ] Heading hierarchy is correct
- [ ] Core Web Vitals targets met

### Accessibility
- [ ] Keyboard navigation works
- [ ] Focus states are visible
- [ ] Color is not sole indicator
- [ ] Form labels are proper
- [ ] Error messages are clear

---

## Usage Instructions

1. **Start the config interface:**
   ```bash
   cd website-redesign-system
   npm run dev  # or python -m http.server
   ```

2. **Enter customer URL and configure options**

3. **Run the crawler:**
   ```bash
   python src/crawler/site-crawler.py --config config/crawler-config.yaml
   ```

4. **Generate designs:**
   ```bash
   python src/generator/theme-generator.py --input output/crawled-data --variations 3
   ```

5. **Preview and select:**
   Open the preview interface to compare variations

6. **Export selected design:**
   ```bash
   python src/output/export-shopify.py --theme selected-theme --output ./export
   ```

---

## Notes for Claude Code

When implementing this system:

1. **Read the frontend-design skill** before creating any UI components
2. **Use the theme-factory patterns** for consistent theming
3. **Follow brand-guidelines principles** for maintaining brand consistency
4. **Reference canvas-design** for any static visual assets

Remember: The goal is professional, conversion-optimized e-commerce sites that look like they were designed by an experienced human designer, not generated by AI. Every design decision should be defensible and purposeful.
"""
Website Redesign System

A comprehensive system for crawling existing websites,
extracting content and brand elements, and generating
modern e-commerce design options.

Modules:
- crawler: Site crawling and content extraction
- analyzer: SEO audit and industry detection
- generator: Theme and design generation
- ecommerce: Cart, checkout, and payment systems
- output: Static preview and export functionality
- seo: SEO and GEO (Generative Engine Optimization)
"""

__version__ = '0.1.0'

from . import crawler
from . import analyzer
from . import generator
from . import ecommerce
from . import output
from . import seo

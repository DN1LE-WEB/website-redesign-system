"""
Pytest Configuration and Shared Fixtures
"""

import pytest
import tempfile
import shutil
import sys
from pathlib import Path
import json

# Add src directory to path for imports
src_path = Path(__file__).parent.parent / "src"
if str(src_path) not in sys.path:
    sys.path.insert(0, str(src_path))


@pytest.fixture
def temp_dir():
    """Create a temporary directory for tests."""
    tmp = tempfile.mkdtemp()
    yield Path(tmp)
    shutil.rmtree(tmp, ignore_errors=True)


@pytest.fixture
def sample_crawled_data(temp_dir):
    """Create sample crawled data structure."""
    data_dir = temp_dir / "crawled-data"
    data_dir.mkdir(parents=True)

    # Create crawl data file (used by generator)
    crawl_data = {
        "url": "https://example.com",
        "title": "Example Store",
        "crawled_at": "2024-01-01T00:00:00",
        "pages": [
            {"url": "https://example.com", "title": "Home", "type": "homepage"},
            {"url": "https://example.com/products", "title": "Products", "type": "collection"}
        ],
        "brand": {
            "name": "Example Brand",
            "colors": {
                "primary": "#3498db",
                "secondary": "#2ecc71",
                "accent": "#e74c3c"
            },
            "fonts": {
                "heading": "Montserrat",
                "body": "Open Sans"
            }
        },
        "industry": "ecommerce",
        "content": {
            "hero": {"headline": "Welcome", "subheadline": "Shop Now"}
        },
        "products": [
            {"id": "1", "name": "Product 1", "price": 29.99},
            {"id": "2", "name": "Product 2", "price": 49.99}
        ],
        "statistics": {
            "pages_crawled": 5,
            "products_found": 2,
            "assets_downloaded": 0
        }
    }

    with open(data_dir / "crawl_data.json", "w") as f:
        json.dump(crawl_data, f)

    # Create pages directory
    pages_dir = data_dir / "pages"
    pages_dir.mkdir()

    # Create sample page
    page_data = {
        "url": "https://example.com",
        "title": "Home",
        "content": "<html><body><h1>Welcome</h1></body></html>",
        "type": "home"
    }

    with open(pages_dir / "home.json", "w") as f:
        json.dump(page_data, f)

    # Create assets directory
    assets_dir = data_dir / "assets"
    assets_dir.mkdir()

    return data_dir


@pytest.fixture
def sample_design(temp_dir):
    """Create sample design variation structure."""
    design_dir = temp_dir / "designs" / "variation-1"
    design_dir.mkdir(parents=True)

    # Create variation.json (used by export)
    variation_data = {
        "id": "variation-1",
        "name": "Modern Professional",
        "description": "A modern professional design",
        "style": "contemporary",
        "industry": "general",
        "colors": {
            "primary": "#3498db",
            "secondary": "#2ecc71",
            "accent": "#e74c3c",
            "background": "#ffffff",
            "text": "#333333"
        },
        "typography": {
            "heading": "Montserrat",
            "body": "Open Sans"
        },
        "layout": {
            "max_width": 1200,
            "columns": 12,
            "gutter": 24
        }
    }

    with open(design_dir / "variation.json", "w") as f:
        json.dump(variation_data, f)

    # Also create config.json for backwards compatibility
    with open(design_dir / "config.json", "w") as f:
        json.dump(variation_data, f)

    # Create templates directory
    templates_dir = design_dir / "templates"
    templates_dir.mkdir()

    # Create sample template
    with open(templates_dir / "index.html", "w") as f:
        f.write("<html><head><title>{{ title }}</title></head><body></body></html>")

    # Create assets directory
    assets_dir = design_dir / "assets"
    assets_dir.mkdir()

    # Create sample CSS
    with open(assets_dir / "theme.css", "w") as f:
        f.write(":root { --color-primary: #3498db; }")

    return design_dir


@pytest.fixture
def sample_project(temp_dir, sample_crawled_data, sample_design):
    """Create a complete sample project structure."""
    project_dir = temp_dir

    # Move crawled data
    shutil.move(str(sample_crawled_data), str(project_dir / "crawled-data"))

    # Move design
    designs_dir = project_dir / "designs"
    designs_dir.mkdir(exist_ok=True)
    shutil.move(str(sample_design), str(designs_dir / "variation-1"))

    # Create exports directory
    exports_dir = project_dir / "exports"
    exports_dir.mkdir()

    return project_dir


@pytest.fixture
def mock_html_content():
    """Sample HTML content for testing."""
    return """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <title>Test Page</title>
        <link rel="stylesheet" href="/css/style.css">
    </head>
    <body>
        <header>
            <nav>
                <a href="/">Home</a>
                <a href="/products">Products</a>
                <a href="/about">About</a>
            </nav>
        </header>
        <main>
            <h1>Welcome to Our Store</h1>
            <div class="products">
                <div class="product" data-price="29.99">
                    <h2>Product 1</h2>
                    <p>Description of product 1</p>
                </div>
            </div>
        </main>
        <footer>
            <p>&copy; 2024 Test Store</p>
        </footer>
    </body>
    </html>
    """


@pytest.fixture
def mock_css_content():
    """Sample CSS content for testing."""
    return """
    :root {
        --primary-color: #3498db;
        --secondary-color: #2ecc71;
        --font-family: 'Open Sans', sans-serif;
    }

    body {
        font-family: var(--font-family);
        color: #333;
        background: #fff;
    }

    .header {
        background: var(--primary-color);
        padding: 20px;
    }

    .product {
        border: 1px solid #ddd;
        padding: 15px;
        margin: 10px;
    }
    """

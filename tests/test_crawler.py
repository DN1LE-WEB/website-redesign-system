"""
Tests for the Crawler Module
"""

import pytest
import json
from pathlib import Path


class TestContentExtractor:
    """Tests for content extraction functionality."""

    def test_extract_text_from_html(self, mock_html_content):
        """Test extracting text content from HTML."""
        from bs4 import BeautifulSoup

        soup = BeautifulSoup(mock_html_content, 'html.parser')
        text = soup.get_text(separator=' ', strip=True)

        assert "Welcome to Our Store" in text
        assert "Product 1" in text

    def test_extract_links(self, mock_html_content):
        """Test extracting links from HTML."""
        from bs4 import BeautifulSoup

        soup = BeautifulSoup(mock_html_content, 'html.parser')
        links = [a.get('href') for a in soup.find_all('a')]

        assert '/' in links
        assert '/products' in links
        assert '/about' in links

    def test_extract_title(self, mock_html_content):
        """Test extracting page title."""
        from bs4 import BeautifulSoup

        soup = BeautifulSoup(mock_html_content, 'html.parser')
        title = soup.title.string if soup.title else None

        assert title == "Test Page"


class TestBrandExtractor:
    """Tests for brand extraction functionality."""

    def test_extract_colors_from_css(self, mock_css_content):
        """Test color extraction from CSS."""
        import re

        # Extract hex colors
        hex_pattern = r'#[0-9a-fA-F]{3,6}'
        colors = re.findall(hex_pattern, mock_css_content)

        assert '#3498db' in colors
        assert '#2ecc71' in colors
        assert '#333' in colors

    def test_extract_css_variables(self, mock_css_content):
        """Test CSS variable extraction."""
        import re

        var_pattern = r'--([a-zA-Z-]+):\s*([^;]+);'
        variables = dict(re.findall(var_pattern, mock_css_content))

        assert 'primary-color' in variables
        assert variables['primary-color'].strip() == '#3498db'

    def test_extract_font_families(self, mock_css_content):
        """Test font family extraction."""
        import re

        font_pattern = r"font-family:\s*([^;]+)"
        fonts = re.findall(font_pattern, mock_css_content)

        assert len(fonts) > 0
        assert any('Open Sans' in f for f in fonts)


class TestSiteAnalysis:
    """Tests for site analysis data structure."""

    def test_site_analysis_structure(self, sample_crawled_data):
        """Test that crawl data JSON has required fields."""
        data_path = sample_crawled_data / "crawl_data.json"

        with open(data_path) as f:
            data = json.load(f)

        assert 'url' in data
        assert 'brand' in data
        assert 'colors' in data['brand']
        assert 'fonts' in data['brand']

    def test_brand_colors_structure(self, sample_crawled_data):
        """Test brand colors have expected structure."""
        data_path = sample_crawled_data / "crawl_data.json"

        with open(data_path) as f:
            data = json.load(f)

        colors = data['brand']['colors']
        assert 'primary' in colors
        assert colors['primary'].startswith('#')


class TestCrawlerCLI:
    """Tests for crawler CLI module."""

    def test_crawl_site_function_exists(self):
        """Test that crawl_site function is importable."""
        from cli.crawler_cli import crawl_site
        assert callable(crawl_site)

    def test_mock_crawl_returns_data(self, temp_dir):
        """Test that mock crawl creates expected output."""
        from cli.crawler_cli import crawl_site

        output_dir = temp_dir / "output"
        result = crawl_site(
            url="https://example.com",
            output_dir=str(output_dir),
            max_pages=5
        )

        assert result is not None
        assert 'pages_crawled' in result
        assert result['pages_crawled'] > 0


class TestURLParsing:
    """Tests for URL parsing utilities."""

    def test_normalize_url(self):
        """Test URL normalization."""
        from urllib.parse import urlparse, urljoin

        base = "https://example.com"
        relative = "/products/item-1"
        full = urljoin(base, relative)

        assert full == "https://example.com/products/item-1"

    def test_extract_domain(self):
        """Test domain extraction from URL."""
        from urllib.parse import urlparse

        url = "https://www.example.com/path/to/page"
        parsed = urlparse(url)

        assert parsed.netloc == "www.example.com"
        assert parsed.scheme == "https"

    def test_is_same_domain(self):
        """Test checking if URL is on same domain."""
        from urllib.parse import urlparse

        base_domain = "example.com"
        url1 = "https://example.com/page"
        url2 = "https://other.com/page"

        assert base_domain in urlparse(url1).netloc
        assert base_domain not in urlparse(url2).netloc

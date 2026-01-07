"""
Website Redesign System - Setup Script

A comprehensive system for crawling existing websites,
extracting content and brand elements, and generating
modern e-commerce design options.
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read README for long description
readme_path = Path(__file__).parent / "README.md"
long_description = ""
if readme_path.exists():
    long_description = readme_path.read_text(encoding="utf-8")

setup(
    name="website-redesign-system",
    version="0.1.0",
    description="Transform websites into modern e-commerce designs",
    long_description=long_description,
    long_description_content_type="text/markdown",
    author="Website Redesign System",
    python_requires=">=3.9",
    packages=find_packages(where="src") + find_packages(where="."),
    package_dir={"": "src", "cli": "cli"},
    include_package_data=True,
    install_requires=[
        "playwright>=1.40.0",
        "aiohttp>=3.9.0",
        "aiofiles>=23.2.0",
        "beautifulsoup4>=4.12.0",
        "lxml>=5.0.0",
        "pyyaml>=6.0.0",
        "Pillow>=10.0.0",
        "cssutils>=2.9.0",
        "requests>=2.31.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.4.0",
            "pytest-asyncio>=0.21.0",
            "black>=23.0.0",
            "flake8>=6.0.0",
            "mypy>=1.0.0",
            "pytest-cov>=4.1.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "redesign=cli.main:main",
            "crawl-site=cli.crawler_cli:crawl_site",
        ],
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Internet :: WWW/HTTP :: Site Management",
        "Topic :: Software Development :: Code Generators",
    ],
    keywords="website redesign ecommerce shopify theme generator crawler",
)

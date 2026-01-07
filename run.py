#!/usr/bin/env python3
"""
Website Redesign System - Main Entry Point

Run the system without installing the package.

Usage:
    python run.py crawl https://example.com
    python run.py generate ./output/crawled-data
    python run.py export ./output/designs/variation-1
    python run.py run https://example.com --full-pipeline
    python run.py serve --port 8000
    python run.py quality ./output/exports/variation-1
"""

import sys
import os

# Add src and cli to path for development
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))
sys.path.insert(0, os.path.dirname(__file__))

from cli.main import cli

if __name__ == '__main__':
    cli()

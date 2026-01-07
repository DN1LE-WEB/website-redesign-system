"""
Asset Downloader Module
Website Redesign System

Downloads and organizes website assets:
- Images (JPG, PNG, WebP, SVG, GIF)
- Fonts (WOFF, WOFF2, TTF, OTF)
- Videos (optional)
- Documents (optional)
"""

import asyncio
import hashlib
import logging
import mimetypes
import os
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional
from urllib.parse import urljoin, urlparse

import aiohttp
import aiofiles

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class AssetConfig:
    """Configuration for asset downloading."""
    download_images: bool = True
    download_fonts: bool = True
    download_videos: bool = False
    download_documents: bool = False
    max_image_size: int = 5 * 1024 * 1024  # 5MB
    max_font_size: int = 2 * 1024 * 1024   # 2MB
    max_video_size: int = 50 * 1024 * 1024  # 50MB
    image_formats: list = field(default_factory=lambda: ['.jpg', '.jpeg', '.png', '.webp', '.svg', '.gif'])
    font_formats: list = field(default_factory=lambda: ['.woff', '.woff2', '.ttf', '.otf', '.eot'])
    video_formats: list = field(default_factory=lambda: ['.mp4', '.webm', '.mov'])
    concurrent_downloads: int = 5
    timeout: int = 30
    user_agent: str = "WebsiteRedesignBot/1.0"


@dataclass
class DownloadedAsset:
    """Information about a downloaded asset."""
    original_url: str
    local_path: str
    filename: str
    file_type: str
    size: int
    mime_type: str
    hash: str


class AssetDownloader:
    """
    Downloads and organizes website assets.

    Features:
    - Concurrent downloads with rate limiting
    - Deduplication using content hashing
    - Automatic file type detection
    - Size limits and format filtering
    - Progress tracking
    """

    def __init__(self, config: Optional[AssetConfig] = None):
        self.config = config or AssetConfig()
        self.downloaded_hashes: set = set()
        self.assets: list = []
        self.session: Optional[aiohttp.ClientSession] = None
        self.semaphore: Optional[asyncio.Semaphore] = None

    async def initialize(self):
        """Initialize the HTTP session."""
        timeout = aiohttp.ClientTimeout(total=self.config.timeout)
        headers = {'User-Agent': self.config.user_agent}
        self.session = aiohttp.ClientSession(timeout=timeout, headers=headers)
        self.semaphore = asyncio.Semaphore(self.config.concurrent_downloads)

    async def close(self):
        """Close the HTTP session."""
        if self.session:
            await self.session.close()

    def get_file_type(self, url: str, content_type: str = '') -> str:
        """Determine file type from URL or content type."""
        # Try URL extension first
        parsed = urlparse(url)
        path = parsed.path.lower()

        for ext in self.config.image_formats:
            if path.endswith(ext):
                return 'image'

        for ext in self.config.font_formats:
            if path.endswith(ext):
                return 'font'

        for ext in self.config.video_formats:
            if path.endswith(ext):
                return 'video'

        # Try content type
        if content_type:
            if 'image' in content_type:
                return 'image'
            elif 'font' in content_type:
                return 'font'
            elif 'video' in content_type:
                return 'video'

        return 'unknown'

    def get_max_size(self, file_type: str) -> int:
        """Get maximum allowed size for file type."""
        if file_type == 'image':
            return self.config.max_image_size
        elif file_type == 'font':
            return self.config.max_font_size
        elif file_type == 'video':
            return self.config.max_video_size
        return self.config.max_image_size

    def should_download(self, url: str, file_type: str) -> bool:
        """Check if asset should be downloaded based on config."""
        if file_type == 'image' and not self.config.download_images:
            return False
        if file_type == 'font' and not self.config.download_fonts:
            return False
        if file_type == 'video' and not self.config.download_videos:
            return False
        return file_type != 'unknown'

    def generate_filename(self, url: str, content_type: str = '') -> str:
        """Generate a unique filename for the asset."""
        parsed = urlparse(url)
        original_name = os.path.basename(parsed.path)

        if original_name and '.' in original_name:
            # Clean the filename
            name = re.sub(r'[^\w\-\.]', '_', original_name)
            return name[:100]  # Limit length

        # Generate name from URL hash
        url_hash = hashlib.md5(url.encode()).hexdigest()[:12]

        # Guess extension from content type
        ext = mimetypes.guess_extension(content_type) or ''
        return f"asset_{url_hash}{ext}"

    async def download_asset(self, url: str, output_dir: Path) -> Optional[DownloadedAsset]:
        """
        Download a single asset.

        Args:
            url: URL of the asset
            output_dir: Directory to save the asset

        Returns:
            DownloadedAsset object or None if download failed
        """
        async with self.semaphore:
            try:
                async with self.session.get(url, allow_redirects=True) as response:
                    if response.status != 200:
                        logger.debug(f"HTTP {response.status} for {url}")
                        return None

                    content_type = response.headers.get('content-type', '')
                    content_length = int(response.headers.get('content-length', 0))

                    # Determine file type
                    file_type = self.get_file_type(url, content_type)

                    if not self.should_download(url, file_type):
                        return None

                    # Check size
                    max_size = self.get_max_size(file_type)
                    if content_length > max_size:
                        logger.debug(f"Skipping {url}: size {content_length} exceeds limit")
                        return None

                    # Read content
                    content = await response.read()

                    # Check actual size
                    if len(content) > max_size:
                        logger.debug(f"Skipping {url}: actual size exceeds limit")
                        return None

                    # Generate hash for deduplication
                    content_hash = hashlib.md5(content).hexdigest()
                    if content_hash in self.downloaded_hashes:
                        logger.debug(f"Skipping duplicate: {url}")
                        return None

                    self.downloaded_hashes.add(content_hash)

                    # Generate filename and save
                    filename = self.generate_filename(url, content_type)

                    # Organize by type
                    type_dir = output_dir / file_type
                    type_dir.mkdir(parents=True, exist_ok=True)

                    local_path = type_dir / filename

                    # Handle filename conflicts
                    counter = 1
                    original_path = local_path
                    while local_path.exists():
                        stem = original_path.stem
                        suffix = original_path.suffix
                        local_path = type_dir / f"{stem}_{counter}{suffix}"
                        counter += 1

                    # Write file
                    async with aiofiles.open(local_path, 'wb') as f:
                        await f.write(content)

                    asset = DownloadedAsset(
                        original_url=url,
                        local_path=str(local_path),
                        filename=filename,
                        file_type=file_type,
                        size=len(content),
                        mime_type=content_type.split(';')[0],
                        hash=content_hash
                    )

                    self.assets.append(asset)
                    logger.debug(f"Downloaded: {filename} ({len(content)} bytes)")

                    return asset

            except asyncio.TimeoutError:
                logger.debug(f"Timeout downloading {url}")
            except Exception as e:
                logger.debug(f"Error downloading {url}: {e}")

            return None

    async def download_all(self, urls: list, output_dir: str) -> list:
        """
        Download multiple assets concurrently.

        Args:
            urls: List of asset URLs
            output_dir: Base directory for downloads

        Returns:
            List of DownloadedAsset objects
        """
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        await self.initialize()

        try:
            # Filter and deduplicate URLs
            unique_urls = list(set(urls))
            logger.info(f"Downloading {len(unique_urls)} assets to {output_dir}")

            # Create download tasks
            tasks = [
                self.download_asset(url, output_path)
                for url in unique_urls
            ]

            # Execute with progress
            results = []
            for i, task in enumerate(asyncio.as_completed(tasks)):
                result = await task
                if result:
                    results.append(result)
                if (i + 1) % 10 == 0:
                    logger.info(f"Progress: {i + 1}/{len(tasks)} assets processed")

            logger.info(f"Downloaded {len(results)} assets successfully")
            return results

        finally:
            await self.close()

    def extract_asset_urls(self, pages: list, base_url: str) -> dict:
        """
        Extract all asset URLs from crawled pages.

        Args:
            pages: List of PageData objects
            base_url: Base URL for resolving relative URLs

        Returns:
            Dictionary with categorized asset URLs
        """
        assets = {
            'images': set(),
            'fonts': set(),
            'videos': set()
        }

        for page in pages:
            # Images from page data
            for img in page.images:
                url = img.get('url', '')
                if url:
                    absolute_url = urljoin(base_url, url)
                    assets['images'].add(absolute_url)

            # Extract fonts and additional images from stylesheets
            # This is a simplified version - full implementation would parse CSS
            for stylesheet in page.stylesheets:
                # Font URLs often in stylesheet references
                if any(ext in stylesheet.lower() for ext in self.config.font_formats):
                    absolute_url = urljoin(base_url, stylesheet)
                    assets['fonts'].add(absolute_url)

            # Extract from HTML for fonts (preload links)
            if hasattr(page, 'html'):
                # Font preload links
                font_pattern = r'<link[^>]*href=["\']([^"\']+\.(woff2?|ttf|otf|eot))["\'][^>]*>'
                for match in re.finditer(font_pattern, page.html, re.I):
                    url = match.group(1)
                    absolute_url = urljoin(base_url, url)
                    assets['fonts'].add(absolute_url)

                # Additional image URLs from srcset, data-src, etc.
                img_patterns = [
                    r'src=["\']([^"\']+\.(?:jpg|jpeg|png|webp|gif|svg))["\']',
                    r'srcset=["\']([^"\']+\.(?:jpg|jpeg|png|webp|gif))',
                    r'data-src=["\']([^"\']+\.(?:jpg|jpeg|png|webp|gif|svg))["\']',
                    r'background(?:-image)?:\s*url\(["\']?([^"\')\s]+)["\']?\)'
                ]
                for pattern in img_patterns:
                    for match in re.finditer(pattern, page.html, re.I):
                        url = match.group(1).split()[0]  # Handle srcset
                        absolute_url = urljoin(base_url, url)
                        assets['images'].add(absolute_url)

        return {k: list(v) for k, v in assets.items()}

    def generate_manifest(self, output_dir: str) -> dict:
        """
        Generate a manifest of downloaded assets.

        Args:
            output_dir: Directory where assets were saved

        Returns:
            Manifest dictionary
        """
        manifest = {
            'total_assets': len(self.assets),
            'total_size': sum(a.size for a in self.assets),
            'by_type': {},
            'assets': []
        }

        # Group by type
        for asset in self.assets:
            if asset.file_type not in manifest['by_type']:
                manifest['by_type'][asset.file_type] = {
                    'count': 0,
                    'size': 0
                }
            manifest['by_type'][asset.file_type]['count'] += 1
            manifest['by_type'][asset.file_type]['size'] += asset.size

        # Asset list
        manifest['assets'] = [
            {
                'original_url': a.original_url,
                'local_path': a.local_path,
                'filename': a.filename,
                'type': a.file_type,
                'size': a.size,
                'mime_type': a.mime_type
            }
            for a in self.assets
        ]

        return manifest

    async def download_from_pages(self, pages: list, base_url: str, output_dir: str) -> dict:
        """
        Complete asset download workflow from crawled pages.

        Args:
            pages: List of PageData objects
            base_url: Base URL of the website
            output_dir: Directory to save assets

        Returns:
            Download manifest
        """
        # Extract URLs
        asset_urls = self.extract_asset_urls(pages, base_url)

        # Combine all URLs
        all_urls = (
            asset_urls.get('images', []) +
            asset_urls.get('fonts', []) +
            asset_urls.get('videos', [])
        )

        logger.info(f"Found {len(all_urls)} asset URLs to download")
        logger.info(f"  Images: {len(asset_urls.get('images', []))}")
        logger.info(f"  Fonts: {len(asset_urls.get('fonts', []))}")

        # Download
        await self.download_all(all_urls, output_dir)

        # Generate manifest
        manifest = self.generate_manifest(output_dir)

        # Save manifest
        import json
        manifest_path = Path(output_dir) / 'manifest.json'
        with open(manifest_path, 'w') as f:
            json.dump(manifest, f, indent=2)

        return manifest


async def main():
    """CLI entry point for standalone asset downloading."""
    import argparse
    import json

    parser = argparse.ArgumentParser(description='Download assets from URLs')
    parser.add_argument('--urls-file', '-f', help='JSON file with URLs to download')
    parser.add_argument('--output', '-o', default='output/assets', help='Output directory')
    parser.add_argument('--no-images', action='store_true', help='Skip image downloads')
    parser.add_argument('--no-fonts', action='store_true', help='Skip font downloads')

    args = parser.parse_args()

    config = AssetConfig(
        download_images=not args.no_images,
        download_fonts=not args.no_fonts
    )

    downloader = AssetDownloader(config)

    if args.urls_file:
        with open(args.urls_file) as f:
            urls = json.load(f)
        if isinstance(urls, dict):
            all_urls = urls.get('images', []) + urls.get('fonts', [])
        else:
            all_urls = urls

        await downloader.download_all(all_urls, args.output)

        manifest = downloader.generate_manifest(args.output)
        print(f"\nDownload Summary:")
        print(f"  Total assets: {manifest['total_assets']}")
        print(f"  Total size: {manifest['total_size'] / 1024 / 1024:.2f} MB")
        for file_type, stats in manifest['by_type'].items():
            print(f"  {file_type}: {stats['count']} files ({stats['size'] / 1024:.1f} KB)")


if __name__ == '__main__':
    asyncio.run(main())

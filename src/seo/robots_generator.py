"""
Robots.txt Generator Module
Website Redesign System

Generates robots.txt configuration:
- User-agent rules
- Allow/Disallow directives
- Sitemap references
- Crawl-delay settings
"""

import logging
from dataclasses import dataclass, field
from typing import Dict, List, Optional

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class RobotsRule:
    """A robots.txt rule for a specific user-agent."""
    user_agent: str = "*"
    allow: List[str] = field(default_factory=list)
    disallow: List[str] = field(default_factory=list)
    crawl_delay: Optional[int] = None

    def to_string(self) -> str:
        """Convert rule to robots.txt format."""
        lines = [f"User-agent: {self.user_agent}"]

        for path in self.disallow:
            lines.append(f"Disallow: {path}")

        for path in self.allow:
            lines.append(f"Allow: {path}")

        if self.crawl_delay is not None:
            lines.append(f"Crawl-delay: {self.crawl_delay}")

        return '\n'.join(lines)


class RobotsGenerator:
    """
    Generates robots.txt files.

    Features:
    - Multiple user-agent support
    - Allow/Disallow rules
    - Crawl-delay settings
    - Sitemap references
    - E-commerce specific patterns
    """

    # Common paths to disallow for e-commerce
    ECOMMERCE_DISALLOW = [
        '/cart',
        '/cart/*',
        '/checkout',
        '/checkout/*',
        '/account',
        '/account/*',
        '/admin',
        '/admin/*',
        '/*?*variant=',
        '/*?*sort_by=',
        '/*?*filter=',
        '/search',
        '/search/*'
    ]

    # Paths that should typically be allowed
    ECOMMERCE_ALLOW = [
        '/collections/*',
        '/products/*',
        '/pages/*',
        '/blogs/*',
        '/*.js',
        '/*.css',
        '/*.png',
        '/*.jpg',
        '/*.gif',
        '/*.svg',
        '/*.webp'
    ]

    def __init__(self, site_url: str):
        self.site_url = site_url.rstrip('/')
        self.rules: List[RobotsRule] = []
        self.sitemaps: List[str] = []

    def add_rule(
        self,
        user_agent: str = "*",
        allow: List[str] = None,
        disallow: List[str] = None,
        crawl_delay: Optional[int] = None
    ):
        """
        Add a robots rule.

        Args:
            user_agent: User agent string (* for all)
            allow: List of paths to allow
            disallow: List of paths to disallow
            crawl_delay: Crawl delay in seconds
        """
        rule = RobotsRule(
            user_agent=user_agent,
            allow=allow or [],
            disallow=disallow or [],
            crawl_delay=crawl_delay
        )
        self.rules.append(rule)

    def add_sitemap(self, sitemap_url: str):
        """
        Add a sitemap reference.

        Args:
            sitemap_url: Full URL to sitemap
        """
        if not sitemap_url.startswith('http'):
            sitemap_url = f"{self.site_url}{sitemap_url}"
        self.sitemaps.append(sitemap_url)

    def add_default_ecommerce_rules(self):
        """Add default rules for e-commerce sites."""
        self.add_rule(
            user_agent="*",
            allow=self.ECOMMERCE_ALLOW,
            disallow=self.ECOMMERCE_DISALLOW
        )

    def add_googlebot_rules(
        self,
        allow: List[str] = None,
        disallow: List[str] = None,
        crawl_delay: Optional[int] = None
    ):
        """Add specific rules for Googlebot."""
        self.add_rule(
            user_agent="Googlebot",
            allow=allow or [],
            disallow=disallow or [],
            crawl_delay=crawl_delay
        )

    def add_bingbot_rules(
        self,
        allow: List[str] = None,
        disallow: List[str] = None,
        crawl_delay: Optional[int] = None
    ):
        """Add specific rules for Bingbot."""
        self.add_rule(
            user_agent="Bingbot",
            allow=allow or [],
            disallow=disallow or [],
            crawl_delay=crawl_delay
        )

    def add_ai_bot_rules(
        self,
        allow: bool = True,
        bots: List[str] = None
    ):
        """
        Add rules for AI crawler bots.

        Args:
            allow: Whether to allow AI bots
            bots: List of bot names (defaults to common AI bots)
        """
        if bots is None:
            bots = [
                "GPTBot",
                "ChatGPT-User",
                "Google-Extended",
                "CCBot",
                "anthropic-ai",
                "Claude-Web",
                "Bytespider",
                "PerplexityBot"
            ]

        for bot in bots:
            self.add_rule(
                user_agent=bot,
                allow=["/"] if allow else [],
                disallow=[] if allow else ["/"]
            )

    def disallow_all(self):
        """Disallow all crawling (useful for staging sites)."""
        self.rules = [RobotsRule(user_agent="*", disallow=["/"])]

    def allow_all(self):
        """Allow all crawling."""
        self.rules = [RobotsRule(user_agent="*", allow=["/"])]

    def generate(self) -> str:
        """
        Generate robots.txt content.

        Returns:
            Robots.txt content string
        """
        sections = []

        # Add rules
        for rule in self.rules:
            sections.append(rule.to_string())

        # Add sitemaps
        for sitemap in self.sitemaps:
            sections.append(f"Sitemap: {sitemap}")

        return '\n\n'.join(sections) + '\n'

    def save(self, file_path: str):
        """
        Save robots.txt to file.

        Args:
            file_path: Output file path
        """
        content = self.generate()

        with open(file_path, 'w') as f:
            f.write(content)

        logger.info(f"Saved robots.txt to {file_path}")

    @classmethod
    def for_production(cls, site_url: str, sitemap_path: str = "/sitemap.xml") -> 'RobotsGenerator':
        """
        Create robots.txt for production e-commerce site.

        Args:
            site_url: Site base URL
            sitemap_path: Path to sitemap

        Returns:
            Configured RobotsGenerator
        """
        generator = cls(site_url)
        generator.add_default_ecommerce_rules()
        generator.add_sitemap(sitemap_path)
        return generator

    @classmethod
    def for_staging(cls, site_url: str) -> 'RobotsGenerator':
        """
        Create robots.txt for staging site (disallow all).

        Args:
            site_url: Site base URL

        Returns:
            Configured RobotsGenerator
        """
        generator = cls(site_url)
        generator.disallow_all()
        return generator

    @classmethod
    def for_development(cls, site_url: str) -> 'RobotsGenerator':
        """
        Create robots.txt for development (disallow all with comment).

        Args:
            site_url: Site base URL

        Returns:
            Configured RobotsGenerator
        """
        generator = cls(site_url)
        generator.disallow_all()
        return generator


def generate_robots_txt(
    site_url: str,
    environment: str = "production",
    sitemap_path: str = "/sitemap.xml",
    custom_rules: Dict = None,
    allow_ai_bots: bool = True
) -> str:
    """
    Convenience function to generate robots.txt.

    Args:
        site_url: Site base URL
        environment: production, staging, or development
        sitemap_path: Path to sitemap
        custom_rules: Custom rules dict {user_agent: {allow: [], disallow: []}}
        allow_ai_bots: Whether to allow AI crawler bots

    Returns:
        Robots.txt content string
    """
    if environment == "staging":
        generator = RobotsGenerator.for_staging(site_url)
    elif environment == "development":
        generator = RobotsGenerator.for_development(site_url)
    else:
        generator = RobotsGenerator.for_production(site_url, sitemap_path)

        # Add AI bot rules
        generator.add_ai_bot_rules(allow=allow_ai_bots)

    # Add custom rules
    if custom_rules:
        for user_agent, rules in custom_rules.items():
            generator.add_rule(
                user_agent=user_agent,
                allow=rules.get('allow', []),
                disallow=rules.get('disallow', []),
                crawl_delay=rules.get('crawl_delay')
            )

    return generator.generate()

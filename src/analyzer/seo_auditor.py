"""
SEO Auditor Module
Website Redesign System

Analyzes current SEO status of crawled pages:
- Technical SEO (structure, meta tags, schema)
- On-page SEO (headings, content, keywords)
- Performance indicators
- Accessibility basics
"""

import logging
import re
from dataclasses import dataclass, field
from typing import Optional
from bs4 import BeautifulSoup
from urllib.parse import urlparse

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class SEOIssue:
    """A single SEO issue found."""
    severity: str  # 'critical', 'warning', 'info'
    category: str  # 'technical', 'content', 'performance'
    page_url: str
    issue: str
    recommendation: str


@dataclass
class SEOReport:
    """Complete SEO audit report."""
    score: int = 0  # 0-100
    issues: list = field(default_factory=list)
    summary: dict = field(default_factory=dict)
    page_reports: list = field(default_factory=list)


@dataclass
class PageSEOReport:
    """SEO report for a single page."""
    url: str
    score: int = 0
    title: str = ""
    title_length: int = 0
    meta_description: str = ""
    meta_description_length: int = 0
    h1_count: int = 0
    h1_text: str = ""
    heading_structure: dict = field(default_factory=dict)
    images_without_alt: int = 0
    total_images: int = 0
    internal_links: int = 0
    external_links: int = 0
    word_count: int = 0
    has_canonical: bool = False
    has_schema: bool = False
    schema_types: list = field(default_factory=list)
    issues: list = field(default_factory=list)


class SEOAuditor:
    """
    Audits SEO health of crawled pages.

    Checks:
    - Title tags (length, uniqueness)
    - Meta descriptions
    - Heading hierarchy
    - Image alt texts
    - Internal/external linking
    - Schema markup
    - Canonical URLs
    - Content quality indicators
    """

    def __init__(self):
        self.title_min_length = 30
        self.title_max_length = 60
        self.meta_desc_min_length = 120
        self.meta_desc_max_length = 160

    def audit(self, pages: list) -> SEOReport:
        """
        Perform SEO audit on crawled pages.

        Args:
            pages: List of PageData objects

        Returns:
            SEOReport with findings
        """
        report = SEOReport()
        all_issues = []
        page_reports = []

        # Track for duplicate detection
        seen_titles = {}
        seen_descriptions = {}

        for page in pages:
            page_report = self._audit_page(page)
            page_reports.append(page_report)
            all_issues.extend(page_report.issues)

            # Track duplicates
            if page_report.title:
                if page_report.title in seen_titles:
                    all_issues.append(SEOIssue(
                        severity='warning',
                        category='content',
                        page_url=page.url,
                        issue=f'Duplicate title tag: "{page_report.title[:50]}..."',
                        recommendation='Each page should have a unique title tag'
                    ))
                seen_titles[page_report.title] = page.url

            if page_report.meta_description:
                if page_report.meta_description in seen_descriptions:
                    all_issues.append(SEOIssue(
                        severity='warning',
                        category='content',
                        page_url=page.url,
                        issue='Duplicate meta description',
                        recommendation='Each page should have a unique meta description'
                    ))
                seen_descriptions[page_report.meta_description] = page.url

        # Calculate overall score
        report.issues = all_issues
        report.page_reports = page_reports
        report.score = self._calculate_score(all_issues, len(pages))
        report.summary = self._generate_summary(page_reports, all_issues)

        return report

    def _audit_page(self, page) -> PageSEOReport:
        """Audit a single page."""
        report = PageSEOReport(url=page.url)
        soup = BeautifulSoup(page.html, 'html.parser')

        # Title
        title_tag = soup.find('title')
        if title_tag:
            report.title = title_tag.get_text(strip=True)
            report.title_length = len(report.title)

            if report.title_length < self.title_min_length:
                report.issues.append(SEOIssue(
                    severity='warning',
                    category='content',
                    page_url=page.url,
                    issue=f'Title too short ({report.title_length} chars)',
                    recommendation=f'Title should be {self.title_min_length}-{self.title_max_length} characters'
                ))
            elif report.title_length > self.title_max_length:
                report.issues.append(SEOIssue(
                    severity='warning',
                    category='content',
                    page_url=page.url,
                    issue=f'Title too long ({report.title_length} chars)',
                    recommendation=f'Title may be truncated in search results. Keep under {self.title_max_length} chars'
                ))
        else:
            report.issues.append(SEOIssue(
                severity='critical',
                category='content',
                page_url=page.url,
                issue='Missing title tag',
                recommendation='Add a unique, descriptive title tag to the page'
            ))

        # Meta description
        meta_desc = soup.find('meta', attrs={'name': 'description'})
        if meta_desc:
            report.meta_description = meta_desc.get('content', '')
            report.meta_description_length = len(report.meta_description)

            if report.meta_description_length < self.meta_desc_min_length:
                report.issues.append(SEOIssue(
                    severity='info',
                    category='content',
                    page_url=page.url,
                    issue=f'Meta description short ({report.meta_description_length} chars)',
                    recommendation=f'Consider expanding to {self.meta_desc_min_length}-{self.meta_desc_max_length} chars'
                ))
            elif report.meta_description_length > self.meta_desc_max_length:
                report.issues.append(SEOIssue(
                    severity='info',
                    category='content',
                    page_url=page.url,
                    issue=f'Meta description long ({report.meta_description_length} chars)',
                    recommendation='May be truncated in search results'
                ))
        else:
            report.issues.append(SEOIssue(
                severity='warning',
                category='content',
                page_url=page.url,
                issue='Missing meta description',
                recommendation='Add a compelling meta description for better CTR'
            ))

        # H1 tags
        h1_tags = soup.find_all('h1')
        report.h1_count = len(h1_tags)
        if h1_tags:
            report.h1_text = h1_tags[0].get_text(strip=True)

        if report.h1_count == 0:
            report.issues.append(SEOIssue(
                severity='warning',
                category='content',
                page_url=page.url,
                issue='Missing H1 tag',
                recommendation='Add a single H1 tag with the main topic of the page'
            ))
        elif report.h1_count > 1:
            report.issues.append(SEOIssue(
                severity='info',
                category='content',
                page_url=page.url,
                issue=f'Multiple H1 tags ({report.h1_count})',
                recommendation='Best practice is to have a single H1 tag per page'
            ))

        # Heading structure
        for level in range(1, 7):
            tags = soup.find_all(f'h{level}')
            report.heading_structure[f'h{level}'] = len(tags)

        # Check heading hierarchy
        if report.heading_structure.get('h1', 0) == 0 and report.heading_structure.get('h2', 0) > 0:
            report.issues.append(SEOIssue(
                severity='info',
                category='technical',
                page_url=page.url,
                issue='H2 tags without H1',
                recommendation='Maintain proper heading hierarchy starting with H1'
            ))

        # Images
        images = soup.find_all('img')
        report.total_images = len(images)
        report.images_without_alt = sum(1 for img in images if not img.get('alt'))

        if report.images_without_alt > 0:
            report.issues.append(SEOIssue(
                severity='warning',
                category='content',
                page_url=page.url,
                issue=f'{report.images_without_alt} images missing alt text',
                recommendation='Add descriptive alt text to all images'
            ))

        # Links
        links = soup.find_all('a', href=True)
        page_domain = urlparse(page.url).netloc

        for link in links:
            href = link.get('href', '')
            if href.startswith(('http://', 'https://')):
                link_domain = urlparse(href).netloc
                if link_domain == page_domain:
                    report.internal_links += 1
                else:
                    report.external_links += 1
            elif href.startswith('/'):
                report.internal_links += 1

        # Canonical
        canonical = soup.find('link', rel='canonical')
        report.has_canonical = canonical is not None

        if not report.has_canonical:
            report.issues.append(SEOIssue(
                severity='info',
                category='technical',
                page_url=page.url,
                issue='Missing canonical tag',
                recommendation='Add canonical URL to prevent duplicate content issues'
            ))

        # Schema markup
        scripts = soup.find_all('script', type='application/ld+json')
        report.has_schema = len(scripts) > 0

        if scripts:
            import json
            for script in scripts:
                try:
                    data = json.loads(script.string)
                    if isinstance(data, dict):
                        schema_type = data.get('@type', '')
                        if schema_type:
                            report.schema_types.append(schema_type)
                except (json.JSONDecodeError, TypeError):
                    continue

        # Word count
        text = soup.get_text(separator=' ', strip=True)
        words = re.findall(r'\b\w+\b', text)
        report.word_count = len(words)

        if report.word_count < 300:
            report.issues.append(SEOIssue(
                severity='info',
                category='content',
                page_url=page.url,
                issue=f'Thin content ({report.word_count} words)',
                recommendation='Consider adding more valuable content (aim for 300+ words)'
            ))

        # Calculate page score
        report.score = self._calculate_page_score(report)

        return report

    def _calculate_page_score(self, page_report: PageSEOReport) -> int:
        """Calculate SEO score for a single page."""
        score = 100

        for issue in page_report.issues:
            if issue.severity == 'critical':
                score -= 15
            elif issue.severity == 'warning':
                score -= 8
            elif issue.severity == 'info':
                score -= 3

        return max(0, min(100, score))

    def _calculate_score(self, issues: list, page_count: int) -> int:
        """Calculate overall SEO score."""
        if page_count == 0:
            return 0

        # Start with 100 and deduct based on issues
        score = 100
        critical_count = sum(1 for i in issues if i.severity == 'critical')
        warning_count = sum(1 for i in issues if i.severity == 'warning')
        info_count = sum(1 for i in issues if i.severity == 'info')

        # Deductions scaled by page count
        score -= (critical_count * 10) / page_count
        score -= (warning_count * 5) / page_count
        score -= (info_count * 2) / page_count

        return max(0, min(100, int(score)))

    def _generate_summary(self, page_reports: list, issues: list) -> dict:
        """Generate summary statistics."""
        return {
            'total_pages': len(page_reports),
            'total_issues': len(issues),
            'critical_issues': sum(1 for i in issues if i.severity == 'critical'),
            'warnings': sum(1 for i in issues if i.severity == 'warning'),
            'info': sum(1 for i in issues if i.severity == 'info'),
            'pages_with_schema': sum(1 for p in page_reports if p.has_schema),
            'pages_with_canonical': sum(1 for p in page_reports if p.has_canonical),
            'average_word_count': sum(p.word_count for p in page_reports) // len(page_reports) if page_reports else 0,
            'total_images': sum(p.total_images for p in page_reports),
            'images_missing_alt': sum(p.images_without_alt for p in page_reports)
        }

    def generate_recommendations(self, report: SEOReport) -> list:
        """Generate prioritized SEO recommendations."""
        recommendations = []

        # Group issues by category
        categories = {}
        for issue in report.issues:
            if issue.category not in categories:
                categories[issue.category] = []
            categories[issue.category].append(issue)

        # Prioritize recommendations
        if categories.get('technical'):
            technical = categories['technical']
            critical = [i for i in technical if i.severity == 'critical']
            if critical:
                recommendations.append({
                    'priority': 'high',
                    'category': 'Technical SEO',
                    'action': 'Fix critical technical issues',
                    'details': [i.recommendation for i in critical[:3]]
                })

        if categories.get('content'):
            content = categories['content']
            missing_meta = [i for i in content if 'missing' in i.issue.lower()]
            if missing_meta:
                recommendations.append({
                    'priority': 'high',
                    'category': 'Content',
                    'action': 'Add missing meta tags',
                    'details': list(set(i.recommendation for i in missing_meta))[:3]
                })

        # Schema recommendations
        if report.summary.get('pages_with_schema', 0) == 0:
            recommendations.append({
                'priority': 'medium',
                'category': 'Structured Data',
                'action': 'Implement schema markup',
                'details': [
                    'Add Organization schema to homepage',
                    'Add Product schema to product pages',
                    'Add BreadcrumbList for navigation'
                ]
            })

        return recommendations

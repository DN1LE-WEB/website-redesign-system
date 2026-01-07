"""
Main CLI Entry Point
Website Redesign System

Provides unified command-line interface for all system functionality.
"""

import argparse
import sys
import json
import logging
from pathlib import Path
from typing import Optional

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def create_parser() -> argparse.ArgumentParser:
    """Alias for setup_parser for backwards compatibility."""
    return setup_parser()


def setup_parser() -> argparse.ArgumentParser:
    """Set up the argument parser with all commands."""
    parser = argparse.ArgumentParser(
        prog='redesign',
        description='Website Redesign System - Transform websites into modern e-commerce designs',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  redesign crawl https://example.com --output ./data
  redesign generate ./data/crawled --variations 3
  redesign export ./designs/variation-1 --format shopify
  redesign run https://example.com --full-pipeline
        '''
    )

    parser.add_argument(
        '--version',
        action='version',
        version='Website Redesign System 0.1.0'
    )

    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Enable verbose output'
    )

    parser.add_argument(
        '--config', '-c',
        type=str,
        help='Path to configuration file'
    )

    # Create subparsers for commands
    subparsers = parser.add_subparsers(dest='command', help='Available commands')

    # Crawl command
    crawl_parser = subparsers.add_parser(
        'crawl',
        help='Crawl a website and extract content'
    )
    crawl_parser.add_argument(
        'url',
        help='URL of the website to crawl'
    )
    crawl_parser.add_argument(
        '--output', '-o',
        type=str,
        default='./output/crawled-data',
        help='Output directory for crawled data'
    )
    crawl_parser.add_argument(
        '--max-pages',
        type=int,
        default=50,
        help='Maximum number of pages to crawl'
    )
    crawl_parser.add_argument(
        '--rate-limit',
        type=float,
        default=2.0,
        help='Requests per second rate limit'
    )
    crawl_parser.add_argument(
        '--js-render',
        action='store_true',
        default=True,
        help='Enable JavaScript rendering'
    )
    crawl_parser.add_argument(
        '--no-js-render',
        action='store_false',
        dest='js_render',
        help='Disable JavaScript rendering'
    )
    crawl_parser.add_argument(
        '--extract-products',
        action='store_true',
        default=True,
        help='Extract product data'
    )
    crawl_parser.add_argument(
        '--download-assets',
        action='store_true',
        default=True,
        help='Download media assets'
    )

    # Analyze command
    analyze_parser = subparsers.add_parser(
        'analyze',
        help='Analyze crawled data'
    )
    analyze_parser.add_argument(
        'input',
        help='Path to crawled data directory'
    )
    analyze_parser.add_argument(
        '--output', '-o',
        type=str,
        help='Output path for analysis results'
    )
    analyze_parser.add_argument(
        '--seo-audit',
        action='store_true',
        default=True,
        help='Run SEO audit'
    )
    analyze_parser.add_argument(
        '--detect-industry',
        action='store_true',
        default=True,
        help='Detect industry/vertical'
    )
    analyze_parser.add_argument(
        '--extract-brand',
        action='store_true',
        default=True,
        help='Extract brand elements'
    )

    # Generate command
    generate_parser = subparsers.add_parser(
        'generate',
        help='Generate design variations'
    )
    generate_parser.add_argument(
        'input',
        help='Path to crawled/analyzed data'
    )
    generate_parser.add_argument(
        '--output', '-o',
        type=str,
        default='./output/designs',
        help='Output directory for designs'
    )
    generate_parser.add_argument(
        '--variations', '-n',
        type=int,
        default=3,
        help='Number of design variations to generate'
    )
    generate_parser.add_argument(
        '--style',
        type=str,
        choices=['contemporary', 'classic', 'bold', 'elegant', 'minimal'],
        help='Design style preference'
    )
    generate_parser.add_argument(
        '--mobile-first',
        action='store_true',
        default=True,
        help='Prioritize mobile-first design'
    )
    generate_parser.add_argument(
        '--dark-mode',
        action='store_true',
        help='Include dark mode variant'
    )
    generate_parser.add_argument(
        '--industry',
        type=str,
        help='Override detected industry'
    )

    # Export command
    export_parser = subparsers.add_parser(
        'export',
        help='Export design to theme format'
    )
    export_parser.add_argument(
        'input',
        help='Path to design variation'
    )
    export_parser.add_argument(
        '--output', '-o',
        type=str,
        default='./output/exports',
        help='Output directory for export'
    )
    export_parser.add_argument(
        '--format', '-f',
        type=str,
        choices=['shopify', 'static', 'tokens', 'all'],
        default='shopify',
        help='Export format'
    )
    export_parser.add_argument(
        '--theme-name',
        type=str,
        help='Name for the exported theme'
    )
    export_parser.add_argument(
        '--minify',
        action='store_true',
        default=True,
        help='Minify CSS and JS'
    )
    export_parser.add_argument(
        '--no-minify',
        action='store_false',
        dest='minify',
        help='Skip minification'
    )
    export_parser.add_argument(
        '--optimize-images',
        action='store_true',
        default=True,
        help='Optimize images'
    )

    # Run command (full pipeline)
    run_parser = subparsers.add_parser(
        'run',
        help='Run full redesign pipeline'
    )
    run_parser.add_argument(
        'url',
        help='URL of the website to redesign'
    )
    run_parser.add_argument(
        '--output', '-o',
        type=str,
        default='./output',
        help='Base output directory'
    )
    run_parser.add_argument(
        '--variations', '-n',
        type=int,
        default=3,
        help='Number of design variations'
    )
    run_parser.add_argument(
        '--style',
        type=str,
        choices=['contemporary', 'classic', 'bold', 'elegant', 'minimal'],
        help='Design style preference'
    )
    run_parser.add_argument(
        '--export-format',
        type=str,
        choices=['shopify', 'static', 'tokens', 'all'],
        default='shopify',
        help='Export format for designs'
    )
    run_parser.add_argument(
        '--skip-export',
        action='store_true',
        help='Skip export step'
    )

    # Quality check command
    quality_parser = subparsers.add_parser(
        'quality',
        help='Run quality validation checks'
    )
    quality_parser.add_argument(
        'input',
        help='Path to design or export to validate'
    )
    quality_parser.add_argument(
        '--output', '-o',
        type=str,
        help='Output path for quality report'
    )
    quality_parser.add_argument(
        '--checks',
        type=str,
        nargs='+',
        choices=['visual', 'functionality', 'seo', 'accessibility', 'performance', 'all'],
        default=['all'],
        help='Quality checks to run'
    )
    quality_parser.add_argument(
        '--strict',
        action='store_true',
        help='Fail on any warning'
    )

    # Serve command (local preview server)
    serve_parser = subparsers.add_parser(
        'serve',
        help='Start local preview server'
    )
    serve_parser.add_argument(
        '--port', '-p',
        type=int,
        default=8000,
        help='Port to serve on'
    )
    serve_parser.add_argument(
        '--host',
        type=str,
        default='localhost',
        help='Host to bind to'
    )
    serve_parser.add_argument(
        '--open',
        action='store_true',
        help='Open browser automatically'
    )

    return parser


def load_config(config_path: Optional[str]) -> dict:
    """Load configuration from file."""
    if not config_path:
        return {}

    path = Path(config_path)
    if not path.exists():
        logger.warning(f"Config file not found: {config_path}")
        return {}

    with open(path) as f:
        if path.suffix in ['.yaml', '.yml']:
            try:
                import yaml
                return yaml.safe_load(f)
            except ImportError:
                logger.warning("PyYAML not installed, skipping YAML config")
                return {}
        else:
            return json.load(f)


def cmd_crawl(args, config):
    """Execute crawl command."""
    from .crawler_cli import crawl_site

    logger.info(f"Starting crawl of {args.url}")

    result = crawl_site(
        url=args.url,
        output_dir=args.output,
        max_pages=args.max_pages,
        rate_limit=args.rate_limit,
        js_render=args.js_render,
        extract_products=args.extract_products,
        download_assets=args.download_assets
    )

    if result['success']:
        logger.info(f"Crawl completed. Data saved to {result['output_path']}")
        print(f"\nCrawl Summary:")
        print(f"  Pages crawled: {result['pages_crawled']}")
        print(f"  Products found: {result['products_found']}")
        print(f"  Assets downloaded: {result['assets_downloaded']}")
        print(f"  Output: {result['output_path']}")
    else:
        logger.error(f"Crawl failed: {result['error']}")
        sys.exit(1)


def cmd_analyze(args, config):
    """Execute analyze command."""
    logger.info(f"Analyzing data from {args.input}")

    # Import and run analysis
    try:
        from src.analyzer import IndustryDetector, SEOAuditor
        from src.crawler import BrandAnalyzer

        results = {
            'industry': None,
            'seo_audit': None,
            'brand_elements': None
        }

        if args.detect_industry:
            detector = IndustryDetector()
            results['industry'] = detector.detect(args.input)
            print(f"\nDetected Industry: {results['industry']}")

        if args.seo_audit:
            auditor = SEOAuditor()
            results['seo_audit'] = auditor.audit(args.input)
            print(f"SEO Score: {results['seo_audit'].get('score', 'N/A')}")

        if args.extract_brand:
            analyzer = BrandAnalyzer()
            results['brand_elements'] = analyzer.analyze(args.input)
            print(f"Brand Elements Extracted: {len(results['brand_elements'])} items")

        # Save results
        output_path = args.output or f"{args.input}/analysis.json"
        with open(output_path, 'w') as f:
            json.dump(results, f, indent=2, default=str)

        logger.info(f"Analysis saved to {output_path}")

    except Exception as e:
        logger.error(f"Analysis failed: {e}")
        sys.exit(1)


def cmd_generate(args, config):
    """Execute generate command."""
    from .generator_cli import generate_designs

    logger.info(f"Generating {args.variations} design variations")

    result = generate_designs(
        input_path=args.input,
        output_dir=args.output,
        variations=args.variations,
        style=args.style,
        mobile_first=args.mobile_first,
        dark_mode=args.dark_mode,
        industry=args.industry
    )

    if result['success']:
        logger.info(f"Generation completed. Designs saved to {result['output_path']}")
        print(f"\nGeneration Summary:")
        print(f"  Variations created: {len(result['variations'])}")
        for var in result['variations']:
            print(f"    - {var['name']} ({var['style']})")
        print(f"  Output: {result['output_path']}")
    else:
        logger.error(f"Generation failed: {result['error']}")
        sys.exit(1)


def cmd_export(args, config):
    """Execute export command."""
    from .export_cli import export_theme

    logger.info(f"Exporting design as {args.format}")

    result = export_theme(
        input_path=args.input,
        output_dir=args.output,
        format=args.format,
        theme_name=args.theme_name,
        minify=args.minify,
        optimize_images=args.optimize_images
    )

    if result['success']:
        logger.info(f"Export completed. Files saved to {result['output_path']}")
        print(f"\nExport Summary:")
        print(f"  Format: {args.format}")
        print(f"  Files: {result['file_count']}")
        print(f"  Size: {result['total_size']}")
        print(f"  Output: {result['output_path']}")
    else:
        logger.error(f"Export failed: {result['error']}")
        sys.exit(1)


def cmd_run(args, config):
    """Execute full pipeline."""
    logger.info(f"Starting full redesign pipeline for {args.url}")

    output_base = Path(args.output)
    output_base.mkdir(parents=True, exist_ok=True)

    # Step 1: Crawl
    print("\n[1/4] Crawling website...")
    from .crawler_cli import crawl_site

    crawl_result = crawl_site(
        url=args.url,
        output_dir=str(output_base / 'crawled-data'),
        max_pages=50,
        rate_limit=2.0,
        js_render=True,
        extract_products=True,
        download_assets=True
    )

    if not crawl_result['success']:
        logger.error(f"Crawl failed: {crawl_result['error']}")
        sys.exit(1)

    print(f"  Crawled {crawl_result['pages_crawled']} pages")

    # Step 2: Analyze
    print("\n[2/4] Analyzing content...")
    # Analysis is typically done as part of crawling

    # Step 3: Generate
    print("\n[3/4] Generating designs...")
    from .generator_cli import generate_designs

    generate_result = generate_designs(
        input_path=crawl_result['output_path'],
        output_dir=str(output_base / 'designs'),
        variations=args.variations,
        style=args.style,
        mobile_first=True,
        dark_mode=False
    )

    if not generate_result['success']:
        logger.error(f"Generation failed: {generate_result['error']}")
        sys.exit(1)

    print(f"  Generated {len(generate_result['variations'])} variations")

    # Step 4: Export (optional)
    if not args.skip_export:
        print("\n[4/4] Exporting designs...")
        from .export_cli import export_theme

        for var in generate_result['variations']:
            export_result = export_theme(
                input_path=var['path'],
                output_dir=str(output_base / 'exports' / var['id']),
                format=args.export_format,
                theme_name=var['name']
            )

            if export_result['success']:
                print(f"  Exported: {var['name']}")

    print("\n" + "=" * 50)
    print("Redesign pipeline completed!")
    print(f"Output directory: {output_base}")
    print("=" * 50)


def cmd_quality(args, config):
    """Execute quality check command."""
    logger.info(f"Running quality checks on {args.input}")

    from .quality_cli import run_quality_checks

    result = run_quality_checks(
        input_path=args.input,
        checks=args.checks,
        strict=args.strict
    )

    # Print report
    print("\n" + "=" * 50)
    print("QUALITY REPORT")
    print("=" * 50)

    total_passed = 0
    total_failed = 0

    for category, checks in result['results'].items():
        passed = sum(1 for c in checks if c['passed'])
        failed = len(checks) - passed
        total_passed += passed
        total_failed += failed

        status = "PASS" if failed == 0 else "FAIL"
        print(f"\n{category.upper()}: {status} ({passed}/{len(checks)})")

        for check in checks:
            icon = "[+]" if check['passed'] else "[-]"
            print(f"  {icon} {check['name']}")
            if not check['passed'] and check.get('message'):
                print(f"      {check['message']}")

    print("\n" + "-" * 50)
    print(f"Total: {total_passed} passed, {total_failed} failed")

    if args.output:
        with open(args.output, 'w') as f:
            json.dump(result, f, indent=2)
        print(f"\nReport saved to {args.output}")

    if total_failed > 0 and args.strict:
        sys.exit(1)


def cmd_serve(args, config):
    """Start local preview server."""
    import http.server
    import socketserver
    import webbrowser

    port = args.port
    host = args.host

    # Change to web-interface directory
    web_dir = Path(__file__).parent.parent / 'web-interface'

    class Handler(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=str(web_dir), **kwargs)

    print(f"\nStarting preview server at http://{host}:{port}")
    print("Press Ctrl+C to stop")

    if args.open:
        webbrowser.open(f"http://{host}:{port}")

    with socketserver.TCPServer((host, port), Handler) as httpd:
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nServer stopped")


def cli():
    """Main CLI entry point."""
    parser = setup_parser()
    args = parser.parse_args()

    # Set logging level
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)

    # Load config
    config = load_config(args.config)

    # Execute command
    if args.command == 'crawl':
        cmd_crawl(args, config)
    elif args.command == 'analyze':
        cmd_analyze(args, config)
    elif args.command == 'generate':
        cmd_generate(args, config)
    elif args.command == 'export':
        cmd_export(args, config)
    elif args.command == 'run':
        cmd_run(args, config)
    elif args.command == 'quality':
        cmd_quality(args, config)
    elif args.command == 'serve':
        cmd_serve(args, config)
    else:
        parser.print_help()


def main():
    """Entry point for package installation."""
    cli()


if __name__ == '__main__':
    main()

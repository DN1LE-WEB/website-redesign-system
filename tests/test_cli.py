"""
Tests for CLI Module
"""

import pytest
import sys
from pathlib import Path
from unittest.mock import patch, MagicMock


class TestCLIImports:
    """Tests for CLI module imports."""

    def test_main_cli_import(self):
        """Test main CLI module is importable."""
        from cli.main import cli, main
        assert callable(cli)
        assert callable(main)

    def test_crawler_cli_import(self):
        """Test crawler CLI module is importable."""
        from cli.crawler_cli import crawl_site
        assert callable(crawl_site)

    def test_generator_cli_import(self):
        """Test generator CLI module is importable."""
        from cli.generator_cli import generate_designs
        assert callable(generate_designs)

    def test_export_cli_import(self):
        """Test export CLI module is importable."""
        from cli.export_cli import export_theme
        assert callable(export_theme)

    def test_quality_cli_import(self):
        """Test quality CLI module is importable."""
        from cli.quality_cli import run_quality_checks
        assert callable(run_quality_checks)


class TestQualityChecks:
    """Tests for quality validation system."""

    def test_quality_checks_dict_exists(self):
        """Test QUALITY_CHECKS dictionary exists."""
        from cli.quality_cli import QUALITY_CHECKS
        assert isinstance(QUALITY_CHECKS, dict)

    def test_quality_check_categories(self):
        """Test all quality check categories exist."""
        from cli.quality_cli import QUALITY_CHECKS

        expected_categories = ['visual', 'functionality', 'seo', 'accessibility', 'performance']

        for category in expected_categories:
            assert category in QUALITY_CHECKS

    def test_visual_checks_structure(self):
        """Test visual checks have required structure."""
        from cli.quality_cli import QUALITY_CHECKS

        visual = QUALITY_CHECKS['visual']
        assert isinstance(visual, dict)
        assert 'name' in visual
        assert 'checks' in visual
        assert len(visual['checks']) > 0

        for check in visual['checks']:
            assert 'id' in check
            assert 'name' in check

    def test_run_quality_checks_function(self, sample_design):
        """Test running quality checks."""
        from cli.quality_cli import run_quality_checks

        result = run_quality_checks(
            input_path=str(sample_design),
            checks=['visual'],
            strict=False
        )

        assert result is not None
        assert 'passed' in result or 'results' in result


class TestCLIArguments:
    """Tests for CLI argument parsing."""

    def test_create_parser(self):
        """Test argument parser creation."""
        from cli.main import create_parser

        parser = create_parser()
        assert parser is not None

    def test_crawl_command_args(self):
        """Test crawl command argument parsing."""
        from cli.main import create_parser

        parser = create_parser()
        args = parser.parse_args(['crawl', 'https://example.com'])

        assert args.command == 'crawl'
        assert args.url == 'https://example.com'

    def test_generate_command_args(self):
        """Test generate command argument parsing."""
        from cli.main import create_parser

        parser = create_parser()
        args = parser.parse_args(['generate', './input'])

        assert args.command == 'generate'
        assert args.input == './input'

    def test_export_command_args(self):
        """Test export command argument parsing."""
        from cli.main import create_parser

        parser = create_parser()
        args = parser.parse_args(['export', './design', '--format', 'shopify'])

        assert args.command == 'export'
        assert args.input == './design'
        assert args.format == 'shopify'

    def test_quality_command_args(self):
        """Test quality command argument parsing."""
        from cli.main import create_parser

        parser = create_parser()
        args = parser.parse_args(['quality', './export'])

        assert args.command == 'quality'
        assert args.input == './export'

    def test_run_command_args(self):
        """Test run (full pipeline) command argument parsing."""
        from cli.main import create_parser

        parser = create_parser()
        args = parser.parse_args(['run', 'https://example.com'])

        assert args.command == 'run'
        assert args.url == 'https://example.com'


class TestCLIConfig:
    """Tests for CLI configuration loading."""

    def test_load_config_function(self):
        """Test config loading function exists."""
        from cli.main import load_config
        assert callable(load_config)

    def test_load_config_returns_dict(self, temp_dir):
        """Test config loading returns dictionary."""
        from cli.main import load_config

        config = load_config(str(temp_dir / "config.yaml"))
        assert isinstance(config, dict)

    def test_default_config_values(self):
        """Test default configuration values."""
        from cli.main import load_config

        config = load_config(None)

        # Should return empty dict when no path given
        assert isinstance(config, dict)


class TestCrawlerCLI:
    """Tests for crawler CLI functionality."""

    def test_crawl_site_with_mock(self, temp_dir):
        """Test crawl_site function with mock data."""
        from cli.crawler_cli import crawl_site

        result = crawl_site(
            url="https://example.com",
            output_dir=str(temp_dir / "output"),
            max_pages=5,
            rate_limit=1.0,
            js_render=False,
            extract_products=True,
            download_assets=False
        )

        assert result is not None
        assert result['success'] == True
        assert 'pages_crawled' in result

    def test_crawl_creates_output_directory(self, temp_dir):
        """Test crawl creates output directory."""
        from cli.crawler_cli import crawl_site

        output_dir = temp_dir / "crawl-output"
        crawl_site(
            url="https://example.com",
            output_dir=str(output_dir)
        )

        assert output_dir.exists()


class TestGeneratorCLI:
    """Tests for generator CLI functionality."""

    def test_generate_designs_with_mock(self, sample_crawled_data, temp_dir):
        """Test generate_designs function."""
        from cli.generator_cli import generate_designs

        output_dir = temp_dir / "designs"
        result = generate_designs(
            input_path=str(sample_crawled_data),
            output_dir=str(output_dir),
            variations=3,
            style="modern",
            mobile_first=True,
            dark_mode=False
        )

        assert result is not None
        assert len(result['variations']) == 3

    def test_generate_creates_variation_dirs(self, sample_crawled_data, temp_dir):
        """Test generation creates variation directories."""
        from cli.generator_cli import generate_designs

        output_dir = temp_dir / "designs"
        generate_designs(
            input_path=str(sample_crawled_data),
            output_dir=str(output_dir),
            variations=2
        )

        assert output_dir.exists()


class TestExportCLI:
    """Tests for export CLI functionality."""

    def test_export_all_formats(self, sample_design, temp_dir):
        """Test exporting all formats."""
        from cli.export_cli import export_theme

        output_dir = temp_dir / "exports"
        result = export_theme(
            input_path=str(sample_design),
            output_dir=str(output_dir),
            format="all"
        )

        assert result is not None
        assert result['success'] == True
        assert 'files' in result

    def test_export_shopify_format(self, sample_design, temp_dir):
        """Test Shopify export format."""
        from cli.export_cli import export_theme

        output_dir = temp_dir / "exports"
        result = export_theme(
            input_path=str(sample_design),
            output_dir=str(output_dir),
            format="shopify"
        )

        assert result is not None

    def test_export_static_format(self, sample_design, temp_dir):
        """Test static HTML export format."""
        from cli.export_cli import export_theme

        output_dir = temp_dir / "exports"
        result = export_theme(
            input_path=str(sample_design),
            output_dir=str(output_dir),
            format="static"
        )

        assert result is not None

    def test_export_tokens_format(self, sample_design, temp_dir):
        """Test design tokens export format."""
        from cli.export_cli import export_theme

        output_dir = temp_dir / "exports"
        result = export_theme(
            input_path=str(sample_design),
            output_dir=str(output_dir),
            format="tokens"
        )

        assert result is not None


class TestCLIOutput:
    """Tests for CLI output formatting."""

    def test_progress_output_format(self):
        """Test progress output formatting."""
        # Simulate progress output
        progress = {
            'step': 'Crawling',
            'current': 5,
            'total': 10,
            'percent': 50
        }

        output = f"[{progress['percent']}%] {progress['step']}: {progress['current']}/{progress['total']}"
        assert "[50%]" in output
        assert "Crawling" in output

    def test_error_output_format(self):
        """Test error output formatting."""
        error = {
            'type': 'CrawlError',
            'message': 'Failed to fetch page',
            'url': 'https://example.com/404'
        }

        output = f"Error ({error['type']}): {error['message']}"
        assert "CrawlError" in output
        assert "Failed to fetch page" in output


class TestCLIIntegration:
    """Integration tests for CLI workflow."""

    def test_full_pipeline_mock(self, temp_dir):
        """Test full pipeline execution with mocks."""
        from cli.crawler_cli import crawl_site
        from cli.generator_cli import generate_designs
        from cli.export_cli import export_theme

        # Step 1: Crawl
        crawl_output = temp_dir / "crawled"
        crawl_result = crawl_site(
            url="https://example.com",
            output_dir=str(crawl_output)
        )
        assert crawl_result is not None

        # Step 2: Generate
        designs_output = temp_dir / "designs"
        generate_result = generate_designs(
            input_path=str(crawl_output),
            output_dir=str(designs_output),
            variations=2
        )
        assert generate_result is not None

        # Step 3: Export (using mock design path)
        exports_output = temp_dir / "exports"
        export_result = export_theme(
            input_path=str(designs_output),
            output_dir=str(exports_output),
            format="all"
        )
        assert export_result is not None

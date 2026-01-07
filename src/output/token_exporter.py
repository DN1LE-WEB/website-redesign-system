"""
Design Token Exporter Module
Website Redesign System

Exports design tokens in multiple formats:
- JSON (W3C Design Tokens format)
- SCSS variables
- CSS custom properties
- JavaScript/TypeScript constants
"""

import json
import logging
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Any
from enum import Enum

from ..generator.theme_generator import Theme
from ..generator.color_palette import ColorPalette
from ..generator.font_pairing import FontPairing

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TokenFormat(Enum):
    """Supported token export formats."""
    JSON = "json"
    SCSS = "scss"
    CSS = "css"
    JS = "js"
    TS = "ts"


@dataclass
class DesignTokens:
    """Collection of design tokens."""
    colors: Dict[str, str] = field(default_factory=dict)
    typography: Dict[str, Any] = field(default_factory=dict)
    spacing: Dict[str, str] = field(default_factory=dict)
    borders: Dict[str, Any] = field(default_factory=dict)
    shadows: Dict[str, str] = field(default_factory=dict)
    breakpoints: Dict[str, str] = field(default_factory=dict)
    animations: Dict[str, Any] = field(default_factory=dict)


class DesignTokenExporter:
    """
    Exports design tokens from themes.

    Supports multiple output formats for different
    development workflows and tooling.
    """

    # Default spacing scale
    DEFAULT_SPACING = {
        "0": "0",
        "1": "0.25rem",
        "2": "0.5rem",
        "3": "0.75rem",
        "4": "1rem",
        "5": "1.25rem",
        "6": "1.5rem",
        "8": "2rem",
        "10": "2.5rem",
        "12": "3rem",
        "16": "4rem",
        "20": "5rem",
        "24": "6rem",
        "32": "8rem"
    }

    # Default breakpoints
    DEFAULT_BREAKPOINTS = {
        "sm": "640px",
        "md": "768px",
        "lg": "1024px",
        "xl": "1280px",
        "2xl": "1536px"
    }

    # Default border radii
    DEFAULT_BORDERS = {
        "radius": {
            "none": "0",
            "sm": "0.125rem",
            "default": "0.25rem",
            "md": "0.375rem",
            "lg": "0.5rem",
            "xl": "0.75rem",
            "2xl": "1rem",
            "3xl": "1.5rem",
            "full": "9999px"
        },
        "width": {
            "0": "0",
            "1": "1px",
            "2": "2px",
            "4": "4px",
            "8": "8px"
        }
    }

    # Default shadows
    DEFAULT_SHADOWS = {
        "sm": "0 1px 2px 0 rgba(0, 0, 0, 0.05)",
        "default": "0 1px 3px 0 rgba(0, 0, 0, 0.1), 0 1px 2px -1px rgba(0, 0, 0, 0.1)",
        "md": "0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -2px rgba(0, 0, 0, 0.1)",
        "lg": "0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -4px rgba(0, 0, 0, 0.1)",
        "xl": "0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 8px 10px -6px rgba(0, 0, 0, 0.1)",
        "2xl": "0 25px 50px -12px rgba(0, 0, 0, 0.25)",
        "none": "none"
    }

    def __init__(self):
        self.tokens = DesignTokens()

    def extract_tokens(self, theme: Theme) -> DesignTokens:
        """
        Extract design tokens from a theme.

        Args:
            theme: Theme to extract tokens from

        Returns:
            DesignTokens collection
        """
        tokens = DesignTokens()

        # Extract colors
        if theme.colors:
            tokens.colors = self._extract_colors(theme.colors)

        # Extract typography
        if theme.fonts:
            tokens.typography = self._extract_typography(theme.fonts)

        # Add defaults
        tokens.spacing = self.DEFAULT_SPACING.copy()
        tokens.borders = self.DEFAULT_BORDERS.copy()
        tokens.shadows = self.DEFAULT_SHADOWS.copy()
        tokens.breakpoints = self.DEFAULT_BREAKPOINTS.copy()
        tokens.animations = self._get_default_animations()

        self.tokens = tokens
        return tokens

    def _extract_colors(self, colors: ColorPalette) -> Dict[str, str]:
        """Extract color tokens from palette."""
        color_tokens = {}

        # Primary colors
        if colors.primary:
            color_tokens["primary"] = colors.primary
            color_tokens["primary-light"] = self._lighten_color(colors.primary, 0.1)
            color_tokens["primary-dark"] = self._darken_color(colors.primary, 0.1)

        if colors.secondary:
            color_tokens["secondary"] = colors.secondary
            color_tokens["secondary-light"] = self._lighten_color(colors.secondary, 0.1)
            color_tokens["secondary-dark"] = self._darken_color(colors.secondary, 0.1)

        if colors.accent:
            color_tokens["accent"] = colors.accent
            color_tokens["accent-light"] = self._lighten_color(colors.accent, 0.1)
            color_tokens["accent-dark"] = self._darken_color(colors.accent, 0.1)

        # Background and surface colors
        if colors.background:
            color_tokens["background"] = colors.background

        if colors.surface:
            color_tokens["surface"] = colors.surface

        # Text colors
        if colors.text:
            color_tokens["text"] = colors.text
            color_tokens["text-muted"] = self._adjust_opacity(colors.text, 0.6)
            color_tokens["text-subtle"] = self._adjust_opacity(colors.text, 0.4)

        # Semantic colors
        color_tokens["success"] = colors.success if hasattr(colors, 'success') and colors.success else "#10b981"
        color_tokens["warning"] = colors.warning if hasattr(colors, 'warning') and colors.warning else "#f59e0b"
        color_tokens["error"] = colors.error if hasattr(colors, 'error') and colors.error else "#ef4444"
        color_tokens["info"] = "#3b82f6"

        return color_tokens

    def _extract_typography(self, fonts: FontPairing) -> Dict[str, Any]:
        """Extract typography tokens from font pairing."""
        return {
            "font-family": {
                "heading": fonts.heading,
                "body": fonts.body,
                "mono": "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, monospace"
            },
            "font-size": {
                "xs": "0.75rem",
                "sm": "0.875rem",
                "base": "1rem",
                "lg": "1.125rem",
                "xl": "1.25rem",
                "2xl": "1.5rem",
                "3xl": "1.875rem",
                "4xl": "2.25rem",
                "5xl": "3rem",
                "6xl": "3.75rem"
            },
            "font-weight": {
                "light": "300",
                "normal": "400",
                "medium": "500",
                "semibold": "600",
                "bold": "700",
                "extrabold": "800"
            },
            "line-height": {
                "none": "1",
                "tight": "1.25",
                "snug": "1.375",
                "normal": "1.5",
                "relaxed": "1.625",
                "loose": "2"
            },
            "letter-spacing": {
                "tighter": "-0.05em",
                "tight": "-0.025em",
                "normal": "0",
                "wide": "0.025em",
                "wider": "0.05em",
                "widest": "0.1em"
            }
        }

    def _get_default_animations(self) -> Dict[str, Any]:
        """Get default animation tokens."""
        return {
            "duration": {
                "fast": "150ms",
                "normal": "200ms",
                "slow": "300ms",
                "slower": "500ms"
            },
            "easing": {
                "linear": "linear",
                "ease": "ease",
                "ease-in": "ease-in",
                "ease-out": "ease-out",
                "ease-in-out": "ease-in-out"
            }
        }

    def _lighten_color(self, color: str, amount: float) -> str:
        """Lighten a hex color."""
        try:
            color = color.lstrip('#')
            r = int(color[0:2], 16)
            g = int(color[2:4], 16)
            b = int(color[4:6], 16)

            r = min(255, int(r + (255 - r) * amount))
            g = min(255, int(g + (255 - g) * amount))
            b = min(255, int(b + (255 - b) * amount))

            return f"#{r:02x}{g:02x}{b:02x}"
        except Exception:
            return color

    def _darken_color(self, color: str, amount: float) -> str:
        """Darken a hex color."""
        try:
            color = color.lstrip('#')
            r = int(color[0:2], 16)
            g = int(color[2:4], 16)
            b = int(color[4:6], 16)

            r = max(0, int(r * (1 - amount)))
            g = max(0, int(g * (1 - amount)))
            b = max(0, int(b * (1 - amount)))

            return f"#{r:02x}{g:02x}{b:02x}"
        except Exception:
            return color

    def _adjust_opacity(self, color: str, opacity: float) -> str:
        """Convert hex color to rgba with opacity."""
        try:
            color = color.lstrip('#')
            r = int(color[0:2], 16)
            g = int(color[2:4], 16)
            b = int(color[4:6], 16)
            return f"rgba({r}, {g}, {b}, {opacity})"
        except Exception:
            return color

    def export(
        self,
        tokens: DesignTokens,
        output_dir: str,
        formats: List[TokenFormat] = None,
        prefix: str = ""
    ) -> List[str]:
        """
        Export tokens to specified formats.

        Args:
            tokens: Design tokens to export
            output_dir: Output directory
            formats: List of formats to export (default: all)
            prefix: Optional prefix for token names

        Returns:
            List of generated file paths
        """
        if formats is None:
            formats = [TokenFormat.JSON, TokenFormat.SCSS, TokenFormat.CSS]

        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        generated_files = []

        for fmt in formats:
            if fmt == TokenFormat.JSON:
                file_path = self._export_json(tokens, output_path, prefix)
            elif fmt == TokenFormat.SCSS:
                file_path = self._export_scss(tokens, output_path, prefix)
            elif fmt == TokenFormat.CSS:
                file_path = self._export_css(tokens, output_path, prefix)
            elif fmt == TokenFormat.JS:
                file_path = self._export_js(tokens, output_path, prefix)
            elif fmt == TokenFormat.TS:
                file_path = self._export_ts(tokens, output_path, prefix)
            else:
                continue

            generated_files.append(file_path)
            logger.info(f"Exported tokens to {file_path}")

        return generated_files

    def _export_json(self, tokens: DesignTokens, output_path: Path, prefix: str) -> str:
        """Export tokens to W3C Design Tokens JSON format."""
        token_data = {
            "$schema": "https://design-tokens.github.io/community-group/format/",
            "color": {},
            "typography": {},
            "spacing": {},
            "border": {},
            "shadow": {},
            "breakpoint": {},
            "animation": {}
        }

        # Colors
        for name, value in tokens.colors.items():
            token_name = f"{prefix}{name}" if prefix else name
            token_data["color"][token_name] = {
                "$value": value,
                "$type": "color"
            }

        # Typography
        for category, values in tokens.typography.items():
            if isinstance(values, dict):
                for name, value in values.items():
                    token_name = f"{prefix}{category}-{name}" if prefix else f"{category}-{name}"
                    token_data["typography"][token_name] = {
                        "$value": value,
                        "$type": "dimension" if "size" in category else "fontFamily"
                    }

        # Spacing
        for name, value in tokens.spacing.items():
            token_name = f"{prefix}spacing-{name}" if prefix else f"spacing-{name}"
            token_data["spacing"][token_name] = {
                "$value": value,
                "$type": "dimension"
            }

        # Borders
        for category, values in tokens.borders.items():
            if isinstance(values, dict):
                for name, value in values.items():
                    token_name = f"{prefix}border-{category}-{name}" if prefix else f"border-{category}-{name}"
                    token_data["border"][token_name] = {
                        "$value": value,
                        "$type": "dimension"
                    }

        # Shadows
        for name, value in tokens.shadows.items():
            token_name = f"{prefix}shadow-{name}" if prefix else f"shadow-{name}"
            token_data["shadow"][token_name] = {
                "$value": value,
                "$type": "shadow"
            }

        # Breakpoints
        for name, value in tokens.breakpoints.items():
            token_name = f"{prefix}breakpoint-{name}" if prefix else f"breakpoint-{name}"
            token_data["breakpoint"][token_name] = {
                "$value": value,
                "$type": "dimension"
            }

        # Animations
        for category, values in tokens.animations.items():
            if isinstance(values, dict):
                for name, value in values.items():
                    token_name = f"{prefix}animation-{category}-{name}" if prefix else f"animation-{category}-{name}"
                    token_data["animation"][token_name] = {
                        "$value": value,
                        "$type": "duration" if category == "duration" else "cubicBezier"
                    }

        file_path = output_path / "tokens.json"
        with open(file_path, 'w') as f:
            json.dump(token_data, f, indent=2)

        return str(file_path)

    def _export_scss(self, tokens: DesignTokens, output_path: Path, prefix: str) -> str:
        """Export tokens to SCSS variables."""
        lines = ["// Design Tokens - Auto-generated", "// Do not edit manually", ""]

        prefix_str = f"{prefix}-" if prefix else ""

        # Colors
        lines.append("// Colors")
        for name, value in tokens.colors.items():
            lines.append(f"${prefix_str}color-{name}: {value};")
        lines.append("")

        # Typography - Font families
        lines.append("// Font Families")
        if "font-family" in tokens.typography:
            for name, value in tokens.typography["font-family"].items():
                lines.append(f"${prefix_str}font-{name}: {value};")
        lines.append("")

        # Typography - Font sizes
        lines.append("// Font Sizes")
        if "font-size" in tokens.typography:
            for name, value in tokens.typography["font-size"].items():
                lines.append(f"${prefix_str}text-{name}: {value};")
        lines.append("")

        # Typography - Font weights
        lines.append("// Font Weights")
        if "font-weight" in tokens.typography:
            for name, value in tokens.typography["font-weight"].items():
                lines.append(f"${prefix_str}font-{name}: {value};")
        lines.append("")

        # Spacing
        lines.append("// Spacing")
        for name, value in tokens.spacing.items():
            lines.append(f"${prefix_str}space-{name}: {value};")
        lines.append("")

        # Border radius
        lines.append("// Border Radius")
        if "radius" in tokens.borders:
            for name, value in tokens.borders["radius"].items():
                lines.append(f"${prefix_str}rounded-{name}: {value};")
        lines.append("")

        # Shadows
        lines.append("// Shadows")
        for name, value in tokens.shadows.items():
            lines.append(f"${prefix_str}shadow-{name}: {value};")
        lines.append("")

        # Breakpoints
        lines.append("// Breakpoints")
        for name, value in tokens.breakpoints.items():
            lines.append(f"${prefix_str}screen-{name}: {value};")
        lines.append("")

        # Animations
        lines.append("// Animations")
        if "duration" in tokens.animations:
            for name, value in tokens.animations["duration"].items():
                lines.append(f"${prefix_str}duration-{name}: {value};")

        file_path = output_path / "_tokens.scss"
        with open(file_path, 'w') as f:
            f.write('\n'.join(lines))

        return str(file_path)

    def _export_css(self, tokens: DesignTokens, output_path: Path, prefix: str) -> str:
        """Export tokens to CSS custom properties."""
        lines = ["/* Design Tokens - Auto-generated */", "/* Do not edit manually */", "", ":root {"]

        prefix_str = f"--{prefix}-" if prefix else "--"

        # Colors
        lines.append("  /* Colors */")
        for name, value in tokens.colors.items():
            lines.append(f"  {prefix_str}color-{name}: {value};")
        lines.append("")

        # Typography - Font families
        lines.append("  /* Font Families */")
        if "font-family" in tokens.typography:
            for name, value in tokens.typography["font-family"].items():
                lines.append(f"  {prefix_str}font-{name}: {value};")
        lines.append("")

        # Typography - Font sizes
        lines.append("  /* Font Sizes */")
        if "font-size" in tokens.typography:
            for name, value in tokens.typography["font-size"].items():
                lines.append(f"  {prefix_str}text-{name}: {value};")
        lines.append("")

        # Typography - Font weights
        lines.append("  /* Font Weights */")
        if "font-weight" in tokens.typography:
            for name, value in tokens.typography["font-weight"].items():
                lines.append(f"  {prefix_str}font-weight-{name}: {value};")
        lines.append("")

        # Typography - Line heights
        lines.append("  /* Line Heights */")
        if "line-height" in tokens.typography:
            for name, value in tokens.typography["line-height"].items():
                lines.append(f"  {prefix_str}leading-{name}: {value};")
        lines.append("")

        # Spacing
        lines.append("  /* Spacing */")
        for name, value in tokens.spacing.items():
            lines.append(f"  {prefix_str}space-{name}: {value};")
        lines.append("")

        # Border radius
        lines.append("  /* Border Radius */")
        if "radius" in tokens.borders:
            for name, value in tokens.borders["radius"].items():
                lines.append(f"  {prefix_str}rounded-{name}: {value};")
        lines.append("")

        # Border width
        lines.append("  /* Border Width */")
        if "width" in tokens.borders:
            for name, value in tokens.borders["width"].items():
                lines.append(f"  {prefix_str}border-{name}: {value};")
        lines.append("")

        # Shadows
        lines.append("  /* Shadows */")
        for name, value in tokens.shadows.items():
            lines.append(f"  {prefix_str}shadow-{name}: {value};")
        lines.append("")

        # Breakpoints (as CSS values, not media queries)
        lines.append("  /* Breakpoints */")
        for name, value in tokens.breakpoints.items():
            lines.append(f"  {prefix_str}screen-{name}: {value};")
        lines.append("")

        # Animations
        lines.append("  /* Animation Durations */")
        if "duration" in tokens.animations:
            for name, value in tokens.animations["duration"].items():
                lines.append(f"  {prefix_str}duration-{name}: {value};")
        lines.append("")

        lines.append("  /* Animation Easings */")
        if "easing" in tokens.animations:
            for name, value in tokens.animations["easing"].items():
                lines.append(f"  {prefix_str}ease-{name}: {value};")

        lines.append("}")

        file_path = output_path / "tokens.css"
        with open(file_path, 'w') as f:
            f.write('\n'.join(lines))

        return str(file_path)

    def _export_js(self, tokens: DesignTokens, output_path: Path, prefix: str) -> str:
        """Export tokens to JavaScript module."""
        lines = [
            "// Design Tokens - Auto-generated",
            "// Do not edit manually",
            "",
            "export const tokens = {"
        ]

        # Colors
        lines.append("  colors: {")
        for name, value in tokens.colors.items():
            safe_name = name.replace("-", "_")
            lines.append(f"    {safe_name}: '{value}',")
        lines.append("  },")

        # Typography
        lines.append("  typography: {")
        for category, values in tokens.typography.items():
            safe_category = category.replace("-", "_")
            if isinstance(values, dict):
                lines.append(f"    {safe_category}: {{")
                for name, value in values.items():
                    safe_name = name.replace("-", "_")
                    lines.append(f"      {safe_name}: '{value}',")
                lines.append("    },")
        lines.append("  },")

        # Spacing
        lines.append("  spacing: {")
        for name, value in tokens.spacing.items():
            safe_name = f"s{name}" if name.isdigit() else name
            lines.append(f"    {safe_name}: '{value}',")
        lines.append("  },")

        # Borders
        lines.append("  borders: {")
        for category, values in tokens.borders.items():
            if isinstance(values, dict):
                lines.append(f"    {category}: {{")
                for name, value in values.items():
                    safe_name = name.replace("-", "_")
                    lines.append(f"      {safe_name}: '{value}',")
                lines.append("    },")
        lines.append("  },")

        # Shadows
        lines.append("  shadows: {")
        for name, value in tokens.shadows.items():
            safe_name = name.replace("-", "_")
            lines.append(f"    {safe_name}: '{value}',")
        lines.append("  },")

        # Breakpoints
        lines.append("  breakpoints: {")
        for name, value in tokens.breakpoints.items():
            safe_name = name.replace("-", "_")
            lines.append(f"    {safe_name}: '{value}',")
        lines.append("  },")

        # Animations
        lines.append("  animations: {")
        for category, values in tokens.animations.items():
            if isinstance(values, dict):
                lines.append(f"    {category}: {{")
                for name, value in values.items():
                    safe_name = name.replace("-", "_")
                    lines.append(f"      {safe_name}: '{value}',")
                lines.append("    },")
        lines.append("  },")

        lines.append("};")
        lines.append("")
        lines.append("export default tokens;")

        file_path = output_path / "tokens.js"
        with open(file_path, 'w') as f:
            f.write('\n'.join(lines))

        return str(file_path)

    def _export_ts(self, tokens: DesignTokens, output_path: Path, prefix: str) -> str:
        """Export tokens to TypeScript module with types."""
        lines = [
            "// Design Tokens - Auto-generated",
            "// Do not edit manually",
            "",
            "export interface DesignTokens {",
            "  colors: Record<string, string>;",
            "  typography: {",
            "    font_family: Record<string, string>;",
            "    font_size: Record<string, string>;",
            "    font_weight: Record<string, string>;",
            "    line_height: Record<string, string>;",
            "    letter_spacing: Record<string, string>;",
            "  };",
            "  spacing: Record<string, string>;",
            "  borders: {",
            "    radius: Record<string, string>;",
            "    width: Record<string, string>;",
            "  };",
            "  shadows: Record<string, string>;",
            "  breakpoints: Record<string, string>;",
            "  animations: {",
            "    duration: Record<string, string>;",
            "    easing: Record<string, string>;",
            "  };",
            "}",
            "",
            "export const tokens: DesignTokens = {"
        ]

        # Colors
        lines.append("  colors: {")
        for name, value in tokens.colors.items():
            safe_name = name.replace("-", "_")
            lines.append(f"    {safe_name}: '{value}',")
        lines.append("  },")

        # Typography
        lines.append("  typography: {")
        for category, values in tokens.typography.items():
            safe_category = category.replace("-", "_")
            if isinstance(values, dict):
                lines.append(f"    {safe_category}: {{")
                for name, value in values.items():
                    safe_name = name.replace("-", "_")
                    lines.append(f"      {safe_name}: '{value}',")
                lines.append("    },")
        lines.append("  },")

        # Spacing
        lines.append("  spacing: {")
        for name, value in tokens.spacing.items():
            safe_name = f"s{name}" if name.isdigit() else name
            lines.append(f"    {safe_name}: '{value}',")
        lines.append("  },")

        # Borders
        lines.append("  borders: {")
        for category, values in tokens.borders.items():
            if isinstance(values, dict):
                lines.append(f"    {category}: {{")
                for name, value in values.items():
                    safe_name = name.replace("-", "_")
                    lines.append(f"      {safe_name}: '{value}',")
                lines.append("    },")
        lines.append("  },")

        # Shadows
        lines.append("  shadows: {")
        for name, value in tokens.shadows.items():
            safe_name = name.replace("-", "_")
            lines.append(f"    {safe_name}: '{value}',")
        lines.append("  },")

        # Breakpoints
        lines.append("  breakpoints: {")
        for name, value in tokens.breakpoints.items():
            safe_name = name.replace("-", "_")
            lines.append(f"    {safe_name}: '{value}',")
        lines.append("  },")

        # Animations
        lines.append("  animations: {")
        for category, values in tokens.animations.items():
            if isinstance(values, dict):
                lines.append(f"    {category}: {{")
                for name, value in values.items():
                    safe_name = name.replace("-", "_")
                    lines.append(f"      {safe_name}: '{value}',")
                lines.append("    },")
        lines.append("  },")

        lines.append("};")
        lines.append("")
        lines.append("export default tokens;")

        file_path = output_path / "tokens.ts"
        with open(file_path, 'w') as f:
            f.write('\n'.join(lines))

        return str(file_path)


def export_design_tokens(
    theme: Theme,
    output_dir: str,
    formats: List[str] = None,
    prefix: str = ""
) -> List[str]:
    """
    Convenience function to export design tokens.

    Args:
        theme: Theme to extract tokens from
        output_dir: Output directory
        formats: List of format strings ('json', 'scss', 'css', 'js', 'ts')
        prefix: Optional prefix for token names

    Returns:
        List of generated file paths
    """
    exporter = DesignTokenExporter()
    tokens = exporter.extract_tokens(theme)

    # Convert string formats to enum
    format_map = {
        'json': TokenFormat.JSON,
        'scss': TokenFormat.SCSS,
        'css': TokenFormat.CSS,
        'js': TokenFormat.JS,
        'ts': TokenFormat.TS
    }

    token_formats = None
    if formats:
        token_formats = [format_map[f.lower()] for f in formats if f.lower() in format_map]

    return exporter.export(tokens, output_dir, token_formats, prefix)

"""
Design Tokens Generator
Website Redesign System

Generates design tokens in various formats:
- CSS Custom Properties
- JSON (Style Dictionary format)
- SCSS Variables
- Tailwind Config
- Figma Tokens
"""

import json
import logging
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Dict, Any, Optional, List

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class DesignTokens:
    """Complete design token set."""
    name: str = "default"
    colors: dict = field(default_factory=dict)
    typography: dict = field(default_factory=dict)
    spacing: dict = field(default_factory=dict)
    sizing: dict = field(default_factory=dict)
    border_radius: dict = field(default_factory=dict)
    shadows: dict = field(default_factory=dict)
    breakpoints: dict = field(default_factory=dict)
    z_index: dict = field(default_factory=dict)
    transitions: dict = field(default_factory=dict)


class DesignTokensGenerator:
    """
    Generates design tokens from theme configuration.

    Supports multiple output formats for different tools
    and frameworks.
    """

    def __init__(self):
        self.default_tokens = self._get_default_tokens()

    def _get_default_tokens(self) -> DesignTokens:
        """Get default token values."""
        return DesignTokens(
            name="default",
            colors={
                'primary': {'value': '#1f2937', 'type': 'color'},
                'secondary': {'value': '#4b5563', 'type': 'color'},
                'accent': {'value': '#3b82f6', 'type': 'color'},
                'background': {'value': '#ffffff', 'type': 'color'},
                'surface': {'value': '#f9fafb', 'type': 'color'},
                'text': {'value': '#1f2937', 'type': 'color'},
                'text-secondary': {'value': '#6b7280', 'type': 'color'},
                'border': {'value': '#e5e7eb', 'type': 'color'},
                'success': {'value': '#059669', 'type': 'color'},
                'warning': {'value': '#d97706', 'type': 'color'},
                'error': {'value': '#dc2626', 'type': 'color'}
            },
            typography={
                'font-family': {
                    'heading': {'value': 'Inter, sans-serif', 'type': 'fontFamily'},
                    'body': {'value': 'Inter, sans-serif', 'type': 'fontFamily'}
                },
                'font-size': {
                    'xs': {'value': '12px', 'type': 'fontSize'},
                    'sm': {'value': '14px', 'type': 'fontSize'},
                    'base': {'value': '16px', 'type': 'fontSize'},
                    'lg': {'value': '18px', 'type': 'fontSize'},
                    'xl': {'value': '20px', 'type': 'fontSize'},
                    '2xl': {'value': '24px', 'type': 'fontSize'},
                    '3xl': {'value': '30px', 'type': 'fontSize'},
                    '4xl': {'value': '36px', 'type': 'fontSize'},
                    '5xl': {'value': '48px', 'type': 'fontSize'}
                },
                'font-weight': {
                    'normal': {'value': '400', 'type': 'fontWeight'},
                    'medium': {'value': '500', 'type': 'fontWeight'},
                    'semibold': {'value': '600', 'type': 'fontWeight'},
                    'bold': {'value': '700', 'type': 'fontWeight'}
                },
                'line-height': {
                    'tight': {'value': '1.2', 'type': 'lineHeight'},
                    'normal': {'value': '1.5', 'type': 'lineHeight'},
                    'relaxed': {'value': '1.625', 'type': 'lineHeight'},
                    'loose': {'value': '1.75', 'type': 'lineHeight'}
                }
            },
            spacing={
                '0': {'value': '0', 'type': 'spacing'},
                '1': {'value': '4px', 'type': 'spacing'},
                '2': {'value': '8px', 'type': 'spacing'},
                '3': {'value': '12px', 'type': 'spacing'},
                '4': {'value': '16px', 'type': 'spacing'},
                '5': {'value': '20px', 'type': 'spacing'},
                '6': {'value': '24px', 'type': 'spacing'},
                '8': {'value': '32px', 'type': 'spacing'},
                '10': {'value': '40px', 'type': 'spacing'},
                '12': {'value': '48px', 'type': 'spacing'},
                '16': {'value': '64px', 'type': 'spacing'},
                '20': {'value': '80px', 'type': 'spacing'},
                '24': {'value': '96px', 'type': 'spacing'}
            },
            sizing={
                'container-sm': {'value': '640px', 'type': 'sizing'},
                'container-md': {'value': '768px', 'type': 'sizing'},
                'container-lg': {'value': '1024px', 'type': 'sizing'},
                'container-xl': {'value': '1280px', 'type': 'sizing'},
                'container-2xl': {'value': '1536px', 'type': 'sizing'}
            },
            border_radius={
                'none': {'value': '0', 'type': 'borderRadius'},
                'sm': {'value': '4px', 'type': 'borderRadius'},
                'default': {'value': '8px', 'type': 'borderRadius'},
                'md': {'value': '12px', 'type': 'borderRadius'},
                'lg': {'value': '16px', 'type': 'borderRadius'},
                'xl': {'value': '24px', 'type': 'borderRadius'},
                'full': {'value': '9999px', 'type': 'borderRadius'}
            },
            shadows={
                'sm': {'value': '0 1px 2px rgba(0, 0, 0, 0.05)', 'type': 'shadow'},
                'default': {'value': '0 2px 4px rgba(0, 0, 0, 0.06)', 'type': 'shadow'},
                'md': {'value': '0 4px 8px rgba(0, 0, 0, 0.08)', 'type': 'shadow'},
                'lg': {'value': '0 8px 16px rgba(0, 0, 0, 0.1)', 'type': 'shadow'},
                'xl': {'value': '0 16px 32px rgba(0, 0, 0, 0.12)', 'type': 'shadow'}
            },
            breakpoints={
                'sm': {'value': '640px', 'type': 'breakpoint'},
                'md': {'value': '768px', 'type': 'breakpoint'},
                'lg': {'value': '1024px', 'type': 'breakpoint'},
                'xl': {'value': '1280px', 'type': 'breakpoint'},
                '2xl': {'value': '1536px', 'type': 'breakpoint'}
            },
            z_index={
                'dropdown': {'value': '1000', 'type': 'zIndex'},
                'sticky': {'value': '1020', 'type': 'zIndex'},
                'fixed': {'value': '1030', 'type': 'zIndex'},
                'modal-backdrop': {'value': '1040', 'type': 'zIndex'},
                'modal': {'value': '1050', 'type': 'zIndex'},
                'popover': {'value': '1060', 'type': 'zIndex'},
                'tooltip': {'value': '1070', 'type': 'zIndex'}
            },
            transitions={
                'fast': {'value': '150ms ease', 'type': 'transition'},
                'default': {'value': '200ms ease', 'type': 'transition'},
                'slow': {'value': '300ms ease', 'type': 'transition'},
                'slower': {'value': '500ms ease', 'type': 'transition'}
            }
        )

    def generate_from_theme(self, theme) -> DesignTokens:
        """
        Generate design tokens from a Theme object.

        Args:
            theme: Theme object with colors, fonts, layout

        Returns:
            DesignTokens object
        """
        tokens = DesignTokens(name=theme.name)

        # Colors from theme
        if theme.colors:
            colors_dict = asdict(theme.colors)
            tokens.colors = {}
            for key, value in colors_dict.items():
                if isinstance(value, str) and (value.startswith('#') or value.startswith('rgb')):
                    token_key = key.replace('_', '-')
                    tokens.colors[token_key] = {'value': value, 'type': 'color'}

        # Typography
        tokens.typography = {
            'font-family': {
                'heading': {
                    'value': theme.fonts.fallback_stack.get('heading', 'Inter, sans-serif') if theme.fonts else 'Inter, sans-serif',
                    'type': 'fontFamily'
                },
                'body': {
                    'value': theme.fonts.fallback_stack.get('body', 'Inter, sans-serif') if theme.fonts else 'Inter, sans-serif',
                    'type': 'fontFamily'
                }
            },
            'font-size': {},
            'font-weight': self.default_tokens.typography['font-weight'],
            'line-height': self.default_tokens.typography['line-height']
        }

        # Font sizes from scale
        if theme.typography_scale and 'scale' in theme.typography_scale:
            for key, value in theme.typography_scale['scale'].items():
                tokens.typography['font-size'][key] = {
                    'value': f'{value}px',
                    'type': 'fontSize'
                }
        else:
            tokens.typography['font-size'] = self.default_tokens.typography['font-size']

        # Spacing from layout
        if theme.layout and 'spacing' in theme.layout:
            tokens.spacing = {}
            for key, value in theme.layout['spacing'].items():
                tokens.spacing[key] = {'value': value, 'type': 'spacing'}
        else:
            tokens.spacing = self.default_tokens.spacing

        # Border radius
        if theme.layout and 'border_radius' in theme.layout:
            tokens.border_radius = {}
            for key, value in theme.layout['border_radius'].items():
                tokens.border_radius[key] = {'value': value, 'type': 'borderRadius'}
        else:
            tokens.border_radius = self.default_tokens.border_radius

        # Shadows
        if theme.layout and 'shadows' in theme.layout:
            tokens.shadows = {}
            for key, value in theme.layout['shadows'].items():
                tokens.shadows[key] = {'value': value, 'type': 'shadow'}
        else:
            tokens.shadows = self.default_tokens.shadows

        # Breakpoints
        if theme.layout and 'breakpoints' in theme.layout:
            tokens.breakpoints = {}
            for key, value in theme.layout['breakpoints'].items():
                tokens.breakpoints[key] = {'value': value, 'type': 'breakpoint'}
        else:
            tokens.breakpoints = self.default_tokens.breakpoints

        # Use defaults for z-index and transitions
        tokens.z_index = self.default_tokens.z_index
        tokens.transitions = self.default_tokens.transitions
        tokens.sizing = self.default_tokens.sizing

        return tokens

    def export_css(self, tokens: DesignTokens) -> str:
        """Export tokens as CSS custom properties."""
        css_lines = [f"/* Design Tokens - {tokens.name} */", ":root {"]

        # Colors
        css_lines.append("  /* Colors */")
        for key, token in tokens.colors.items():
            css_lines.append(f"  --color-{key}: {token['value']};")

        # Typography
        css_lines.append("\n  /* Typography */")
        for category, items in tokens.typography.items():
            for key, token in items.items():
                css_lines.append(f"  --{category}-{key}: {token['value']};")

        # Spacing
        css_lines.append("\n  /* Spacing */")
        for key, token in tokens.spacing.items():
            css_lines.append(f"  --space-{key}: {token['value']};")

        # Sizing
        css_lines.append("\n  /* Sizing */")
        for key, token in tokens.sizing.items():
            css_lines.append(f"  --{key}: {token['value']};")

        # Border Radius
        css_lines.append("\n  /* Border Radius */")
        for key, token in tokens.border_radius.items():
            css_lines.append(f"  --radius-{key}: {token['value']};")

        # Shadows
        css_lines.append("\n  /* Shadows */")
        for key, token in tokens.shadows.items():
            css_lines.append(f"  --shadow-{key}: {token['value']};")

        # Z-Index
        css_lines.append("\n  /* Z-Index */")
        for key, token in tokens.z_index.items():
            css_lines.append(f"  --z-{key}: {token['value']};")

        # Transitions
        css_lines.append("\n  /* Transitions */")
        for key, token in tokens.transitions.items():
            css_lines.append(f"  --transition-{key}: {token['value']};")

        css_lines.append("}")
        return "\n".join(css_lines)

    def export_json(self, tokens: DesignTokens) -> str:
        """Export tokens as JSON (Style Dictionary format)."""
        token_dict = {
            'name': tokens.name,
            'color': {},
            'typography': {},
            'spacing': {},
            'sizing': {},
            'borderRadius': {},
            'shadow': {},
            'zIndex': {},
            'transition': {}
        }

        # Colors
        for key, token in tokens.colors.items():
            token_dict['color'][key] = token

        # Typography
        for category, items in tokens.typography.items():
            if category not in token_dict['typography']:
                token_dict['typography'][category] = {}
            for key, token in items.items():
                token_dict['typography'][category][key] = token

        # Spacing
        for key, token in tokens.spacing.items():
            token_dict['spacing'][key] = token

        # Sizing
        for key, token in tokens.sizing.items():
            token_dict['sizing'][key] = token

        # Border Radius
        for key, token in tokens.border_radius.items():
            token_dict['borderRadius'][key] = token

        # Shadows
        for key, token in tokens.shadows.items():
            token_dict['shadow'][key] = token

        # Z-Index
        for key, token in tokens.z_index.items():
            token_dict['zIndex'][key] = token

        # Transitions
        for key, token in tokens.transitions.items():
            token_dict['transition'][key] = token

        return json.dumps(token_dict, indent=2)

    def export_scss(self, tokens: DesignTokens) -> str:
        """Export tokens as SCSS variables."""
        scss_lines = [f"// Design Tokens - {tokens.name}", ""]

        # Colors
        scss_lines.append("// Colors")
        for key, token in tokens.colors.items():
            scss_lines.append(f"$color-{key}: {token['value']};")

        # Typography
        scss_lines.append("\n// Typography")
        for category, items in tokens.typography.items():
            for key, token in items.items():
                scss_lines.append(f"${category}-{key}: {token['value']};")

        # Spacing
        scss_lines.append("\n// Spacing")
        for key, token in tokens.spacing.items():
            scss_lines.append(f"$space-{key}: {token['value']};")

        # Border Radius
        scss_lines.append("\n// Border Radius")
        for key, token in tokens.border_radius.items():
            scss_lines.append(f"$radius-{key}: {token['value']};")

        # Shadows
        scss_lines.append("\n// Shadows")
        for key, token in tokens.shadows.items():
            scss_lines.append(f"$shadow-{key}: {token['value']};")

        # Add SCSS maps for convenience
        scss_lines.append("\n// Maps")
        scss_lines.append("$colors: (")
        for key, token in tokens.colors.items():
            scss_lines.append(f"  '{key}': {token['value']},")
        scss_lines.append(");")

        return "\n".join(scss_lines)

    def export_tailwind_config(self, tokens: DesignTokens) -> str:
        """Export tokens as Tailwind CSS config extension."""
        config = {
            'theme': {
                'extend': {
                    'colors': {},
                    'fontFamily': {},
                    'fontSize': {},
                    'spacing': {},
                    'borderRadius': {},
                    'boxShadow': {}
                }
            }
        }

        # Colors
        for key, token in tokens.colors.items():
            config['theme']['extend']['colors'][key] = token['value']

        # Font families
        if 'font-family' in tokens.typography:
            for key, token in tokens.typography['font-family'].items():
                config['theme']['extend']['fontFamily'][key] = [token['value']]

        # Font sizes
        if 'font-size' in tokens.typography:
            for key, token in tokens.typography['font-size'].items():
                config['theme']['extend']['fontSize'][key] = token['value']

        # Spacing
        for key, token in tokens.spacing.items():
            config['theme']['extend']['spacing'][key] = token['value']

        # Border radius
        for key, token in tokens.border_radius.items():
            config['theme']['extend']['borderRadius'][key] = token['value']

        # Shadows
        for key, token in tokens.shadows.items():
            config['theme']['extend']['boxShadow'][key] = token['value']

        # Format as module.exports
        config_str = json.dumps(config, indent=2)
        return f"/** @type {{import('tailwindcss').Config}} */\nmodule.exports = {config_str}"

    def export_figma_tokens(self, tokens: DesignTokens) -> str:
        """Export tokens in Figma Tokens format."""
        figma_tokens = {
            tokens.name: {
                'colors': {},
                'typography': {},
                'spacing': {},
                'borderRadius': {},
                'boxShadow': {}
            }
        }

        # Colors
        for key, token in tokens.colors.items():
            figma_tokens[tokens.name]['colors'][key] = {
                'value': token['value'],
                'type': 'color'
            }

        # Typography
        if 'font-family' in tokens.typography:
            figma_tokens[tokens.name]['typography']['fontFamilies'] = {}
            for key, token in tokens.typography['font-family'].items():
                figma_tokens[tokens.name]['typography']['fontFamilies'][key] = {
                    'value': token['value'],
                    'type': 'fontFamilies'
                }

        if 'font-size' in tokens.typography:
            figma_tokens[tokens.name]['typography']['fontSize'] = {}
            for key, token in tokens.typography['font-size'].items():
                figma_tokens[tokens.name]['typography']['fontSize'][key] = {
                    'value': token['value'],
                    'type': 'fontSizes'
                }

        # Spacing
        for key, token in tokens.spacing.items():
            figma_tokens[tokens.name]['spacing'][key] = {
                'value': token['value'],
                'type': 'spacing'
            }

        # Border Radius
        for key, token in tokens.border_radius.items():
            figma_tokens[tokens.name]['borderRadius'][key] = {
                'value': token['value'],
                'type': 'borderRadius'
            }

        # Shadows
        for key, token in tokens.shadows.items():
            figma_tokens[tokens.name]['boxShadow'][key] = {
                'value': token['value'],
                'type': 'boxShadow'
            }

        return json.dumps(figma_tokens, indent=2)

    def save_all_formats(self, tokens: DesignTokens, output_dir: str):
        """Save tokens in all supported formats."""
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        # CSS
        css_file = output_path / f"{tokens.name}-tokens.css"
        with open(css_file, 'w') as f:
            f.write(self.export_css(tokens))

        # JSON
        json_file = output_path / f"{tokens.name}-tokens.json"
        with open(json_file, 'w') as f:
            f.write(self.export_json(tokens))

        # SCSS
        scss_file = output_path / f"{tokens.name}-tokens.scss"
        with open(scss_file, 'w') as f:
            f.write(self.export_scss(tokens))

        # Tailwind
        tailwind_file = output_path / f"{tokens.name}-tailwind.config.js"
        with open(tailwind_file, 'w') as f:
            f.write(self.export_tailwind_config(tokens))

        # Figma
        figma_file = output_path / f"{tokens.name}-figma-tokens.json"
        with open(figma_file, 'w') as f:
            f.write(self.export_figma_tokens(tokens))

        logger.info(f"Saved all token formats to {output_path}")

        return {
            'css': str(css_file),
            'json': str(json_file),
            'scss': str(scss_file),
            'tailwind': str(tailwind_file),
            'figma': str(figma_file)
        }

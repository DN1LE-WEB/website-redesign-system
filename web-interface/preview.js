/**
 * Design Preview System
 * Website Redesign System
 *
 * Interactive preview for design variations with:
 * - Variation switching
 * - Device preview (desktop/tablet/mobile)
 * - Side-by-side comparison
 * - Export functionality
 * - Interactive element demos
 */

class DesignPreview {
    constructor() {
        this.currentVariation = null;
        this.currentPage = 'homepage';
        this.currentDevice = 'desktop';
        this.compareMode = false;
        this.variations = [];
        this.selectedForExport = new Set();

        this.init();
    }

    async init() {
        this.cacheElements();
        this.bindEvents();
        await this.loadVariations();
        this.updateProjectName();
    }

    cacheElements() {
        // Header elements
        this.projectNameEl = document.getElementById('project-name');
        this.btnCompare = document.getElementById('btn-compare');
        this.btnExport = document.getElementById('btn-export');

        // Sidebar elements
        this.variationList = document.getElementById('variation-list');
        this.pageList = document.getElementById('page-list');
        this.deviceButtons = document.querySelectorAll('.device-btn');

        // Theme details
        this.themeStyle = document.getElementById('theme-style');
        this.primarySwatch = document.getElementById('primary-swatch');
        this.primaryColor = document.getElementById('primary-color');
        this.headingFont = document.getElementById('heading-font');
        this.bodyFont = document.getElementById('body-font');

        // Preview elements
        this.singlePreview = document.getElementById('single-preview');
        this.comparePreview = document.getElementById('compare-preview');
        this.previewFrame = document.getElementById('preview-frame');
        this.previewIframe = document.getElementById('preview-iframe');
        this.previewUrl = document.getElementById('preview-url');
        this.compareGrid = document.getElementById('compare-grid');

        // Frame actions
        this.btnRefresh = document.getElementById('btn-refresh');
        this.btnNewWindow = document.getElementById('btn-new-window');

        // Elements panel
        this.elementsPanel = document.getElementById('elements-panel');
        this.elementsToggle = document.getElementById('elements-toggle');
        this.closeElements = document.getElementById('close-elements');

        // Export modal
        this.exportModal = document.getElementById('export-modal');
        this.closeExport = document.getElementById('close-export');
        this.btnCancelExport = document.getElementById('btn-cancel-export');
        this.btnConfirmExport = document.getElementById('btn-confirm-export');

        // Color blocks
        this.colorPrimary = document.getElementById('color-primary');
        this.colorSecondary = document.getElementById('color-secondary');
        this.colorAccent = document.getElementById('color-accent');
        this.colorBackground = document.getElementById('color-background');
        this.colorText = document.getElementById('color-text');
    }

    bindEvents() {
        // Compare mode toggle
        this.btnCompare.addEventListener('click', () => this.toggleCompareMode());

        // Export button
        this.btnExport.addEventListener('click', () => this.openExportModal());

        // Page selection
        this.pageList.addEventListener('click', (e) => {
            const pageItem = e.target.closest('.page-item');
            if (pageItem) {
                this.selectPage(pageItem.dataset.page);
            }
        });

        // Device selection
        this.deviceButtons.forEach(btn => {
            btn.addEventListener('click', () => this.selectDevice(btn.dataset.device));
        });

        // Frame actions
        this.btnRefresh.addEventListener('click', () => this.refreshPreview());
        this.btnNewWindow.addEventListener('click', () => this.openInNewWindow());

        // Elements panel
        this.elementsToggle.addEventListener('click', () => this.toggleElementsPanel());
        this.closeElements.addEventListener('click', () => this.closeElementsPanel());

        // Export modal
        this.closeExport.addEventListener('click', () => this.closeExportModal());
        this.btnCancelExport.addEventListener('click', () => this.closeExportModal());
        this.btnConfirmExport.addEventListener('click', () => this.confirmExport());
        this.exportModal.querySelector('.modal__backdrop').addEventListener('click', () => this.closeExportModal());

        // Keyboard shortcuts
        document.addEventListener('keydown', (e) => this.handleKeyboard(e));
    }

    async loadVariations() {
        // In production, this would fetch from API
        // For demo, using mock data
        this.variations = this.getMockVariations();
        this.renderVariationList();

        if (this.variations.length > 0) {
            this.selectVariation(this.variations[0].id);
        }
    }

    getMockVariations() {
        return [
            {
                id: 'variation-1',
                name: 'Modern Minimal',
                thumbnail: 'data:image/svg+xml,' + encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" width="200" height="150" viewBox="0 0 200 150"><rect fill="#f8f9fa" width="200" height="150"/><rect fill="#1a1a1a" x="10" y="10" width="180" height="30" rx="4"/><rect fill="#e9ecef" x="10" y="50" width="120" height="60" rx="4"/><rect fill="#1a1a1a" x="140" y="50" width="50" height="20" rx="4"/></svg>'),
                style: 'Minimalist',
                colors: {
                    primary: '#1a1a1a',
                    secondary: '#6c757d',
                    accent: '#0d6efd',
                    background: '#ffffff',
                    text: '#212529'
                },
                fonts: {
                    heading: 'Inter',
                    body: 'Inter'
                },
                previewUrl: 'about:blank'
            },
            {
                id: 'variation-2',
                name: 'Bold & Vibrant',
                thumbnail: 'data:image/svg+xml,' + encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" width="200" height="150" viewBox="0 0 200 150"><rect fill="#1a1a2e" width="200" height="150"/><rect fill="#e94560" x="10" y="10" width="180" height="30" rx="4"/><rect fill="#16213e" x="10" y="50" width="120" height="60" rx="4"/><rect fill="#e94560" x="140" y="50" width="50" height="20" rx="4"/></svg>'),
                style: 'Bold',
                colors: {
                    primary: '#e94560',
                    secondary: '#16213e',
                    accent: '#0f3460',
                    background: '#1a1a2e',
                    text: '#ffffff'
                },
                fonts: {
                    heading: 'Poppins',
                    body: 'Open Sans'
                },
                previewUrl: 'about:blank'
            },
            {
                id: 'variation-3',
                name: 'Elegant Classic',
                thumbnail: 'data:image/svg+xml,' + encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" width="200" height="150" viewBox="0 0 200 150"><rect fill="#faf8f5" width="200" height="150"/><rect fill="#2c3e50" x="10" y="10" width="180" height="30" rx="4"/><rect fill="#ecf0f1" x="10" y="50" width="120" height="60" rx="4"/><rect fill="#c9a959" x="140" y="50" width="50" height="20" rx="4"/></svg>'),
                style: 'Classic',
                colors: {
                    primary: '#2c3e50',
                    secondary: '#7f8c8d',
                    accent: '#c9a959',
                    background: '#faf8f5',
                    text: '#2c3e50'
                },
                fonts: {
                    heading: 'Playfair Display',
                    body: 'Lora'
                },
                previewUrl: 'about:blank'
            }
        ];
    }

    renderVariationList() {
        this.variationList.innerHTML = this.variations.map(variation => `
            <div class="variation-card" data-variation-id="${variation.id}">
                <div class="variation-card__checkbox">
                    <input type="checkbox" id="select-${variation.id}" class="variation-checkbox">
                </div>
                <img src="${variation.thumbnail}" alt="${variation.name}" class="variation-card__thumbnail">
                <div class="variation-card__info">
                    <h4 class="variation-card__name">${variation.name}</h4>
                    <span class="variation-card__style">${variation.style}</span>
                </div>
                <div class="variation-card__colors">
                    ${Object.entries(variation.colors).slice(0, 4).map(([name, color]) =>
                        `<span class="variation-card__color" style="background-color: ${color}" title="${name}"></span>`
                    ).join('')}
                </div>
            </div>
        `).join('');

        // Bind click events
        this.variationList.querySelectorAll('.variation-card').forEach(card => {
            card.addEventListener('click', (e) => {
                // Don't select variation if clicking checkbox
                if (e.target.type === 'checkbox') {
                    this.toggleExportSelection(card.dataset.variationId, e.target.checked);
                    return;
                }
                this.selectVariation(card.dataset.variationId);
            });
        });
    }

    selectVariation(variationId) {
        this.currentVariation = this.variations.find(v => v.id === variationId);

        if (!this.currentVariation) return;

        // Update active state
        this.variationList.querySelectorAll('.variation-card').forEach(card => {
            card.classList.toggle('variation-card--active', card.dataset.variationId === variationId);
        });

        // Update theme details
        this.updateThemeDetails();

        // Update preview
        this.updatePreview();

        // Update interactive elements
        this.updateInteractiveElements();
    }

    updateThemeDetails() {
        if (!this.currentVariation) return;

        this.themeStyle.textContent = this.currentVariation.style;
        this.primarySwatch.style.backgroundColor = this.currentVariation.colors.primary;
        this.primaryColor.textContent = this.currentVariation.colors.primary;
        this.headingFont.textContent = this.currentVariation.fonts.heading;
        this.bodyFont.textContent = this.currentVariation.fonts.body;
    }

    updatePreview() {
        if (!this.currentVariation) return;

        // Update URL display
        this.previewUrl.textContent = `preview.local/${this.currentPage}`;

        // In production, load actual preview
        // For demo, show placeholder with theme colors
        const previewHtml = this.generatePreviewContent();
        this.previewIframe.srcdoc = previewHtml;
    }

    generatePreviewContent() {
        const v = this.currentVariation;
        const page = this.currentPage;

        return `
<!DOCTYPE html>
<html>
<head>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: ${v.fonts.body}, sans-serif;
            background-color: ${v.colors.background};
            color: ${v.colors.text};
            min-height: 100vh;
        }
        .header {
            background-color: ${v.colors.primary};
            color: ${v.colors.background};
            padding: 20px 40px;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        .logo {
            font-family: ${v.fonts.heading}, serif;
            font-size: 24px;
            font-weight: bold;
        }
        .nav {
            display: flex;
            gap: 30px;
        }
        .nav a {
            color: ${v.colors.background};
            text-decoration: none;
            opacity: 0.9;
        }
        .hero {
            padding: 80px 40px;
            text-align: center;
            background: linear-gradient(135deg, ${v.colors.secondary}22 0%, ${v.colors.accent}22 100%);
        }
        .hero h1 {
            font-family: ${v.fonts.heading}, serif;
            font-size: 48px;
            margin-bottom: 20px;
            color: ${v.colors.primary};
        }
        .hero p {
            font-size: 18px;
            color: ${v.colors.secondary};
            max-width: 600px;
            margin: 0 auto 30px;
        }
        .btn {
            display: inline-block;
            padding: 14px 32px;
            background-color: ${v.colors.accent};
            color: ${v.colors.background};
            text-decoration: none;
            border-radius: 4px;
            font-weight: 600;
        }
        .products {
            padding: 60px 40px;
        }
        .products h2 {
            font-family: ${v.fonts.heading}, serif;
            font-size: 32px;
            margin-bottom: 40px;
            text-align: center;
        }
        .product-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 30px;
            max-width: 1200px;
            margin: 0 auto;
        }
        .product-card {
            background: ${v.colors.background};
            border: 1px solid ${v.colors.secondary}22;
            border-radius: 8px;
            overflow: hidden;
        }
        .product-image {
            aspect-ratio: 1;
            background: linear-gradient(135deg, ${v.colors.secondary}33 0%, ${v.colors.accent}33 100%);
        }
        .product-info {
            padding: 20px;
        }
        .product-info h3 {
            font-family: ${v.fonts.heading}, serif;
            margin-bottom: 8px;
        }
        .product-info .price {
            color: ${v.colors.accent};
            font-weight: 600;
            font-size: 18px;
        }
        .footer {
            background-color: ${v.colors.primary};
            color: ${v.colors.background};
            padding: 40px;
            text-align: center;
            margin-top: 60px;
        }
    </style>
</head>
<body>
    <header class="header">
        <div class="logo">Brand Name</div>
        <nav class="nav">
            <a href="#">Shop</a>
            <a href="#">Collections</a>
            <a href="#">About</a>
            <a href="#">Contact</a>
        </nav>
    </header>

    ${page === 'homepage' ? `
    <section class="hero">
        <h1>Welcome to Our Store</h1>
        <p>Discover our curated collection of premium products designed for modern living.</p>
        <a href="#" class="btn">Shop Now</a>
    </section>
    ` : ''}

    <section class="products">
        <h2>${this.getPageTitle(page)}</h2>
        <div class="product-grid">
            ${[1, 2, 3, 4].map(i => `
            <div class="product-card">
                <div class="product-image"></div>
                <div class="product-info">
                    <h3>Product ${i}</h3>
                    <p class="price">$${(49 + i * 25).toFixed(2)}</p>
                </div>
            </div>
            `).join('')}
        </div>
    </section>

    <footer class="footer">
        <p>&copy; 2024 Brand Name. All rights reserved.</p>
    </footer>
</body>
</html>
        `;
    }

    getPageTitle(page) {
        const titles = {
            homepage: 'Featured Products',
            collection: 'All Products',
            product: 'Product Details',
            cart: 'Shopping Cart',
            about: 'About Us'
        };
        return titles[page] || 'Products';
    }

    selectPage(page) {
        this.currentPage = page;

        // Update active state
        this.pageList.querySelectorAll('.page-item').forEach(item => {
            item.classList.toggle('page-item--active', item.dataset.page === page);
        });

        // Update preview
        this.updatePreview();
    }

    selectDevice(device) {
        this.currentDevice = device;

        // Update active state
        this.deviceButtons.forEach(btn => {
            btn.classList.toggle('device-btn--active', btn.dataset.device === device);
        });

        // Update preview frame class
        this.previewFrame.className = `preview-frame preview-frame--${device}`;
    }

    toggleCompareMode() {
        this.compareMode = !this.compareMode;

        if (this.compareMode) {
            this.singlePreview.style.display = 'none';
            this.comparePreview.style.display = 'block';
            this.btnCompare.innerHTML = `
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <rect x="3" y="3" width="18" height="18" rx="2" ry="2"></rect>
                </svg>
                Single View
            `;
            this.renderCompareGrid();
        } else {
            this.singlePreview.style.display = 'block';
            this.comparePreview.style.display = 'none';
            this.btnCompare.innerHTML = `
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <rect x="3" y="3" width="7" height="7"></rect>
                    <rect x="14" y="3" width="7" height="7"></rect>
                    <rect x="3" y="14" width="7" height="7"></rect>
                    <rect x="14" y="14" width="7" height="7"></rect>
                </svg>
                Compare All
            `;
        }
    }

    renderCompareGrid() {
        this.compareGrid.innerHTML = this.variations.map(variation => `
            <div class="compare-item" data-variation-id="${variation.id}">
                <div class="compare-item__header">
                    <h4>${variation.name}</h4>
                    <span class="compare-item__style">${variation.style}</span>
                </div>
                <div class="compare-item__frame">
                    <iframe srcdoc="${this.escapeHtml(this.generatePreviewContentForVariation(variation))}"></iframe>
                </div>
                <div class="compare-item__colors">
                    ${Object.entries(variation.colors).map(([name, color]) =>
                        `<span class="compare-item__color" style="background-color: ${color}" title="${name}"></span>`
                    ).join('')}
                </div>
            </div>
        `).join('');

        // Bind click to select
        this.compareGrid.querySelectorAll('.compare-item').forEach(item => {
            item.addEventListener('click', () => {
                this.toggleCompareMode();
                this.selectVariation(item.dataset.variationId);
            });
        });
    }

    generatePreviewContentForVariation(variation) {
        const originalVariation = this.currentVariation;
        this.currentVariation = variation;
        const content = this.generatePreviewContent();
        this.currentVariation = originalVariation;
        return content;
    }

    escapeHtml(html) {
        return html
            .replace(/&/g, '&amp;')
            .replace(/"/g, '&quot;')
            .replace(/'/g, '&#39;')
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;');
    }

    refreshPreview() {
        this.updatePreview();
    }

    openInNewWindow() {
        const content = this.generatePreviewContent();
        const blob = new Blob([content], { type: 'text/html' });
        const url = URL.createObjectURL(blob);
        window.open(url, '_blank');
    }

    toggleElementsPanel() {
        this.elementsPanel.classList.toggle('elements-panel--open');
    }

    closeElementsPanel() {
        this.elementsPanel.classList.remove('elements-panel--open');
    }

    updateInteractiveElements() {
        if (!this.currentVariation) return;

        const v = this.currentVariation;

        // Update color blocks
        this.colorPrimary.style.backgroundColor = v.colors.primary;
        this.colorSecondary.style.backgroundColor = v.colors.secondary;
        this.colorAccent.style.backgroundColor = v.colors.accent;
        this.colorBackground.style.backgroundColor = v.colors.background;
        this.colorText.style.backgroundColor = v.colors.text;

        // Update demo buttons
        const primaryBtn = document.querySelector('.demo-btn--primary');
        const secondaryBtn = document.querySelector('.demo-btn--secondary');
        const textBtn = document.querySelector('.demo-btn--text');

        if (primaryBtn) {
            primaryBtn.style.backgroundColor = v.colors.primary;
            primaryBtn.style.color = v.colors.background;
        }
        if (secondaryBtn) {
            secondaryBtn.style.backgroundColor = 'transparent';
            secondaryBtn.style.border = `2px solid ${v.colors.primary}`;
            secondaryBtn.style.color = v.colors.primary;
        }
        if (textBtn) {
            textBtn.style.color = v.colors.accent;
        }

        // Update demo inputs
        const demoInputs = document.querySelectorAll('.demo-input, .demo-select');
        demoInputs.forEach(input => {
            input.style.borderColor = v.colors.secondary;
            input.style.color = v.colors.text;
        });

        // Update demo card
        const demoCard = document.querySelector('.demo-card');
        if (demoCard) {
            demoCard.style.borderColor = `${v.colors.secondary}33`;
            const cardImage = demoCard.querySelector('.demo-card__image');
            if (cardImage) {
                cardImage.style.background = `linear-gradient(135deg, ${v.colors.secondary}33 0%, ${v.colors.accent}33 100%)`;
            }
        }

        // Update typography
        const headings = document.querySelectorAll('.demo-heading');
        headings.forEach(h => {
            h.style.fontFamily = `${v.fonts.heading}, serif`;
            h.style.color = v.colors.primary;
        });

        const bodyText = document.querySelector('.demo-body');
        if (bodyText) {
            bodyText.style.fontFamily = `${v.fonts.body}, sans-serif`;
            bodyText.style.color = v.colors.text;
        }
    }

    toggleExportSelection(variationId, selected) {
        if (selected) {
            this.selectedForExport.add(variationId);
        } else {
            this.selectedForExport.delete(variationId);
        }
    }

    openExportModal() {
        // Select current variation if none selected
        if (this.selectedForExport.size === 0 && this.currentVariation) {
            this.selectedForExport.add(this.currentVariation.id);
            const checkbox = document.getElementById(`select-${this.currentVariation.id}`);
            if (checkbox) checkbox.checked = true;
        }

        this.exportModal.classList.add('modal--open');
    }

    closeExportModal() {
        this.exportModal.classList.remove('modal--open');
    }

    async confirmExport() {
        const format = document.querySelector('input[name="export-format"]:checked').value;
        const variations = this.variations.filter(v => this.selectedForExport.has(v.id));

        if (variations.length === 0) {
            alert('Please select at least one variation to export.');
            return;
        }

        // Show loading state
        this.btnConfirmExport.disabled = true;
        this.btnConfirmExport.innerHTML = `
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" class="spin">
                <circle cx="12" cy="12" r="10"></circle>
                <path d="M12 6v6l4 2"></path>
            </svg>
            Exporting...
        `;

        try {
            // In production, this would call the export API
            await this.simulateExport(format, variations);

            this.closeExportModal();
            this.showNotification(`Successfully exported ${variations.length} variation(s) as ${format.toUpperCase()}`);
        } catch (error) {
            alert('Export failed. Please try again.');
        } finally {
            this.btnConfirmExport.disabled = false;
            this.btnConfirmExport.innerHTML = `
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path>
                    <polyline points="7 10 12 15 17 10"></polyline>
                    <line x1="12" y1="15" x2="12" y2="3"></line>
                </svg>
                Export
            `;
        }
    }

    async simulateExport(format, variations) {
        // Simulate export delay
        return new Promise(resolve => setTimeout(resolve, 1500));
    }

    showNotification(message) {
        // Create notification element
        const notification = document.createElement('div');
        notification.className = 'notification';
        notification.innerHTML = `
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"></path>
                <polyline points="22 4 12 14.01 9 11.01"></polyline>
            </svg>
            <span>${message}</span>
        `;

        // Add styles
        notification.style.cssText = `
            position: fixed;
            bottom: 24px;
            right: 24px;
            background: #10b981;
            color: white;
            padding: 16px 24px;
            border-radius: 8px;
            display: flex;
            align-items: center;
            gap: 12px;
            box-shadow: 0 4px 12px rgba(0,0,0,0.15);
            z-index: 1000;
            animation: slideIn 0.3s ease;
        `;

        document.body.appendChild(notification);

        // Remove after delay
        setTimeout(() => {
            notification.style.animation = 'slideOut 0.3s ease';
            setTimeout(() => notification.remove(), 300);
        }, 3000);
    }

    handleKeyboard(e) {
        // Escape closes modals/panels
        if (e.key === 'Escape') {
            this.closeExportModal();
            this.closeElementsPanel();
        }

        // Arrow keys for variation navigation
        if (e.key === 'ArrowUp' || e.key === 'ArrowDown') {
            if (document.activeElement.tagName !== 'INPUT') {
                e.preventDefault();
                this.navigateVariations(e.key === 'ArrowUp' ? -1 : 1);
            }
        }

        // Number keys for device switching
        if (e.key === '1') this.selectDevice('desktop');
        if (e.key === '2') this.selectDevice('tablet');
        if (e.key === '3') this.selectDevice('mobile');

        // C for compare mode
        if (e.key === 'c' && !e.ctrlKey && !e.metaKey && document.activeElement.tagName !== 'INPUT') {
            this.toggleCompareMode();
        }
    }

    navigateVariations(direction) {
        const currentIndex = this.variations.findIndex(v => v.id === this.currentVariation?.id);
        const newIndex = Math.max(0, Math.min(this.variations.length - 1, currentIndex + direction));

        if (newIndex !== currentIndex) {
            this.selectVariation(this.variations[newIndex].id);
        }
    }

    updateProjectName() {
        // In production, get from API
        this.projectNameEl.textContent = 'Sample E-Commerce Store';
    }
}

// Add notification animation styles
const style = document.createElement('style');
style.textContent = `
    @keyframes slideIn {
        from {
            transform: translateX(100%);
            opacity: 0;
        }
        to {
            transform: translateX(0);
            opacity: 1;
        }
    }
    @keyframes slideOut {
        from {
            transform: translateX(0);
            opacity: 1;
        }
        to {
            transform: translateX(100%);
            opacity: 0;
        }
    }
    .spin {
        animation: spin 1s linear infinite;
    }
    @keyframes spin {
        from { transform: rotate(0deg); }
        to { transform: rotate(360deg); }
    }
`;
document.head.appendChild(style);

// Initialize on DOM ready
document.addEventListener('DOMContentLoaded', () => {
    window.designPreview = new DesignPreview();
});

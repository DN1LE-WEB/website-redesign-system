/**
 * Dashboard - Website Redesign System
 *
 * Main dashboard for managing redesign projects:
 * - Project overview and management
 * - Design variation browsing
 * - Export management
 * - Quality validation
 * - System settings
 */

class Dashboard {
    constructor() {
        this.projects = [];
        this.designs = [];
        this.exports = [];
        this.currentSection = 'overview';
        this.settings = this.loadSettings();

        this.init();
    }

    async init() {
        this.cacheElements();
        this.bindEvents();
        await this.loadData();
        this.render();
    }

    cacheElements() {
        // Navigation
        this.navItems = document.querySelectorAll('.nav-item');
        this.sections = document.querySelectorAll('.section');

        // Stats
        this.statProjects = document.getElementById('stat-projects');
        this.statDesigns = document.getElementById('stat-designs');
        this.statExports = document.getElementById('stat-exports');
        this.statPending = document.getElementById('stat-pending');

        // Lists
        this.recentProjects = document.getElementById('recent-projects');
        this.projectsGrid = document.getElementById('projects-grid');
        this.designsGrid = document.getElementById('designs-grid');
        this.exportsList = document.getElementById('exports-list');

        // Filters
        this.filterStatus = document.getElementById('filter-status');
        this.filterSort = document.getElementById('filter-sort');
        this.filterProject = document.getElementById('filter-project');
        this.filterFormat = document.getElementById('filter-format');
        this.searchInput = document.getElementById('search-input');

        // Modals
        this.projectModal = document.getElementById('project-modal');
        this.qualityModal = document.getElementById('quality-modal');

        // Settings
        this.settingsInputs = document.querySelectorAll('.settings-panel input, .settings-panel select');

        // Action buttons
        this.actionImport = document.getElementById('action-import');
        this.actionBatch = document.getElementById('action-batch');
        this.actionQuality = document.getElementById('action-quality');
    }

    bindEvents() {
        // Navigation
        this.navItems.forEach(item => {
            item.addEventListener('click', (e) => {
                e.preventDefault();
                this.navigateToSection(item.dataset.section);
            });
        });

        // Panel links
        document.querySelectorAll('.panel__link').forEach(link => {
            link.addEventListener('click', (e) => {
                e.preventDefault();
                this.navigateToSection(link.dataset.section);
            });
        });

        // Filters
        this.filterStatus?.addEventListener('change', () => this.renderProjects());
        this.filterSort?.addEventListener('change', () => this.renderProjects());
        this.filterProject?.addEventListener('change', () => this.renderDesigns());
        this.filterFormat?.addEventListener('change', () => this.renderExports());

        // Search
        this.searchInput?.addEventListener('input', debounce(() => this.handleSearch(), 300));

        // Quick actions
        this.actionImport?.addEventListener('click', () => this.handleImport());
        this.actionBatch?.addEventListener('click', () => this.handleBatchExport());
        this.actionQuality?.addEventListener('click', () => this.openQualityModal());

        // Modal close buttons
        document.getElementById('close-project-modal')?.addEventListener('click', () => this.closeProjectModal());
        document.getElementById('close-quality-modal')?.addEventListener('click', () => this.closeQualityModal());

        // Modal backdrops
        document.querySelectorAll('.modal__backdrop').forEach(backdrop => {
            backdrop.addEventListener('click', () => {
                this.closeProjectModal();
                this.closeQualityModal();
            });
        });

        // Quality modal actions
        document.getElementById('btn-run-quality')?.addEventListener('click', () => this.runQualityChecks());
        document.getElementById('btn-export-report')?.addEventListener('click', () => this.exportQualityReport());

        // Settings
        document.getElementById('btn-save-settings')?.addEventListener('click', () => this.saveSettings());
        document.getElementById('btn-reset-settings')?.addEventListener('click', () => this.resetSettings());

        // Keyboard shortcuts
        document.addEventListener('keydown', (e) => this.handleKeyboard(e));
    }

    async loadData() {
        // In production, fetch from API
        // For demo, using localStorage and mock data
        this.projects = this.loadFromStorage('projects') || this.getMockProjects();
        this.designs = this.loadFromStorage('designs') || this.getMockDesigns();
        this.exports = this.loadFromStorage('exports') || this.getMockExports();
    }

    getMockProjects() {
        return [
            {
                id: 'proj-1',
                name: 'The Hometown Co',
                url: 'https://thehometownco.com',
                status: 'completed',
                createdAt: new Date(Date.now() - 2 * 24 * 60 * 60 * 1000).toISOString(),
                industry: 'Promotional Products',
                designs: ['design-1', 'design-2', 'design-3']
            },
            {
                id: 'proj-2',
                name: 'Mountain Gear Shop',
                url: 'https://mountaingearshop.com',
                status: 'generating',
                createdAt: new Date(Date.now() - 1 * 24 * 60 * 60 * 1000).toISOString(),
                industry: 'Outdoor Apparel',
                designs: []
            },
            {
                id: 'proj-3',
                name: 'Artisan Coffee Roasters',
                url: 'https://artisancoffeeroasters.com',
                status: 'crawling',
                createdAt: new Date().toISOString(),
                industry: 'Food & Beverage',
                designs: []
            }
        ];
    }

    getMockDesigns() {
        return [
            {
                id: 'design-1',
                projectId: 'proj-1',
                name: 'Modern Professional',
                style: 'Contemporary',
                colors: { primary: '#1a1a1a', secondary: '#6b7280', accent: '#3b82f6' },
                createdAt: new Date(Date.now() - 2 * 24 * 60 * 60 * 1000).toISOString()
            },
            {
                id: 'design-2',
                projectId: 'proj-1',
                name: 'Bold & Dynamic',
                style: 'Bold',
                colors: { primary: '#dc2626', secondary: '#1f2937', accent: '#f59e0b' },
                createdAt: new Date(Date.now() - 2 * 24 * 60 * 60 * 1000).toISOString()
            },
            {
                id: 'design-3',
                projectId: 'proj-1',
                name: 'Classic Elegance',
                style: 'Elegant',
                colors: { primary: '#1e3a5f', secondary: '#94a3b8', accent: '#c9a959' },
                createdAt: new Date(Date.now() - 2 * 24 * 60 * 60 * 1000).toISOString()
            }
        ];
    }

    getMockExports() {
        return [
            {
                id: 'export-1',
                projectId: 'proj-1',
                designId: 'design-1',
                format: 'shopify',
                name: 'The Hometown Co - Modern Professional',
                size: '2.4 MB',
                createdAt: new Date(Date.now() - 1 * 24 * 60 * 60 * 1000).toISOString()
            },
            {
                id: 'export-2',
                projectId: 'proj-1',
                designId: 'design-1',
                format: 'static',
                name: 'The Hometown Co - Static Preview',
                size: '1.8 MB',
                createdAt: new Date(Date.now() - 1 * 24 * 60 * 60 * 1000).toISOString()
            }
        ];
    }

    loadFromStorage(key) {
        try {
            const data = localStorage.getItem(`redesign_${key}`);
            return data ? JSON.parse(data) : null;
        } catch (e) {
            return null;
        }
    }

    saveToStorage(key, data) {
        try {
            localStorage.setItem(`redesign_${key}`, JSON.stringify(data));
        } catch (e) {
            console.error('Failed to save to storage:', e);
        }
    }

    loadSettings() {
        return this.loadFromStorage('settings') || {
            rateLimit: 2,
            maxPages: 50,
            timeout: 30,
            jsRender: true,
            variations: 3,
            defaultStyle: 'contemporary',
            darkMode: false,
            mobileFirst: true,
            exportFormat: 'shopify',
            minify: true,
            optimizeImages: true,
            includeTokens: false,
            checkAccessibility: true,
            checkSeo: true,
            checkPerformance: true,
            checkResponsive: true
        };
    }

    saveSettings() {
        this.settings = {
            rateLimit: parseInt(document.getElementById('setting-rate-limit').value),
            maxPages: parseInt(document.getElementById('setting-max-pages').value),
            timeout: parseInt(document.getElementById('setting-timeout').value),
            jsRender: document.getElementById('setting-js-render').checked,
            variations: parseInt(document.getElementById('setting-variations').value),
            defaultStyle: document.getElementById('setting-default-style').value,
            darkMode: document.getElementById('setting-dark-mode').checked,
            mobileFirst: document.getElementById('setting-mobile-first').checked,
            exportFormat: document.getElementById('setting-export-format').value,
            minify: document.getElementById('setting-minify').checked,
            optimizeImages: document.getElementById('setting-optimize-images').checked,
            includeTokens: document.getElementById('setting-include-tokens').checked,
            checkAccessibility: document.getElementById('setting-check-accessibility').checked,
            checkSeo: document.getElementById('setting-check-seo').checked,
            checkPerformance: document.getElementById('setting-check-performance').checked,
            checkResponsive: document.getElementById('setting-check-responsive').checked
        };

        this.saveToStorage('settings', this.settings);
        this.showNotification('Settings saved successfully');
    }

    resetSettings() {
        this.settings = this.loadSettings();
        this.populateSettings();
        this.showNotification('Settings reset to defaults');
    }

    populateSettings() {
        document.getElementById('setting-rate-limit').value = this.settings.rateLimit;
        document.getElementById('setting-max-pages').value = this.settings.maxPages;
        document.getElementById('setting-timeout').value = this.settings.timeout;
        document.getElementById('setting-js-render').checked = this.settings.jsRender;
        document.getElementById('setting-variations').value = this.settings.variations;
        document.getElementById('setting-default-style').value = this.settings.defaultStyle;
        document.getElementById('setting-dark-mode').checked = this.settings.darkMode;
        document.getElementById('setting-mobile-first').checked = this.settings.mobileFirst;
        document.getElementById('setting-export-format').value = this.settings.exportFormat;
        document.getElementById('setting-minify').checked = this.settings.minify;
        document.getElementById('setting-optimize-images').checked = this.settings.optimizeImages;
        document.getElementById('setting-include-tokens').checked = this.settings.includeTokens;
        document.getElementById('setting-check-accessibility').checked = this.settings.checkAccessibility;
        document.getElementById('setting-check-seo').checked = this.settings.checkSeo;
        document.getElementById('setting-check-performance').checked = this.settings.checkPerformance;
        document.getElementById('setting-check-responsive').checked = this.settings.checkResponsive;
    }

    render() {
        this.renderStats();
        this.renderRecentProjects();
        this.renderProjects();
        this.renderDesigns();
        this.renderExports();
        this.populateProjectFilter();
        this.populateSettings();
    }

    renderStats() {
        this.statProjects.textContent = this.projects.length;
        this.statDesigns.textContent = this.designs.length;
        this.statExports.textContent = this.exports.length;
        this.statPending.textContent = this.projects.filter(p =>
            ['crawling', 'analyzing', 'generating'].includes(p.status)
        ).length;
    }

    renderRecentProjects() {
        const recent = [...this.projects]
            .sort((a, b) => new Date(b.createdAt) - new Date(a.createdAt))
            .slice(0, 5);

        if (recent.length === 0) {
            this.recentProjects.innerHTML = this.getEmptyState('No projects yet', 'Create your first project to get started.');
            return;
        }

        this.recentProjects.innerHTML = recent.map(project => `
            <div class="project-item" data-project-id="${project.id}">
                <div class="project-item__icon">
                    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                        <circle cx="12" cy="12" r="10"></circle>
                        <line x1="2" y1="12" x2="22" y2="12"></line>
                        <path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"></path>
                    </svg>
                </div>
                <div class="project-item__info">
                    <div class="project-item__name">${project.name}</div>
                    <div class="project-item__url">${project.url}</div>
                </div>
                <span class="project-item__status project-item__status--${project.status}">
                    ${this.getStatusIcon(project.status)}
                    ${this.formatStatus(project.status)}
                </span>
                <span class="project-item__date">${this.formatDate(project.createdAt)}</span>
            </div>
        `).join('');

        // Bind click events
        this.recentProjects.querySelectorAll('.project-item').forEach(item => {
            item.addEventListener('click', () => this.openProjectModal(item.dataset.projectId));
        });
    }

    renderProjects() {
        let filtered = [...this.projects];

        // Apply status filter
        const statusFilter = this.filterStatus?.value;
        if (statusFilter && statusFilter !== 'all') {
            filtered = filtered.filter(p => p.status === statusFilter);
        }

        // Apply sort
        const sortBy = this.filterSort?.value || 'recent';
        filtered.sort((a, b) => {
            if (sortBy === 'recent') return new Date(b.createdAt) - new Date(a.createdAt);
            if (sortBy === 'name') return a.name.localeCompare(b.name);
            if (sortBy === 'status') return a.status.localeCompare(b.status);
            return 0;
        });

        // Apply search
        const search = this.searchInput?.value.toLowerCase();
        if (search) {
            filtered = filtered.filter(p =>
                p.name.toLowerCase().includes(search) ||
                p.url.toLowerCase().includes(search)
            );
        }

        if (filtered.length === 0) {
            this.projectsGrid.innerHTML = this.getEmptyState('No projects found', 'Try adjusting your filters or create a new project.');
            return;
        }

        this.projectsGrid.innerHTML = filtered.map(project => `
            <div class="project-card" data-project-id="${project.id}">
                <div class="project-card__preview">
                    <svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1">
                        <circle cx="12" cy="12" r="10"></circle>
                        <line x1="2" y1="12" x2="22" y2="12"></line>
                        <path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"></path>
                    </svg>
                </div>
                <div class="project-card__content">
                    <div class="project-card__name">${project.name}</div>
                    <div class="project-card__url">${project.url}</div>
                    <div class="project-card__footer">
                        <span class="project-item__status project-item__status--${project.status}">
                            ${this.formatStatus(project.status)}
                        </span>
                        <span class="project-card__date">${this.formatDate(project.createdAt)}</span>
                    </div>
                </div>
            </div>
        `).join('');

        // Bind click events
        this.projectsGrid.querySelectorAll('.project-card').forEach(card => {
            card.addEventListener('click', () => this.openProjectModal(card.dataset.projectId));
        });
    }

    renderDesigns() {
        let filtered = [...this.designs];

        // Apply project filter
        const projectFilter = this.filterProject?.value;
        if (projectFilter && projectFilter !== 'all') {
            filtered = filtered.filter(d => d.projectId === projectFilter);
        }

        if (filtered.length === 0) {
            this.designsGrid.innerHTML = this.getEmptyState('No designs yet', 'Complete a project crawl to generate design variations.');
            return;
        }

        this.designsGrid.innerHTML = filtered.map(design => {
            const project = this.projects.find(p => p.id === design.projectId);
            return `
                <div class="design-card" data-design-id="${design.id}">
                    <div class="design-card__preview" style="background: ${design.colors.primary}15;">
                        <div class="design-card__colors">
                            <span style="background-color: ${design.colors.primary}"></span>
                            <span style="background-color: ${design.colors.accent}"></span>
                        </div>
                    </div>
                    <div class="design-card__content">
                        <div class="design-card__name">${design.name}</div>
                        <div class="design-card__style">${design.style} - ${project?.name || 'Unknown Project'}</div>
                        <div class="design-card__actions">
                            <button onclick="dashboard.previewDesign('${design.id}')">Preview</button>
                            <button class="btn--primary" onclick="dashboard.exportDesign('${design.id}')">Export</button>
                        </div>
                    </div>
                </div>
            `;
        }).join('');
    }

    renderExports() {
        let filtered = [...this.exports];

        // Apply format filter
        const formatFilter = this.filterFormat?.value;
        if (formatFilter && formatFilter !== 'all') {
            filtered = filtered.filter(e => e.format === formatFilter);
        }

        if (filtered.length === 0) {
            this.exportsList.innerHTML = this.getEmptyState('No exports yet', 'Export a design to see it here.');
            return;
        }

        this.exportsList.innerHTML = filtered.map(exp => `
            <div class="export-item" data-export-id="${exp.id}">
                <div class="export-item__icon export-item__icon--${exp.format}">
                    ${this.getFormatIcon(exp.format)}
                </div>
                <div class="export-item__info">
                    <div class="export-item__name">${exp.name}</div>
                    <div class="export-item__meta">${this.formatFormat(exp.format)} - ${exp.size} - ${this.formatDate(exp.createdAt)}</div>
                </div>
                <div class="export-item__actions">
                    <button onclick="dashboard.downloadExport('${exp.id}')">Download</button>
                    <button onclick="dashboard.deleteExport('${exp.id}')">Delete</button>
                </div>
            </div>
        `).join('');
    }

    populateProjectFilter() {
        if (!this.filterProject) return;

        this.filterProject.innerHTML = '<option value="all">All Projects</option>' +
            this.projects.map(p => `<option value="${p.id}">${p.name}</option>`).join('');
    }

    navigateToSection(section) {
        this.currentSection = section;

        // Update nav
        this.navItems.forEach(item => {
            item.classList.toggle('nav-item--active', item.dataset.section === section);
        });

        // Update sections
        this.sections.forEach(sec => {
            sec.classList.toggle('section--active', sec.id === `section-${section}`);
        });
    }

    openProjectModal(projectId) {
        const project = this.projects.find(p => p.id === projectId);
        if (!project) return;

        const designs = this.designs.filter(d => d.projectId === projectId);
        const projectExports = this.exports.filter(e => e.projectId === projectId);

        document.getElementById('modal-project-title').textContent = project.name;
        document.getElementById('modal-project-content').innerHTML = `
            <div class="project-detail">
                <div class="project-detail__section">
                    <h4>Project Information</h4>
                    <dl class="project-detail__info">
                        <dt>URL</dt>
                        <dd><a href="${project.url}" target="_blank">${project.url}</a></dd>
                        <dt>Industry</dt>
                        <dd>${project.industry}</dd>
                        <dt>Status</dt>
                        <dd><span class="project-item__status project-item__status--${project.status}">${this.formatStatus(project.status)}</span></dd>
                        <dt>Created</dt>
                        <dd>${new Date(project.createdAt).toLocaleString()}</dd>
                    </dl>
                </div>

                <div class="project-detail__section">
                    <h4>Design Variations (${designs.length})</h4>
                    ${designs.length > 0 ? `
                        <div class="project-detail__designs">
                            ${designs.map(d => `
                                <div class="mini-design-card">
                                    <div class="mini-design-card__colors">
                                        <span style="background-color: ${d.colors.primary}"></span>
                                        <span style="background-color: ${d.colors.accent}"></span>
                                    </div>
                                    <span>${d.name}</span>
                                </div>
                            `).join('')}
                        </div>
                    ` : '<p class="text-muted">No designs generated yet.</p>'}
                </div>

                <div class="project-detail__section">
                    <h4>Exports (${projectExports.length})</h4>
                    ${projectExports.length > 0 ? `
                        <ul class="project-detail__exports">
                            ${projectExports.map(e => `
                                <li>${e.name} - ${this.formatFormat(e.format)}</li>
                            `).join('')}
                        </ul>
                    ` : '<p class="text-muted">No exports created yet.</p>'}
                </div>

                <div class="project-detail__actions">
                    ${project.status === 'completed' ? `
                        <button class="btn btn--primary" onclick="dashboard.openPreview('${project.id}')">View Designs</button>
                        <button class="btn btn--secondary" onclick="dashboard.rerunProject('${project.id}')">Re-run Crawl</button>
                    ` : `
                        <button class="btn btn--secondary" disabled>Processing...</button>
                    `}
                    <button class="btn btn--secondary" onclick="dashboard.deleteProject('${project.id}')">Delete Project</button>
                </div>
            </div>
        `;

        this.projectModal.classList.add('modal--open');
    }

    closeProjectModal() {
        this.projectModal.classList.remove('modal--open');
    }

    openQualityModal() {
        const checklist = document.getElementById('quality-checklist');
        checklist.innerHTML = this.getQualityChecklist();
        this.qualityModal.classList.add('modal--open');
    }

    closeQualityModal() {
        this.qualityModal.classList.remove('modal--open');
    }

    getQualityChecklist() {
        const sections = [
            {
                name: 'Visual Design',
                items: [
                    { id: 'no-ai-aesthetic', label: 'No AI aesthetic (gradients, glows, particles)' },
                    { id: 'industry-appropriate', label: 'Industry-appropriate styling' },
                    { id: 'consistent-spacing', label: 'Consistent spacing system' },
                    { id: 'color-contrast', label: 'Proper color contrast (WCAG AA)' },
                    { id: 'typography-hierarchy', label: 'Typography hierarchy is clear' },
                    { id: 'images-optimized', label: 'Images are optimized and properly sized' },
                    { id: 'icons-consistent', label: 'Icons are consistent in style' }
                ]
            },
            {
                name: 'Functionality',
                items: [
                    { id: 'links-work', label: 'All links work' },
                    { id: 'forms-validate', label: 'Forms validate properly' },
                    { id: 'cart-functions', label: 'Cart functions correctly' },
                    { id: 'checkout-complete', label: 'Checkout flow is complete' },
                    { id: 'payment-display', label: 'Payment methods display correctly' },
                    { id: 'mobile-nav', label: 'Mobile navigation works' }
                ]
            },
            {
                name: 'SEO/GEO',
                items: [
                    { id: 'unique-meta-titles', label: 'All pages have unique meta titles' },
                    { id: 'meta-descriptions', label: 'Meta descriptions are compelling' },
                    { id: 'schema-valid', label: 'Schema markup is valid' },
                    { id: 'image-alt-text', label: 'Images have alt text' },
                    { id: 'heading-hierarchy', label: 'Heading hierarchy is correct' },
                    { id: 'core-web-vitals', label: 'Core Web Vitals targets met' }
                ]
            },
            {
                name: 'Accessibility',
                items: [
                    { id: 'keyboard-nav', label: 'Keyboard navigation works' },
                    { id: 'focus-states', label: 'Focus states are visible' },
                    { id: 'color-not-sole', label: 'Color is not sole indicator' },
                    { id: 'form-labels', label: 'Form labels are proper' },
                    { id: 'error-messages', label: 'Error messages are clear' }
                ]
            }
        ];

        return sections.map(section => `
            <div class="quality-section">
                <div class="quality-section__header">
                    <span>${section.name}</span>
                    <span class="quality-section__status quality-section__status--pending">
                        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                            <circle cx="12" cy="12" r="10"></circle>
                        </svg>
                        Pending
                    </span>
                </div>
                ${section.items.map(item => `
                    <div class="quality-item" data-check-id="${item.id}">
                        <div class="quality-item__icon quality-item__icon--pending">
                            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                <circle cx="12" cy="12" r="10"></circle>
                            </svg>
                        </div>
                        <span>${item.label}</span>
                    </div>
                `).join('')}
            </div>
        `).join('');
    }

    async runQualityChecks() {
        const items = document.querySelectorAll('.quality-item');

        for (const item of items) {
            // Simulate check
            await new Promise(resolve => setTimeout(resolve, 100 + Math.random() * 200));

            const passed = Math.random() > 0.2; // 80% pass rate for demo
            const icon = item.querySelector('.quality-item__icon');

            icon.className = `quality-item__icon quality-item__icon--${passed ? 'pass' : 'fail'}`;
            icon.innerHTML = passed ?
                '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"></path><polyline points="22 4 12 14.01 9 11.01"></polyline></svg>' :
                '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"></circle><line x1="15" y1="9" x2="9" y2="15"></line><line x1="9" y1="9" x2="15" y2="15"></line></svg>';
        }

        // Update section statuses
        document.querySelectorAll('.quality-section').forEach(section => {
            const items = section.querySelectorAll('.quality-item');
            const passed = section.querySelectorAll('.quality-item__icon--pass').length;
            const total = items.length;
            const allPassed = passed === total;

            const status = section.querySelector('.quality-section__status');
            status.className = `quality-section__status quality-section__status--${allPassed ? 'pass' : 'fail'}`;
            status.innerHTML = allPassed ?
                '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"></path><polyline points="22 4 12 14.01 9 11.01"></polyline></svg> All Passed' :
                `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"></circle><line x1="15" y1="9" x2="9" y2="15"></line><line x1="9" y1="9" x2="15" y2="15"></line></svg> ${passed}/${total} Passed`;
        });

        this.showNotification('Quality checks completed');
    }

    exportQualityReport() {
        this.showNotification('Quality report exported');
    }

    handleSearch() {
        if (this.currentSection === 'projects') {
            this.renderProjects();
        }
    }

    handleImport() {
        this.showNotification('Import feature - open file dialog');
    }

    handleBatchExport() {
        this.showNotification('Batch export - select projects to export');
    }

    previewDesign(designId) {
        window.open(`preview.html?design=${designId}`, '_blank');
    }

    exportDesign(designId) {
        this.showNotification(`Exporting design ${designId}...`);
    }

    downloadExport(exportId) {
        this.showNotification(`Downloading export ${exportId}...`);
    }

    deleteExport(exportId) {
        if (confirm('Are you sure you want to delete this export?')) {
            this.exports = this.exports.filter(e => e.id !== exportId);
            this.saveToStorage('exports', this.exports);
            this.renderExports();
            this.renderStats();
            this.showNotification('Export deleted');
        }
    }

    openPreview(projectId) {
        window.open(`preview.html?project=${projectId}`, '_blank');
    }

    rerunProject(projectId) {
        const project = this.projects.find(p => p.id === projectId);
        if (project) {
            project.status = 'crawling';
            this.render();
            this.closeProjectModal();
            this.showNotification('Re-crawling project...');
        }
    }

    deleteProject(projectId) {
        if (confirm('Are you sure you want to delete this project and all associated designs?')) {
            this.projects = this.projects.filter(p => p.id !== projectId);
            this.designs = this.designs.filter(d => d.projectId !== projectId);
            this.exports = this.exports.filter(e => e.projectId !== projectId);
            this.saveToStorage('projects', this.projects);
            this.saveToStorage('designs', this.designs);
            this.saveToStorage('exports', this.exports);
            this.render();
            this.closeProjectModal();
            this.showNotification('Project deleted');
        }
    }

    handleKeyboard(e) {
        if (e.key === 'Escape') {
            this.closeProjectModal();
            this.closeQualityModal();
        }
    }

    getStatusIcon(status) {
        const icons = {
            crawling: '<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"></circle><polyline points="12 6 12 12 16 14"></polyline></svg>',
            analyzing: '<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="8"></circle><line x1="21" y1="21" x2="16.65" y2="16.65"></line></svg>',
            generating: '<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polygon points="12 2 2 7 12 12 22 7 12 2"></polygon><polyline points="2 17 12 22 22 17"></polyline></svg>',
            completed: '<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"></path><polyline points="22 4 12 14.01 9 11.01"></polyline></svg>',
            error: '<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"></circle><line x1="15" y1="9" x2="9" y2="15"></line><line x1="9" y1="9" x2="15" y2="15"></line></svg>'
        };
        return icons[status] || '';
    }

    formatStatus(status) {
        return status.charAt(0).toUpperCase() + status.slice(1);
    }

    formatDate(dateStr) {
        const date = new Date(dateStr);
        const now = new Date();
        const diff = now - date;

        if (diff < 60000) return 'Just now';
        if (diff < 3600000) return `${Math.floor(diff / 60000)}m ago`;
        if (diff < 86400000) return `${Math.floor(diff / 3600000)}h ago`;
        if (diff < 604800000) return `${Math.floor(diff / 86400000)}d ago`;
        return date.toLocaleDateString();
    }

    formatFormat(format) {
        const formats = {
            shopify: 'Shopify Theme',
            static: 'Static HTML',
            tokens: 'Design Tokens'
        };
        return formats[format] || format;
    }

    getFormatIcon(format) {
        const icons = {
            shopify: '<svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor"><path d="M15.34 2.65c-.09-.04-.18-.03-.27.03-.08.05-1.1 1.1-1.1 1.1-.07-.4-.41-.62-.8-.72-.4-.1-.91-.06-1.43.15-.84.35-1.73 1.19-2.42 2.58-.5.99-.89 2.21-1.01 3.16l-2.5.78c-.38.12-.59.23-.63.52-.05.3-1.41 10.9-1.41 10.9L14.89 24l7.68-1.66S18.07 3.66 18.04 3.47c-.03-.19-.14-.29-.27-.35-.14-.05-2.43-.47-2.43-.47zM13.5 5.1c-.24.08-.52.16-.83.26 0-.54-.07-1.31-.32-1.94.79.15 1.18.99 1.15 1.68zm-1.88.58c-.57.18-1.2.37-1.85.57.18-.69.52-1.38.94-1.83.16-.17.38-.36.64-.47.25.52.28 1.26.27 1.73zm-.9-2.27c.21 0 .39.05.55.14-.24.13-.47.33-.69.57-.58.65-.99 1.65-1.15 2.62l-1.46.45c.29-1.31.96-2.86 2.75-3.78z"/></svg>',
            static: '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path><polyline points="14 2 14 8 20 8"></polyline><line x1="16" y1="13" x2="8" y2="13"></line><line x1="16" y1="17" x2="8" y2="17"></line><polyline points="10 9 9 9 8 9"></polyline></svg>',
            tokens: '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="16 18 22 12 16 6"></polyline><polyline points="8 6 2 12 8 18"></polyline></svg>'
        };
        return icons[format] || '';
    }

    getEmptyState(title, description) {
        return `
            <div class="empty-state">
                <svg width="64" height="64" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1">
                    <path d="M22 19a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h5l2 3h9a2 2 0 0 1 2 2z"></path>
                </svg>
                <h3>${title}</h3>
                <p>${description}</p>
            </div>
        `;
    }

    showNotification(message) {
        const notification = document.createElement('div');
        notification.className = 'notification';
        notification.innerHTML = `
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"></path>
                <polyline points="22 4 12 14.01 9 11.01"></polyline>
            </svg>
            <span>${message}</span>
        `;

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

        setTimeout(() => {
            notification.style.animation = 'slideOut 0.3s ease';
            setTimeout(() => notification.remove(), 300);
        }, 3000);
    }
}

// Utility functions
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// Add notification animations
const style = document.createElement('style');
style.textContent = `
    @keyframes slideIn {
        from { transform: translateX(100%); opacity: 0; }
        to { transform: translateX(0); opacity: 1; }
    }
    @keyframes slideOut {
        from { transform: translateX(0); opacity: 1; }
        to { transform: translateX(100%); opacity: 0; }
    }
    .project-detail__section { margin-bottom: 24px; }
    .project-detail__section h4 { font-size: 0.875rem; font-weight: 600; margin-bottom: 12px; text-transform: uppercase; letter-spacing: 0.05em; color: #6b7280; }
    .project-detail__info { display: grid; grid-template-columns: 120px 1fr; gap: 8px 16px; }
    .project-detail__info dt { font-weight: 500; color: #6b7280; }
    .project-detail__info dd { margin: 0; }
    .project-detail__info a { color: #3b82f6; }
    .project-detail__designs { display: flex; gap: 12px; flex-wrap: wrap; }
    .mini-design-card { display: flex; align-items: center; gap: 8px; padding: 8px 12px; background: #f9fafb; border-radius: 6px; font-size: 0.875rem; }
    .mini-design-card__colors { display: flex; gap: 4px; }
    .mini-design-card__colors span { width: 16px; height: 16px; border-radius: 50%; border: 1px solid rgba(0,0,0,0.1); }
    .project-detail__exports { margin: 0; padding-left: 20px; }
    .project-detail__exports li { margin-bottom: 4px; font-size: 0.875rem; }
    .project-detail__actions { display: flex; gap: 12px; padding-top: 16px; border-top: 1px solid #e5e7eb; margin-top: 24px; }
    .text-muted { color: #6b7280; font-size: 0.875rem; }
`;
document.head.appendChild(style);

// Initialize dashboard
let dashboard;
document.addEventListener('DOMContentLoaded', () => {
    dashboard = new Dashboard();
});

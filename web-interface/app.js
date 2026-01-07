/**
 * Website Redesign System - Configuration Interface
 * Handles form navigation, validation, and submission
 */

document.addEventListener('DOMContentLoaded', () => {
  const form = document.getElementById('configForm');
  const progressSteps = document.querySelectorAll('.progress__step');
  const formSections = document.querySelectorAll('.form-section');
  const loadingOverlay = document.getElementById('loadingOverlay');

  let currentStep = 1;

  // Industry descriptions for preview
  const industryDescriptions = {
    auto: {
      title: 'Auto-detect',
      description: 'The system will analyze the website content to automatically determine the most appropriate industry category and apply relevant design themes.'
    },
    fashion_apparel: {
      title: 'Fashion & Apparel',
      description: 'Editorial aesthetic with high-contrast imagery, elegant serif headers, and neutral palettes with seasonal accents. Optimized for visual storytelling.'
    },
    outdoor_apparel: {
      title: 'Outdoor & Adventure',
      description: 'Rugged, natural aesthetic with bold condensed typography, earth tones, and full-bleed adventure imagery. Built for the outdoor lifestyle.'
    },
    food_beverage: {
      title: 'Food & Beverage',
      description: 'Warm, appetizing design with friendly serifs, rich photography, and an artisanal feel. Perfect for culinary brands.'
    },
    health_beauty: {
      title: 'Health & Beauty',
      description: 'Clean, luxurious aesthetic with elegant thin typography, soft neutrals, and plenty of whitespace. Refined and sophisticated.'
    },
    electronics_tech: {
      title: 'Electronics & Technology',
      description: 'Sleek, modern design with geometric sans-serifs, cool neutrals, and precise layouts. Perfect for tech-forward brands.'
    },
    home_garden: {
      title: 'Home & Garden',
      description: 'Warm, inviting aesthetic with lifestyle photography, friendly typography, and natural tones. Creates a sense of comfort.'
    },
    promotional_products: {
      title: 'Promotional & Custom Products',
      description: 'Professional, trustworthy design with strong typography and clear customization interfaces. Built for B2B and corporate clients.'
    },
    sports_outdoors: {
      title: 'Sports & Fitness',
      description: 'Dynamic, energetic design with bold athletic typography, high-contrast colors, and action-oriented imagery.'
    },
    pets: {
      title: 'Pet Supplies',
      description: 'Friendly, playful aesthetic with rounded typography, warm colors, and engaging pet photography. Appeals to pet lovers.'
    },
    jewelry_accessories: {
      title: 'Jewelry & Accessories',
      description: 'Luxurious, elegant design with refined serifs, metallic accents, and high-quality product closeups. Premium feel.'
    }
  };

  // Navigation functions
  function goToStep(step) {
    if (step < 1 || step > 5) return;

    // Validate current step before proceeding
    if (step > currentStep && !validateStep(currentStep)) {
      return;
    }

    // Update progress indicator
    progressSteps.forEach((el, index) => {
      const stepNum = index + 1;
      el.classList.remove('progress__step--active', 'progress__step--completed');

      if (stepNum < step) {
        el.classList.add('progress__step--completed');
      } else if (stepNum === step) {
        el.classList.add('progress__step--active');
      }
    });

    // Show/hide form sections
    formSections.forEach(section => {
      const sectionStep = parseInt(section.dataset.step);
      section.classList.toggle('form-section--active', sectionStep === step);
    });

    currentStep = step;
  }

  // Validation functions
  function validateStep(step) {
    switch (step) {
      case 1:
        return validateUrl();
      default:
        return true;
    }
  }

  function validateUrl() {
    const urlInput = document.getElementById('websiteUrl');
    const errorEl = document.getElementById('urlError');
    const value = urlInput.value.trim();

    if (!value) {
      errorEl.textContent = 'Please enter a website URL';
      urlInput.focus();
      return false;
    }

    // Basic URL validation
    const urlPattern = /^[a-zA-Z0-9][a-zA-Z0-9-]*(\.[a-zA-Z0-9-]+)*\.[a-zA-Z]{2,}(\/.*)?$/;
    if (!urlPattern.test(value)) {
      errorEl.textContent = 'Please enter a valid domain (e.g., example.com)';
      urlInput.focus();
      return false;
    }

    errorEl.textContent = '';
    return true;
  }

  // Navigation button handlers
  document.querySelectorAll('[data-next]').forEach(btn => {
    btn.addEventListener('click', () => {
      const nextStep = parseInt(btn.dataset.next);
      goToStep(nextStep);
    });
  });

  document.querySelectorAll('[data-prev]').forEach(btn => {
    btn.addEventListener('click', () => {
      const prevStep = parseInt(btn.dataset.prev);
      goToStep(prevStep);
    });
  });

  // Crawl scope radio - show/hide custom pages
  const crawlScopeRadios = document.querySelectorAll('input[name="crawlScope"]');
  const customPagesEl = document.getElementById('customPages');

  crawlScopeRadios.forEach(radio => {
    radio.addEventListener('change', () => {
      customPagesEl.style.display = radio.value === 'custom' ? 'flex' : 'none';
    });
  });

  // File upload handlers
  setupFileUpload('brandGuideUpload', 'brandGuideFile', 'uploadPreview', 'fileName', 'removeFile');
  setupFileUpload('logoUpload', 'logoFile', 'logoPreview', 'logoFileName', 'removeLogoFile');

  function setupFileUpload(dropZoneId, inputId, previewId, fileNameId, removeId) {
    const dropZone = document.getElementById(dropZoneId);
    const input = document.getElementById(inputId);
    const preview = document.getElementById(previewId);
    const fileNameEl = document.getElementById(fileNameId);
    const removeBtn = document.getElementById(removeId);

    if (!dropZone || !input) return;

    dropZone.addEventListener('click', () => input.click());

    dropZone.addEventListener('dragover', (e) => {
      e.preventDefault();
      dropZone.style.borderColor = 'var(--color-accent)';
    });

    dropZone.addEventListener('dragleave', () => {
      dropZone.style.borderColor = '';
    });

    dropZone.addEventListener('drop', (e) => {
      e.preventDefault();
      dropZone.style.borderColor = '';
      if (e.dataTransfer.files.length) {
        input.files = e.dataTransfer.files;
        handleFileSelect(input, preview, fileNameEl, dropZone);
      }
    });

    input.addEventListener('change', () => {
      handleFileSelect(input, preview, fileNameEl, dropZone);
    });

    if (removeBtn) {
      removeBtn.addEventListener('click', () => {
        input.value = '';
        preview.style.display = 'none';
        dropZone.style.display = 'block';
      });
    }
  }

  function handleFileSelect(input, preview, fileNameEl, dropZone) {
    if (input.files.length) {
      const file = input.files[0];
      fileNameEl.textContent = file.name;
      preview.style.display = 'flex';
      dropZone.style.display = 'none';
    }
  }

  // Color picker sync
  setupColorSync('primaryColorPicker', 'primaryColor');
  setupColorSync('secondaryColorPicker', 'secondaryColor');

  function setupColorSync(pickerId, inputId) {
    const picker = document.getElementById(pickerId);
    const input = document.getElementById(inputId);

    if (!picker || !input) return;

    picker.addEventListener('input', () => {
      input.value = picker.value;
    });

    input.addEventListener('input', () => {
      if (/^#[0-9A-Fa-f]{6}$/.test(input.value)) {
        picker.value = input.value;
      }
    });
  }

  // Industry selection preview
  const industrySelect = document.getElementById('industry');
  const industryPreview = document.getElementById('industryPreview');

  if (industrySelect && industryPreview) {
    industrySelect.addEventListener('change', () => {
      const industry = industryDescriptions[industrySelect.value] || industryDescriptions.auto;
      industryPreview.querySelector('.industry-preview__title').textContent = industry.title;
      industryPreview.querySelector('.industry-preview__description').textContent = industry.description;
    });
  }

  // Form submission
  form.addEventListener('submit', async (e) => {
    e.preventDefault();

    if (!validateStep(currentStep)) return;

    // Collect form data
    const formData = new FormData(form);
    const config = {
      websiteUrl: 'https://' + formData.get('websiteUrl'),
      crawlScope: formData.get('crawlScope'),
      customPages: formData.get('customPages')?.split('\n').filter(p => p.trim()) || [],
      extractProducts: formData.get('extractProducts') === 'on',
      downloadMedia: formData.get('downloadMedia') === 'on',
      analyzeBrand: formData.get('analyzeBrand') === 'on',
      auditSeo: formData.get('auditSeo') === 'on',
      primaryColor: formData.get('primaryColor'),
      secondaryColor: formData.get('secondaryColor'),
      fontFamily: formData.get('fontFamily'),
      industry: formData.get('industry'),
      designStyle: formData.get('designStyle'),
      mobileFirst: formData.get('mobileFirst') === 'on',
      darkMode: formData.get('darkMode') === 'on'
    };

    // Show loading overlay
    showLoading();

    // Simulate crawl process (replace with actual API call)
    await simulateCrawl(config);
  });

  function showLoading() {
    loadingOverlay.classList.add('loading-overlay--visible');
  }

  function hideLoading() {
    loadingOverlay.classList.remove('loading-overlay--visible');
  }

  function updateLoadingProgress(percent, text, status) {
    const progressBar = document.getElementById('loadingProgressBar');
    const loadingText = document.getElementById('loadingText');
    const loadingStatus = document.getElementById('loadingStatus');

    if (progressBar) progressBar.style.width = percent + '%';
    if (loadingText) loadingText.textContent = text;
    if (loadingStatus) loadingStatus.textContent = status;
  }

  async function simulateCrawl(config) {
    const steps = [
      { percent: 10, text: 'Connecting to website...', status: `Accessing ${config.websiteUrl}` },
      { percent: 25, text: 'Crawling pages...', status: 'Discovering site structure' },
      { percent: 40, text: 'Extracting content...', status: 'Processing page content' },
      { percent: 55, text: 'Analyzing brand...', status: 'Detecting colors and typography' },
      { percent: 70, text: 'Downloading assets...', status: 'Fetching images and media' },
      { percent: 85, text: 'Processing data...', status: 'Building site profile' },
      { percent: 100, text: 'Complete!', status: 'Redirecting to design generator...' }
    ];

    for (const step of steps) {
      updateLoadingProgress(step.percent, step.text, step.status);
      await sleep(1500);
    }

    // Redirect to dashboard (placeholder)
    await sleep(1000);
    console.log('Crawl configuration:', config);
    alert('Crawl configuration saved! In a full implementation, this would start the crawling process and redirect to the dashboard.');
    hideLoading();
  }

  function sleep(ms) {
    return new Promise(resolve => setTimeout(resolve, ms));
  }

  // Clear URL error on input
  const urlInput = document.getElementById('websiteUrl');
  if (urlInput) {
    urlInput.addEventListener('input', () => {
      document.getElementById('urlError').textContent = '';
    });
  }
});

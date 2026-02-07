/* Presentation functionality - Samuel (ThatOneSchmu) - 2026-01-06

This file contains the main functionality for the Reveal.js presentation, including:
- Loading icon configuration from markdown comments
- Building the sidebar with icons
- Updating icons based on the current slide
- Initializing Reveal.js with plugins and settings
- Implementing an image lightbox for images in the presentation

*/

// Store for icon config (can be overridden by markdown)
let currentIconConfig = typeof iconConfig !== 'undefined' ? iconConfig : {};

// Parse icon config from markdown file
async function loadIconConfigFromMarkdown() 
{
    try 
    {
        // Get the markdown file path from the data-markdown attribute
        const markdownSection = document.querySelector('[data-markdown]');
        if (!markdownSection) return;
        
        const markdownPath = markdownSection.getAttribute('data-markdown');
        const response = await fetch(markdownPath);
        const text = await response.text();
        
        // Look for config comment: <!-- config { ... } -->
        const configMatch = text.match(/<!--\s*config\s*([\s\S]*?)-->/);
        if (configMatch) {
            try {
                const configText = configMatch[1].trim();
                const config = JSON.parse(configText);
                
                if (config.iconConfig && Array.isArray(config.iconConfig)) 
                    {
                    // Convert array to object format
                    currentIconConfig = {};
                    config.iconConfig.forEach((item, idx) => 
                        {
                            currentIconConfig[`section${idx + 1}`] = item;
                        });
                    console.log('Loaded icon config from markdown:', currentIconConfig);
                }
            } 
            catch (e) 
            {
                console.warn('Failed to parse icon config from markdown:', e);
            }
        }
    } 
    catch (e) 
    {
        console.warn('Could not load markdown for icon config:', e);
    }
}

// Build sidebar from config
function buildSidebar() 
{
    const sidebar = document.getElementById('sidebar');
    sidebar.innerHTML = '';
    
    Object.values(currentIconConfig).forEach((section, idx) => 
        {
            const div = document.createElement('div');
            div.className = 'sidebar-icon';
            div.dataset.slides = `${section.slides[0]}-${section.slides[1]}`;
            div.title = section.title;
            div.innerHTML = `<i class="${section.icon}"></i>`;
            sidebar.appendChild(div);
        });

    // Add click handlers
    document.querySelectorAll('.sidebar-icon').forEach(icon => 
        {
            icon.addEventListener('click', () => {
                const range = icon.dataset.slides.split('-').map(Number);
                Reveal.slide(range[0]);
            });
        });

    // Add pdf support at end
    const to_pdf = document.createElement('div');
    to_pdf.className = 'sidebar-icon';
    to_pdf.title = "Export as PDF";
    to_pdf.innerHTML = `<a href="?print-pdf" style="color: inherit; text-decoration: none;"><i class="fa-solid fa-file-pdf"></i></a>`;

    to_pdf.style.position = "fixed";
    to_pdf.style.left = "0";
    to_pdf.style.bottom = "0";
    to_pdf.style.opacity = "0.4";
    to_pdf.style.marginBottom = "20px";
    to_pdf.style.marginLeft = "20px";
    sidebar.appendChild(to_pdf);
}

// Update icons when slide changes
function updateIcons(slideIndex) 
{
    const mainIconEl = document.querySelector('.main-icon i');
    
    // Find active section and update main icon
    const sections = Object.values(currentIconConfig);
    let activeIcon = sections.length > 0 ? sections[0].icon : 'fa-solid fa-rocket';
    sections.forEach(section => 
        {
            if (slideIndex >= section.slides[0] && slideIndex <= section.slides[1]) 
            {
                activeIcon = section.icon;
            }
        });
    mainIconEl.className = activeIcon;

    // Update sidebar active state
    document.querySelectorAll('.sidebar-icon').forEach(el => 
        {
            const range = el.dataset.slides.split('-').map(Number);
            const isActive = slideIndex >= range[0] && slideIndex <= range[1];
            el.classList.toggle('active', isActive);
        });
}


// Load config from markdown, then initialize
loadIconConfigFromMarkdown().then(() => 
{
    buildSidebar();
    
    Reveal.initialize({
        hash: true,
        transition: 'slide',
        backgroundTransition: 'fade',
        slideNumber: true,
        math: {
            mathjax: 'https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-mml-chtml.js',
            config: 'TeX-AMS_HTML-full',
            TeX: {
                Macros: {},
                inlineMath: [['$', '$'], ['\\(', '\\)']],
                displayMath: [['$$', '$$'], ['\\[', '\\]']]
            }
        },
        plugins: [ RevealMarkdown, RevealHighlight, RevealNotes, RevealMath ]
    });

    // Mark slides that have images for two-column layout
    function markImageSlides() {
    document.querySelectorAll('.reveal section').forEach(section => 
        {
        const imgParagraph = section.querySelector(':scope > p > img');
        if (imgParagraph) {
            section.classList.add('has-side-image');
            imgParagraph.parentElement.classList.add('side-image');
            }
        });
    }

    Reveal.on('slidechanged', event => updateIcons(event.indexh));
    Reveal.on('ready', event => {
        updateIcons(event.indexh);
        markImageSlides();
    });
});

// Image Lightbox functionality
function initImageLightbox() 
{
    const lightbox = document.getElementById('imageLightbox');
    const lightboxImg = lightbox.querySelector('img');

    // Function to open lightbox
    function openLightbox(imgSrc, imgAlt) 
    {
        lightboxImg.src = imgSrc;
        lightboxImg.alt = imgAlt || 'Enlarged image';
        lightbox.classList.add('active');
        document.body.style.overflow = 'hidden';

        // calculate scale to fit image within viewport
        const screenWidth = window.screen.width;
        const screenHeight = window.screen.height;

        const scale = Math.min(screenWidth / lightboxImg.naturalWidth, screenHeight / lightboxImg.naturalHeight) * 0.80;

        lightboxImg.style.transform = `scale(${scale})`;
    }

    // Function to close lightbox
    function closeLightbox() 
    {
        lightbox.classList.remove('active');
        document.body.style.overflow = '';
    }

    // Use capturing phase to intercept clicks before reveal.js
    document.addEventListener('click', (e) => 
        {
            // Check if clicked element is an image inside reveal
            if (e.target.tagName === 'IMG' && e.target.closest('.reveal')) {
                e.preventDefault();
                e.stopPropagation();
                e.stopImmediatePropagation();
                openLightbox(e.target.src, e.target.alt);
                return false;
            }
        }, true);  // true = capturing phase

    // Close lightbox when clicking on it
    lightbox.addEventListener('click', closeLightbox);

    // Close on Escape key
    document.addEventListener('keydown', (e) => 
        {
            if (e.key === 'Escape' && lightbox.classList.contains('active')) {
                closeLightbox();
            }
        });
}

// Initialize lightbox immediately (doesn't need to wait for images)
initImageLightbox();
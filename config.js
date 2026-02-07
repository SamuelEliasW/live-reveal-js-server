// config.js - Configuration file for Reveal.js presentation icons
// Samuel (ThatOneSchmu) - 2026
// ============================================
// This file defines the default-configuration for 
// icons that will be displayed in the sidebar of the Reveal.js presentation.
// The config can be overridden via Markdown comments in 
// the presentation slides.

const iconConfig = {
    section1: {
        slides: [0, 3],                    // Start and end slide
        icon: 'fa-solid fa-rocket',        // Icon class
        title: 'Introduction'              // Tooltip text
    },

    section2: {
        slides: [4, 7],
        icon: 'fa-solid fa-microchip',
        title: 'Architecture'
    },

    section3: {
        slides: [8, 11],
        icon: 'fa-solid fa-code-compare',
        title: 'Comparison'
    },

    section4: {
        slides: [12, 14],
        icon: 'fa-solid fa-terminal',
        title: 'Practice'
    }
};
// SAMA MAIRIE - Documentation Site JavaScript

document.addEventListener('DOMContentLoaded', function() {
    // Initialize all components
    initSearch();
    initFilters();
    initAnimations();
    initModuleCards();
    initStats();
    
    console.log('SAMA MAIRIE Documentation Site loaded successfully');
});

// Search functionality
function initSearch() {
    const searchInput = document.getElementById('searchInput');
    if (!searchInput) return;
    
    searchInput.addEventListener('input', function(e) {
        const searchTerm = e.target.value.toLowerCase();
        filterModules(searchTerm);
    });
}

// Filter functionality
function initFilters() {
    const filterButtons = document.querySelectorAll('.filter-btn');
    
    filterButtons.forEach(button => {
        button.addEventListener('click', function() {
            // Remove active class from all buttons
            filterButtons.forEach(btn => btn.classList.remove('active'));
            
            // Add active class to clicked button
            this.classList.add('active');
            
            // Filter modules
            const filterValue = this.dataset.filter;
            filterModulesByCategory(filterValue);
        });
    });
}

// Filter modules by search term
function filterModules(searchTerm) {
    const moduleCards = document.querySelectorAll('.module-card');
    
    moduleCards.forEach(card => {
        const title = card.querySelector('.module-title').textContent.toLowerCase();
        const description = card.querySelector('.module-description').textContent.toLowerCase();
        const features = Array.from(card.querySelectorAll('.module-features li'))
            .map(li => li.textContent.toLowerCase())
            .join(' ');
        
        const isVisible = title.includes(searchTerm) || 
                         description.includes(searchTerm) || 
                         features.includes(searchTerm);
        
        card.style.display = isVisible ? 'block' : 'none';
        
        // Add animation when showing
        if (isVisible) {
            card.classList.add('fade-in-up');
        }
    });
    
    updateResultsCount();
}

// Filter modules by category
function filterModulesByCategory(category) {
    const moduleCards = document.querySelectorAll('.module-card');
    
    moduleCards.forEach(card => {
        if (category === 'all') {
            card.style.display = 'block';
        } else {
            const isVisible = card.classList.contains(category);
            card.style.display = isVisible ? 'block' : 'none';
        }
        
        // Add animation when showing
        if (card.style.display === 'block') {
            card.classList.add('fade-in-up');
        }
    });
    
    updateResultsCount();
}

// Update results count
function updateResultsCount() {
    const visibleCards = document.querySelectorAll('.module-card[style*="block"], .module-card:not([style*="none"])');
    const resultsCount = document.getElementById('resultsCount');
    
    if (resultsCount) {
        resultsCount.textContent = `${visibleCards.length} module(s) trouvé(s)`;
    }
}

// Initialize animations
function initAnimations() {
    // Intersection Observer for scroll animations
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('fade-in-up');
            }
        });
    }, {
        threshold: 0.1
    });
    
    // Observe all module cards
    document.querySelectorAll('.module-card').forEach(card => {
        observer.observe(card);
    });
    
    // Observe overview items
    document.querySelectorAll('.overview-item').forEach(item => {
        observer.observe(item);
    });
}

// Initialize module cards interactions
function initModuleCards() {
    const moduleCards = document.querySelectorAll('.module-card');
    
    moduleCards.forEach(card => {
        // Add hover effects
        card.addEventListener('mouseenter', function() {
            this.style.transform = 'translateY(-5px)';
        });
        
        card.addEventListener('mouseleave', function() {
            this.style.transform = 'translateY(0)';
        });
        
        // Add click to expand functionality
        const expandBtn = card.querySelector('.btn-expand');
        if (expandBtn) {
            expandBtn.addEventListener('click', function(e) {
                e.preventDefault();
                toggleModuleDetails(card);
            });
        }
    });
}

// Toggle module details
function toggleModuleDetails(card) {
    const details = card.querySelector('.module-details');
    const expandBtn = card.querySelector('.btn-expand');
    
    if (details) {
        const isExpanded = details.style.display === 'block';
        
        if (isExpanded) {
            details.style.display = 'none';
            expandBtn.textContent = 'Voir plus';
            card.classList.remove('expanded');
        } else {
            details.style.display = 'block';
            expandBtn.textContent = 'Voir moins';
            card.classList.add('expanded');
            
            // Smooth scroll to show details
            setTimeout(() => {
                details.scrollIntoView({ 
                    behavior: 'smooth', 
                    block: 'nearest' 
                });
            }, 100);
        }
    }
}

// Initialize statistics counters
function initStats() {
    const statNumbers = document.querySelectorAll('.stat-number, .hero-stat .number');
    
    const animateCounter = (element, target) => {
        let current = 0;
        const increment = target / 100;
        const timer = setInterval(() => {
            current += increment;
            if (current >= target) {
                current = target;
                clearInterval(timer);
            }
            
            // Format number based on content
            if (element.textContent.includes('%')) {
                element.textContent = Math.round(current) + '%';
            } else if (element.textContent.includes('K')) {
                element.textContent = Math.round(current) + 'K+';
            } else if (element.textContent.includes('/')) {
                element.textContent = element.dataset.original || element.textContent;
            } else {
                element.textContent = Math.round(current);
            }
        }, 20);
    };
    
    // Intersection Observer for stats
    const statsObserver = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting && !entry.target.classList.contains('animated')) {
                const target = parseInt(entry.target.dataset.target) || 
                              parseInt(entry.target.textContent.replace(/[^\d]/g, ''));
                
                if (target) {
                    entry.target.dataset.original = entry.target.textContent;
                    animateCounter(entry.target, target);
                    entry.target.classList.add('animated');
                }
            }
        });
    }, { threshold: 0.5 });
    
    statNumbers.forEach(stat => {
        statsObserver.observe(stat);
    });
}

// Smooth scrolling for navigation links
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function (e) {
        e.preventDefault();
        const target = document.querySelector(this.getAttribute('href'));
        if (target) {
            target.scrollIntoView({
                behavior: 'smooth',
                block: 'start'
            });
        }
    });
});

// Mobile menu toggle
function toggleMobileMenu() {
    const nav = document.querySelector('.nav');
    nav.classList.toggle('mobile-open');
}

// Theme switcher (if needed)
function toggleTheme() {
    document.body.classList.toggle('dark-theme');
    localStorage.setItem('theme', document.body.classList.contains('dark-theme') ? 'dark' : 'light');
}

// Load saved theme
function loadTheme() {
    const savedTheme = localStorage.getItem('theme');
    if (savedTheme === 'dark') {
        document.body.classList.add('dark-theme');
    }
}

// Export functions for global access
window.SAMA_DOCS = {
    filterModules,
    filterModulesByCategory,
    toggleModuleDetails,
    toggleMobileMenu,
    toggleTheme
};

// Performance monitoring
window.addEventListener('load', function() {
    const loadTime = performance.now();
    console.log(`SAMA MAIRIE Docs loaded in ${Math.round(loadTime)}ms`);
});

// Error handling
window.addEventListener('error', function(e) {
    console.error('SAMA MAIRIE Docs Error:', e.error);
});

// Service Worker registration (for offline support)
if ('serviceWorker' in navigator) {
    window.addEventListener('load', function() {
        navigator.serviceWorker.register('/sw.js')
            .then(function(registration) {
                console.log('SW registered: ', registration);
            })
            .catch(function(registrationError) {
                console.log('SW registration failed: ', registrationError);
            });
    });
}
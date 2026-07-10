// Global JavaScript for Antigravity Course Portal

document.addEventListener('DOMContentLoaded', () => {
    initTheme();
    initMobileNav();
    initAlertDismiss();
    initSearch();
});

/**
 * Initialize Dark/Light Mode Theme based on localStorage or system preferences
 */
function initTheme() {
    const themeToggle = document.getElementById('theme-toggle');
    if (!themeToggle) return;

    const currentTheme = localStorage.getItem('theme') || 'dark'; // default to dark
    document.documentElement.setAttribute('data-theme', currentTheme);
    updateThemeIcon(themeToggle, currentTheme);

    themeToggle.addEventListener('click', () => {
        let theme = document.documentElement.getAttribute('data-theme');
        let newTheme = theme === 'dark' ? 'light' : 'dark';
        
        document.documentElement.setAttribute('data-theme', newTheme);
        localStorage.setItem('theme', newTheme);
        updateThemeIcon(themeToggle, newTheme);
        
        // Dispatch custom event so charts can redraw if necessary
        window.dispatchEvent(new Event('themeChanged'));
    });
}

function updateThemeIcon(btn, theme) {
    const icon = btn.querySelector('i');
    if (!icon) return;
    if (theme === 'dark') {
        icon.className = 'fas fa-sun';
    } else {
        icon.className = 'fas fa-moon';
    }
}

/**
 * Initialize Mobile Navigation Burger Menu
 */
function initMobileNav() {
    const burger = document.querySelector('.burger');
    const navMenu = document.querySelector('.nav-menu');
    
    if (!burger || !navMenu) return;
    
    burger.addEventListener('click', () => {
        navMenu.classList.toggle('active');
        burger.classList.toggle('toggle');
        
        // Burger lines animation
        const line1 = burger.querySelector('.line1');
        const line2 = burger.querySelector('.line2');
        const line3 = burger.querySelector('.line3');
        
        if (burger.classList.contains('toggle')) {
            line1.style.transform = 'rotate(-45deg) translate(-5px, 6px)';
            line2.style.opacity = '0';
            line3.style.transform = 'rotate(45deg) translate(-5px, -6px)';
        } else {
            line1.style.transform = 'none';
            line2.style.opacity = '1';
            line3.style.transform = 'none';
        }
    });
}

/**
 * Auto-dismiss Alerts / Toast messages after 5 seconds
 */
function initAlertDismiss() {
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(alert => {
        setTimeout(() => {
            alert.style.opacity = '1';
            alert.style.transition = 'opacity 0.5s ease';
            
            // Fade out
            alert.style.opacity = '0';
            setTimeout(() => {
                alert.remove();
            }, 500);
        }, 5000);
    });
}

/**
 * Global Search triggers
 */
function initSearch() {
    const searchForm = document.getElementById('global-search-form');
    if (!searchForm) return;

    searchForm.addEventListener('submit', (e) => {
        const input = searchForm.querySelector('input');
        if (!input || !input.value.trim()) {
            e.preventDefault();
        }
    });
}

/**
 * Show a client-side warning/success toast notification dynamically
 */
function showToast(message, type = 'success') {
    const container = document.getElementById('toast-container');
    if (!container) {
        // Create container if it doesn't exist
        const div = document.createElement('div');
        div.id = 'toast-container';
        div.style.position = 'fixed';
        div.style.bottom = '20px';
        div.style.right = '20px';
        div.style.zIndex = '99999';
        div.style.display = 'flex';
        div.style.flexDirection = 'column';
        div.style.gap = '10px';
        document.body.appendChild(div);
    }
    
    const toast = document.createElement('div');
    toast.className = `alert alert-${type} glass`;
    toast.style.margin = '0';
    toast.style.boxShadow = 'var(--shadow-lg)';
    toast.style.minWidth = '280px';
    
    let iconClass = 'fa-check-circle';
    if (type === 'danger') iconClass = 'fa-exclamation-circle';
    if (type === 'warning') iconClass = 'fa-exclamation-triangle';
    
    toast.innerHTML = `
        <i class="fas ${iconClass}"></i>
        <span>${message}</span>
    `;
    
    document.getElementById('toast-container').appendChild(toast);
    
    // Auto remove
    setTimeout(() => {
        toast.style.opacity = '1';
        toast.style.transition = 'opacity 0.5s ease';
        toast.style.opacity = '0';
        setTimeout(() => {
            toast.remove();
        }, 500);
    }, 4000);
}

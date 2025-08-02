// Authentication functionality for KhanaBanam
class AuthManager {
    constructor() {
        this.currentUser = null;
        this.init();
    }

    init() {
        this.loadUserData();
        this.setupEventListeners();
    }

    loadUserData() {
        const token = localStorage.getItem('khanabanam_auth_token');
        if (token) {
            try {
                this.currentUser = this.parseJwt(token);
                this.updateUI();
            } catch (error) {
                console.error('Error parsing JWT token:', error);
                this.logout();
            }
        }
    }

    setupEventListeners() {
        // Login form submission
        const loginForm = document.getElementById('login-form');
        if (loginForm) {
            loginForm.addEventListener('submit', (e) => {
                e.preventDefault();
                this.handleLogin(e.target);
            });
        }

        // Register form submission
        const registerForm = document.getElementById('register-form');
        if (registerForm) {
            registerForm.addEventListener('submit', (e) => {
                e.preventDefault();
                this.handleRegister(e.target);
            });
        }

        // Logout button
        const logoutBtn = document.querySelector('[data-action="logout"]');
        if (logoutBtn) {
            logoutBtn.addEventListener('click', (e) => {
                e.preventDefault();
                this.logout();
            });
        }
    }

    async handleLogin(form) {
        const formData = new FormData(form);
        const email = formData.get('username'); // Django uses 'username' field
        const password = formData.get('password');

        try {
            const response = await fetch(`${CONFIG.API_BASE_URL}/users/login/`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    email: email,
                    password: password
                })
            });

            if (response.ok) {
                const data = await response.json();
                this.setToken(data.access);
                this.currentUser = this.parseJwt(data.access);
                this.updateUI();
                this.showToast('Login successful!', 'success');
                
                // Redirect to home page
                setTimeout(() => {
                    window.location.href = '/';
                }, 1000);
            } else {
                const errorData = await response.json();
                this.showToast(errorData.error || 'Login failed', 'error');
            }
        } catch (error) {
            console.error('Login error:', error);
            this.showToast('Network error. Please try again.', 'error');
        }
    }

    async handleRegister(form) {
        const formData = new FormData(form);
        const username = formData.get('username');
        const email = formData.get('email');
        const password1 = formData.get('password1');
        const password2 = formData.get('password2');

        if (password1 !== password2) {
            this.showToast('Passwords do not match', 'error');
            return;
        }

        try {
            const response = await fetch(`${CONFIG.API_BASE_URL}/users/register/`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    username: username,
                    email: email,
                    password: password1
                })
            });

            if (response.ok) {
                const data = await response.json();
                this.showToast('Registration successful! Please log in.', 'success');
                
                // Redirect to login page
                setTimeout(() => {
                    window.location.href = '/login/';
                }, 2000);
            } else {
                const errorData = await response.json();
                const errorMessage = errorData.error || Object.values(errorData).flat().join(', ');
                this.showToast(errorMessage, 'error');
            }
        } catch (error) {
            console.error('Registration error:', error);
            this.showToast('Network error. Please try again.', 'error');
        }
    }

    logout() {
        localStorage.removeItem('khanabanam_auth_token');
        this.currentUser = null;
        this.updateUI();
        this.showToast('Logged out successfully', 'info');
        
        // Redirect to home page
        setTimeout(() => {
            window.location.href = '/';
        }, 1000);
    }

    setToken(token) {
        localStorage.setItem('khanabanam_auth_token', token);
    }

    getToken() {
        return localStorage.getItem('khanabanam_auth_token');
    }

    isAuthenticated() {
        return !!this.currentUser;
    }

    updateUI() {
        const authElements = document.querySelectorAll('[data-auth]');
        authElements.forEach(element => {
            const authType = element.dataset.auth;
            
            if (authType === 'authenticated') {
                element.style.display = this.isAuthenticated() ? 'block' : 'none';
            } else if (authType === 'anonymous') {
                element.style.display = this.isAuthenticated() ? 'none' : 'block';
            }
        });

        // Update user info in navbar
        const userDropdown = document.querySelector('.navbar-nav .dropdown-toggle');
        if (userDropdown && this.currentUser) {
            userDropdown.textContent = this.currentUser.username || this.currentUser.email;
        }
    }

    showToast(message, type = 'info') {
        // Create toast notification
        const toast = document.createElement('div');
        toast.className = `toast toast-${type}`;
        toast.innerHTML = `
            <div class="toast-content">
                <i class="fas fa-${this.getToastIcon(type)}"></i>
                <span>${message}</span>
            </div>
        `;
        
        document.body.appendChild(toast);
        
        // Add styles
        toast.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            background: ${this.getToastColor(type)};
            color: white;
            padding: 12px 20px;
            border-radius: 8px;
            box-shadow: 0 4px 12px rgba(0,0,0,0.15);
            z-index: 9999;
            transform: translateX(100%);
            transition: transform 0.3s ease;
        `;
        
        // Animate in
        setTimeout(() => {
            toast.style.transform = 'translateX(0)';
        }, 100);
        
        // Remove after delay
        setTimeout(() => {
            toast.style.transform = 'translateX(100%)';
            setTimeout(() => {
                if (document.body.contains(toast)) {
                    document.body.removeChild(toast);
                }
            }, 300);
        }, 3000);
    }

    getToastIcon(type) {
        const icons = {
            success: 'check-circle',
            error: 'exclamation-circle',
            warning: 'exclamation-triangle',
            info: 'info-circle'
        };
        return icons[type] || 'info-circle';
    }

    getToastColor(type) {
        const colors = {
            success: '#28a745',
            error: '#dc3545',
            warning: '#ffc107',
            info: '#17a2b8'
        };
        return colors[type] || '#17a2b8';
    }

    parseJwt(token) {
        try {
            const base64Url = token.split('.')[1];
            const base64 = base64Url.replace(/-/g, '+').replace(/_/g, '/');
            const jsonPayload = decodeURIComponent(atob(base64).split('').map(function(c) {
                return '%' + ('00' + c.charCodeAt(0).toString(16)).slice(-2);
            }).join(''));
            return JSON.parse(jsonPayload);
        } catch (error) {
            throw new Error('Invalid JWT token');
        }
    }
}

// Initialize auth manager when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    window.authManager = new AuthManager();
});

// Global auth functions
window.login = function(email, password) {
    if (window.authManager) {
        return window.authManager.handleLogin({ email, password });
    }
};

window.logout = function() {
    if (window.authManager) {
        window.authManager.logout();
    }
};

window.isAuthenticated = function() {
    if (window.authManager) {
        return window.authManager.isAuthenticated();
    }
    return false;
}; 
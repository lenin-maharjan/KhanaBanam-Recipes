// Recipe Display Functionality for KhanaBanam
// This file handles recipe display, favorites, and cooking history

class RecipeDisplay {
    constructor(containerId = 'recipesGrid', options = {}) {
        this.container = document.getElementById(containerId);
        this.currentUser = null;
        this.favorites = new Set();
        this.cookedRecipes = new Set();
        this.currentPage = 1;
        this.loading = false;
        this.options = {
            itemsPerPage: 12,
            showPagination: true,
            showFilters: true,
            autoLoad: true,
            ...options
        };
        this.init();
    }

    init() {
        this.loadUserData();
        this.setupEventListeners();
        this.loadFavorites();
        this.loadCookedHistory();
        
        if (this.options.autoLoad) {
            this.loadRecipes();
        }
    }

    loadUserData() {
        // Check if user is authenticated
        const token = localStorage.getItem('khanabanam_auth_token');
        if (token) {
            try {
                this.currentUser = this.parseJwt(token);
            } catch (error) {
                console.error('Error parsing JWT token:', error);
                localStorage.removeItem('khanabanam_auth_token');
            }
        }
    }

    setupEventListeners() {
        // Favorite buttons
        document.addEventListener('click', (e) => {
            if (e.target.classList.contains('favorite-btn')) {
                this.toggleFavorite(e.target);
            }
            
            if (e.target.classList.contains('cook-btn')) {
                this.markAsCooked(e.target);
            }
        });

        // Recipe card interactions
        document.addEventListener('click', (e) => {
            if (e.target.closest('.recipe-card')) {
                const card = e.target.closest('.recipe-card');
                const recipeId = card.dataset.recipeId;
                
                if (e.target.classList.contains('recipe-link')) {
                    this.viewRecipe(recipeId);
                }
            }
        });

        // Infinite scroll
        if (this.options.showPagination) {
            window.addEventListener('scroll', this.handleScroll.bind(this));
        }
    }

    async loadFavorites() {
        if (!this.currentUser) return;

        try {
            const response = await fetch(`${CONFIG.API_BASE_URL}/recipes/favorites/`, {
                headers: {
                    'Authorization': `Bearer ${localStorage.getItem('khanabanam_auth_token')}`,
                    'Content-Type': 'application/json'
                }
            });

            if (response.ok) {
                const data = await response.json();
                this.favorites = new Set(data.results.map(fav => fav.recipe.id));
                this.updateFavoriteButtons();
            }
        } catch (error) {
            console.error('Error loading favorites:', error);
        }
    }

    async loadCookedHistory() {
        if (!this.currentUser) return;

        try {
            const response = await fetch(`${CONFIG.API_BASE_URL}/recipes/cooked-history/`, {
                headers: {
                    'Authorization': `Bearer ${localStorage.getItem('khanabanam_auth_token')}`,
                    'Content-Type': 'application/json'
                }
            });

            if (response.ok) {
                const data = await response.json();
                this.cookedRecipes = new Set(data.results.map(history => history.recipe.id));
                this.updateCookedButtons();
            }
        } catch (error) {
            console.error('Error loading cooked history:', error);
        }
    }

    async loadRecipes(page = 1) {
        if (this.loading) return;
        
        this.loading = true;
        this.showLoading();

        try {
            const url = new URL(`${CONFIG.API_BASE_URL}/recipes/recipes/`, window.location.origin);
            url.searchParams.set('page', page);
            url.searchParams.set('page_size', this.options.itemsPerPage);

            // Add filters from URL parameters
            const urlParams = new URLSearchParams(window.location.search);
            if (urlParams.get('mood')) {
                url.searchParams.set('mood', urlParams.get('mood'));
            }
            if (urlParams.get('search')) {
                url.searchParams.set('search', urlParams.get('search'));
            }
            if (urlParams.get('difficulty')) {
                url.searchParams.set('difficulty', urlParams.get('difficulty'));
            }

            const response = await fetch(url);
            
            if (response.ok) {
                const data = await response.json();
                this.renderRecipes(data.results, page === 1);
                this.currentPage = page;
                
                if (this.options.showPagination && data.next) {
                    this.renderPagination(data);
                }
            } else {
                this.showError('Failed to load recipes');
            }
        } catch (error) {
            console.error('Error loading recipes:', error);
            this.showError('Network error. Please try again.');
        } finally {
            this.loading = false;
            this.hideLoading();
        }
    }

    renderRecipes(recipes, clearContainer = true) {
        if (clearContainer && this.container) {
            this.container.innerHTML = '';
        }

        if (!recipes || recipes.length === 0) {
            this.showEmptyState();
            return;
        }

        recipes.forEach(recipe => {
            const recipeCard = this.createRecipeCard(recipe);
            if (this.container) {
                this.container.appendChild(recipeCard);
            }
        });
    }

    createRecipeCard(recipe) {
        const card = document.createElement('div');
        card.className = 'recipe-card';
        card.dataset.recipeId = recipe.id;
        
        const isFavorited = this.favorites.has(recipe.id);
        const isCooked = this.cookedRecipes.has(recipe.id);
        
        card.innerHTML = `
            <div class="recipe-image-container">
                ${recipe.image_url ? `<img src="${recipe.image_url}" alt="${recipe.title}" class="recipe-image">` : 
                  `<div class="recipe-image-placeholder"><i class="fas fa-utensils"></i></div>`}
                <div class="recipe-overlay">
                    <button class="btn btn-sm btn-light favorite-btn ${isFavorited ? 'active' : ''}" 
                            data-recipe-id="${recipe.id}" title="${isFavorited ? 'Remove from favorites' : 'Add to favorites'}">
                        <i class="fas fa-heart"></i>
                    </button>
                </div>
            </div>
            <div class="recipe-content">
                <h3 class="recipe-title">${recipe.title}</h3>
                <div class="recipe-meta">
                    <span class="recipe-cook-time">
                        <i class="fas fa-clock"></i> ${recipe.get_cook_time_display || '30 min'}
                    </span>
                    <span class="recipe-difficulty difficulty-${recipe.difficulty || 'medium'}">
                        ${recipe.get_difficulty_display || 'Medium'}
                    </span>
                </div>
                <div class="recipe-tags">
                    ${recipe.mood ? `<span class="recipe-tag">${recipe.mood.name}</span>` : ''}
                    ${recipe.is_vegetarian ? '<span class="recipe-tag">Vegetarian</span>' : ''}
                    ${recipe.is_vegan ? '<span class="recipe-tag">Vegan</span>' : ''}
                </div>
                <div class="recipe-actions">
                    <a href="/recipes/${recipe.id}/" class="btn btn-primary recipe-view-btn">
                        <i class="fas fa-eye me-1"></i>View Recipe
                    </a>
                    <button class="btn btn-outline-success cook-btn ${isCooked ? 'active' : ''}" 
                            data-recipe-id="${recipe.id}" title="${isCooked ? 'Already cooked' : 'Mark as cooked'}">
                        <i class="fas fa-check"></i>
                    </button>
                </div>
            </div>
        `;
        
        return card;
    }

    async toggleFavorite(button) {
        if (!this.currentUser) {
            this.showLoginPrompt();
            return;
        }

        const recipeId = button.dataset.recipeId;
        const isFavorited = this.favorites.has(parseInt(recipeId));

        try {
            const url = isFavorited ? 
                `${CONFIG.API_BASE_URL}/recipes/recipes/${recipeId}/unfavorite/` :
                `${CONFIG.API_BASE_URL}/recipes/recipes/${recipeId}/favorite/`;

            const response = await fetch(url, {
                method: 'POST',
                headers: {
                    'Authorization': `Bearer ${localStorage.getItem('khanabanam_auth_token')}`,
                    'Content-Type': 'application/json'
                }
            });

            if (response.ok) {
                if (isFavorited) {
                    this.favorites.delete(parseInt(recipeId));
                    this.showToast('Recipe removed from favorites', 'success');
                } else {
                    this.favorites.add(parseInt(recipeId));
                    this.showToast('Recipe added to favorites!', 'success');
                }
                this.updateFavoriteButton(button, !isFavorited);
            } else {
                this.showToast('Failed to update favorites', 'error');
            }
        } catch (error) {
            console.error('Error toggling favorite:', error);
            this.showToast('Network error. Please try again.', 'error');
        }
    }

    async markAsCooked(button) {
        if (!this.currentUser) {
            this.showLoginPrompt();
            return;
        }

        const recipeId = button.dataset.recipeId;
        const isCooked = this.cookedRecipes.has(parseInt(recipeId));

        if (isCooked) {
            this.showToast('Recipe already marked as cooked', 'info');
            return;
        }

        try {
            const response = await fetch(`${CONFIG.API_BASE_URL}/recipes/recipes/${recipeId}/mark_cooked/`, {
                method: 'POST',
                headers: {
                    'Authorization': `Bearer ${localStorage.getItem('khanabanam_auth_token')}`,
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    rating: 5,
                    notes: 'Cooked successfully!'
                })
            });

            if (response.ok) {
                this.cookedRecipes.add(parseInt(recipeId));
                this.updateCookedButton(button, true);
                this.showToast('Recipe marked as cooked!', 'success');
            } else {
                this.showToast('Failed to mark as cooked', 'error');
            }
        } catch (error) {
            console.error('Error marking as cooked:', error);
            this.showToast('Network error. Please try again.', 'error');
        }
    }

    updateFavoriteButtons() {
        document.querySelectorAll('.favorite-btn').forEach(button => {
            const recipeId = parseInt(button.dataset.recipeId);
            const isFavorited = this.favorites.has(recipeId);
            this.updateFavoriteButton(button, isFavorited);
        });
    }

    updateFavoriteButton(button, isFavorited) {
        if (isFavorited) {
            button.classList.add('active');
            button.title = 'Remove from favorites';
        } else {
            button.classList.remove('active');
            button.title = 'Add to favorites';
        }
    }

    updateCookedButtons() {
        document.querySelectorAll('.cook-btn').forEach(button => {
            const recipeId = parseInt(button.dataset.recipeId);
            const isCooked = this.cookedRecipes.has(recipeId);
            this.updateCookedButton(button, isCooked);
        });
    }

    updateCookedButton(button, isCooked) {
        if (isCooked) {
            button.classList.add('active');
            button.title = 'Already cooked';
        } else {
            button.classList.remove('active');
            button.title = 'Mark as cooked';
        }
    }

    viewRecipe(recipeId) {
        window.location.href = `/recipes/${recipeId}/`;
    }

    showLoginPrompt() {
        this.showToast('Please log in to use this feature', 'warning');
        setTimeout(() => {
            window.location.href = '/login/';
        }, 2000);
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
                document.body.removeChild(toast);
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

    showLoading() {
        if (this.container) {
            const loading = document.createElement('div');
            loading.className = 'loading-spinner';
            loading.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Loading recipes...';
            loading.style.cssText = `
                text-align: center;
                padding: 2rem;
                color: #666;
            `;
            this.container.appendChild(loading);
        }
    }

    hideLoading() {
        const loading = this.container?.querySelector('.loading-spinner');
        if (loading) {
            loading.remove();
        }
    }

    showError(message) {
        if (this.container) {
            this.container.innerHTML = `
                <div class="error-message" style="text-align: center; padding: 2rem; color: #dc3545;">
                    <i class="fas fa-exclamation-circle fa-2x mb-3"></i>
                    <h4>Error</h4>
                    <p>${message}</p>
                    <button class="btn btn-primary" onclick="location.reload()">Try Again</button>
                </div>
            `;
        }
    }

    showEmptyState() {
        if (this.container) {
            this.container.innerHTML = `
                <div class="empty-state" style="text-align: center; padding: 2rem; color: #666;">
                    <i class="fas fa-utensils fa-3x mb-3"></i>
                    <h4>No recipes found</h4>
                    <p>Try adjusting your search criteria or browse all recipes.</p>
                    <a href="/recipes/" class="btn btn-primary">Browse All Recipes</a>
                </div>
            `;
        }
    }

    handleScroll() {
        if (this.loading) return;
        
        const scrollTop = window.pageYOffset || document.documentElement.scrollTop;
        const windowHeight = window.innerHeight;
        const documentHeight = document.documentElement.scrollHeight;
        
        if (scrollTop + windowHeight >= documentHeight - 100) {
            this.loadRecipes(this.currentPage + 1);
        }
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

// Global functions for backward compatibility
window.toggleFavorite = function(recipeId) {
    const button = document.querySelector(`[data-recipe-id="${recipeId}"].favorite-btn`);
    if (button && window.recipeDisplay) {
        window.recipeDisplay.toggleFavorite(button);
    }
};

window.markAsCooked = function(recipeId) {
    const button = document.querySelector(`[data-recipe-id="${recipeId}"].cook-btn`);
    if (button && window.recipeDisplay) {
        window.recipeDisplay.markAsCooked(button);
    }
};

// Initialize recipe display if container exists
document.addEventListener('DOMContentLoaded', function() {
    const container = document.getElementById('recipesGrid');
    if (container) {
        window.recipeDisplay = new RecipeDisplay('recipesGrid', {
            itemsPerPage: 12,
            showPagination: true,
            showFilters: true,
            autoLoad: true
        });
    }
}); 
    module.exports = RecipeDisplay;
} 
    module.exports = RecipeDisplay;
} 
// KhanaBanam API Configuration
const CONFIG = {
    // API Base URL
    API_BASE_URL: window.location.origin + '/api',
    
    // Recipe API endpoints
    RECIPES_API: {
        ALL: '/recipes/recipes/',
        BY_ID: (id) => `/recipes/recipes/${id}/`,
        BY_MOOD: '/recipes/recipes/mood/',
        BY_COOK_TIME: '/recipes/recipes/cooktime/',
        SEARCH: '/recipes/recipes/',
        ZERO_WASTE: '/recipes/recipes/zero_waste/',
        SPOONACULAR_MOOD: '/recipes/recipes/spoonacular_mood/',
        FAVORITE: (id) => `/recipes/recipes/${id}/favorite/`,
        UNFAVORITE: (id) => `/recipes/recipes/${id}/unfavorite/`,
        MARK_COOKED: (id) => `/recipes/recipes/${id}/mark_cooked/`,
    },
    
    // User API endpoints
    USERS_API: {
        REGISTER: '/users/register/',
        LOGIN: '/users/login/',
        PROFILE: '/users/profile/',
        PREFERENCES: '/users/preferences/',
    },
    
    // Mood API endpoints
    MOOD_API: {
        ALL: '/mood/moods/',
        CREATE: '/mood/moods/',
        RECOMMENDATIONS: '/mood/recommendations/',
    },
    
    // Music API endpoints
    MUSIC_API: {
        TRACKS: '/music/tracks/',
        PLAYLISTS: '/music/playlists/',
        RECOMMENDATIONS: '/music/recommendations/',
    },
    
    // Default settings
    DEFAULTS: {
        ITEMS_PER_PAGE: 12,
        MAX_COOK_TIME: 480, // 8 hours in minutes
        MIN_COOK_TIME: 1,
        MAX_SERVINGS: 20,
        MIN_SERVINGS: 1,
    },
    
    // Mood categories
    MOODS: [
        'happy', 'sad', 'tired', 'lazy', 'celebration',
        'comfort', 'energetic', 'stressed', 'relaxed', 'excited'
    ],
    
    // Difficulty levels
    DIFFICULTIES: ['easy', 'medium', 'hard'],
    
    // API request settings
    REQUEST_TIMEOUT: 10000, // 10 seconds
    RETRY_ATTEMPTS: 3,
    RETRY_DELAY: 1000, // 1 second
    
    // Local storage keys
    STORAGE_KEYS: {
        AUTH_TOKEN: 'khanabanam_auth_token',
        USER_PREFERENCES: 'khanabanam_user_preferences',
        FAVORITE_RECIPES: 'khanabanam_favorite_recipes',
        COOKED_RECIPES: 'khanabanam_cooked_recipes',
    },
    
    // Error messages
    ERRORS: {
        NETWORK_ERROR: 'Network error. Please check your connection.',
        API_ERROR: 'API error. Please try again later.',
        AUTH_ERROR: 'Authentication error. Please log in again.',
        VALIDATION_ERROR: 'Please check your input and try again.',
        NOT_FOUND: 'The requested resource was not found.',
        SERVER_ERROR: 'Server error. Please try again later.',
    },
    
    // Success messages
    SUCCESS: {
        RECIPE_FAVORITED: 'Recipe added to favorites!',
        RECIPE_UNFAVORITED: 'Recipe removed from favorites.',
        RECIPE_COOKED: 'Recipe marked as cooked!',
        PROFILE_UPDATED: 'Profile updated successfully!',
        PREFERENCES_SAVED: 'Preferences saved successfully!',
    },
    
    // UI settings
    UI: {
        ANIMATION_DURATION: 300, // milliseconds
        TOAST_DURATION: 3000, // milliseconds
        LOADING_DELAY: 500, // milliseconds before showing loading state
        INFINITE_SCROLL_THRESHOLD: 100, // pixels from bottom
    },
    
    // Feature flags
    FEATURES: {
        ENABLE_INFINITE_SCROLL: true,
        ENABLE_LAZY_LOADING: true,
        ENABLE_OFFLINE_MODE: false,
        ENABLE_PUSH_NOTIFICATIONS: false,
        ENABLE_SOCIAL_SHARING: true,
    },
};

// Export for use in other modules
if (typeof module !== 'undefined' && module.exports) {
    module.exports = CONFIG;
} else {
    window.CONFIG = CONFIG;
} 
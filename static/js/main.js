// Navigation and Section Management
document.addEventListener('DOMContentLoaded', function() {
    initNavigation();
    initResponseModal();
    console.log('Dashboard initialized');
});

function initNavigation() {
    const navLinks = document.querySelectorAll('.nav-link');
    const sections = document.querySelectorAll('.section');

    navLinks.forEach(link => {
        link.addEventListener('click', function(e) {
            e.preventDefault();
            
            const sectionId = this.dataset.section;
            const pageTitle = this.textContent.trim().split(' ').pop();
            
            // Update active link
            navLinks.forEach(l => l.classList.remove('active'));
            this.classList.add('active');
            
            // Update active section
            sections.forEach(s => s.classList.remove('active'));
            const activeSection = document.getElementById(sectionId);
            if (activeSection) {
                activeSection.classList.add('active');
                document.getElementById('page-title').textContent = this.textContent.trim();
            }
        });
    });

    // Set initial active
    navLinks[0].classList.add('active');
}

function initResponseModal() {
    const modal = document.getElementById('responseModal');
    const closeBtn = document.querySelector('.close');

    closeBtn.addEventListener('click', () => {
        modal.classList.remove('active');
    });

    window.addEventListener('click', (e) => {
        if (e.target === modal) {
            modal.classList.remove('active');
        }
    });
}

// API Testing Functions
async function testEndpoint(url, method = 'GET', data = null) {
    try {
        const options = {
            method: method,
            headers: {
                'Content-Type': 'application/json',
            }
        };

        if (data) {
            options.body = JSON.stringify(data);
        }

        const response = await fetch(url, options);
        const result = await response.json();
        
        showResponse(result, response.status);
    } catch (error) {
        showResponse({ error: error.message }, 'error');
    }
}

function showResponse(data, status) {
    const modal = document.getElementById('responseModal');
    const responseBody = document.getElementById('responseBody');
    
    let statusText = status === 'error' ? 'Error' : `HTTP ${status}`;
    let content = `Status: ${statusText}\n\n`;
    content += JSON.stringify(data, null, 2);
    
    responseBody.textContent = content;
    modal.classList.add('active');
}

// API Helper Functions
const API = {
    async request(endpoint, method = 'GET', data = null, token = null) {
        const options = {
            method: method,
            headers: {
                'Content-Type': 'application/json',
            }
        };

        if (token) {
            options.headers['Authorization'] = `Bearer ${token}`;
        }

        if (data) {
            options.body = JSON.stringify(data);
        }

        try {
            const response = await fetch(endpoint, options);
            return await response.json();
        } catch (error) {
            console.error('API Error:', error);
            return { error: error.message };
        }
    },

    async register(username, email, password) {
        return this.request('/api/auth/register/', 'POST', {
            username,
            email,
            password
        });
    },

    async login(username, password) {
        return this.request('/api/token/', 'POST', {
            username,
            password
        });
    },

    async getProfile(token) {
        return this.request('/api/auth/profile/', 'GET', null, token);
    },

    async getEmotionHistory(token) {
        return this.request('/api/emotions/history/', 'GET', null, token);
    },

    async analyzeEmotion(imageBase64, token) {
        return this.request('/api/emotions/analyze/', 'POST', {
            image_base64: imageBase64
        }, token);
    },

    async getRecipeSuggestions(token) {
        return this.request('/api/recipes/suggestions/', 'GET', null, token);
    },

    async acceptRecipeSuggestion(id, token) {
        return this.request(`/api/recipes/suggestions/${id}/accept/`, 'POST', {}, token);
    },

    async getEatOutOptions(token) {
        return this.request('/api/recipes/eat-out/', 'GET', null, token);
    },

    async getPantryItems(token) {
        return this.request('/api/pantry/items/', 'GET', null, token);
    },

    async addPantryItem(ingredient, quantity, token) {
        return this.request('/api/pantry/items/', 'POST', {
            ingredient,
            quantity
        }, token);
    },

    async getShoppingList(token) {
        return this.request('/api/pantry/shopping-list/', 'GET', null, token);
    },

    async getMealTracking(token) {
        return this.request('/api/nutrition/tracking/', 'GET', null, token);
    },

    async getMealPlans(token) {
        return this.request('/api/nutrition/meal-plans/', 'GET', null, token);
    }
};

// Export for console access
window.API = API;

// Example usage in console:
// API.register('username', 'email@example.com', 'password')
// API.login('username', 'password')
// etc.

console.log('API module loaded. Use window.API to make requests.');
console.log('Available methods: register, login, getProfile, getEmotionHistory, analyzeEmotion, getRecipeSuggestions, etc.');

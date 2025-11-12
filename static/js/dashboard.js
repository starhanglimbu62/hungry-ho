// Dashboard functionality
document.addEventListener('DOMContentLoaded', function() {
    console.log('Dashboard loaded successfully');
    
    // Add smooth scrolling
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({ behavior: 'smooth' });
            }
        });
    });

    // Add click handlers to endpoint cards
    const endpointCards = document.querySelectorAll('.endpoint-card');
    endpointCards.forEach(card => {
        card.addEventListener('mouseenter', function() {
            this.style.transform = 'scale(1.02)';
        });
        card.addEventListener('mouseleave', function() {
            this.style.transform = 'scale(1)';
        });
    });

    // Log available endpoints
    console.log('Available API Endpoints:');
    console.log('- Admin: /admin/');
    console.log('- Auth: /api/auth/');
    console.log('- Emotions: /api/emotions/');
    console.log('- Pantry: /api/pantry/');
    console.log('- Recipes: /api/recipes/');
    console.log('- Nutrition: /api/nutrition/');
    console.log('- Token: /api/token/');
    console.log('- Token Refresh: /api/token/refresh/');
});

// Function to fetch and display API endpoints
async function fetchEndpoints() {
    try {
        const response = await fetch('/');
        const data = await response.json();
        console.log('API Response:', data);
    } catch (error) {
        console.error('Error fetching endpoints:', error);
    }
}

// Function to make API requests with token
async function apiRequest(url, method = 'GET', data = null, token = null) {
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
        const response = await fetch(url, options);
        const result = await response.json();
        return result;
    } catch (error) {
        console.error('API Request Error:', error);
        return null;
    }
}

// Example: Register a new user
async function registerUser(username, email, password) {
    const userData = {
        username: username,
        email: email,
        password: password
    };

    const result = await apiRequest('/api/auth/register/', 'POST', userData);
    console.log('Registration Result:', result);
    return result;
}

// Example: Get authentication token
async function getAuthToken(username, password) {
    const credentials = {
        username: username,
        password: password
    };

    const result = await apiRequest('/api/token/', 'POST', credentials);
    console.log('Token Result:', result);
    return result;
}

// Example: Get user profile
async function getUserProfile(token) {
    const result = await apiRequest('/api/auth/profile/', 'GET', null, token);
    console.log('Profile Result:', result);
    return result;
}

// Export functions for use in console
window.HungryHoAPI = {
    registerUser,
    getAuthToken,
    getUserProfile,
    apiRequest,
    fetchEndpoints
};

console.log('HungryHo API functions available. Use window.HungryHoAPI to access.');

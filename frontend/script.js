// API Configuration
const API_BASE_URL = 'http://localhost:8000';

// DOM Elements
const imageInput = document.getElementById('imageInput');
const fileName = document.getElementById('fileName');
const imagePreview = document.getElementById('imagePreview');
const previewImg = document.getElementById('previewImg');
const analyzeBtn = document.getElementById('analyzeBtn');
const loading = document.getElementById('loading');
const errorMessage = document.getElementById('errorMessage');
const resultsSection = document.getElementById('resultsSection');
const resultsDiv = document.getElementById('results');

// Store selected file
let selectedFile = null;

// Handle file selection
imageInput.addEventListener('change', (event) => {
    const file = event.target.files[0];
    
    if (file) {
        selectedFile = file;
        fileName.textContent = file.name;
        
        // Show image preview
        const reader = new FileReader();
        reader.onload = (e) => {
            previewImg.src = e.target.result;
            imagePreview.style.display = 'block';
            analyzeBtn.disabled = false;
        };
        reader.readAsDataURL(file);
        
        // Hide previous results and errors
        hideError();
        hideResults();
    } else {
        resetUI();
    }
});

// Handle analyze button click
analyzeBtn.addEventListener('click', async () => {
    if (!selectedFile) {
        showError('Please select an image first.');
        return;
    }
    
    // Validate file type
    const validTypes = ['image/jpeg', 'image/jpg', 'image/png', 'image/bmp', 'image/gif'];
    if (!validTypes.includes(selectedFile.type)) {
        showError('Invalid file type. Please upload a valid image (JPG, PNG, BMP, or GIF).');
        return;
    }
    
    // Validate file size (10MB max)
    const maxSize = 10 * 1024 * 1024;
    if (selectedFile.size > maxSize) {
        showError('File is too large. Maximum size is 10MB.');
        return;
    }
    
    await analyzeImage();
});

// Analyze image function
async function analyzeImage() {
    try {
        // Show loading, hide results and errors
        showLoading();
        hideError();
        hideResults();
        analyzeBtn.disabled = true;
        
        // Create FormData
        const formData = new FormData();
        formData.append('file', selectedFile);
        
        // Send request to backend
        const response = await fetch(`${API_BASE_URL}/analyze`, {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        
        if (response.ok) {
            displayResults(data);
        } else {
            showError(`Error: ${data.message || 'Failed to analyze image'}`);
        }
        
    } catch (error) {
        console.error('Error:', error);
        showError(`Network error: ${error.message}. Make sure the backend is running on ${API_BASE_URL}`);
    } finally {
        hideLoading();
        analyzeBtn.disabled = false;
    }
}

// Display results
function displayResults(data) {
    resultsDiv.textContent = JSON.stringify(data, null, 2);
    resultsSection.style.display = 'block';
    
    // Scroll to results
    resultsSection.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

// Show loading indicator
function showLoading() {
    loading.style.display = 'block';
}

// Hide loading indicator
function hideLoading() {
    loading.style.display = 'none';
}

// Show error message
function showError(message) {
    errorMessage.textContent = message;
    errorMessage.style.display = 'block';
}

// Hide error message
function hideError() {
    errorMessage.style.display = 'none';
    errorMessage.textContent = '';
}

// Hide results
function hideResults() {
    resultsSection.style.display = 'none';
    resultsDiv.textContent = '';
}

// Reset UI
function resetUI() {
    selectedFile = null;
    fileName.textContent = 'No file chosen';
    imagePreview.style.display = 'none';
    previewImg.src = '';
    analyzeBtn.disabled = true;
    hideError();
    hideResults();
}

// Check backend health on load
async function checkBackendHealth() {
    try {
        const response = await fetch(`${API_BASE_URL}/health`);
        if (response.ok) {
            console.log('✅ Backend is running');
        }
    } catch (error) {
        console.warn('⚠️ Backend is not reachable. Please start the backend server.');
        showError('Backend server is not running. Please start it with: uvicorn app.main:app --reload');
    }
}

// Initialize
checkBackendHealth();

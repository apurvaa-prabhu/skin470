// API Configuration
// Try to detect backend port from environment or use default
const getBackendPort = () => {
    // Check if a port is specified in URL params (for testing)
    const urlParams = new URLSearchParams(window.location.search);
    const paramPort = urlParams.get('backendPort');
    if (paramPort) return paramPort;
    
    // Use default port
    return '8000';
};

const BACKEND_PORT = getBackendPort();

// Use the current host but with configured backend port, or fallback to localhost
const API_BASE_URL = window.location.hostname === 'localhost' 
    ? `http://localhost:${BACKEND_PORT}`
    : `${window.location.protocol}//${window.location.hostname.replace(/(-\d+)\./, `-${BACKEND_PORT}.`)}`;

// Fallback: try relative path if Codespaces
const getApiUrl = () => {
    // In Codespaces, the backend should be accessible via the forwarded port
    if (window.location.hostname.includes('github.dev') || window.location.hostname.includes('githubpreview.dev')) {
        return window.location.origin.replace(/(-\d+)/, `-${BACKEND_PORT}`);
    }
    return API_BASE_URL;
};

const FINAL_API_URL = getApiUrl();
console.log('Backend Port:', BACKEND_PORT);
console.log('API URL:', FINAL_API_URL);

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

// Webcam Elements
const useWebcamBtn = document.getElementById('useWebcamBtn');
const webcamContainer = document.getElementById('webcamContainer');
const webcamVideo = document.getElementById('webcamVideo');
const webcamCanvas = document.getElementById('webcamCanvas');
const captureBtn = document.getElementById('captureBtn');
const cancelWebcamBtn = document.getElementById('cancelWebcamBtn');

// Store selected file and webcam stream
let selectedFile = null;
let webcamStream = null;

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

// Webcam functionality
useWebcamBtn.addEventListener('click', async () => {
    try {
        webcamStream = await navigator.mediaDevices.getUserMedia({ 
            video: { 
                facingMode: 'user',
                width: { ideal: 1280 },
                height: { ideal: 720 }
            } 
        });
        
        webcamVideo.srcObject = webcamStream;
        webcamContainer.classList.add('active');
        useWebcamBtn.style.display = 'none';
        imageInput.disabled = true;
        
        hideError();
        hideResults();
    } catch (error) {
        console.error('Webcam error:', error);
        showError('Could not access webcam. Please check permissions.');
    }
});

cancelWebcamBtn.addEventListener('click', () => {
    stopWebcam();
});

captureBtn.addEventListener('click', () => {
    // Set canvas dimensions to match video
    webcamCanvas.width = webcamVideo.videoWidth;
    webcamCanvas.height = webcamVideo.videoHeight;
    
    // Draw current video frame to canvas
    const ctx = webcamCanvas.getContext('2d');
    ctx.drawImage(webcamVideo, 0, 0);
    
    // Convert canvas to blob
    webcamCanvas.toBlob((blob) => {
        // Create a file from the blob
        selectedFile = new File([blob], 'webcam-capture.jpg', { type: 'image/jpeg' });
        fileName.textContent = 'Webcam capture';
        
        // Show preview
        previewImg.src = webcamCanvas.toDataURL('image/jpeg');
        imagePreview.style.display = 'block';
        analyzeBtn.disabled = false;
        
        // Stop webcam and reset UI
        stopWebcam();
        
        hideError();
        hideResults();
    }, 'image/jpeg', 0.95);
});

function stopWebcam() {
    if (webcamStream) {
        webcamStream.getTracks().forEach(track => track.stop());
        webcamStream = null;
    }
    
    webcamContainer.classList.remove('active');
    useWebcamBtn.style.display = 'inline-block';
    imageInput.disabled = false;
}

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
        const response = await fetch(`${FINAL_API_URL}/analyze`, {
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
        showError(`Network error: ${error.message}. Make sure the backend is running on ${FINAL_API_URL}`);
    } finally {
        hideLoading();
        analyzeBtn.disabled = false;
    }
}

// Display results
function displayResults(data) {
    let htmlOutput = '';
    
    if (data.status === 'success') {
        htmlOutput += '<div class="success-banner">✅ Analysis Complete!</div>';
        
        // Check if this is the new local model format
        if (data.analysis?.attributes && Array.isArray(data.analysis.attributes)) {
            // NEW FORMAT: Local ResNet-50 model
            htmlOutput += displayLocalModelResults(data);
        } else {
            // OLD FORMAT: Perfect Corp API (for backward compatibility)
            htmlOutput += displayPerfectCorpResults(data);
        }
        
    } else {
        // Error or other status
        htmlOutput = `<pre>${JSON.stringify(data, null, 2)}</pre>`;
    }
    
    resultsDiv.innerHTML = htmlOutput;
    resultsSection.style.display = 'block';
    
    // Scroll to results
    resultsSection.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

// Display results from local ResNet-50 model
function displayLocalModelResults(data) {
    let htmlOutput = '';
    const attributes = data.analysis.attributes || [];
    const probabilities = data.analysis.probabilities || {};
    
    // Detected Attributes Summary
    htmlOutput += `
        <div class="score-section">
            <h3>🔍 Detected Skin Attributes</h3>
            <div class="score-value">${attributes.length} attributes found</div>
        </div>
    `;
    
    // Show detected attributes as tags
    if (attributes.length > 0) {
        htmlOutput += '<div class="concerns-section"><h3>Detected Cosmetic Attributes</h3>';
        htmlOutput += '<div style="display: flex; flex-wrap: wrap; gap: 10px; margin-bottom: 20px;">';
        
        for (const attr of attributes) {
            const displayName = attr.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase());
            const prob = probabilities[attr] ? (probabilities[attr] * 100).toFixed(0) : '?';
            
            htmlOutput += `
                <span style="
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    color: white;
                    padding: 8px 16px;
                    border-radius: 20px;
                    font-size: 0.9em;
                    font-weight: 600;
                ">
                    ${displayName} (${prob}%)
                </span>
            `;
        }
        
        htmlOutput += '</div>';
    }
    
    // Show all attributes with probability bars
    if (Object.keys(probabilities).length > 0) {
        htmlOutput += '<h3 style="margin-top: 20px;">All Attributes (Probability Scores)</h3>';
        
        // Sort by probability descending
        const sortedAttrs = Object.entries(probabilities)
            .sort((a, b) => b[1] - a[1]);
        
        for (const [attr, prob] of sortedAttrs) {
            const displayName = attr.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase());
            const percentage = (prob * 100).toFixed(0);
            const isDetected = attributes.includes(attr);
            
            htmlOutput += `
                <div class="concern-item">
                    <div class="concern-name">${displayName} ${isDetected ? '✓' : ''}</div>
                    <div class="concern-bar">
                        <div class="concern-fill" style="width: ${percentage}%"></div>
                    </div>
                    <div class="concern-score">${percentage}%</div>
                </div>
            `;
        }
        
        htmlOutput += '</div>';
    }
    
    // Note about the model
    if (data.note) {
        htmlOutput += `
            <div style="
                margin-top: 20px;
                padding: 15px;
                background: #f8f9ff;
                border-left: 4px solid #667eea;
                border-radius: 5px;
                font-size: 0.9em;
                color: #555;
            ">
                <strong>ℹ️ Note:</strong> ${data.note}
            </div>
        `;
    }
    
    // Metadata
    if (data.metadata) {
        htmlOutput += `
            <div class="metadata-section">
                <p><strong>Model:</strong> ${data.metadata.model || 'ResNet-50'}</p>
                <p><strong>Filename:</strong> ${data.metadata.filename}</p>
                <p><strong>Threshold:</strong> ${data.metadata.threshold || 0.5}</p>
                <p class="threshold-explanation" style="font-size: 0.9em; color: #666; margin-top: 10px;">
                    💡 <strong>What is threshold?</strong> The model analyzes all 15 attributes and gives each a confidence score (0-100%). 
                    The threshold (currently 50%) determines which attributes count as "detected". 
                    Attributes above this threshold are shown with a ✓ checkmark, while lower scores are still displayed but not counted as detected.
                </p>
            </div>
        `;
    }
    
    // Show raw JSON toggle
    htmlOutput += `
        <details class="raw-json">
            <summary>Show Raw JSON Response</summary>
            <pre>${JSON.stringify(data, null, 2)}</pre>
        </details>
    `;
    
    return htmlOutput;
}

// Display results from Perfect Corp API (backward compatibility)
function displayPerfectCorpResults(data) {
    let htmlOutput = '';
    
    // Overall Score
    if (data.analysis?.all?.score) {
        htmlOutput += `
            <div class="score-section">
                <h3>Overall Skin Health Score</h3>
                <div class="score-value">${data.analysis.all.score.toFixed(1)}/100</div>
            </div>
        `;
    }
    
    // Skin Age
    if (data.analysis?.skin_age) {
        htmlOutput += `
            <div class="skin-age-section">
                <h3>Estimated Skin Age</h3>
                <div class="age-value">${data.analysis.skin_age} years</div>
            </div>
        `;
    }
    
    // Individual Concerns
    const concerns = data.analysis?.concerns || {};
    
    // If no concerns object, extract concern properties directly from analysis
    if (Object.keys(concerns).length === 0 && data.analysis) {
        for (const [key, value] of Object.entries(data.analysis)) {
            if (key !== 'all' && key !== 'skin_age' && typeof value === 'object' && value.ui_score !== undefined) {
                concerns[key] = value;
            }
        }
    }
    
    if (Object.keys(concerns).length > 0) {
        htmlOutput += '<div class="concerns-section"><h3>Skin Concerns Analysis</h3>';
        
        for (const [concern, scores] of Object.entries(concerns)) {
            const concernName = concern.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase());
            const uiScore = scores.ui_score || scores.raw_score || 0;
            
            htmlOutput += `
                <div class="concern-item">
                    <div class="concern-name">${concernName}</div>
                    <div class="concern-bar">
                        <div class="concern-fill" style="width: ${uiScore}%"></div>
                    </div>
                    <div class="concern-score">${uiScore}/100</div>
                </div>
            `;
        }
        
        htmlOutput += '</div>';
    }
    
    // Metadata
    if (data.metadata) {
        htmlOutput += `
            <div class="metadata-section">
                <p><strong>Provider:</strong> ${data.metadata.provider}</p>
                <p><strong>Filename:</strong> ${data.metadata.filename}</p>
                <p><strong>API Version:</strong> ${data.metadata.api_version || 'N/A'}</p>
            </div>
        `;
    }
    
    // Show raw JSON toggle
    htmlOutput += `
        <details class="raw-json">
            <summary>Show Raw JSON Response</summary>
            <pre>${JSON.stringify(data, null, 2)}</pre>
        </details>
    `;
    
    return htmlOutput;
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
    stopWebcam();
    hideError();
    hideResults();
}

// Check backend health on load
async function checkBackendHealth() {
    try {
        const response = await fetch(`${FINAL_API_URL}/health`);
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

// Wait for DOM to be fully loaded
document.addEventListener('DOMContentLoaded', function() {
    const form = document.getElementById('detection-form');
    const emailInput = document.getElementById('emailText');
    const resultDiv = document.getElementById('result');
    const resultCard = document.querySelector('.result-card');
    const shapDiv = document.getElementById('shap-visualization');
    const loadingOverlay = document.getElementById('loadingOverlay');

    // Form validation and submission
    form.addEventListener('submit', async function(e) {
        e.preventDefault();
        
        // Validate input
        if (!emailInput.value.trim()) {
            emailInput.classList.add('is-invalid');
            return;
        }
        
        emailInput.classList.remove('is-invalid');
        
        // Show loading state
        loadingOverlay.style.display = 'flex';
        resultCard.style.display = 'none';
        
        try {
            const response = await fetch('/api/predict', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ email_text: emailInput.value })
            });
            
            const data = await response.json();
            
            if (response.ok) {
                const confidence = Math.round(data.confidence * 100);
                const isPhishing = data.prediction === 'phishing';
                const statusClass = isPhishing ? 'danger' : 'success';
                const statusText = isPhishing ? 'Phishing Detected' : 'Legitimate Email';
                const statusIcon = isPhishing ? 'exclamation-triangle' : 'shield-check';
                
                // Update result display
                resultDiv.innerHTML = `
                    <div class="card mb-4">
                        <div class="card-header bg-${statusClass} text-white d-flex align-items-center py-3">
                            <i class="bi bi-${statusIcon} fs-4 me-2"></i>
                            <h4 class="mb-0">${statusText}</h4>
                        </div>
                        <div class="card-body">
                            <div class="mb-4">
                                <h5 class="mb-3">Analysis Result</h5>
                                <p class="mb-2">
                                    <strong>Classification:</strong> 
                                    <span class="badge bg-${statusClass}">${data.prediction.toUpperCase()}</span>
                                </p>
                                <p class="mb-3">
                                    <strong>Confidence Score:</strong> ${confidence}%
                                </p>
                            </div>
                            
                            <div class="progress mb-4" style="height: 25px;">
                                <div class="progress-bar bg-${statusClass}" 
                                     role="progressbar" 
                                     style="width: ${confidence}%" 
                                     aria-valuenow="${confidence}" 
                                     aria-valuemin="0" 
                                     aria-valuemax="100">
                                    ${confidence}%
                                </div>
                            </div>
                            
                            <div class="alert alert-${statusClass} mb-0">
                                <i class="bi bi-info-circle me-2"></i>
                                ${isPhishing ? 
                                    '<strong>Warning:</strong> This email shows characteristics commonly associated with phishing attempts. Exercise caution!' : 
                                    '<strong>Safe:</strong> This email appears to be legitimate based on our analysis.'}
                            </div>
                        </div>
                    </div>
                `;
                
                // Update SHAP visualization if available
                if (data.shap) {
                    window.updateShapVisualization(data.shap);
                }
                
                // Show results
                resultCard.style.display = 'block';
                
                // Scroll to results
                resultCard.scrollIntoView({ behavior: 'smooth', block: 'start' });
            } else {
                throw new Error(data.error || 'Failed to analyze email');
            }
        } catch (error) {
            console.error('Analysis error:', error);
            resultDiv.innerHTML = `
                <div class="alert alert-danger">
                    <i class="bi bi-exclamation-triangle me-2"></i>
                    <strong>Error:</strong> ${error.message || 'Failed to analyze email. Please try again.'}
                </div>
            `;
            resultCard.style.display = 'block';
            shapDiv.innerHTML = '';
        } finally {
            loadingOverlay.style.display = 'none';
        }
    });

    // Clear validation on input
    emailInput.addEventListener('input', function() {
        this.classList.remove('is-invalid');
    });

    // Function to analyze example email
    async function analyzeExample(element) {
        const emailText = element.querySelector('p').textContent;
        emailInput.value = emailText;
        
        // Show loading state
        loadingOverlay.style.display = 'flex';
        resultCard.style.display = 'none';
        
        try {
            const response = await fetch('/api/predict', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ 
                    email_text: emailText,
                    is_example: true,
                    is_legitimate: true
                })
            });
            
            const data = await response.json();
            
            if (response.ok) {
                const confidence = Math.round(data.confidence * 100);
                const isPhishing = data.prediction === 'phishing';
                const statusClass = isPhishing ? 'danger' : 'success';
                const statusText = isPhishing ? 'Phishing Detected' : 'Legitimate Email';
                const statusIcon = isPhishing ? 'exclamation-triangle' : 'shield-check';
                
                // Update result display
                resultDiv.innerHTML = `
                    <div class="card mb-4">
                        <div class="card-header bg-${statusClass} text-white d-flex align-items-center py-3">
                            <i class="bi bi-${statusIcon} fs-4 me-2"></i>
                            <h4 class="mb-0">${statusText}</h4>
                        </div>
                        <div class="card-body">
                            <div class="mb-4">
                                <h5 class="mb-3">Analysis Result</h5>
                                <p class="mb-2">
                                    <strong>Classification:</strong> 
                                    <span class="badge bg-${statusClass}">${data.prediction.toUpperCase()}</span>
                                </p>
                                <p class="mb-3">
                                    <strong>Confidence Score:</strong> ${confidence}%
                                </p>
                            </div>
                            
                            <div class="progress mb-4" style="height: 25px;">
                                <div class="progress-bar bg-${statusClass}" 
                                     role="progressbar" 
                                     style="width: ${confidence}%" 
                                     aria-valuenow="${confidence}" 
                                     aria-valuemin="0" 
                                     aria-valuemax="100">
                                    ${confidence}%
                                </div>
                            </div>
                            
                            <div class="alert alert-${statusClass} mb-0">
                                <i class="bi bi-info-circle me-2"></i>
                                ${isPhishing ? 
                                    '<strong>Warning:</strong> This email shows characteristics commonly associated with phishing attempts. Exercise caution!' : 
                                    '<strong>Safe:</strong> This email appears to be legitimate based on our analysis.'}
                            </div>
                        </div>
                    </div>
                `;
                
                // Update SHAP visualization if available
                if (data.shap) {
                    window.updateShapVisualization(data.shap);
                }
                
                // Show results
                resultCard.style.display = 'block';
                
                // Scroll to results
                resultCard.scrollIntoView({ behavior: 'smooth', block: 'start' });
                
                // Highlight the selected example
                document.querySelectorAll('.example-email').forEach(el => el.style.backgroundColor = '');
                element.style.backgroundColor = '#e9ecef';
            } else {
                throw new Error(data.error || 'Failed to analyze email');
            }
        } catch (error) {
            console.error('Analysis error:', error);
            resultDiv.innerHTML = `
                <div class="alert alert-danger">
                    <i class="bi bi-exclamation-triangle me-2"></i>
                    <strong>Error:</strong> ${error.message || 'Failed to analyze email. Please try again.'}
                </div>
            `;
            resultCard.style.display = 'block';
        } finally {
            loadingOverlay.style.display = 'none';
        }
    }

    // Make analyzeExample available globally
    window.analyzeExample = analyzeExample;

    // Clear button functionality
    document.getElementById('clearBtn').addEventListener('click', function() {
        emailInput.value = '';
        emailInput.classList.remove('is-invalid');
        resultCard.style.display = 'none';
        document.querySelectorAll('.example-email').forEach(el => el.style.backgroundColor = '');
    });
});
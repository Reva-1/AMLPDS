// Function to update SHAP visualization
window.updateShapVisualization = function(shapData) {
    const shapDiv = document.getElementById('shap-visualization');
    if (!shapDiv) return;

    // Clear previous visualization
    shapDiv.innerHTML = '';

    if (!shapData || !shapData.values || shapData.values.length === 0) {
        shapDiv.innerHTML = '<div class="alert alert-warning">No SHAP explanation available</div>';
        return;
    }

    // Create title
    const title = document.createElement('h5');
    title.className = 'mb-3';
    title.textContent = 'Feature Importance Visualization';
    shapDiv.appendChild(title);

    // Get the values, tokens, and colors
    const values = shapData.values;
    const tokens = shapData.data;
    const baseValue = shapData.base_value || 0.5;
    const positiveColor = shapData.positive_color || '#198754';  // Bootstrap success color
    const negativeColor = shapData.negative_color || '#dc3545';  // Bootstrap danger color

    // Create a container for the bars
    const container = document.createElement('div');
    container.className = 'shap-bars';
    container.style.width = '100%';
    container.style.marginBottom = '20px';

    // Calculate maximum absolute value for scaling
    const maxAbsValue = Math.max(...values.map(Math.abs));

    // Create and append bars
    values.forEach((value, i) => {
        if (i >= tokens.length) return;

        // Create bar container
        const barContainer = document.createElement('div');
        barContainer.className = 'shap-bar-container mb-2';
        barContainer.style.display = 'flex';
        barContainer.style.alignItems = 'center';
        barContainer.style.height = '30px';

        // Token label
        const label = document.createElement('div');
        label.className = 'shap-label';
        label.style.width = '120px';
        label.style.paddingRight = '10px';
        label.style.textAlign = 'right';
        label.style.overflow = 'hidden';
        label.style.textOverflow = 'ellipsis';
        label.style.whiteSpace = 'nowrap';
        label.textContent = tokens[i];
        label.title = tokens[i];  // For tooltip on hover

        // Bar wrapper for centering
        const barWrapper = document.createElement('div');
        barWrapper.className = 'shap-bar-wrapper';
        barWrapper.style.flex = '1';
        barWrapper.style.display = 'flex';
        barWrapper.style.alignItems = 'center';
        barWrapper.style.padding = '0 10px';

        // The actual bar
        const bar = document.createElement('div');
        bar.className = 'shap-bar';
        bar.style.height = '20px';
        bar.style.transition = 'width 0.3s ease';
        bar.style.borderRadius = '4px';

        // Calculate bar width and position
        const widthPercent = (Math.abs(value) / maxAbsValue) * 100;
        bar.style.width = `${widthPercent}%`;
        bar.style.backgroundColor = value > 0 ? positiveColor : negativeColor;

        // Value label
        const valueLabel = document.createElement('div');
        valueLabel.className = 'shap-value';
        valueLabel.style.width = '60px';
        valueLabel.style.paddingLeft = '10px';
        valueLabel.textContent = value.toFixed(3);

        // Assemble the bar component
        barWrapper.appendChild(bar);
        barContainer.appendChild(label);
        barContainer.appendChild(barWrapper);
        barContainer.appendChild(valueLabel);
        container.appendChild(barContainer);
    });

    shapDiv.appendChild(container);

    // Add legend
    const legend = document.createElement('div');
    legend.className = 'shap-legend mt-3';
    legend.innerHTML = `
        <div class="d-flex justify-content-center align-items-center">
            <div class="me-4">
                <span class="badge bg-danger me-1">&nbsp;</span>
                <small>Indicates Phishing</small>
            </div>
            <div>
                <span class="badge bg-success me-1">&nbsp;</span>
                <small>Indicates Legitimate</small>
            </div>
        </div>
    `;
    shapDiv.appendChild(legend);
};

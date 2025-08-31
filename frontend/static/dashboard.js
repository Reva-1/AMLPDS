window.onload = function() {
    let rows = Array.from(document.querySelectorAll("#histTable tbody tr"));
    let searchInput = document.getElementById("searchInput");
    searchInput.oninput = function() {
        let val = this.value.toLowerCase();
        rows.forEach(tr => {
            tr.style.display = tr.innerText.toLowerCase().includes(val) ? "" : "none";
        });
    };
    // Plotly chart for predictions
    let predCounts = { phishing: 0, legitimate: 0 };
    rows.forEach(tr => {
        let pred = tr.children[1].innerText;
        if (predCounts[pred] !== undefined) predCounts[pred]++;
    });
    Plotly.newPlot('chart', [{
        x: Object.keys(predCounts),
        y: Object.values(predCounts),
        type: 'bar',
        marker: { color: ['#ff3355', '#33ffbb'] }
    }], { title: 'Prediction Distribution', paper_bgcolor:'rgba(0,0,0,0)', font:{color:'#fff'} });
};
window.viewShap = function(shapJson) {
    document.getElementById('shapModal').style.display = "block";
    Plotly.newPlot('shapPlot', [{
        y: shapJson[0],
        type: 'bar',
        marker:{color:'#00ffe7'}
    }], { title: 'SHAP Values', paper_bgcolor:'rgba(0,0,0,0)', font:{color:'#fff'} });
};
window.closeShap = function() { document.getElementById('shapModal').style.display = "none"; }

// Email details modal functionality
function showDetails(emailText, shapData) {
    const modal = new bootstrap.Modal(document.getElementById('emailDetailsModal'));
    document.getElementById('modalEmailContent').textContent = emailText;
    
    if (shapData) {
        window.updateShapVisualization(shapData, 'modalShapVisualization');
    } else {
        document.getElementById('modalShapVisualization').innerHTML = 
            '<div class="alert alert-info">No SHAP analysis available for this email.</div>';
    }
    
    modal.show();
}

// Table search and filter functionality
document.addEventListener('DOMContentLoaded', function() {
    const searchInput = document.getElementById('emailSearch');
    const filterSelect = document.getElementById('filterType');
    const tableBody = document.querySelector('table tbody');
    const rows = Array.from(tableBody.getElementsByTagName('tr'));

    function filterTable() {
        const searchTerm = searchInput.value.toLowerCase();
        const filterType = filterSelect.value;

        rows.forEach(row => {
            const emailContent = row.cells[0].textContent.toLowerCase();
            const detectionType = row.cells[1].textContent.toLowerCase();
            
            const matchesSearch = emailContent.includes(searchTerm);
            const matchesFilter = filterType === 'all' || detectionType.includes(filterType);
            
            row.style.display = matchesSearch && matchesFilter ? '' : 'none';
        });
    }

    searchInput.addEventListener('input', filterTable);
    filterSelect.addEventListener('change', filterTable);
});
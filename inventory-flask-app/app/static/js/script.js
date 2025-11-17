// Inventory Management System - JavaScript Functions

// Auto-dismiss alerts after 5 seconds
document.addEventListener('DOMContentLoaded', function() {
    // Auto-dismiss alerts
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(alert => {
        setTimeout(() => {
            const bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        }, 5000);
    });

    // Enable tooltips
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    const tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });

    // Enable popovers
    const popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'));
    const popoverList = popoverTriggerList.map(function (popoverTriggerEl) {
        return new bootstrap.Popover(popoverTriggerEl);
    });
});

// Form validation enhancement
function validateForm(formId) {
    const form = document.getElementById(formId);
    const inputs = form.querySelectorAll('input[required], select[required], textarea[required]');
    
    let isValid = true;
    inputs.forEach(input => {
        if (!input.value.trim()) {
            input.classList.add('is-invalid');
            isValid = false;
        } else {
            input.classList.remove('is-invalid');
        }
    });
    
    return isValid;
}

// Number formatting
function formatCurrency(amount) {
    return new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: 'USD'
    }).format(amount);
}

// Stock level indicator
function getStockLevelClass(quantity, minStock) {
    if (quantity === 0) return 'bg-danger';
    if (quantity <= minStock) return 'bg-warning';
    if (quantity <= minStock * 2) return 'bg-info';
    return 'bg-success';
}

// Search functionality for tables
function setupTableSearch(tableId, searchInputId) {
    const searchInput = document.getElementById(searchInputId);
    const table = document.getElementById(tableId);
    
    if (searchInput && table) {
        searchInput.addEventListener('input', function() {
            const filter = this.value.toLowerCase();
            const rows = table.getElementsByTagName('tbody')[0].getElementsByTagName('tr');
            
            for (let i = 0; i < rows.length; i++) {
                const cells = rows[i].getElementsByTagName('td');
                let found = false;
                
                for (let j = 0; j < cells.length; j++) {
                    const cellText = cells[j].textContent || cells[j].innerText;
                    if (cellText.toLowerCase().indexOf(filter) > -1) {
                        found = true;
                        break;
                    }
                }
                
                rows[i].style.display = found ? '' : 'none';
            }
        });
    }
}

// Confirmation for delete actions
function confirmDelete(message = 'Are you sure you want to delete this item?') {
    return confirm(message);
}

// Auto-calculate totals in sales and purchase forms
function setupAutoCalculate() {
    const quantityInputs = document.querySelectorAll('input[name="quantity"]');
    const priceInputs = document.querySelectorAll('input[name="sale_price"], input[name="purchase_price"]');
    
    const calculateTotal = function() {
        const quantity = parseFloat(document.querySelector('input[name="quantity"]').value) || 0;
        const price = parseFloat(document.querySelector('input[name="sale_price"], input[name="purchase_price"]').value) || 0;
        const total = quantity * price;
        
        const totalInput = document.querySelector('input[name="total_amount"], input[name="total_cost"]');
        if (totalInput) {
            totalInput.value = total.toFixed(2);
        }
    };
    
    quantityInputs.forEach(input => input.addEventListener('input', calculateTotal));
    priceInputs.forEach(input => input.addEventListener('input', calculateTotal));
}

// Initialize when document is ready
document.addEventListener('DOMContentLoaded', function() {
    setupAutoCalculate();
    
    // Initialize all table searches
    const tables = document.querySelectorAll('table[data-searchable="true"]');
    tables.forEach((table, index) => {
        const tableId = table.id || `table-${index}`;
        table.id = tableId;
        
        // Create search input if it doesn't exist
        if (!document.getElementById(`search-${tableId}`)) {
            const searchHtml = `
                <div class="row mb-3">
                    <div class="col-md-4">
                        <input type="text" class="form-control" id="search-${tableId}" placeholder="Search...">
                    </div>
                </div>
            `;
            table.insertAdjacentHTML('beforebegin', searchHtml);
        }
        
        setupTableSearch(tableId, `search-${tableId}`);
    });
});

// Export data functionality
function exportTableToCSV(tableId, filename) {
    const table = document.getElementById(tableId);
    const rows = table.querySelectorAll('tr');
    const csv = [];
    
    for (let i = 0; i < rows.length; i++) {
        const row = [], cols = rows[i].querySelectorAll('td, th');
        
        for (let j = 0; j < cols.length; j++) {
            // Clean and escape data
            let data = cols[j].innerText.replace(/(\r\n|\n|\r)/gm, '').replace(/(\s\s)/gm, ' ');
            data = data.replace(/"/g, '""');
            row.push('"' + data + '"');
        }
        
        csv.push(row.join(','));
    }
    
    // Download CSV file
    const csvString = csv.join('\n');
    const blob = new Blob([csvString], { type: 'text/csv' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    
    a.setAttribute('hidden', '');
    a.setAttribute('href', url);
    a.setAttribute('download', filename + '.csv');
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
}

// Real-time stock updates
function updateStockLevel(productId, newQuantity) {
    fetch('/api/update-stock', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            product_id: productId,
            quantity: newQuantity
        })
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            showNotification('Stock updated successfully!', 'success');
        } else {
            showNotification('Error updating stock: ' + data.message, 'error');
        }
    })
    .catch(error => {
        console.error('Error:', error);
        showNotification('Error updating stock', 'error');
    });
}

// Notification system
function showNotification(message, type = 'info') {
    const alertClass = {
        'success': 'alert-success',
        'error': 'alert-danger',
        'warning': 'alert-warning',
        'info': 'alert-info'
    }[type] || 'alert-info';
    
    const notification = document.createElement('div');
    notification.className = `alert ${alertClass} alert-dismissible fade show`;
    notification.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    // Add to page
    const container = document.querySelector('.container');
    container.insertBefore(notification, container.firstChild);
    
    // Auto remove after 5 seconds
    setTimeout(() => {
        if (notification.parentNode) {
            notification.remove();
        }
    }, 5000);
}

// Dashboard charts (placeholder for future implementation)
function initializeCharts() {
    // This would be implemented with Chart.js or similar library
    console.log('Charts would be initialized here');
}
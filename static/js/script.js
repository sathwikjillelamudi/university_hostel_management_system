// Custom JavaScript for Hostel Management System

document.addEventListener('DOMContentLoaded', function() {
    // Initialize tooltips
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });

    // Auto-hide alerts after 5 seconds
    setTimeout(function() {
        var alerts = document.querySelectorAll('.alert');
        alerts.forEach(function(alert) {
            var bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        });
    }, 5000);

    // Confirm delete actions
    document.addEventListener('click', function(e) {
        if (e.target.classList.contains('delete-btn') || e.target.closest('.delete-btn')) {
            e.preventDefault();
            var link = e.target.classList.contains('delete-btn') ? e.target : e.target.closest('.delete-btn');
            var itemName = link.getAttribute('data-item-name') || 'item';

            if (confirm('Are you sure you want to delete this ' + itemName + '? This action cannot be undone.')) {
                window.location.href = link.getAttribute('href');
            }
        }
    });

    // Form validation
    var forms = document.querySelectorAll('.needs-validation');
    Array.prototype.slice.call(forms).forEach(function(form) {
        form.addEventListener('submit', function(event) {
            if (!form.checkValidity()) {
                event.preventDefault();
                event.stopPropagation();
            }
            form.classList.add('was-validated');
        }, false);
    });

    // Loading state for forms
    document.addEventListener('submit', function(e) {
        var form = e.target;
        if (form.tagName === 'FORM') {
            var submitBtn = form.querySelector('button[type="submit"]');
            if (submitBtn) {
                submitBtn.classList.add('btn-loading');
                submitBtn.disabled = true;
            }
        }
    });

    // Search functionality
    var searchInputs = document.querySelectorAll('.search-input');
    searchInputs.forEach(function(input) {
        input.addEventListener('input', function() {
            var searchTerm = this.value.toLowerCase();
            var table = this.closest('.card-body').querySelector('table');
            if (table) {
                var rows = table.querySelectorAll('tbody tr');
                rows.forEach(function(row) {
                    var text = row.textContent.toLowerCase();
                    if (text.includes(searchTerm)) {
                        row.style.display = '';
                    } else {
                        row.style.display = 'none';
                    }
                });
            }
        });
    });

    // Date picker initialization (if using native date inputs)
    var dateInputs = document.querySelectorAll('input[type="date"]');
    dateInputs.forEach(function(input) {
        input.addEventListener('change', function() {
            // Validate date is not in future for birth dates
            if (this.classList.contains('birth-date')) {
                var selectedDate = new Date(this.value);
                var today = new Date();
                if (selectedDate > today) {
                    alert('Birth date cannot be in the future.');
                    this.value = '';
                }
            }
        });
    });

    // Auto-generate student ID
    var nameInput = document.getElementById('name');
    var studentIdInput = document.getElementById('student_id');
    if (nameInput && studentIdInput) {
        nameInput.addEventListener('input', function() {
            if (!studentIdInput.value) {
                var name = this.value.trim();
                if (name.length >= 3) {
                    var prefix = name.substring(0, 3).toUpperCase();
                    var randomNum = Math.floor(Math.random() * 900) + 100;
                    studentIdInput.value = prefix + randomNum;
                }
            }
        });
    }

    // Room capacity validation
    var capacityInput = document.getElementById('capacity');
    if (capacityInput) {
        capacityInput.addEventListener('change', function() {
            var capacity = parseInt(this.value);
            if (capacity < 1 || capacity > 10) {
                alert('Room capacity must be between 1 and 10.');
                this.value = 1;
            }
        });
    }

    // Payment amount validation
    var amountInput = document.getElementById('amount');
    if (amountInput) {
        amountInput.addEventListener('change', function() {
            var amount = parseFloat(this.value);
            if (amount <= 0) {
                alert('Payment amount must be greater than 0.');
                this.value = '';
            }
        });
    }

    // Dynamic form fields for allocations
    var studentSelect = document.getElementById('student_id');
    var roomSelect = document.getElementById('room_id');
    if (studentSelect && roomSelect) {
        studentSelect.addEventListener('change', function() {
            // Could add AJAX call to check student allocation status
            console.log('Student selected:', this.value);
        });

        roomSelect.addEventListener('change', function() {
            // Could add AJAX call to check room availability
            console.log('Room selected:', this.value);
        });
    }

    // Export functionality
    var exportButtons = document.querySelectorAll('.export-btn');
    exportButtons.forEach(function(btn) {
        btn.addEventListener('click', function(e) {
            e.preventDefault();
            var table = this.closest('.card-body').querySelector('table');
            if (table) {
                exportTableToCSV(table, 'export.csv');
            }
        });
    });

    // Print functionality
    var printButtons = document.querySelectorAll('.print-btn');
    printButtons.forEach(function(btn) {
        btn.addEventListener('click', function(e) {
            e.preventDefault();
            window.print();
        });
    });
});

// Export table to CSV
function exportTableToCSV(table, filename) {
    var csv = [];
    var rows = table.querySelectorAll('tr');

    for (var i = 0; i < rows.length; i++) {
        var row = [], cols = rows[i].querySelectorAll('td, th');

        for (var j = 0; j < cols.length; j++) {
            row.push('"' + cols[j].innerText.replace(/"/g, '""') + '"');
        }

        csv.push(row.join(','));
    }

    // Download CSV file
    var csvFile = new Blob([csv.join('\n')], {type: 'text/csv'});
    var downloadLink = document.createElement('a');
    downloadLink.download = filename;
    downloadLink.href = window.URL.createObjectURL(csvFile);
    downloadLink.style.display = 'none';
    document.body.appendChild(downloadLink);
    downloadLink.click();
    document.body.removeChild(downloadLink);
}

// Utility functions
function formatCurrency(amount) {
    return '₹' + parseFloat(amount).toFixed(2);
}

function formatDate(dateString) {
    var date = new Date(dateString);
    return date.toLocaleDateString('en-IN');
}

function showToast(message, type = 'info') {
    // Create toast element
    var toastHtml = `
        <div class="toast align-items-center text-white bg-${type} border-0" role="alert">
            <div class="d-flex">
                <div class="toast-body">${message}</div>
                <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
            </div>
        </div>
    `;

    // Add to toast container or create one
    var toastContainer = document.querySelector('.toast-container');
    if (!toastContainer) {
        toastContainer = document.createElement('div');
        toastContainer.className = 'toast-container position-fixed top-0 end-0 p-3';
        document.body.appendChild(toastContainer);
    }

    toastContainer.insertAdjacentHTML('beforeend', toastHtml);

    // Initialize and show toast
    var toastElement = toastContainer.lastElementChild;
    var toast = new bootstrap.Toast(toastElement);
    toast.show();

    // Remove after hide
    toastElement.addEventListener('hidden.bs.toast', function() {
        this.remove();
    });
}

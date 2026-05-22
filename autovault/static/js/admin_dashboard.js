// ========================================
// Admin Dashboard JavaScript
// ========================================

// Chart instances
let salesChart, userChart, categoryChart;

// Initialize when DOM is ready
document.addEventListener('DOMContentLoaded', function() {
    initializeEventListeners();
    initializeCharts();
    setupModuleNavigation();
    setupDropdowns();
    setupNotifications();
    setupSidebar();
});

// ========================================
// Initialize Event Listeners
// ========================================

function initializeEventListeners() {
    // Toggle sidebar on mobile
    document.getElementById('toggleSidebar')?.addEventListener('click', toggleSidebar);

    // Navigation links
    document.querySelectorAll('.nav-link').forEach(link => {
        link.addEventListener('click', handleNavigation);
    });

    // Search functionality
    document.getElementById('globalSearch')?.addEventListener('input', handleGlobalSearch);

    // Action buttons
    document.querySelectorAll('.action-btn').forEach(btn => {
        btn.addEventListener('click', handleActionButton);
    });

    // Filter buttons
    document.querySelectorAll('.filter-select, .filter-input').forEach(filter => {
        filter.addEventListener('change', handleFilterChange);
    });

    // Pagination
    document.querySelectorAll('.pagination-btn').forEach(btn => {
        btn.addEventListener('click', handlePagination);
    });

    // Checkbox interactions
    document.querySelectorAll('.select-all').forEach(checkbox => {
        checkbox.addEventListener('change', handleSelectAll);
    });

    // Add buttons
    document.getElementById('addUserBtn')?.addEventListener('click', () => showModal('addUser'));
    document.getElementById('addProductBtn')?.addEventListener('click', () => showModal('addProduct'));
    document.getElementById('addCategoryBtn')?.addEventListener('click', () => showModal('addCategory'));

    // Settings save
    document.querySelector('.btn-lg')?.addEventListener('click', handleSaveSettings);
}

// ========================================
// Module Navigation
// ========================================

function setupModuleNavigation() {
    const navLinks = document.querySelectorAll('.nav-link');
    
    navLinks.forEach(link => {
        link.addEventListener('click', function(e) {
            e.preventDefault();

            // Remove active class from all links
            navLinks.forEach(l => l.classList.remove('active'));
            this.classList.add('active');

            // Get module name
            const moduleName = this.getAttribute('data-module');
            
            // Hide all modules
            document.querySelectorAll('.module-content').forEach(module => {
                module.classList.remove('active');
            });

            // Show selected module
            const selectedModule = document.getElementById(moduleName);
            if (selectedModule) {
                selectedModule.classList.add('active');
                
                // Update page title and breadcrumb
                updatePageHeader(this.textContent.trim(), moduleName);
                
                // Reinitialize charts if dashboard is shown
                if (moduleName === 'dashboard') {
                    setTimeout(() => {
                        if (salesChart) salesChart.resize();
                        if (userChart) userChart.resize();
                        if (categoryChart) categoryChart.resize();
                    }, 100);
                }
            }
        });
    });
}

function updatePageHeader(title, module) {
    document.querySelector('.page-title').textContent = title;
    document.getElementById('breadcrumb-current').textContent = title;
}

// ========================================
// Charts Initialization
// ========================================

function initializeCharts() {
    const chartOptions = {
        responsive: true,
        maintainAspectRatio: true,
        plugins: {
            legend: {
                display: true,
                position: 'bottom',
                labels: {
                    usePointStyle: true,
                    padding: 15,
                    font: {
                        size: 12,
                        weight: '500'
                    }
                }
            }
        }
    };

    // Sales Chart
    const salesCtx = document.getElementById('salesChart');
    if (salesCtx) {
        salesChart = new Chart(salesCtx, {
            type: 'line',
            data: {
                labels: ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'],
                datasets: [
                    {
                        label: 'Sales',
                        data: [4200, 3800, 5100, 4800, 6200, 5900, 7100],
                        borderColor: '#6366f1',
                        backgroundColor: 'rgba(99, 102, 241, 0.1)',
                        borderWidth: 3,
                        fill: true,
                        tension: 0.4,
                        pointBackgroundColor: '#6366f1',
                        pointBorderColor: '#fff',
                        pointBorderWidth: 2,
                        pointRadius: 5,
                        pointHoverRadius: 7
                    },
                    {
                        label: 'Revenue',
                        data: [3200, 2800, 4100, 3800, 5200, 4900, 6100],
                        borderColor: '#06b6d4',
                        backgroundColor: 'rgba(6, 182, 212, 0.1)',
                        borderWidth: 3,
                        fill: true,
                        tension: 0.4,
                        pointBackgroundColor: '#06b6d4',
                        pointBorderColor: '#fff',
                        pointBorderWidth: 2,
                        pointRadius: 5,
                        pointHoverRadius: 7
                    }
                ]
            },
            options: {
                ...chartOptions,
                scales: {
                    y: {
                        beginAtZero: true,
                        grid: {
                            color: 'rgba(0, 0, 0, 0.05)'
                        },
                        ticks: {
                            font: {
                                size: 12
                            }
                        }
                    },
                    x: {
                        grid: {
                            display: false
                        },
                        ticks: {
                            font: {
                                size: 12
                            }
                        }
                    }
                }
            }
        });
    }

    // User Chart
    const userCtx = document.getElementById('userChart');
    if (userCtx) {
        userChart = new Chart(userCtx, {
            type: 'bar',
            data: {
                labels: ['Week 1', 'Week 2', 'Week 3', 'Week 4', 'Week 5'],
                datasets: [
                    {
                        label: 'New Users',
                        data: [120, 190, 150, 170, 220],
                        backgroundColor: '#6366f1',
                        borderRadius: 6,
                        borderSkipped: false
                    },
                    {
                        label: 'Active Users',
                        data: [450, 520, 480, 610, 720],
                        backgroundColor: '#06b6d4',
                        borderRadius: 6,
                        borderSkipped: false
                    }
                ]
            },
            options: {
                ...chartOptions,
                scales: {
                    y: {
                        beginAtZero: true,
                        grid: {
                            color: 'rgba(0, 0, 0, 0.05)'
                        }
                    },
                    x: {
                        grid: {
                            display: false
                        }
                    }
                }
            }
        });
    }

    // Category Chart
    const categoryCtx = document.getElementById('categoryChart');
    if (categoryCtx) {
        categoryChart = new Chart(categoryCtx, {
            type: 'doughnut',
            data: {
                labels: ['Cars', 'Motorcycles', 'Trucks', 'Other'],
                datasets: [
                    {
                        data: [2345, 567, 892, 456],
                        backgroundColor: [
                            '#6366f1',
                            '#06b6d4',
                            '#10b981',
                            '#f59e0b'
                        ],
                        borderColor: '#fff',
                        borderWidth: 2
                    }
                ]
            },
            options: {
                ...chartOptions,
                plugins: {
                    ...chartOptions.plugins,
                    tooltip: {
                        callbacks: {
                            label: function(context) {
                                return context.label + ': ' + context.parsed + ' items';
                            }
                        }
                    }
                }
            }
        });
    }
}

// ========================================
// Dropdown Management
// ========================================

function setupDropdowns() {
    // Notification dropdown
    const notificationBtn = document.getElementById('notificationBtn');
    const notificationDropdown = document.getElementById('notificationDropdown');
    
    if (notificationBtn && notificationDropdown) {
        notificationBtn.addEventListener('click', (e) => {
            e.stopPropagation();
            notificationDropdown.classList.toggle('active');
            document.getElementById('profileDropdown').classList.remove('active');
        });
    }

    // Profile dropdown
    const profileBtn = document.getElementById('profileBtn');
    const profileDropdown = document.getElementById('profileDropdown');
    
    if (profileBtn && profileDropdown) {
        profileBtn.addEventListener('click', (e) => {
            e.stopPropagation();
            profileDropdown.classList.toggle('active');
            notificationDropdown.classList.remove('active');
        });
    }

    // Close dropdowns when clicking outside
    document.addEventListener('click', function(event) {
        if (!event.target.closest('.notifications') && notificationDropdown) {
            notificationDropdown.classList.remove('active');
        }
        if (!event.target.closest('.admin-profile') && profileDropdown) {
            profileDropdown.classList.remove('active');
        }
    });
}

// ========================================
// Sidebar Management
// ========================================

function setupSidebar() {
    const toggleBtn = document.getElementById('toggleSidebar');
    const sidebarNav = document.querySelector('.sidebar-nav');

    if (toggleBtn && sidebarNav) {
        toggleBtn.addEventListener('click', function() {
            sidebarNav.classList.toggle('active');
        });
    }

    // Close sidebar when navigation link is clicked
    document.querySelectorAll('.nav-link').forEach(link => {
        link.addEventListener('click', () => {
            if (window.innerWidth <= 768) {
                sidebarNav.classList.remove('active');
            }
        });
    });
}

function toggleSidebar() {
    const sidebar = document.querySelector('.sidebar-nav');
    sidebar.classList.toggle('active');
}

// ========================================
// Notifications
// ========================================

function setupNotifications() {
    // You can add real-time notification updates here
    // This is a placeholder for demonstration
}

// ========================================
// Global Search
// ========================================

function handleGlobalSearch(e) {
    const searchTerm = e.target.value.toLowerCase();
    
    // Search in tables
    const rows = document.querySelectorAll('.data-table tbody tr');
    rows.forEach(row => {
        const text = row.textContent.toLowerCase();
        row.style.display = text.includes(searchTerm) ? '' : 'none';
    });

    // Search in review cards
    const reviewCards = document.querySelectorAll('.review-card');
    reviewCards.forEach(card => {
        const text = card.textContent.toLowerCase();
        card.style.display = text.includes(searchTerm) ? '' : 'none';
    });

    // Search in category cards
    const categoryCards = document.querySelectorAll('.category-card');
    categoryCards.forEach(card => {
        const text = card.textContent.toLowerCase();
        card.style.display = text.includes(searchTerm) ? '' : 'none';
    });
}

// ========================================
// Filter Handling
// ========================================

function handleFilterChange(e) {
    const filterValue = e.target.value;
    console.log('Filter changed:', filterValue);
    
    // Implement specific filter logic based on the module
    // This is a placeholder implementation
    showNotification('Filters applied', 'success');
}

// ========================================
// Action Button Handling
// ========================================

function handleActionButton(e) {
    e.preventDefault();
    const button = e.currentTarget;
    const action = Array.from(button.classList).find(c => 
        ['edit', 'view', 'danger', 'warning'].includes(c)
    );

    const row = button.closest('tr');
    const card = button.closest('.review-card, .category-card');
    
    if (action === 'edit') {
        if (row) {
            const itemName = row.querySelector('td:nth-child(2)')?.textContent || 'Item';
            showModal('edit', itemName);
        }
    } else if (action === 'view') {
        if (row) {
            const itemName = row.querySelector('td:nth-child(2)')?.textContent || 'Item';
            showModal('view', itemName);
        }
    } else if (action === 'danger') {
        const itemName = row?.querySelector('td:nth-child(2)')?.textContent || 
                        card?.querySelector('h3')?.textContent || 'Item';
        showConfirmation(`Delete ${itemName}?`, deleteItem);
    } else if (action === 'warning') {
        showNotification('Action marked', 'info');
    }
}

// ========================================
// Pagination
// ========================================

function handlePagination(e) {
    e.preventDefault();
    const button = e.currentTarget;
    
    if (button.disabled) return;
    
    // Remove active state from all buttons
    document.querySelectorAll('.pagination-btn').forEach(btn => {
        btn.classList.remove('active');
    });
    
    // Add active state to clicked button
    if (button.textContent.trim() !== '❮' && button.textContent.trim() !== '❯') {
        button.classList.add('active');
    }
    
    showNotification('Page updated', 'success');
}

// ========================================
// Checkbox Handling
// ========================================

function handleSelectAll(e) {
    const isChecked = e.currentTarget.checked;
    const table = e.currentTarget.closest('table');
    
    if (table) {
        table.querySelectorAll('.row-checkbox').forEach(checkbox => {
            checkbox.checked = isChecked;
        });
    }
}

// ========================================
// Modal Management
// ========================================

function showModal(type, name = '') {
    const modalContent = {
        addUser: `
            <div class="modal-header">
                <h3>Add New User</h3>
            </div>
            <div class="modal-body">
                <input type="text" placeholder="Full Name" class="setting-input">
                <input type="email" placeholder="Email" class="setting-input">
                <input type="password" placeholder="Password" class="setting-input">
                <select class="setting-input">
                    <option>Select Role</option>
                    <option>Buyer</option>
                    <option>Seller</option>
                </select>
            </div>
            <div class="modal-footer">
                <button class="btn btn-primary">Add User</button>
                <button class="btn" onclick="closeModal()">Cancel</button>
            </div>
        `,
        addProduct: `
            <div class="modal-header">
                <h3>Add New Product</h3>
            </div>
            <div class="modal-body">
                <input type="text" placeholder="Product Name" class="setting-input">
                <input type="number" placeholder="Price" class="setting-input">
                <select class="setting-input">
                    <option>Select Category</option>
                    <option>Cars</option>
                    <option>Motorcycles</option>
                    <option>Trucks</option>
                </select>
                <textarea placeholder="Description" class="setting-input" rows="4"></textarea>
            </div>
            <div class="modal-footer">
                <button class="btn btn-primary">Add Product</button>
                <button class="btn" onclick="closeModal()">Cancel</button>
            </div>
        `,
        addCategory: `
            <div class="modal-header">
                <h3>Add New Category</h3>
            </div>
            <div class="modal-body">
                <input type="text" placeholder="Category Name" class="setting-input">
                <textarea placeholder="Description" class="setting-input" rows="4"></textarea>
            </div>
            <div class="modal-footer">
                <button class="btn btn-primary">Add Category</button>
                <button class="btn" onclick="closeModal()">Cancel</button>
            </div>
        `
    };

    const html = modalContent[type];
    if (html) {
        // Create modal
        const modal = document.createElement('div');
        modal.className = 'modal-overlay';
        modal.innerHTML = `
            <div class="modal-content">
                ${html}
            </div>
        `;

        document.body.appendChild(modal);
        modal.classList.add('active');

        // Close modal on background click
        modal.addEventListener('click', (e) => {
            if (e.target === modal) {
                modal.remove();
            }
        });
    }
}

function closeModal() {
    const modal = document.querySelector('.modal-overlay.active');
    if (modal) {
        modal.remove();
    }
}

// ========================================
// Confirmation Dialog
// ========================================

function showConfirmation(message, callback) {
    const confirmation = document.createElement('div');
    confirmation.className = 'modal-overlay';
    confirmation.innerHTML = `
        <div class="modal-content confirmation-modal">
            <div class="modal-header">
                <h3>Confirm Action</h3>
            </div>
            <div class="modal-body">
                <p>${message}</p>
            </div>
            <div class="modal-footer">
                <button class="btn btn-primary">Confirm</button>
                <button class="btn" onclick="this.closest('.modal-overlay').remove()">Cancel</button>
            </div>
        </div>
    `;

    document.body.appendChild(confirmation);
    confirmation.classList.add('active');

    confirmation.querySelector('.btn-primary').addEventListener('click', () => {
        callback();
        confirmation.remove();
    });

    confirmation.addEventListener('click', (e) => {
        if (e.target === confirmation) {
            confirmation.remove();
        }
    });
}

// ========================================
// Utility Functions
// ========================================

function deleteItem() {
    showNotification('Item deleted successfully', 'success');
}

function handleSaveSettings() {
    showNotification('Settings saved successfully', 'success');
}

function showNotification(message, type = 'info') {
    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    notification.innerHTML = `
        <i class="fas fa-check-circle"></i>
        <span>${message}</span>
    `;

    document.body.appendChild(notification);

    // Add show class for animation
    setTimeout(() => {
        notification.classList.add('show');
    }, 10);

    // Remove after 3 seconds
    setTimeout(() => {
        notification.classList.remove('show');
        setTimeout(() => {
            notification.remove();
        }, 300);
    }, 3000);
}

function handleNavigation(e) {
    e.preventDefault();
    // Navigation is handled by setupModuleNavigation
}

// ========================================
// Additional Styles for Modals and Notifications
// ========================================

// Add these styles to your CSS if needed
const additionalStyles = `
    .modal-overlay {
        position: fixed;
        top: 0;
        left: 0;
        right: 0;
        bottom: 0;
        background: rgba(0, 0, 0, 0.5);
        display: flex;
        align-items: center;
        justify-content: center;
        z-index: 200;
        opacity: 0;
        transition: opacity 0.3s ease;
    }

    .modal-overlay.active {
        opacity: 1;
    }

    .modal-content {
        background: white;
        border-radius: 12px;
        width: 90%;
        max-width: 500px;
        box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1);
        animation: slideUp 0.3s ease;
    }

    .modal-header {
        padding: 20px;
        border-bottom: 1px solid #e5e7eb;
    }

    .modal-header h3 {
        margin: 0;
        font-size: 18px;
        font-weight: 600;
    }

    .modal-body {
        padding: 20px;
        display: flex;
        flex-direction: column;
        gap: 12px;
    }

    .modal-body input,
    .modal-body select,
    .modal-body textarea {
        padding: 10px 14px;
        border: 1px solid #e5e7eb;
        border-radius: 8px;
        font-size: 14px;
        font-family: inherit;
    }

    .modal-body input:focus,
    .modal-body select:focus,
    .modal-body textarea:focus {
        outline: none;
        border-color: #6366f1;
        box-shadow: 0 0 0 3px rgba(99, 102, 241, 0.1);
    }

    .modal-footer {
        padding: 20px;
        border-top: 1px solid #e5e7eb;
        display: flex;
        gap: 10px;
        justify-content: flex-end;
    }

    .notification {
        position: fixed;
        top: 20px;
        right: 20px;
        background: white;
        padding: 16px 20px;
        border-radius: 8px;
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1);
        display: flex;
        align-items: center;
        gap: 12px;
        z-index: 300;
        transform: translateX(400px);
        transition: transform 0.3s ease;
    }

    .notification.show {
        transform: translateX(0);
    }

    .notification-success {
        border-left: 4px solid #10b981;
        color: #10b981;
    }

    .notification-error {
        border-left: 4px solid #ef4444;
        color: #ef4444;
    }

    .notification-info {
        border-left: 4px solid #3b82f6;
        color: #3b82f6;
    }

    .notification i {
        font-size: 18px;
    }

    @keyframes slideUp {
        from {
            opacity: 0;
            transform: translateY(10px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
`;

// Inject additional styles
const style = document.createElement('style');
style.textContent = additionalStyles;
document.head.appendChild(style);

// ========================================
// Export functions for external use
// ========================================

window.showModal = showModal;
window.closeModal = closeModal;
window.showConfirmation = showConfirmation;
window.showNotification = showNotification;

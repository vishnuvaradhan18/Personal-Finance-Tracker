let currentUserId = null;
let spendingChart = null;
let categoryChart = null;
let trendChart = null;

// API Base URL
const API_URL = 'http://localhost:5000/api';

// Initialize App
document.addEventListener('DOMContentLoaded', () => {
    setupEventListeners();
});

// Setup Event Listeners
function setupEventListeners() {
    // Login Form
    document.getElementById('loginForm').addEventListener('submit', handleLogin);
    
    // Navigation
    document.querySelectorAll('.nav-item').forEach(item => {
        item.addEventListener('click', () => {
            const section = item.dataset.section;
            switchSection(section);
            
            document.querySelectorAll('.nav-item').forEach(nav => nav.classList.remove('active'));
            item.classList.add('active');
        });
    });
    
    // Add Buttons
    document.getElementById('addExpenseBtn').addEventListener('click', () => {
        openModal('transactionModal');
    });
    
    document.getElementById('addGoalBtn').addEventListener('click', () => {
        openModal('goalModal');
    });
    
    document.getElementById('addReminderBtn').addEventListener('click', () => {
        openModal('reminderModal');
    });
    
    // Forms
    document.getElementById('transactionForm').addEventListener('submit', handleAddTransaction);
    document.getElementById('goalForm').addEventListener('submit', handleAddGoal);
    document.getElementById('reminderForm').addEventListener('submit', handleAddReminder);
}

// Handle Login
async function handleLogin(e) {
    e.preventDefault();
    
    const data = {
        name: document.getElementById('userName').value,
        student_id: document.getElementById('studentId').value,
        email: document.getElementById('userEmail').value,
        initial_balance: parseFloat(document.getElementById('initialBalance').value),
        monthly_income: parseFloat(document.getElementById('monthlyIncome').value)
    };
    
    try {
        const response = await fetch(`${API_URL}/init`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });
        
        const result = await response.json();
        currentUserId = result.user_id;
        
        document.getElementById('headerUserName').textContent = data.name;
        document.getElementById('loginModal').classList.remove('active');
        document.getElementById('app').style.display = 'block';
        
        loadDashboard();
    } catch (error) {
        console.error('Login error:', error);
        alert('Error initializing user. Please try again.');
    }
}

// Load Dashboard
async function loadDashboard() {
    try {
        const response = await fetch(`${API_URL}/dashboard/${currentUserId}`);
        const data = await response.json();
        
        document.getElementById('currentBalance').textContent = data.balance.toFixed(2);
        document.getElementById('monthlyIncome').textContent = data.monthly_income.toFixed(2);
        document.getElementById('monthlyExpenses').textContent = data.monthly_expenses.toFixed(2);
        document.getElementById('savingTip').textContent = data.saving_tip;
        
        createSpendingChart(data.monthly_income, data.monthly_expenses);
    } catch (error) {
        console.error('Dashboard error:', error);
    }
}

// Create Spending Chart
function createSpendingChart(income, expenses) {
    const ctx = document.getElementById('spendingChart');
    
    if (spendingChart) {
        spendingChart.destroy();
    }
    
    spendingChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: ['Income', 'Expenses', 'Savings'],
            datasets: [{
                label: 'Amount (₹)',
                data: [income, expenses, income - expenses],
                backgroundColor: [
                    'rgba(16, 185, 129, 0.8)',
                    'rgba(239, 68, 68, 0.8)',
                    'rgba(37, 99, 235, 0.8)'
                ],
                borderRadius: 10
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: { display: false }
            },
            scales: {
                y: { beginAtZero: true }
            }
        }
    });
}

// Load Transactions
async function loadTransactions() {
    try {
        const response = await fetch(`${API_URL}/transactions/${currentUserId}`);
        const transactions = await response.json();
        
        const container = document.getElementById('transactionsList');
        container.innerHTML = '';
        
        if (transactions.length === 0) {
            container.innerHTML = '<p style="text-align: center; color: var(--text-secondary);">No transactions yet</p>';
            return;
        }
        
        transactions.forEach(t => {
            const item = document.createElement('div');
            item.className = 'transaction-item';
            item.innerHTML = `
                <div class="transaction-icon ${t.transaction_type}">
                    <i class="fas fa-${t.transaction_type === 'income' ? 'arrow-down' : 'arrow-up'}"></i>
                </div>
                <div class="transaction-details">
                    <div class="transaction-category">${formatCategory(t.category)}</div>
                    <div class="transaction-note">${t.note || t.payment_mode} • ${formatDate(t.date)}</div>
                </div>
                <div class="transaction-amount ${t.transaction_type}">
                    ${t.transaction_type === 'income' ? '+' : '-'}₹${t.amount.toFixed(2)}
                </div>
            `;
            container.appendChild(item);
        });
    } catch (error) {
        console.error('Transactions error:', error);
    }
}

// Load Statistics
async function loadStatistics() {
    try {
        const response = await fetch(`${API_URL}/statistics/${currentUserId}`);
        const data = await response.json();
        
        // Category Chart
        const categoryCtx = document.getElementById('categoryChart');
        if (categoryChart) {
            categoryChart.destroy();
        }
        
        if (data.category_stats.length > 0) {
            categoryChart = new Chart(categoryCtx, {
                type: 'doughnut',
                data: {
                    labels: data.category_stats.map(c => formatCategory(c.category)),
                    datasets: [{
                        data: data.category_stats.map(c => c.amount),
                        backgroundColor: [
                            '#3b82f6', '#10b981', '#f59e0b', 
                            '#ef4444', '#8b5cf6', '#ec4899'
                        ]
                    }]
                },
                options: {
                    responsive: true,
                    plugins: {
                        legend: { position: 'bottom' }
                    }
                }
            });
        }
        
        // Trend Chart
        const trendCtx = document.getElementById('trendChart');
        if (trendChart) {
            trendChart.destroy();
        }
        
        if (data.monthly_trend.length > 0) {
            const months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
            trendChart = new Chart(trendCtx, {
                type: 'line',
                data: {
                    labels: data.monthly_trend.map(m => months[m.month - 1]),
                    datasets: [{
                        label: 'Expenses',
                        data: data.monthly_trend.map(m => m.amount),
                        borderColor: '#3b82f6',
                        backgroundColor: 'rgba(59, 130, 246, 0.1)',
                        tension: 0.4,
                        fill: true
                    }]
                },
                options: {
                    responsive: true,
                    plugins: {
                        legend: { display: false }
                    },
                    scales: {
                        y: { beginAtZero: true }
                    }
                }
            });
        }
    } catch (error) {
        console.error('Statistics error:', error);
    }
}

// Load Goals
async function loadGoals() {
    try {
        const response = await fetch(`${API_URL}/goals/${currentUserId}`);
        const goals = await response.json();
        
        const container = document.getElementById('goalsList');
        container.innerHTML = '';
        
        if (goals.length === 0) {
            container.innerHTML = '<p style="text-align: center; color: var(--text-secondary);">No goals set yet</p>';
            return;
        }
        
        goals.forEach(g => {
            const item = document.createElement('div');
            item.className = 'goal-item';
            item.innerHTML = `
                <div class="goal-header">
                    <div class="goal-title">${g.title}</div>
                    <div class="goal-amount">₹${g.current_amount.toFixed(0)} / ₹${g.target_amount.toFixed(0)}</div>
                </div>
                <div class="progress-bar">
                    <div class="progress-fill" style="width: ${g.progress}%"></div>
                </div>
                <div class="goal-footer">
                    <span>${g.progress.toFixed(0)}% Complete</span>
                    ${g.deadline ? `<span>Due: ${formatDate(g.deadline)}</span>` : ''}
                </div>
            `;
            container.appendChild(item);
        });
    } catch (error) {
        console.error('Goals error:', error);
    }
}

// Load Reminders
async function loadReminders() {
    try {
        const response = await fetch(`${API_URL}/reminders/${currentUserId}`);
        const reminders = await response.json();
        
        const container = document.getElementById('remindersList');
        container.innerHTML = '';
        
        if (reminders.length === 0) {
            container.innerHTML = '<p style="text-align: center; color: var(--text-secondary);">No reminders set</p>';
            return;
        }
        
        reminders.forEach(r => {
            const item = document.createElement('div');
            item.className = `reminder-item ${r.is_overdue ? 'overdue' : ''}`;
            item.innerHTML = `
                <div class="reminder-icon">
                    <i class="fas fa-bell"></i>
                </div>
                <div class="reminder-details">
                    <div class="reminder-title">${r.title}</div>
                    <div class="reminder-description">${r.description || ''}</div>
                    <div class="reminder-date ${r.is_overdue ? 'overdue' : ''}">
                        ${r.is_overdue ? '⚠️ Overdue: ' : 'Due: '}${formatDate(r.due_date)}
                    </div>
                </div>
                <button class="delete-btn" onclick="deleteReminder(${r.id})">
                    <i class="fas fa-check"></i>
                </button>
            `;
            container.appendChild(item);
        });
    } catch (error) {
        console.error('Reminders error:', error);
    }
}

// Handle Add Transaction
async function handleAddTransaction(e) {
    e.preventDefault();
    
    const data = {
        user_id: currentUserId,
        amount: parseFloat(document.getElementById('transactionAmount').value),
        category: document.getElementById('transactionCategory').value,
        payment_mode: document.getElementById('paymentMode').value,
        transaction_type: document.getElementById('transactionType').value,
        note: document.getElementById('transactionNote').value
    };
    
    try {
        await fetch(`${API_URL}/transactions`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });
        
        closeModal('transactionModal');
        document.getElementById('transactionForm').reset();
        loadDashboard();
        loadTransactions();
    } catch (error) {
        console.error('Add transaction error:', error);
        alert('Error adding transaction');
    }
}

// Handle Add Goal
async function handleAddGoal(e) {
    e.preventDefault();
    
    const data = {
        user_id: currentUserId,
        title: document.getElementById('goalTitle').value,
        target_amount: parseFloat(document.getElementById('goalAmount').value),
        deadline: document.getElementById('goalDeadline').value
    };
    
    try {
        await fetch(`${API_URL}/goals`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });
        
        closeModal('goalModal');
        document.getElementById('goalForm').reset();
        loadGoals();
    } catch (error) {
        console.error('Add goal error:', error);
        alert('Error adding goal');
    }
}

// Handle Add Reminder
async function handleAddReminder(e) {
    e.preventDefault();
    
    const data = {
        user_id: currentUserId,
        title: document.getElementById('reminderTitle').value,
        description: document.getElementById('reminderDescription').value,
        due_date: document.getElementById('reminderDate').value
    };
    
    try {
        await fetch(`${API_URL}/reminders`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });
        
        closeModal('reminderModal');
        document.getElementById('reminderForm').reset();
        loadReminders();
    } catch (error) {
        console.error('Add reminder error:', error);
        alert('Error adding reminder');
    }
}

// Delete Reminder
async function deleteReminder(id) {
    try {
        await fetch(`${API_URL}/reminders/${id}`, {
            method: 'DELETE'
        });
        loadReminders();
    } catch (error) {
        console.error('Delete reminder error:', error);
    }
}

// Switch Section
function switchSection(sectionId) {
    document.querySelectorAll('.section').forEach(section => {
        section.classList.remove('active');
    });
    document.getElementById(sectionId).classList.add('active');
    
    // Load data for specific sections
    if (sectionId === 'transactionsSection') loadTransactions();
    if (sectionId === 'statisticsSection') loadStatistics();
    if (sectionId === 'goalsSection') loadGoals();
    if (sectionId === 'remindersSection') loadReminders();
}

// Modal Functions
function openModal(modalId) {
    document.getElementById(modalId).classList.add('active');
}

function closeModal(modalId) {
    document.getElementById(modalId).classList.remove('active');
}

// Utility Functions
function formatCategory(category) {
    const categories = {
        'food': 'Food & Dining',
        'transport': 'Transportation',
        'bills': 'Bills & Utilities',
        'shopping': 'Shopping',
        'entertainment': 'Entertainment',
        'education': 'Education',
        'health': 'Health',
        'other': 'Other'
    };
    return categories[category] || category;
}

function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-IN', { 
        day: 'numeric', 
        month: 'short', 
        year: 'numeric' 
    });
}
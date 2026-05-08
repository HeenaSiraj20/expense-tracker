let expenseChart = null;

window.onload = function() {
    loadExpenses();
}

async function loadExpenses() {
    const response = await fetch('/expenses');
    const expenses = await response.json();
    renderTransactions(expenses);
    updateSummary(expenses);
    updateChart(expenses);
}

async function addExpense() {
    const description = document.getElementById('description').value.trim();
    const amount = document.getElementById('amount').value;
    const type = document.getElementById('type').value;

    if (!description || !amount) {
        alert('Please fill in all fields!');
        return;
    }

    document.getElementById('aiMessage').textContent = 'Categorizing your expense...';

    const response = await fetch('/expenses', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ 
            description: description, 
            amount: parseFloat(amount), 
            type: type 
        })
    });

    const expense = await response.json();

    document.getElementById('aiMessage').textContent = 'Categorized as: ' + expense.category;

    document.getElementById('description').value = '';
    document.getElementById('amount').value = '';

    loadExpenses();

    setTimeout(function() {
        document.getElementById('aiMessage').textContent = '';
    }, 3000);
}

async function deleteExpense(id) {
    await fetch('/expenses/' + id, {
        method: 'DELETE'
    });
    loadExpenses();
}

function updateSummary(expenses) {
    let totalIncome = 0;
    let totalExpense = 0;

    expenses.forEach(function(e) {
        if (e.type === 'income') {
            totalIncome += e.amount;
        } else {
            totalExpense += e.amount;
        }
    });

    const balance = totalIncome - totalExpense;

    document.getElementById('totalIncome').textContent = 'Rs.' + totalIncome.toFixed(2);
    document.getElementById('totalExpense').textContent = 'Rs.' + totalExpense.toFixed(2);
    document.getElementById('totalBalance').textContent = 'Rs.' + balance.toFixed(2);
}

function updateChart(expenses) {
    const categories = {};
    
    expenses.forEach(function(e) {
        if (e.type === 'expense') {
            if (categories[e.category]) {
                categories[e.category] += e.amount;
            } else {
                categories[e.category] = e.amount;
            }
        }
    });

    const labels = Object.keys(categories);
    const data = Object.values(categories);
    const colors = [
        '#ff6384', '#36a2eb', '#ffce56', '#4bc0c0',
        '#9966ff', '#ff9f40', '#11998e', '#667eea'
    ];

    if (expenseChart) {
        expenseChart.destroy();
    }

    if (labels.length === 0) {
        return;
    }

    const ctx = document.getElementById('expenseChart').getContext('2d');
    expenseChart = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: labels,
            datasets: [{
                data: data,
                backgroundColor: colors
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: {
                    position: 'bottom'
                }
            }
        }
    });
}

function renderTransactions(expenses) {
    const list = document.getElementById('transactionList');

    if (expenses.length === 0) {
        list.innerHTML = '<p class="empty-msg">No transactions yet! Add one above</p>';
        return;
    }

    const reversed = expenses.slice().reverse();
    
    let html = '';
    reversed.forEach(function(e) {
        const sign = e.type === 'income' ? '+' : '-';
        html += '<div class="transaction-item">';
        html += '<div class="description">' + e.description + '</div>';
        html += '<div class="category">' + e.category + '</div>';
        html += '<div class="amount ' + e.type + '">' + sign + 'Rs.' + e.amount.toFixed(2) + '</div>';
        html += '<div class="date">' + e.date + '</div>';
        html += '<button class="delete-btn" onclick="deleteExpense(' + e.id + ')">Delete</button>';
        html += '</div>';
    });
    
    list.innerHTML = html;
}
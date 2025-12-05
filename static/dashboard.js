async function loadExpenses() {
    const res = await fetch("/get-expenses");
    const expenses = await res.json();

    let income = 0, expense = 0;

    const recentList = document.getElementById("recentList");
    recentList.innerHTML = "";

    const categoryTotals = {}; // for pie chart
    const monthlyTotals = {};  // for bar chart

    expenses.forEach(e => {
        if(e.type === "income") income += e.amount;
        else expense += e.amount;

        // recent transactions
        const div = document.createElement("div");
        div.textContent = `${e.date} - ${e.title} - ₹${e.amount} (${e.type}) [${e.category}]`;
        recentList.appendChild(div);

        // category totals
        if(e.type === "expense"){
            categoryTotals[e.category] = (categoryTotals[e.category] || 0) + e.amount;
        }

        // monthly totals
        const month = e.date.slice(0,7); // YYYY-MM
        monthlyTotals[month] = (monthlyTotals[month] || 0) + (e.type === "expense" ? e.amount : 0);
    });

    document.getElementById("incomeVal").textContent = `₹ ${income}`;
    document.getElementById("expenseVal").textContent = `₹ ${expense}`;
    document.getElementById("balanceVal").textContent = `₹ ${income - expense}`;

    // Pie chart
    const pieCtx = document.getElementById('pieChart').getContext('2d');
    new Chart(pieCtx, {
        type: 'pie',
        data: {
            labels: Object.keys(categoryTotals),
            datasets: [{
                label: 'Category Expenses',
                data: Object.values(categoryTotals),
                backgroundColor: [
                    '#FF6384','#36A2EB','#FFCE56','#4BC0C0','#9966FF','#FF9F40','#C9CBCF','#8BC34A'
                ]
            }]
        }
    });

    // Bar chart
    const barCtx = document.getElementById('barChart').getContext('2d');
    new Chart(barCtx, {
        type: 'bar',
        data: {
            labels: Object.keys(monthlyTotals),
            datasets: [{
                label: 'Monthly Expenses',
                data: Object.values(monthlyTotals),
                backgroundColor: '#36A2EB'
            }]
        }
    });
}

loadExpenses();

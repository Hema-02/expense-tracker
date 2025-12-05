async function loadExpenses() {
    const res = await fetch("/get-expenses");
    const data = await res.json();

    const table = document.getElementById("expenseTable");

    data.expenses.forEach(item => {
        const row = document.createElement("tr");
        row.innerHTML = `
            <td>${item.date}</td>
            <td>${item.title}</td>
            <td>₹${item.amount}</td>
            <td>${item.type}</td>
            <td>${item.category}</td>
        `;
        table.appendChild(row);
    });
}

loadExpenses();

document.getElementById("addForm").addEventListener("submit", async (e) => {
    e.preventDefault();

    const data = {
        title: document.getElementById("title").value,
        amount: parseFloat(document.getElementById("amount").value),
        date: document.getElementById("date").value,
        type: document.getElementById("type").value,
        category: document.getElementById("category").value
    };

    await fetch("/add", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(data)
    });

    alert("Added successfully!");
    window.location.href = "/";
});

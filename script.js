
function confirmDelete() {
    return confirm("Are you sure you want to delete this product?");
}

function searchProduct() {
    let input = document.getElementById("searchInput").value.toLowerCase();

    let table = document.getElementById("productsTable");
    let rows = table.getElementsByTagName("tr");

    for (let i = 1; i < rows.length; i++) {
        let productName = rows[i].getElementsByTagName("td")[1];

        if (productName) {
            let name = productName.textContent.toLowerCase();

            rows[i].style.display =
                name.includes(input) ? "" : "none";
        }
    }
}

console.log("Inventory Management System Loaded!");

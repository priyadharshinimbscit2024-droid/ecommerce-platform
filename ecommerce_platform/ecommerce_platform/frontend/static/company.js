const checkoutProducts =
    JSON.parse(localStorage.getItem("checkoutCart")) || [];

console.log(checkoutProducts);
const form = document.getElementById("purchaseForm");
const tableBody = document.querySelector("#purchaseTable tbody");

form.addEventListener("submit", function (e) {
  e.preventDefault();

  const customer = document.getElementById("customerName").value;
  const phone = document.getElementById("customerPhone").value;
  const product = document.getElementById("productName").value;
  const qty = document.getElementById("quantity").value;
  const amount = document.getElementById("amountPaid").value;
  const payment = document.getElementById("paymentMethod").value;

  const row = document.createElement("tr");

  row.innerHTML = `
    <td>${customer}</td>
    <td>${phone}</td>
    <td>${product}</td>
    <td>${qty}</td>
    <td>$${amount}</td>
    <td>${payment}</td>
    <td>${new Date().toLocaleDateString()}</td>
  `;

  tableBody.appendChild(row);
  form.reset();
});
let cartCount = 0;

function addCart(event, product){
    event.stopPropagation();

    cartCount++;

    document.getElementById("cart").innerHTML =
    "🛒 Cart: " + cartCount + " items";

    alert(product + " added to cart");
}


function showProduct(product){
    alert("You selected: " + product);
}

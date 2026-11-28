// ShopSense App - Part 1

let products = [];
let cart = [];

// Load Products
async function loadProducts() {
    try {
        const response = await fetch("/api/products");
        const data = await response.json();

        products = data.products || [];
        displayProducts(products);

    } catch (error) {
        console.error("Error loading products:", error);
    }
}

// Display Products
function displayProducts(productList) {

    const container = document.getElementById("productContainer");

    if (!container) return;

    container.innerHTML = "";

    productList.forEach(product => {

        container.innerHTML += `
            <div class="card">

                <img src="https://picsum.photos/250/200?random=${product.id}" alt="product">

                <h3>${product.name}</h3>

                <p class="price">₹ ${product.price}</p>

                <p class="rating">⭐ ${product.rating}</p>

                <button onclick="addToCart(${product.id})">
                    Add to Cart
                </button>

            </div>
        `;
    });

}

// Add To Cart
function addToCart(id){

    const product = products.find(p => p.id === id);

    if(!product){
        return;
    }

    cart.push(product);

    alert(product.name + " added to cart");

    updateCart();

}
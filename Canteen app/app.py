from datetime import datetime
import os
from flask import Flask, flash, redirect, render_template, request, session, url_for

app = Flask(__name__)

# Secret key is required by Flask to securely store the cart inside the session cookie.
app.secret_key = os.environ.get("SECRET_KEY", "campus-canteen-workshop-secret")

# ---------------------------------------------------------------------------
# 1. MENU DATA (Simple Python list of dictionaries)
# ---------------------------------------------------------------------------
MENU = [
    {
        "id": 1,
        "name": "Veg Biryani",
        "price": 60,
        "type": "Veg",
        "description": "Fragrant basmati rice cooked with mixed veggies and mild spices.",
        "image": "veg-biryani.jpg",
    },
    {
        "id": 2,
        "name": "Chicken Biryani",
        "price": 90,
        "type": "Non-Veg",
        "description": "Classic spiced chicken layered with saffron-flavored basmati rice.",
        "image": "chicken-biryani.jpg",
    },
    {
        "id": 3,
        "name": "Meals",
        "price": 70,
        "type": "Veg",
        "description": "Traditional South Indian thali with rice, sambar, rasam, and sides.",
        "image": "meals.jpg",
    },
    {
        "id": 4,
        "name": "Idli",
        "price": 30,
        "type": "Veg",
        "description": "Soft steamed rice cakes served hot with coconut chutney and sambar.",
        "image": "idli.jpg",
    },
    {
        "id": 5,
        "name": "Dosa",
        "price": 40,
        "type": "Veg",
        "description": "Crispy golden crepe served with fresh chutneys and hot sambar.",
        "image": "dosa.jpg",
    },
    {
        "id": 6,
        "name": "Tea",
        "price": 10,
        "type": "Veg",
        "description": "Hot spiced campus chai brewed fresh with ginger and cardamom.",
        "image": "tea.jpg",
    },
    {
        "id": 7,
        "name": "Coffee",
        "price": 15,
        "type": "Veg",
        "description": "Rich, frothy South Indian filter coffee served piping hot.",
        "image": "coffee.jpg",
    },
]

# Allowed order statuses in order of progression
STATUS_FLOW = ["Preparing", "Ready", "Delivered"]
NEXT_STATUS = {
    "Preparing": "Ready",
    "Ready": "Delivered",
}

# In-memory storage for orders (simple for a workshop; resets when server restarts).
# In a real-world app, you would store these in a database like SQLite.
orders = []
order_counter = 101


# ---------------------------------------------------------------------------
# 2. HELPER FUNCTIONS
# ---------------------------------------------------------------------------
def get_item_by_id(item_id):
    """Find a food item from the MENU list using its ID."""
    for item in MENU:
        if item["id"] == item_id:
            return item
    return None


def get_cart_details():
    """Calculate cart items, line subtotals, total bill, and total quantity in Python."""
    cart = session.get("cart", {})
    cart_items = []
    total_amount = 0
    total_quantity = 0

    for item_id_str, qty in cart.items():
        item = get_item_by_id(int(item_id_str))
        if item and qty > 0:
            subtotal = item["price"] * qty
            total_amount += subtotal
            total_quantity += qty
            cart_items.append(
                {
                    "id": item["id"],
                    "name": item["name"],
                    "price": item["price"],
                    "type": item["type"],
                    "image": item["image"],
                    "quantity": qty,
                    "subtotal": subtotal,
                }
            )

    return cart_items, total_amount, total_quantity


def get_cart_count():
    """Return total number of items currently in the cart."""
    cart = session.get("cart", {})
    return sum(cart.values())


def find_order_by_id(order_id):
    """Find an order by its Order ID (case-insensitive)."""
    target = order_id.strip().upper()
    for order in orders:
        if order["id"] == target:
            return order
    return None


# ---------------------------------------------------------------------------
# 3. ROUTES
# ---------------------------------------------------------------------------
@app.route("/")
def home():
    """Home page showing the Campus Canteen menu."""
    cart = session.get("cart", {})
    return render_template(
        "index.html",
        menu=MENU,
        cart=cart,
        cart_count=get_cart_count(),
    )


@app.route("/add/<int:item_id>", methods=["POST"])
def add_to_cart(item_id):
    """Add 1 quantity of the selected food item to the session cart."""
    item = get_item_by_id(item_id)
    if not item:
        flash("Sorry, that menu item was not found.", "error")
        return redirect(url_for("home"))

    cart = session.get("cart", {})
    key = str(item_id)
    cart[key] = cart.get(key, 0) + 1
    session["cart"] = cart
    session.modified = True  # Tells Flask the session dictionary changed

    flash(f'Added {item["name"]} to your cart!', "success")
    return redirect(url_for("home"))


@app.route("/cart")
def cart_page():
    """Cart page showing selected items, quantity buttons, total bill, and student form."""
    cart_items, total_amount, total_quantity = get_cart_details()
    return render_template(
        "cart.html",
        cart_items=cart_items,
        total_amount=total_amount,
        cart_count=total_quantity,
    )


@app.route("/update_cart/<int:item_id>/<action>", methods=["POST"])
def update_cart(item_id, action):
    """Handle quantity + / - and item removal in the cart."""
    cart = session.get("cart", {})
    key = str(item_id)

    if key in cart:
        if action == "plus":
            cart[key] += 1
        elif action == "minus":
            cart[key] -= 1
            if cart[key] <= 0:
                del cart[key]
        elif action == "remove":
            del cart[key]

        session["cart"] = cart
        session.modified = True

    return redirect(url_for("cart_page"))


@app.route("/place_order", methods=["POST"])
def place_order():
    """Validate student details, calculate final bill in Python, and save the order."""
    global order_counter

    cart_items, total_amount, _ = get_cart_details()
    if not cart_items:
        flash("Your cart is empty. Please add food items first.", "error")
        return redirect(url_for("home"))

    # Read form fields submitted by the student
    student_name = request.form.get("student_name", "").strip()
    roll_no = request.form.get("roll_no", "").strip()
    phone = request.form.get("phone", "").strip()

    if not student_name or not roll_no or not phone:
        flash("Please fill in Name, Roll No, and Phone Number.", "error")
        return redirect(url_for("cart_page"))

    # Create a new order with auto-incremented ID (e.g., CANTEEN-101)
    order_id = f"CANTEEN-{order_counter}"
    order_counter += 1

    new_order = {
        "id": order_id,
        "student_name": student_name,
        "roll_no": roll_no,
        "phone": phone,
        "order_items": cart_items,
        "total": total_amount,
        "estimated_time": "15 minutes",
        "status": "Preparing",
        "placed_at": datetime.now().strftime("%I:%M %p"),
    }
    orders.append(new_order)

    # Track the student's placed order IDs in their session
    my_orders = session.get("my_orders", [])
    my_orders.insert(0, order_id)
    session["my_orders"] = my_orders

    # Clear the cart after placing the order
    session["cart"] = {}
    session.modified = True

    flash(f"Order {order_id} placed successfully!", "success")
    return redirect(url_for("order_detail", order_id=order_id))


@app.route("/order/<order_id>")
def order_detail(order_id):
    """Order confirmation and live status page for a specific Order ID."""
    order = find_order_by_id(order_id)
    if not order:
        flash(f'Order "{order_id}" was not found.', "error")
        return redirect(url_for("orders_page"))

    return render_template(
        "orders.html",
        mode="order",
        order=order,
        status_flow=STATUS_FLOW,
        cart_count=get_cart_count(),
    )


@app.route("/orders")
def orders_page():
    """Student orders page: lookup any order by ID or view recent orders."""
    lookup_id = request.args.get("order_id", "").strip()
    if lookup_id:
        return redirect(url_for("order_detail", order_id=lookup_id))

    my_order_ids = session.get("my_orders", [])
    my_orders = []
    for oid in my_order_ids:
        found = find_order_by_id(oid)
        if found:
            my_orders.append(found)

    return render_template(
        "orders.html",
        mode="list",
        my_orders=my_orders,
        cart_count=get_cart_count(),
    )


@app.route("/admin")
def admin_page():
    """Admin page showing all orders and controls to update order status."""
    # Calculate quick summary counts in Python
    stats = {
        "total": len(orders),
        "preparing": sum(1 for o in orders if o["status"] == "Preparing"),
        "ready": sum(1 for o in orders if o["status"] == "Ready"),
        "delivered": sum(1 for o in orders if o["status"] == "Delivered"),
    }

    # Show newest orders first
    all_orders = list(reversed(orders))

    return render_template(
        "orders.html",
        mode="admin",
        all_orders=all_orders,
        stats=stats,
        status_flow=STATUS_FLOW,
        next_status=NEXT_STATUS,
        cart_count=get_cart_count(),
    )


@app.route("/admin/update_status/<order_id>", methods=["POST"])
def update_order_status(order_id):
    """Update an order's status (Preparing -> Ready -> Delivered)."""
    order = find_order_by_id(order_id)
    new_status = request.form.get("status", "").strip()

    if not order:
        flash(f'Order "{order_id}" not found.', "error")
    elif new_status not in STATUS_FLOW:
        flash("Invalid status selected.", "error")
    else:
        order["status"] = new_status
        flash(f'Order {order["id"]} updated to {new_status}.', "success")

    return redirect(url_for("admin_page"))


if __name__ == "__main__":
    # Use PORT from the environment (required by Render) and bind to 0.0.0.0.
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_DEBUG", "0") == "1"
    app.run(host="0.0.0.0", port=port, debug=debug)

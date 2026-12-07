from flask import Flask, jsonify, request, render_template

from db import get_db
from pricing import line_total

app = Flask(__name__)


def is_int(value):
    """True for real integers. Booleans don't count (True is 1 in Python)."""
    return isinstance(value, int) and not isinstance(value, bool)


def is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/health")
def health():
    return jsonify({"status": "ok"})


# REQ-1
@app.route("/products", methods=["GET"])
def list_products():
    conn = get_db()
    rows = conn.execute("SELECT id, name, price, stock FROM products").fetchall()
    conn.close()
    return jsonify([dict(row) for row in rows])


# REQ-2
@app.route("/products", methods=["POST"])
def add_product():
    data = request.get_json(silent=True) or {}
    name = data.get("name")
    price = data.get("price")
    stock = data.get("stock")

    if not isinstance(name, str) or not name.strip():
        return jsonify({"error": "name is required"}), 400
    if not is_number(price) or price < 0:
        return jsonify({"error": "price must be a number >= 0"}), 400
    if not is_int(stock) or stock < 0:
        return jsonify({"error": "stock must be an integer >= 0"}), 400

    conn = get_db()
    cursor = conn.execute(
        "INSERT INTO products (name, price, stock) VALUES (?, ?, ?)",
        (name.strip(), price, stock),
    )
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()
    return jsonify({"id": new_id, "name": name.strip(), "price": price, "stock": stock}), 201


# REQ-3, 4, 5, 6
@app.route("/orders", methods=["POST"])
def place_order():
    data = request.get_json(silent=True) or {}
    product_id = data.get("product_id")
    quantity = data.get("quantity")

    if not is_int(product_id):
        return jsonify({"error": "product_id must be an integer"}), 400
    if not is_int(quantity) or quantity < 1:
        return jsonify({"error": "quantity must be an integer >= 1"}), 400

    conn = get_db()
    product = conn.execute(
        "SELECT id, price, stock FROM products WHERE id = ?", (product_id,)
    ).fetchone()

    if product is None:
        conn.close()
        return jsonify({"error": "product not found"}), 404
    if quantity > product["stock"]:
        conn.close()
        return jsonify({"error": "insufficient stock"}), 409

    total = line_total(product["price"], quantity)
    cursor = conn.execute(
        "INSERT INTO orders (product_id, quantity, total) VALUES (?, ?, ?)",
        (product_id, quantity, total),
    )
    conn.execute(
        "UPDATE products SET stock = stock - ? WHERE id = ?", (quantity, product_id)
    )
    conn.commit()
    order_id = cursor.lastrowid
    remaining = product["stock"] - quantity
    conn.close()

    return jsonify({"order_id": order_id, "total": total, "remaining_stock": remaining}), 201


# REQ-7
@app.route("/orders", methods=["GET"])
def list_orders():
    conn = get_db()
    rows = conn.execute(
        """
        SELECT o.id, p.name AS product, o.quantity, o.total, o.created_at
        FROM orders o
        JOIN products p ON p.id = o.product_id
        ORDER BY o.id
        """
    ).fetchall()
    conn.close()
    return jsonify([dict(row) for row in rows])


if __name__ == "__main__":
    app.run(debug=True)
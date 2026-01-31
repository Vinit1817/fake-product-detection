from flask import Flask, render_template, request, session, redirect, url_for
from blockchain import Blockchain
import sqlite3
import uuid
import qrcode
import os

# ----------------------------
# Create Flask App
# ----------------------------
app = Flask(__name__)
app.secret_key = "supersecretkey"

# ----------------------------
# Create Blockchain Object
# ----------------------------
blockchain = Blockchain()

# ----------------------------
# Initialize Database (3 columns only)
# ----------------------------
def init_db():
    conn = sqlite3.connect("database.db")
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id TEXT PRIMARY KEY,
            name TEXT,
            manufacturer TEXT
        )
    """)
    conn.commit()
    conn.close()

init_db()

# ----------------------------
# Home Page (Add Product)
# ----------------------------
@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        name = request.form["name"]
        manufacturer = request.form["manufacturer"]

        product_id = str(uuid.uuid4())

        # Add to blockchain
        blockchain.add_block(product_id)

        # Save to database
        conn = sqlite3.connect("database.db")
        c = conn.cursor()
        c.execute("INSERT INTO products (id, name, manufacturer) VALUES (?, ?, ?)",
                  (product_id, name, manufacturer))
        conn.commit()
        conn.close()

        # Generate QR Code
        if not os.path.exists("static/qr_codes"):
            os.makedirs("static/qr_codes")

        qr = qrcode.make(product_id)
        qr_path = f"static/qr_codes/{product_id}.png"
        qr.save(qr_path)

        return f"""
        <h2>Product Added Successfully!</h2>
        <p><strong>Product ID:</strong> {product_id}</p>
        <img src='/{qr_path}' width="200">
        <br><br>
        <a href="/">Add Another Product</a>
        """

    return render_template("index.html")


# ----------------------------
# Login Page
# ----------------------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        if request.form["username"] == "admin" and request.form["password"] == "admin123":
            session["admin"] = True
            return redirect(url_for("dashboard"))
        else:
            return "Invalid Credentials"

    return render_template("login.html")


# ----------------------------
# Dashboard Page
# ----------------------------
@app.route("/dashboard")
def dashboard():
    if "admin" not in session:
        return redirect(url_for("login"))

    conn = sqlite3.connect("database.db")
    c = conn.cursor()
    c.execute("SELECT * FROM products")
    products = c.fetchall()
    conn.close()

    return render_template("dashboard.html", products=products)


# ----------------------------
# Verify Product
# ----------------------------
@app.route("/verify", methods=["GET", "POST"])
def verify():
    if request.method == "POST":
        product_id = request.form["product_id"]

        # Blockchain validation
        if not blockchain.is_valid():
            return "<h2>⚠ Warning: Blockchain Tampered!</h2>"

        conn = sqlite3.connect("database.db")
        c = conn.cursor()
        c.execute("SELECT * FROM products WHERE id=?", (product_id,))
        product = c.fetchone()
        conn.close()

        if product:
            return render_template("verify.html", status="Original Product", product=product)
        else:
            return render_template("verify.html", status="Fake Product", product=None)

    return render_template("verify.html", status=None)


# ----------------------------
# Run App
# ----------------------------
if __name__ == "__main__":
    app.run()

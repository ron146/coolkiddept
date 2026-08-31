from flask import Flask, render_template, request, redirect, url_for, session
from functools import wraps
from datetime import datetime
import json
import os


app = Flask(__name__)

app.secret_key = os.environ.get("SECRET_KEY", "dev-only-secret-key")

# =========================================================
# ADMIN LOGIN
# =========================================================

ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD")


# =========================================================
# ORDER STORAGE
# =========================================================

ORDERS_FILE = "orders.json"


def load_orders():
    if not os.path.exists(ORDERS_FILE):
        return []

    try:
        with open(ORDERS_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)

        if isinstance(data, list):
            return data

        return []

    except (json.JSONDecodeError, OSError):
        return []


def save_orders(orders):
    with open(ORDERS_FILE, "w", encoding="utf-8") as file:
        json.dump(
            orders,
            file,
            indent=4,
            ensure_ascii=False
        )


# =========================================================
# ADMIN PROTECTION
# =========================================================

def admin_required(route_function):

    @wraps(route_function)
    def wrapper(*args, **kwargs):

        if not session.get("admin_logged_in"):
            return redirect(url_for("admin_login"))

        return route_function(*args, **kwargs)

    return wrapper


# =========================================================
# HOME
# =========================================================

@app.route("/")
def home():
    return render_template("index.html")


# =========================================================
# CUSTOMER ORDER
# =========================================================

@app.route("/order", methods=["POST"])
def order():

    name = request.form.get("name", "").strip()
    phone = request.form.get("phone", "").strip()
    address = request.form.get("address", "").strip()
    items_raw = request.form.get("items", "").strip()
    total = request.form.get("total", "0").strip()

    # -----------------------------------------------------
    # REQUIRED FIELDS
    # -----------------------------------------------------

    if not name or not phone or not address or not items_raw:
        return """
        <!DOCTYPE html>
        <html>
        <head>
            <title>Order Error</title>
        </head>

        <body>

            <h1>ORDER ERROR ★</h1>

            <p>
                Some required information is missing.
            </p>

            <a href="/">
                ← RETURN TO COOLKIDDEPT.
            </a>

        </body>
        </html>
        """, 400

    # -----------------------------------------------------
    # CONVERT CART JSON
    # -----------------------------------------------------

    try:
        items = json.loads(items_raw)

    except (json.JSONDecodeError, TypeError):
        items = []

    # Make sure items is actually a list
    if not isinstance(items, list):
        items = []

    # -----------------------------------------------------
    # LOAD ORDERS
    # -----------------------------------------------------

    orders = load_orders()

    # -----------------------------------------------------
    # GENERATE ORDER NUMBER
    # -----------------------------------------------------

    order_number = 1001 + len(orders)

    # -----------------------------------------------------
    # CREATE ORDER
    # -----------------------------------------------------

    new_order = {
        "order_id": order_number,
        "date": datetime.now().strftime("%d/%m/%Y %H:%M"),
        "name": name,
        "phone": phone,
        "address": address,
        "items": items,
        "total": total,
        "payment_status": "PENDING",
        "order_status": "NEW"
    }

    # -----------------------------------------------------
    # SAVE ORDER
    # -----------------------------------------------------

    orders.append(new_order)
    save_orders(orders)

    # -----------------------------------------------------
    # TERMINAL LOG
    # -----------------------------------------------------

    print()
    print("==============================")
    print("     NEW COOLKIDDEPT ORDER")
    print("==============================")
    print("ORDER:", order_number)
    print("NAME:", name)
    print("PHONE:", phone)
    print("ADDRESS:", address)
    print("ITEMS:", items)
    print("TOTAL:", total)
    print("PAYMENT: PENDING")
    print("==============================")
    print()

    # -----------------------------------------------------
    # CUSTOMER CONFIRMATION
    # -----------------------------------------------------

    return f"""
    <!DOCTYPE html>

    <html>

    <head>

        <meta charset="UTF-8">

        <meta
            name="viewport"
            content="width=device-width, initial-scale=1.0"
        >

        <title>Order Received</title>

        <style>

            body {{
                margin: 0;
                min-height: 100vh;

                display: flex;
                align-items: center;
                justify-content: center;

                background: #050505;
                color: white;

                font-family: Arial, sans-serif;
                text-align: center;
            }}

            .box {{
                width: 90%;
                max-width: 500px;

                padding: 40px;

                border: 2px solid #888;

                background: #111;

                box-shadow:
                    0 0 30px
                    rgba(255,255,255,.15);
            }}

            h1 {{
                letter-spacing: 3px;
            }}

            .order-number {{
                color: #ffb9db;
                font-size: 20px;
                font-weight: bold;
            }}

            a {{
                display: inline-block;

                margin-top: 25px;
                padding: 10px 20px;

                color: #111;
                background: #eee;

                text-decoration: none;
                font-weight: bold;
            }}

        </style>

    </head>

    <body>

        <div class="box">

            <h1>
                ORDER RECEIVED ★
            </h1>

            <p class="order-number">
                ORDER #{order_number}
            </p>

            <p>
                Thank you for shopping with
                COOLKIDDEPT.
            </p>

            <p>
                Your order has been received.
            </p>

            <p>
                Payment status:
                <strong>PENDING</strong>
            </p>

            <a href="/">
                ← BACK TO SHOP
            </a>

        </div>

    </body>

    </html>
    """


# =========================================================
# ADMIN LOGIN
# =========================================================

@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():

    if request.method == "POST":

        username = request.form.get("username", "")
        password = request.form.get("password", "")

        if (
            username == ADMIN_USERNAME
            and password == ADMIN_PASSWORD
        ):

            session["admin_logged_in"] = True

            return redirect(
                url_for("admin_orders")
            )

        return """
        <!DOCTYPE html>

        <html>

        <head>

            <title>Access Denied</title>

        </head>

        <body>

            <h1>
                ACCESS DENIED ★
            </h1>

            <p>
                Incorrect username or password.
            </p>

            <a href="/admin/login">
                TRY AGAIN
            </a>

        </body>

        </html>
        """

    return """
    <!DOCTYPE html>

    <html>

    <head>

        <meta charset="UTF-8">

        <meta
            name="viewport"
            content="width=device-width, initial-scale=1.0"
        >

        <title>
            CoolKidDept. Admin
        </title>

        <style>

            * {
                box-sizing: border-box;
            }

            body {
                margin: 0;
                min-height: 100vh;

                display: flex;
                align-items: center;
                justify-content: center;

                background: #050505;
                color: white;

                font-family: Arial, sans-serif;
            }

            .login {
                width: 90%;
                max-width: 400px;

                padding: 30px;

                background: #111;

                border: 2px solid #888;

                box-shadow:
                    0 0 30px
                    rgba(255,255,255,.15);
            }

            h1 {
                text-align: center;

                font-family:
                    Impact,
                    Arial Black,
                    sans-serif;

                letter-spacing: 3px;
            }

            p {
                text-align: center;
            }

            label {
                display: block;

                margin-top: 15px;

                font-size: 11px;
                letter-spacing: 2px;
            }

            input {
                width: 100%;

                padding: 11px;

                margin-top: 6px;

                background: #050505;
                color: white;

                border: 1px solid #777;
            }

            button {
                width: 100%;

                padding: 12px;

                margin-top: 20px;

                background:
                    linear-gradient(
                        #fff,
                        #888
                    );

                border: 1px solid #555;

                font-weight: bold;

                cursor: pointer;
            }

        </style>

    </head>

    <body>

        <div class="login">

            <h1>
                COOLKIDDEPT.
            </h1>

            <p>
                ★ ADMIN ACCESS ★
            </p>

            <form method="POST">

                <label>
                    USERNAME
                </label>

                <input
                    type="text"
                    name="username"
                    required
                >

                <label>
                    PASSWORD
                </label>

                <input
                    type="password"
                    name="password"
                    required
                >

                <button type="submit">
                    ★ ENTER ADMIN ★
                </button>

            </form>

        </div>

    </body>

    </html>
    """


# =========================================================
# ADMIN ORDERS
# =========================================================

@app.route("/admin/orders")
@admin_required
def admin_orders():

    orders = load_orders()

    # -----------------------------------------------------
    # PREPARE EVERY ORDER
    # -----------------------------------------------------

    for order_data in orders:

        raw_items = order_data.get("items", [])

        # -------------------------------------------------
        # NEW ORDERS
        # -------------------------------------------------

        if isinstance(raw_items, list):

            products = raw_items

        # -------------------------------------------------
        # JSON STRING ORDERS
        # -------------------------------------------------

        elif isinstance(raw_items, str):

            try:

                parsed_items = json.loads(raw_items)

                if isinstance(parsed_items, list):
                    products = parsed_items
                else:
                    products = []

            except (json.JSONDecodeError, TypeError):

                products = []

        else:

            products = []

        # -------------------------------------------------
        # NORMALIZE PRODUCTS
        # -------------------------------------------------

        clean_products = []

        for product in products:

            if not isinstance(product, dict):
                continue

            clean_products.append({
                "productName": product.get(
                    "productName",
                    product.get("name", "Unknown Product")
                ),

                "name": product.get(
                    "name",
                    product.get("productName", "Unknown Product")
                ),

                "size": product.get(
                    "size",
                    ""
                ),

                "quantity": product.get(
                    "quantity",
                    1
                ),

                "price": product.get(
                    "price",
                    0
                ),

                "image": product.get(
                    "image",
                    ""
                )
            })

        order_data["products"] = clean_products

    # -----------------------------------------------------
    # NEWEST ORDERS FIRST
    # -----------------------------------------------------

    orders.reverse()

    # -----------------------------------------------------
    # SEND TO JINJA
    # -----------------------------------------------------

    return render_template(
        "admin_orders.html",
        orders=orders
    )


# =========================================================
# ADMIN ROOT
# =========================================================

@app.route("/admin")
def admin():

    return redirect(
        url_for("admin_login")
    )


# =========================================================
# LOGOUT
# =========================================================

@app.route("/admin/logout")
def admin_logout():

    session.clear()

    return redirect(
        url_for("admin_login")
    )


# =========================================================
# RUN SERVER
# =========================================================

if __name__ == "__main__":

    app.run(
        debug=True
    )
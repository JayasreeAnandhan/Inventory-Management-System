
from flask import Flask, render_template, request, redirect, url_for, session
from database import get_db_connection
from werkzeug.security import generate_password_hash, check_password_hash


app = Flask(__name__)
app.secret_key = "inventory_secret_key"


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = generate_password_hash(request.form["password"])

        db = get_db_connection()
        cursor = db.cursor()

        cursor.execute(
            "INSERT INTO users (username, password) VALUES (%s, %s)",
            (username, password)
        )

        db.commit()
        cursor.close()
        db.close()

        return redirect(url_for("login"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        db = get_db_connection()
        cursor = db.cursor()

        cursor.execute(
            "SELECT * FROM users WHERE username = %s",
            (username,)
        )

        user = cursor.fetchone()

        cursor.close()
        db.close()

        if user and check_password_hash(user[2], password):
            session["username"] = username
            return redirect(url_for("home"))

        return "Invalid username or password"

    return render_template("login.html")

@app.route("/logout")
def logout():
    session.pop("username", None)
    return redirect(url_for("login"))



# HOME / DASHBOARD
@app.route("/")
def home():
    if "username" not in session:
        return redirect(url_for("login"))

    db = get_db_connection()
    cursor = db.cursor()

    # Total Products
    cursor.execute("SELECT COUNT(*) FROM Products")
    total_products = cursor.fetchone()[0]

    # Total Stock In
    cursor.execute("SELECT SUM(Stock_in) FROM inventorys")
    stock_in = cursor.fetchone()[0] or 0

    # Total Stock Out
    cursor.execute("SELECT SUM(Stock_out) FROM inventorys")
    stock_out = cursor.fetchone()[0] or 0

    # Total Stock
    cursor.execute("SELECT SUM(stock) FROM Products")
    total_stock = cursor.fetchone()[0] or 0

    # Get all products
    cursor.execute("SELECT * FROM Products")
    products = cursor.fetchall()

    cursor.execute("""
        SELECT inventorys.ID, Products.ProductName,
               inventorys.Stock_in, inventorys.Stock_out,
               inventorys.Date
        FROM inventorys
        JOIN Products
        ON inventorys.ProductID = Products.ProductID
        ORDER BY inventorys.Date DESC
    """)

    stock_history = cursor.fetchall()

    cursor.close()
    db.close()

    return render_template(
        "dashboard.html",
        total_products=total_products,
        stock_in=stock_in,
        stock_out=stock_out,
        total_stock=total_stock,
        products=products,
        stock_history = stock_history
    )


# ADD PRODUCT
@app.route("/add_product", methods=["POST"])
def add_product():

    name = request.form["product_name"]
    price = request.form["price"]
    stock = int(request.form["stock"])

    db = get_db_connection()
    cursor = db.cursor()

    # Generate next Product ID
    cursor.execute("SELECT MAX(ProductID) FROM Products")
    result = cursor.fetchone()[0]
    new_id = (result or 0) + 1

    # Insert product
    cursor.execute(
        "INSERT INTO Products (ProductID, ProductName, Price, stock) VALUES (%s, %s, %s, %s)",
        (new_id, name, price, stock)
    )

    db.commit()

    cursor.close()
    db.close()

    return redirect(url_for("home"))


# STOCK IN
@app.route("/stock_in", methods=["POST"])
def stock_in():

    product_id = int(request.form["product_id"])
    quantity = int(request.form["quantity"])

    if quantity <= 0:
        return "Quantity must be greater than zero", 400

    db = get_db_connection()
    cursor = db.cursor()

    try:

        # Insert stock-in history
        # MySQL trigger automatically updates Products.stock
        cursor.execute(
            "INSERT INTO inventorys (ProductID, Stock_in, Stock_out, Date) VALUES (%s, %s, %s, NOW())",
            (product_id, quantity, 0)
        )

        db.commit()

    except Exception:
        db.rollback()
        raise

    finally:
        cursor.close()
        db.close()

    return redirect(url_for("home"))


# STOCK OUT
@app.route("/stock_out", methods=["POST"])
def stock_out():

    product_id = int(request.form["product_id"])
    quantity = int(request.form["quantity"])

    if quantity <= 0:
        return "Quantity must be greater than zero", 400

    db = get_db_connection()
    cursor = db.cursor()

    try:
        # Check available stock
        cursor.execute(
            "SELECT stock FROM Products WHERE ProductID = %s",
            (product_id,)
        )

        result = cursor.fetchone()

        if result is None:
            return "Product ID not found", 404

        current_stock = result[0]

        if quantity > current_stock:
            return "Insufficient stock!", 400

        # Insert stock-out history.
        # MySQL trigger automatically reduces Products.stock.
        cursor.execute(
            "INSERT INTO inventorys (ProductID, Stock_in, Stock_out, Date) VALUES (%s, %s, %s, NOW())",
            (product_id, 0, quantity)
        )

        db.commit()

    except Exception:
        db.rollback()
        raise

    finally:
        cursor.close()
        db.close()

    return redirect(url_for("home"))


# DELETE PRODUCT
@app.route("/delete_product/<int:product_id>", methods=["POST"])
def delete_product(product_id):

    db = get_db_connection()
    cursor = db.cursor()

    try:
        # Check whether the product has stock history
        cursor.execute(
            "SELECT COUNT(*) FROM inventorys WHERE ProductID = %s",
            (product_id,)
        )

        history_count = cursor.fetchone()[0]

        if history_count > 0:
            return "Cannot delete this product because stock history exists!"

        # Delete product
        cursor.execute(
            "DELETE FROM Products WHERE ProductID = %s",
            (product_id,)
        )

        db.commit()

    except Exception:
        db.rollback()
        raise

    finally:
        cursor.close()
        db.close()

    return redirect(url_for("home"))

# EDIT PRODUCT
@app.route("/edit_product/<int:product_id>", methods=["POST"])
def edit_product(product_id):

    name = request.form["product_name"]
    price = request.form["price"]

    db = get_db_connection()
    cursor = db.cursor()

    cursor.execute(
        "UPDATE Products SET ProductName=%s, Price=%s WHERE ProductID=%s",
        (name, price, product_id)
    )

    db.commit()
    cursor.close()
    db.close()

    return redirect(url_for("home"))



if __name__ == "__main__":
    app.run(debug=True)
=======
from flask import Flask, render_template, request, redirect, url_for, session
from database import get_db_connection
from werkzeug.security import generate_password_hash, check_password_hash


app = Flask(__name__)
app.secret_key = "inventory_secret_key"


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = generate_password_hash(request.form["password"])

        db = get_db_connection()
        cursor = db.cursor()

        cursor.execute(
            "INSERT INTO users (username, password) VALUES (%s, %s)",
            (username, password)
        )

        db.commit()
        cursor.close()
        db.close()

        return redirect(url_for("login"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        db = get_db_connection()
        cursor = db.cursor()

        cursor.execute(
            "SELECT * FROM users WHERE username = %s",
            (username,)
        )

        user = cursor.fetchone()

        cursor.close()
        db.close()

        if user and check_password_hash(user[2], password):
            session["username"] = username
            return redirect(url_for("home"))

        return "Invalid username or password"

    return render_template("login.html")

@app.route("/logout")
def logout():
    session.pop("username", None)
    return redirect(url_for("login"))



# HOME / DASHBOARD
@app.route("/")
def home():
    if "username" not in session:
        return redirect(url_for("login"))

    db = get_db_connection()
    cursor = db.cursor()

    # Total Products
    cursor.execute("SELECT COUNT(*) FROM Products")
    total_products = cursor.fetchone()[0]

    # Total Stock In
    cursor.execute("SELECT SUM(Stock_in) FROM inventorys")
    stock_in = cursor.fetchone()[0] or 0

    # Total Stock Out
    cursor.execute("SELECT SUM(Stock_out) FROM inventorys")
    stock_out = cursor.fetchone()[0] or 0

    # Total Stock
    cursor.execute("SELECT SUM(stock) FROM Products")
    total_stock = cursor.fetchone()[0] or 0

    # Get all products
    cursor.execute("SELECT * FROM Products")
    products = cursor.fetchall()

    cursor.execute("""
        SELECT inventorys.ID, Products.ProductName,
               inventorys.Stock_in, inventorys.Stock_out,
               inventorys.Date
        FROM inventorys
        JOIN Products
        ON inventorys.ProductID = Products.ProductID
        ORDER BY inventorys.Date DESC
    """)

    stock_history = cursor.fetchall()

    cursor.close()
    db.close()

    return render_template(
        "dashboard.html",
        total_products=total_products,
        stock_in=stock_in,
        stock_out=stock_out,
        total_stock=total_stock,
        products=products,
        stock_history = stock_history
    )


# ADD PRODUCT
@app.route("/add_product", methods=["POST"])
def add_product():

    name = request.form["product_name"]
    price = request.form["price"]
    stock = int(request.form["stock"])

    db = get_db_connection()
    cursor = db.cursor()

    # Generate next Product ID
    cursor.execute("SELECT MAX(ProductID) FROM Products")
    result = cursor.fetchone()[0]
    new_id = (result or 0) + 1

    # Insert product
    cursor.execute(
        "INSERT INTO Products (ProductID, ProductName, Price, stock) VALUES (%s, %s, %s, %s)",
        (new_id, name, price, stock)
    )

    db.commit()

    cursor.close()
    db.close()

    return redirect(url_for("home"))


# STOCK IN
@app.route("/stock_in", methods=["POST"])
def stock_in():

    product_id = int(request.form["product_id"])
    quantity = int(request.form["quantity"])

    if quantity <= 0:
        return "Quantity must be greater than zero", 400

    db = get_db_connection()
    cursor = db.cursor()

    try:

        # Insert stock-in history
        # MySQL trigger automatically updates Products.stock
        cursor.execute(
            "INSERT INTO inventorys (ProductID, Stock_in, Stock_out, Date) VALUES (%s, %s, %s, NOW())",
            (product_id, quantity, 0)
        )

        db.commit()

    except Exception:
        db.rollback()
        raise

    finally:
        cursor.close()
        db.close()

    return redirect(url_for("home"))


# STOCK OUT
@app.route("/stock_out", methods=["POST"])
def stock_out():

    product_id = int(request.form["product_id"])
    quantity = int(request.form["quantity"])

    if quantity <= 0:
        return "Quantity must be greater than zero", 400

    db = get_db_connection()
    cursor = db.cursor()

    try:
        # Check available stock
        cursor.execute(
            "SELECT stock FROM Products WHERE ProductID = %s",
            (product_id,)
        )

        result = cursor.fetchone()

        if result is None:
            return "Product ID not found", 404

        current_stock = result[0]

        if quantity > current_stock:
            return "Insufficient stock!", 400

        # Insert stock-out history.
        # MySQL trigger automatically reduces Products.stock.
        cursor.execute(
            "INSERT INTO inventorys (ProductID, Stock_in, Stock_out, Date) VALUES (%s, %s, %s, NOW())",
            (product_id, 0, quantity)
        )

        db.commit()

    except Exception:
        db.rollback()
        raise

    finally:
        cursor.close()
        db.close()

    return redirect(url_for("home"))


# DELETE PRODUCT
@app.route("/delete_product/<int:product_id>", methods=["POST"])
def delete_product(product_id):

    db = get_db_connection()
    cursor = db.cursor()

    try:
        # Check whether the product has stock history
        cursor.execute(
            "SELECT COUNT(*) FROM inventorys WHERE ProductID = %s",
            (product_id,)
        )

        history_count = cursor.fetchone()[0]

        if history_count > 0:
            return "Cannot delete this product because stock history exists!"

        # Delete product
        cursor.execute(
            "DELETE FROM Products WHERE ProductID = %s",
            (product_id,)
        )

        db.commit()

    except Exception:
        db.rollback()
        raise

    finally:
        cursor.close()
        db.close()

    return redirect(url_for("home"))

# EDIT PRODUCT
@app.route("/edit_product/<int:product_id>", methods=["POST"])
def edit_product(product_id):

    name = request.form["product_name"]
    price = request.form["price"]

    db = get_db_connection()
    cursor = db.cursor()

    cursor.execute(
        "UPDATE Products SET ProductName=%s, Price=%s WHERE ProductID=%s",
        (name, price, product_id)
    )

    db.commit()
    cursor.close()
    db.close()

    return redirect(url_for("home"))



if __name__ == "__main__":
    app.run(debug=True)


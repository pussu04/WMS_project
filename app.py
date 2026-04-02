from flask import Flask, render_template, request, redirect, jsonify, session
import sqlite3
from generate_qr import create_qr

app = Flask(__name__)
app.secret_key = "secret123"
# DATABASE CONNECTION
def connect_db():
    return sqlite3.connect("database.db")


# INIT DATABASE (AUTO CREATE TABLE)
def init_db():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        shelf TEXT,
        qr_data TEXT,
        status TEXT
    )
    """)

    conn.commit()
    conn.close()


# HOME PAGE
@app.route("/")
def home():

    if "user" not in session:
        return redirect("/login")

    conn = connect_db()
    cursor = conn.cursor()

    total = cursor.execute("SELECT COUNT(*) FROM items").fetchone()[0]
    in_items = cursor.execute("SELECT COUNT(*) FROM items WHERE status='IN'").fetchone()[0]
    out_items = cursor.execute("SELECT COUNT(*) FROM items WHERE status='OUT'").fetchone()[0]

    conn.close()

    return render_template("index.html", total=total, in_items=in_items, out_items=out_items)

# ADD ITEM
@app.route("/add", methods=["GET", "POST"])
def add_item():

    # 🔴 ADD THIS (FIRST LINE INSIDE FUNCTION)
    if "user" not in session:
        return redirect("/login")

    # 👇 Existing code continues
    if request.method == "POST":

        name = request.form["name"]
        shelf = request.form["shelf"]

        qr_data = name + "_" + shelf

        create_qr(qr_data)

        conn = connect_db()
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO items(name,shelf,qr_data,status) VALUES(?,?,?,?)",
            (name, shelf, qr_data, "IN")
        )

        conn.commit()
        conn.close()

        return redirect("/inventory")

    return render_template("add_item.html")


# INVENTORY PAGE
@app.route("/inventory")
def inventory():

    if "user" not in session:
        return redirect("/login")

    search = request.args.get("search")

    conn = connect_db()
    cursor = conn.cursor()

    if search:
        items = cursor.execute(
            "SELECT * FROM items WHERE name LIKE ?",
            ('%' + search + '%',)
        ).fetchall()
    else:
        items = cursor.execute("SELECT * FROM items").fetchall()

    conn.close()

    return render_template("inventory.html", items=items)

# MARK OUT
@app.route("/out/<int:item_id>")
def mark_out(item_id):

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE items SET status='OUT' WHERE id=?",
        (item_id,)
    )

    conn.commit()
    conn.close()

    return redirect("/inventory")


# MARK IN
@app.route("/in/<int:item_id>")
def mark_in(item_id):

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE items SET status='IN' WHERE id=?",
        (item_id,)
    )

    conn.commit()
    conn.close()

    return redirect("/inventory")


# DELETE ITEM
@app.route("/delete/<int:item_id>")
def delete_item(item_id):

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM items WHERE id=?", (item_id,))

    conn.commit()
    conn.close()

    return redirect("/inventory")


# SCAN QR (AUTO TOGGLE)
@app.route("/scan/<qr_data>")
def scan_item(qr_data):

    conn = connect_db()
    cursor = conn.cursor()

    item = cursor.execute(
        "SELECT status FROM items WHERE qr_data=?",
        (qr_data,)
    ).fetchone()

    if item:

        current_status = item[0]

        if current_status == "IN":
            new_status = "OUT"
        else:
            new_status = "IN"

        cursor.execute(
            "UPDATE items SET status=? WHERE qr_data=?",
            (new_status, qr_data)
        )

        conn.commit()

    conn.close()

    return redirect("/inventory")


# SCAN PAGE
@app.route("/scanpage")
def scan_page():
    return render_template("scan.html")


# API - GET ITEMS
@app.route("/api/items", methods=["GET"])
def api_items():

    conn = connect_db()
    cursor = conn.cursor()

    items = cursor.execute("SELECT * FROM items").fetchall()
    conn.close()

    data = []

    for item in items:
        data.append({
            "id": item[0],
            "name": item[1],
            "shelf": item[2],
            "qr_data": item[3],
            "status": item[4]
        })

    return jsonify(data)


# API - ADD ITEM
@app.route("/api/add_item", methods=["POST"])
def api_add_item():

    data = request.json

    name = data["name"]
    shelf = data["shelf"]

    qr_data = name + "_" + shelf

    create_qr(qr_data)

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO items(name,shelf,qr_data,status) VALUES(?,?,?,?)",
        (name, shelf, qr_data, "IN")
    )

    conn.commit()
    conn.close()

    return jsonify({"message": "Item added successfully"})


# API - SCAN
@app.route("/api/scan", methods=["POST"])
def api_scan():

    data = request.json
    qr_data = data["qr_data"]

    conn = connect_db()
    cursor = conn.cursor()

    item = cursor.execute(
        "SELECT status FROM items WHERE qr_data=?",
        (qr_data,)
    ).fetchone()

    if item:

        current_status = item[0]

        if current_status == "IN":
            new_status = "OUT"
        else:
            new_status = "IN"

        cursor.execute(
            "UPDATE items SET status=? WHERE qr_data=?",
            (new_status, qr_data)
        )

        conn.commit()
        conn.close()

        return jsonify({
            "message": "Status updated",
            "new_status": new_status
        })

    conn.close()

    return jsonify({"message": "Item not found"})

@app.route("/login", methods=["GET","POST"])
def login():

    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        if username == "reddyprasanth6454@gmail.com" and password == "1234":
            session["user"] = username
            return redirect("/")
        else:
            return "Invalid login"

    return render_template("login.html")

@app.route("/register", methods=["GET","POST"])
def register():

    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        # Simple registration flow; in real app, save to DB + hash password
        session["user"] = username
        return redirect("/")

    return render_template("register.html")

@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect("/login")
# RUN APP
if __name__ == "__main__":
    init_db()
    app.run(debug=True)
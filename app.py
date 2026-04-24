from flask import Flask, render_template, request, redirect, session, make_response
import sqlite3

app = Flask(__name__)
app.secret_key = "secret123"

# DB
def init_db():
    conn = sqlite3.connect("database.db")
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        password TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS bookings(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        event TEXT,
        seats INTEGER
    )
    """)

    conn.commit()
    conn.close()

init_db()

# LOGIN
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect("database.db")
        cur = conn.cursor()

        cur.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
        user = cur.fetchone()
        conn.close()

        if user:
            session["user"] = username
            return redirect("/dashboard")
        else:
            return "Invalid Login ❌"

    return render_template("login.html")

# REGISTER
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect("database.db")
        cur = conn.cursor()

        cur.execute("INSERT INTO users(username, password) VALUES(?,?)", (username, password))
        conn.commit()
        conn.close()

        return redirect("/")

    return render_template("register.html")

# DASHBOARD
@app.route("/dashboard")
def dashboard():
    if "user" in session:
        return render_template("dashboard.html", user=session["user"])
    return redirect("/")

# BOOKING
@app.route("/booking", methods=["GET", "POST"])
def booking():
    if "user" not in session:
        return redirect("/")

    if request.method == "POST":
        session["event"] = request.form["event"]
        session["seats"] = request.form["seats"]
        return redirect("/payment")

    return render_template("booking.html")

# PAYMENT
@app.route("/payment", methods=["GET", "POST"])
def payment():
    if "user" not in session:
        return redirect("/")

    if request.method == "POST":
        card = request.form["card"]

        if card == "1234":
            conn = sqlite3.connect("database.db")
            cur = conn.cursor()

            cur.execute("INSERT INTO bookings(username, event, seats) VALUES(?,?,?)",
                        (session["user"], session["event"], session["seats"]))

            conn.commit()
            conn.close()

            return redirect("/ticket")
        else:
            return "Payment Failed ❌"

    return render_template("payment.html")

# VIEW TICKET
@app.route("/ticket")
def ticket():
    if "user" not in session:
        return redirect("/")

    conn = sqlite3.connect("database.db")
    cur = conn.cursor()

    cur.execute("SELECT * FROM bookings WHERE username=?", (session["user"],))
    data = cur.fetchall()
    conn.close()

    return render_template("ticket.html", bookings=data)

# DOWNLOAD TICKET
@app.route("/download/<int:ticket_id>")
def download(ticket_id):
    conn = sqlite3.connect("database.db")
    cur = conn.cursor()

    cur.execute("SELECT * FROM bookings WHERE id=?", (ticket_id,))
    ticket = cur.fetchone()
    conn.close()

    if not ticket:
        return "Ticket not found"

    content = f"""
E-Ticketing System
-------------------
User: {ticket[1]}
Event: {ticket[2]}
Seats: {ticket[3]}
"""

    response = make_response(content)
    response.headers["Content-Disposition"] = f"attachment; filename=ticket_{ticket_id}.txt"
    response.headers["Content-Type"] = "text/plain"

    return response

# LOGOUT
@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)
from flask import Flask, render_template, request, redirect, url_for, session
import mysql.connector

app = Flask(__name__)
app.secret_key = "supersecretkey123"  # Needed for session management

# ================== DATABASE CONNECTION ==================
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",
    database="titicompany_db"
)
cursor = db.cursor()

# ============ CREATE TABLES ============

cursor.execute("""
CREATE TABLE IF NOT EXISTS registrations (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    course VARCHAR(100) NOT NULL
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS contacts (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL,
    message TEXT NOT NULL
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS admin_users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL
)
""")

# Insert default admin if not exists
cursor.execute("SELECT * FROM admin_users WHERE username='admin'")
if not cursor.fetchone():
    cursor.execute(
        "INSERT INTO admin_users (username, password) VALUES (%s, %s)",
        ("admin", "password123")
    )
    db.commit()

# ============ ROUTES ============

@app.route("/")
def home():
    return render_template("home.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        course = request.form["course"]
        cursor.execute(
            "INSERT INTO registrations (name, email, course) VALUES (%s, %s, %s)",
            (name, email, course)
        )
        db.commit()
        return render_template("thankyou_register.html", name=name, email=email, course=course)
    return render_template("register.html")

@app.route("/courses")
def courses():
    return render_template("courses.html")

@app.route("/contact", methods=["GET", "POST"])
def contact():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        message = request.form["message"]
        cursor.execute(
            "INSERT INTO contacts (name, email, message) VALUES (%s, %s, %s)",
            (name, email, message)
        )
        db.commit()
        return render_template("thankyou_contact.html", name=name, email=email, message=message)
    return render_template("contact.html")

# ============ ADMIN LOGIN ============

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        cursor.execute(
            "SELECT * FROM admin_users WHERE username=%s AND password=%s",
            (username, password)
        )
        user = cursor.fetchone()
        if user:
            session["logged_in"] = True
            session["username"] = username
            return redirect(url_for("admin"))
        else:
            return render_template("login.html", error="Invalid username or password")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.pop("logged_in", None)
    session.pop("username", None)
    return redirect(url_for("home"))

# ============ ADMIN PANEL ============

@app.route("/admin")
def admin():
    if not session.get("logged_in"):
        return redirect(url_for("login"))

    cursor.execute("SELECT * FROM registrations ORDER BY id DESC")
    registrations = cursor.fetchall()

    cursor.execute("SELECT * FROM contacts ORDER BY id DESC")
    contacts = cursor.fetchall()

    return render_template("admin.html", registrations=registrations, contacts=contacts)

# ============ DELETE FUNCTIONALITY ============

@app.route("/delete_registration/<int:id>", methods=["POST"])
def delete_registration(id):
    if not session.get("logged_in"):
        return redirect(url_for("login"))
    cursor.execute("DELETE FROM registrations WHERE id=%s", (id,))
    db.commit()
    return redirect(url_for("admin"))

@app.route("/delete_contact/<int:id>", methods=["POST"])
def delete_contact(id):
    if not session.get("logged_in"):
        return redirect(url_for("login"))
    cursor.execute("DELETE FROM contacts WHERE id=%s", (id,))
    db.commit()
    return redirect(url_for("admin"))

# ================== RUN APP ==================
if __name__ == "__main__":
    app.run(debug=True)

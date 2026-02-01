from flask import Flask, request, render_template, send_file, redirect, url_for, flash, session
from flask_mail import Mail, Message
import os
import cv2
import numpy as np
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "7d93b1f44f14cfcaebfa6d9b6c9f8e5"

# Email config
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = 'siri45707@gmail.com'
app.config['MAIL_PASSWORD'] = 'bjli ddkm rsyr apgr'
mail = Mail(app)

UPLOAD_FOLDER = "uploads"
PROCESSED_FOLDER = "processed"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(PROCESSED_FOLDER, exist_ok=True)

# Initialize SQLite Database
def init_db():
    conn = sqlite3.connect('flood_assessment.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS FloodReport (
            report_id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            location TEXT NOT NULL,
            damage_percentage REAL NOT NULL,
            severity TEXT NOT NULL,
            level_measurement REAL
        )
    ''')
    conn.commit()
    conn.close()

# Calculate damage
def calculate_damage(pre_flood_path, post_flood_path):
    pre_img = cv2.imread(pre_flood_path)
    post_img = cv2.imread(post_flood_path)

    if pre_img is None or post_img is None:
        raise ValueError("One or both images couldn't be read.")

    pre_gray = cv2.cvtColor(pre_img, cv2.COLOR_BGR2GRAY)
    post_gray = cv2.cvtColor(post_img, cv2.COLOR_BGR2GRAY)
    diff = cv2.absdiff(pre_gray, post_gray)
    _, damage_mask = cv2.threshold(diff, 20, 255, cv2.THRESH_BINARY)

    total_pixels = damage_mask.size
    damaged_pixels = np.count_nonzero(damage_mask)
    damage_percentage = (damaged_pixels / total_pixels) * 100

    severity = "Low"
    if damage_percentage > 10:
        severity = "Moderate"
    if damage_percentage > 30:
        severity = "Severe"

    post_img[damage_mask > 0] = [0, 0, 255]
    processed_image_path = os.path.join(PROCESSED_FOLDER, "damage_overlay.jpg")
    cv2.imwrite(processed_image_path, post_img)

    return damage_percentage, severity, processed_image_path

# LOGIN
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        conn = sqlite3.connect('flood_assessment.db')
        cursor = conn.cursor()
        cursor.execute("SELECT user_id, password FROM Users WHERE email = ?", (email,))
        user = cursor.fetchone()
        conn.close()

        if user and check_password_hash(user[1], password):
            session['user_id'] = user[0]
            flash('Login successful', 'success')
            return redirect(url_for('index'))
        else:
            flash('Invalid email or password', 'danger')
    return render_template('login.html')

# REGISTER
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        hashed_pw = generate_password_hash(password)

        try:
            conn = sqlite3.connect('flood_assessment.db')
            cursor = conn.cursor()
            cursor.execute("INSERT INTO Users (email, password) VALUES (?, ?)", (email, hashed_pw))
            conn.commit()
            conn.close()
            flash('Registration successful. Please log in.', 'success')
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash('Email already registered.', 'danger')
            return redirect(url_for('register'))

    return render_template('register.html')

# LOGOUT
@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("login"))

# INDEX
@app.route("/index", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        try:
            pre_flood = request.files["pre_flood"]
            post_flood = request.files["post_flood"]
            date = request.form.get("date")
            location = request.form.get("location")

            if not pre_flood or not post_flood:
                return "Both pre-flood and post-flood images are required."

            pre_path = os.path.join(UPLOAD_FOLDER, "pre_flood.jpg")
            post_path = os.path.join(UPLOAD_FOLDER, "post_flood.jpg")
            pre_flood.save(pre_path)
            post_flood.save(post_path)

            damage_percentage, severity, _ = calculate_damage(pre_path, post_path)

            # Calculate the level dynamically (example logic)
            if damage_percentage > 80:
                level = 5.0  # Severe damage
            elif damage_percentage > 50:
                level = 4.0  # High damage
            elif damage_percentage > 20:
                level = 3.0  # Moderate damage
            else:
                level = 2.0  # Low damage

            conn = sqlite3.connect('flood_assessment.db')
            cursor = conn.cursor()
            cursor.execute(''' 
                INSERT INTO FloodReport (date, location, damage_percentage, severity, level_measurement)
                VALUES (?, ?, ?, ?, ?)
            ''', (date, location, damage_percentage, severity, level))
            conn.commit()
            conn.close()

            return render_template("results.html",
                                   damage_percentage=f"{damage_percentage:.2f}",
                                   severity=severity,
                                   date=date,
                                   location=location,
                                   level=level)
        except Exception as e:
            return f"Error calculating damage: {str(e)}"
    return render_template("index.html")


# FORGOT PASSWORD
@app.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():
    if request.method == "POST":
        email = request.form.get("email")
        if email:
            msg = Message("Password Reset Request",
                          sender="siri45707@gmail.com",
                          recipients=[email])
            msg.body = "Here is your password reset link: http://localhost:5000/reset-password"
            try:
                mail.send(msg)
                flash("Password reset link has been sent to your email.", "success")
            except Exception as e:
                flash(f"Error sending email: {e}", "danger")
        else:
            flash("Please enter a valid email.", "warning")
        return redirect(url_for('forgot_password'))
    return render_template("forgot-password.html")

# RESET PASSWORD
@app.route("/reset-password", methods=["GET", "POST"])
def reset_password():
    if request.method == "POST":
        email = request.form.get("email")
        new_password = request.form.get("new_password")
        confirm_password = request.form.get("confirm_password")

        if not email or not new_password or not confirm_password:
            flash("All fields are required.", "warning")
            return redirect(url_for("reset_password"))

        if new_password != confirm_password:
            flash("Passwords do not match.", "danger")
            return redirect(url_for("reset_password"))

        hashed_password = generate_password_hash(new_password)

        conn = sqlite3.connect('flood_assessment.db')
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM Users WHERE email = ?", (email,))
        user = cursor.fetchone()

        if user:
            cursor.execute("UPDATE Users SET password = ? WHERE email = ?", (hashed_password, email))
            conn.commit()
            flash("Your password has been reset successfully.", "success")
            return redirect(url_for("login"))
        else:
            flash("Email not found.", "danger")
        conn.close()

    return render_template("reset-password.html")

# PROCESSED IMAGE
@app.route("/processed_image/<filename>")
def processed_image(filename):
    image_path = os.path.join(PROCESSED_FOLDER, filename)
    if os.path.exists(image_path):
        return send_file(image_path, mimetype="image/jpeg")
    return "No processed image found", 404

# MAIN
if __name__ == "__main__":
    init_db()
    print("Database initialized successfully.")
    app.run(debug=True)

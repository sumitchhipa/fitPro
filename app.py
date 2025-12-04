import os
import json
import random
import pickle
import pymysql
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask import jsonify
from werkzeug.security import generate_password_hash, check_password_hash
import requests


def send_to_n8n(event_type, username, email, user_id=None):
    data = {
        "event": event_type,      # register / login
        "username": username,
        "email": email,
        "user_id": user_id
    }
     
    try:
        requests.post(
            "https://sumitchhipa001.app.n8n.cloud/webhook-test/fitpro",   # <-- yahan apne n8n webhook ka URL daalna
            json=data,
            timeout=5
        )
    except Exception as e:
        print("N8N ERROR:", e)


app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET", "dev-secret-key")

USERS_FILE = "users.json"
WORKOUTS_FILE = "workouts.json"
MESSAGES_FILE = "messages.json"

# ------------------ Machine Learning + Database Setup ------------------
import time
import pymysql

# ------------------ Machine Learning + Database Setup ------------------
import pickle
import numpy as np
from train_model import predict_goal  # assuming your train_model.predict_goal exists

# Wait until MySQL is ready
while True:
    try:
        db = pymysql.connect(
            host="localhost",
            user="root",
            password="12345",
            database="fitpro_db"
        )
        cursor = db.cursor()
        print("✅ Database & ML model connected successfully!")
        break
    except Exception as e:
        print("⏳ MySQL not ready yet... retrying in 2 seconds...")
        time.sleep(2)

# Admin credentials
ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "admin123")


# ========== Utility functions ==========
def load_json(path):
    if not os.path.exists(path):
        return {}
    with open(path, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return {}

def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

def load_users():
    return load_json(USERS_FILE)

def save_users(users):
    save_json(USERS_FILE, users)

def create_user(username, password_plain, email, phone, gender, age):
    users = load_users()
    users[username] = {
        "password_hash": generate_password_hash(password_plain),
        "email": email,
        "phone": phone,
        "gender": gender,
        "age": age,
        "created_at": datetime.utcnow().isoformat()
    }
    save_users(users)

# ====== IMPORTANT: verify_credentials now checks DB ======
def verify_credentials(username, password_plain):
    try:
        cursor.execute("SELECT password_hash FROM users WHERE username=%s", (username,))
        row = cursor.fetchone()
        if row:
            stored_hash = row[0]
            return check_password_hash(stored_hash, password_plain)
        return False
    except Exception as e:
        print("Error in verify_credentials:", e)
        return False

def load_workouts():
    return load_json(WORKOUTS_FILE)

def save_workouts(data):
    save_json(WORKOUTS_FILE, data)

def load_messages():
    return load_json(MESSAGES_FILE)

def save_messages(data):
    save_json(MESSAGES_FILE, data)


#--------------------------prediction model import--------------------------
@app.route("/predict", methods=["GET", "POST"])
def predict():
    result = None
    advice = None
    week_plan = []

    if request.method == "POST":
        try:
            age = int(request.form.get("age"))
            weight = float(request.form.get("weight"))
            height = float(request.form.get("height"))

            # ✅ Predict using logic-based model (your function)
            predicted_goal, advice = predict_goal(age, weight, height)

            # ✅ Generate weekly plan automatically
            if predicted_goal == "gain":
                week_plan = [
                    {"day": "Day 1", "workout": "Chest & Triceps", "diet": "4 eggs + banana shake"},
                    {"day": "Day 2", "workout": "Back & Biceps", "diet": "Rice + paneer + dal"},
                    {"day": "Day 3", "workout": "Legs", "diet": "Chapati + curry + salad"},
                    {"day": "Day 4", "workout": "Shoulders + Abs", "diet": "Milk + nuts + fruits"},
                    {"day": "Day 5", "workout": "Chest + Back", "diet": "Brown rice + chicken/fish"},
                    {"day": "Day 6", "workout": "Full body + light cardio", "diet": "Protein shake + almonds"},
                    {"day": "Day 7", "workout": "Rest", "diet": "Paneer + roti + milk"}
                ]

            elif predicted_goal == "loss":
                week_plan = [
                    {"day": "Day 1", "workout": "HIIT + planks", "diet": "Oats + fruits + green tea"},
                    {"day": "Day 2", "workout": "Cycling + squats", "diet": "Grilled paneer + salad"},
                    {"day": "Day 3", "workout": "Jogging + abs", "diet": "Vegetable soup + nuts"},
                    {"day": "Day 4", "workout": "Yoga", "diet": "Smoothie + sprouts"},
                    {"day": "Day 5", "workout": "Cardio + skipping", "diet": "Paneer bowl + veggies"},
                    {"day": "Day 6", "workout": "HIIT + yoga", "diet": "Protein shake + fruits"},
                    {"day": "Day 7", "workout": "Rest", "diet": "Soup + steamed vegetables"}
                ]

            elif predicted_goal == "strength":
                week_plan = [
                    {"day": "Day 1", "workout": "Deadlifts + push press", "diet": "Oats + eggs + coffee"},
                    {"day": "Day 2", "workout": "Bench press + pull-ups", "diet": "Rice + chicken + salad"},
                    {"day": "Day 3", "workout": "Mobility & rest", "diet": "Protein shake + fruits"},
                    {"day": "Day 4", "workout": "Squats + planks", "diet": "Paneer + dal + roti"},
                    {"day": "Day 5", "workout": "Overhead press + push-ups", "diet": "Eggs + veggies + milk"},
                    {"day": "Day 6", "workout": "Stretching + core", "diet": "Brown rice + dal + salad"},
                    {"day": "Day 7", "workout": "Yoga", "diet": "Soup + nuts + fruits"}
                ]

            else:
                week_plan = [
                    {"day": "Day 1", "workout": "Full body workout", "diet": "Poha + fruits + milk"},
                    {"day": "Day 2", "workout": "Yoga + breathing", "diet": "Rice + dal + salad"},
                    {"day": "Day 3", "workout": "Upper body", "diet": "Chapati + sabzi + curd"},
                    {"day": "Day 4", "workout": "Rest", "diet": "Nuts + green tea"},
                    {"day": "Day 5", "workout": "Lower body", "diet": "Brown rice + dal + veggies"},
                    {"day": "Day 6", "workout": "Meditation", "diet": "Fruits + milk"},
                    {"day": "Day 7", "workout": "Stretching", "diet": "Soup + roti + paneer"}
                ]

            # ✅ Save to database
            username = session.get('user', 'guest')
            cursor.execute("""
                INSERT INTO predictions (username, age, weight, height, predicted_goal, advice)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (username, age, weight, height, predicted_goal, advice))
            db.commit()

            result = f"Predicted Goal: {predicted_goal.capitalize()} ✅"

        except Exception as e:
            print("Error:", e)
            result = "⚠️ Something went wrong during prediction."

    return render_template(
        "predict.html",
        user=session.get('user'),
        result=result,
        advice=advice,
        week_plan=week_plan
    )


# ========== Public Routes (Login / Register / OTP) ==========
@app.route("/")
def index():
    # If already logged in as user -> home, if admin -> admin dashboard
    if 'admin' in session:
        return redirect(url_for('admin_dashboard'))
    if 'user' in session:
        return redirect(url_for('home'))
    return redirect(url_for('login'))


# ====== DATABASE-BASED LOGIN ======
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()

        # admin login shortcut
        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session['admin'] = username
            flash("Admin logged in.", "success")
            return redirect(url_for('admin_dashboard'))

        # normal user login
        if verify_credentials(username, password):
            session['user'] = username

            try:
                cursor.execute("SELECT email FROM users WHERE username=%s", (username,))
                result = cursor.fetchone()

                if result is not None:
                    email = result[0]
                    send_to_n8n("login", username, email)
                else:
                    print("⚠ Email not found for user:", username)

            except Exception as e:
                print("⚠ n8n login error:", e)

            flash("Logged in successfully!", "success")
            return redirect(url_for('home'))

        flash("Invalid username or password.", "error")
        return redirect(url_for('login'))

    return render_template("login.html")


# ========== Protected user pages ==========
def require_user(fn):
    # small decorator-like wrapper used in routes below
    def wrapper(*args, **kwargs):
        if 'user' not in session:
            return redirect(url_for('login'))
        return fn(*args, **kwargs)
    wrapper.__name__ = fn.__name__
    return wrapper

@app.route("/home")
@require_user
def home():
    return render_template("home.html", user=session.get('user'))

@app.route("/about")
@require_user
def about():
    return render_template("about.html", user=session.get('user'))


from flask import jsonify, session, request

import requests

@app.route("/chatbot", methods=["POST"])
def chatbot():
    data = request.get_json()
    try:
        response = requests.post("https://rampofree.app.n8n.cloud/webhook/fitpro", json=data, timeout=8)
        if response.status_code == 200:
            reply_data = response.json()
            return jsonify(reply_data)
        else:
            return jsonify({"reply": "Bot error: Backend not responding"})
    except Exception as e:
        return jsonify({"reply": "Chatbot service unavailable."})


# ==================== REGISTER (Database + OTP integrated) ====================
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        email = request.form.get('email')
        phone = request.form.get('phone')
        gender = request.form.get('gender')
        age = request.form.get('age')

        # Check if username or email already exists in DB
        cursor.execute("SELECT * FROM users WHERE username=%s OR email=%s", (username, email))
        existing_user = cursor.fetchone()
        if existing_user:
            flash("⚠️ Username or Email already exists! Try another.", "error")
            return redirect(url_for('register'))

        # Generate OTP (for testing we set to 111111)
        otp = "111111"

        # Store pending user in session
        session['pending_user'] = {
            'username': username,
            'password': password,
            'email': email,
            'phone': phone,
            'gender': gender,
            'age': age,
            'otp': otp
        }

        print("🔐 OTP:", otp)
        return render_template('verify_otp.html', masked_destination=email)

    return render_template('register.html')


# ==================== VERIFY OTP ====================
@app.route('/verify_otp', methods=['POST'])
def verify_otp():
    # accept either combined hidden `otp` or individual d1..d6 fields
    otp_digits = [request.form.get(f'd{i}') for i in range(1, 7)]
    entered_otp = ''.join(filter(None, otp_digits))
    if not entered_otp:
        entered_otp = request.form.get('otp')

    pending = session.get('pending_user')

    if not pending:
        flash("Session expired. Please register again.", "error")
        return redirect(url_for('register'))

    if entered_otp == pending['otp']:
        try:
            password_hash = generate_password_hash(pending['password'])
            cursor.execute("""
                INSERT INTO users (username, password_hash, email, phone, gender, age)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (
                pending['username'],
                password_hash,
                pending['email'],
                pending['phone'],
                pending['gender'],
                pending['age']
            ))
            db.commit()
            user_id = cursor.lastrowid     # ⭐ NEW
            send_to_n8n("register", pending['username'], pending['email'], user_id)

            # Auto-login after successful registration
            session['user'] = pending['username']
            session.pop('pending_user', None)

            flash("🎉 Account created & logged in successfully!", "success")
            return redirect(url_for('home'))
                
        

        except Exception as e:
            db.rollback()
            print("DB error while inserting user:", e)
            flash(f"❌ Database Error: {e}", "error")
            return redirect(url_for('register'))

    flash("Incorrect OTP. Try again.", "error")
    return render_template("verify_otp.html", masked_destination=pending['email'])


@app.route("/contact", methods=["GET","POST"])
@require_user
def contact():
    if request.method == "POST":
        name = request.form.get("name")
        email = request.form.get("email")
        message = request.form.get("message")
        msgs = load_messages()
        key = f"msg_{int(datetime.utcnow().timestamp())}"
        msgs[key] = {
            "name": name,
            "email": email,
            "message": message,
            "time": datetime.utcnow().isoformat()
        }
        save_messages(msgs)
        flash("Message sent. Admin will contact you soon.", "success")
        return redirect(url_for('contact'))
    return render_template("contact.html", user=session.get('user'))


@app.route("/workouts")
@require_user
def workouts():
    workouts = load_workouts()
    return render_template("workouts.html", workouts=workouts, user=session.get('user'))

@app.route("/logout", methods=["GET","POST"])
def logout():
    session.pop('user', None)
    session.pop('admin', None)
    flash("You have been logged out.", "info")
    return redirect(url_for('login'))

# ========== ADMIN ROUTES ==========
def require_admin(fn):
    def wrapper(*args, **kwargs):
        if 'admin' not in session:
            return redirect(url_for('admin_login'))
        return fn(*args, **kwargs)
    wrapper.__name__ = fn.__name__
    return wrapper

@app.route("/admin/login", methods=["GET","POST"])
def admin_login():
    # if already admin -> dashboard
    if 'admin' in session:
        return redirect(url_for('admin_dashboard'))
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session['admin'] = username
            flash("Admin logged in.", "success")
            return redirect(url_for('admin_dashboard'))
        flash("Invalid admin credentials.", "error")
        return redirect(url_for('admin_login'))
    return render_template("admin_login.html")

@app.route("/admin/dashboard")
@require_admin
def admin_dashboard():
    users = load_users()
    workouts = load_workouts()
    messages = load_messages()
    return render_template("admin_dashboard.html", users=users, workouts=workouts, messages=messages)

# ---- Users management
@app.route("/admin/users")
@require_admin
def admin_users():
    users = load_users()
    return render_template("admin_users.html", users=users)

@app.route("/admin/users/edit/<username>", methods=["GET","POST"])
@require_admin
def admin_edit_user(username):
    users = load_users()
    if username not in users:
        flash("User not found", "error")
        return redirect(url_for('admin_users'))
    if request.method == "POST":
        # update fields
        email = request.form.get("email","")
        phone = request.form.get("phone","")
        gender = request.form.get("gender","")
        age = request.form.get("age","")
        users[username]["email"] = email
        users[username]["phone"] = phone
        users[username]["gender"] = gender
        users[username]["age"] = age
        save_users(users)
        flash("User updated.", "success")
        return redirect(url_for('admin_users'))
    return render_template("admin_edit_user.html", username=username, data=users[username])

@app.route("/admin/users/delete/<username>", methods=["POST"])
@require_admin
def admin_delete_user(username):
    users = load_users()
    if username in users:
        users.pop(username)
        save_users(users)
        flash("User deleted.", "info")
    return redirect(url_for('admin_users'))

# ---- Workouts management
@app.route("/admin/workouts")
@require_admin
def admin_workouts():
    workouts = load_workouts()
    return render_template("admin_workouts.html", workouts=workouts)

@app.route("/admin/workouts/add", methods=["GET","POST"])
@require_admin
def admin_add_workout():
    if request.method == "POST":
        title = request.form.get("title","")
        desc = request.form.get("desc","")
        img = request.form.get("img","")  # image URL
        workouts = load_workouts()
        key = f"w_{int(datetime.utcnow().timestamp())}"
        workouts[key] = {"title": title, "desc": desc, "img": img}
        save_workouts(workouts)
        flash("Workout added.", "success")
        return redirect(url_for('admin_workouts'))
    return render_template("admin_add_workout.html")

@app.route("/admin/workouts/delete/<workout_id>", methods=["POST"])
@require_admin
def admin_delete_workout(workout_id):
    workouts = load_workouts()
    if workout_id in workouts:
        workouts.pop(workout_id)
        save_workouts(workouts)
        flash("Workout deleted.", "info")
    return redirect(url_for('admin_workouts'))

# ---- Messages
@app.route("/admin/messages")
@require_admin
def admin_messages():
    messages = load_messages()
    return render_template("admin_messages.html", messages=messages)

@app.route("/admin/message/delete/<msg_id>", methods=["POST"])
@require_admin
def admin_delete_message(msg_id):
    messages = load_messages()
    if msg_id in messages:
        messages.pop(msg_id)
        save_messages(messages)
        flash("Message deleted.", "info")
    return redirect(url_for('admin_messages'))

@app.route("/admin/logout")
def admin_logout():
    session.pop('admin', None)
    flash("Admin logged out.", "info")
    return redirect(url_for('admin_login'))

if __name__ == "__main__":
    app.run(debug=True)

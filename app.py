from flask import Flask, render_template, request, redirect, session, flash, url_for
import mysql.connector
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import date

app = Flask(__name__)
app.secret_key = 'super_secret_production_key_123'

# ---------------- DATABASE CONFIGURATION ----------------
def get_db_connection():
    return mysql.connector.connect(
        host="127.0.0.1",
        user="root",
        password="Kuyimballa2", 
        database="smart_mess"
    )

# ---------------- MIDDLEWARE (Security) ----------------
@app.before_request
def require_login():
    allowed_routes = ['login', 'admin_login', 'register', 'static']
    if request.endpoint not in allowed_routes and 'user_id' not in session:
        return redirect(url_for('login'))

def admin_required(f):
    def wrap(*args, **kwargs):
        if session.get('role') != 'admin':
            flash("Access Denied: Admin privileges required.", "error")
            return redirect(url_for('admin_login'))
        return f(*args, **kwargs)
    wrap.__name__ = f.__name__
    return wrap

# ---------------- AUTHENTICATION ----------------
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form.get('name')
        reg_no = request.form.get('reg_no') 
        email = request.form.get('email')
        password = request.form.get('password')
        hashed_pw = generate_password_hash(password)
        
        db = get_db_connection()
        cursor = db.cursor()
        try:
            cursor.execute(
                "INSERT INTO users (name, reg_no, email, password, role) VALUES (%s, %s, %s, %s, 'student')",
                (name, reg_no, email, hashed_pw)
            )
            db.commit()
            flash("Registration successful! Please login.", "success")
            return redirect(url_for('login'))
        except mysql.connector.Error:
            db.rollback()
            flash("Error: Email or Reg No already exists.", "error")
        finally:
            cursor.close()
            db.close()
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        db = get_db_connection()
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users WHERE email=%s AND role='student'", (email,))
        user = cursor.fetchone()
        cursor.close()
        db.close()

        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['user_id']
            session['role'] = user['role']
            session['name'] = user['name']
            return redirect(url_for('home'))
        flash("Invalid Student Credentials.", "error")
    return render_template('login.html')

@app.route('/admin_login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        db = get_db_connection()
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users WHERE email=%s AND role='admin'", (email,))
        user = cursor.fetchone()
        cursor.close()
        db.close()

        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['user_id']
            session['role'] = user['role']
            session['name'] = user['name']
            return redirect(url_for('admin_dashboard'))
        flash("Unauthorized Admin Login.", "error")
    return render_template('admin_login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

# ---------------- STUDENT DASHBOARD & ACTIONS ----------------
@app.route('/')
def home():
    today = date.today()
    user_id = session.get('user_id')
    db = get_db_connection()
    cursor = db.cursor(dictionary=True)

    cursor.execute("""
        SELECT f.food_id, f.food_name, f.price, f.diet_type, m.meal_type 
        FROM menu m JOIN food_item f ON m.food_id = f.food_id 
        WHERE m.date=%s
    """, (today,))
    data = cursor.fetchall()

    menu = {'breakfast': [], 'lunch': [], 'snacks': [], 'dinner': []}
    for item in data:
        meal_key = item['meal_type'].lower()
        if meal_key in menu:
            menu[meal_key].append(item)

    cursor.execute("SELECT food_id FROM favorites WHERE user_id=%s", (user_id,))
    favs = [f['food_id'] for f in cursor.fetchall()]

    cursor.close()
    db.close()
    return render_template('home.html', menu=menu, favorites=favs, now_date=today.strftime('%B %d, %Y'))

@app.route('/book', methods=['POST'])
def book():
    if session.get('role') == 'admin':
        flash("Admins cannot book meals.", "error")
        return redirect(url_for('home'))

    user_id = session.get('user_id')
    food_id = request.form.get('food_id')
    
    db = get_db_connection()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT price FROM food_item WHERE food_id = %s", (food_id,))
    food = cursor.fetchone()
    price = food['price'] if food else 0
    
    try:
        # DB Trigger 'after_meal_booking' automatically handles wallet deduction
        cursor.execute(
            "INSERT INTO meal_log (user_id, food_id, total_cost, meal_date) VALUES (%s, %s, %s, CURDATE())",
            (user_id, food_id, price)
        )
        db.commit()
        flash(f"Booked! ₹{price} deducted from wallet automatically.", "success")
    except Exception as e:
        db.rollback()
        flash(f"Booking error: {str(e)}", "error")
    finally:
        cursor.close()
        db.close()
    return redirect(url_for('home'))

@app.route('/toggle_favorite/<int:food_id>')
def toggle_favorite(food_id):
    user_id = session.get('user_id')
    db = get_db_connection()
    cursor = db.cursor()
    cursor.execute("SELECT * FROM favorites WHERE food_id=%s AND user_id=%s", (food_id, user_id))
    if cursor.fetchone():
        cursor.execute("DELETE FROM favorites WHERE food_id=%s AND user_id=%s", (food_id, user_id))
    else:
        cursor.execute("INSERT INTO favorites (food_id, user_id) VALUES (%s,%s)", (food_id, user_id))
    db.commit()
    cursor.close()
    db.close()
    return redirect(url_for('home'))

@app.route('/rate', methods=['POST'])
def rate():
    user_id = session.get('user_id')
    food_id = request.form['food_id']
    rating = request.form['rating']
    comment = request.form['comment']
    db = get_db_connection()
    cursor = db.cursor()
    cursor.execute("SELECT * FROM rating WHERE food_id=%s AND user_id=%s", (food_id, user_id))
    if cursor.fetchone():
        cursor.execute("UPDATE rating SET rating_value=%s, comment=%s, date=CURDATE() WHERE food_id=%s AND user_id=%s", (rating, comment, food_id, user_id))
    else:
        cursor.execute("INSERT INTO rating (food_id, rating_value, comment, user_id, date) VALUES (%s,%s,%s,%s, CURDATE())", (food_id, rating, comment, user_id))
    db.commit()
    cursor.close()
    db.close()
    flash("Feedback submitted!", "success")
    return redirect(url_for('home'))

@app.route('/profile')
def profile():
    if session.get('role') == 'admin':
        return redirect(url_for('admin_dashboard'))

    user_id = session.get('user_id')
    db = get_db_connection()
    cursor = db.cursor(dictionary=True)
    
    cursor.execute("SELECT name, email, reg_no, current_balance FROM users WHERE user_id=%s", (user_id,))
    user = cursor.fetchone()
    
    cursor.execute("""
        SELECT ml.meal_date, f.food_name, ml.total_cost 
        FROM meal_log ml JOIN food_item f ON ml.food_id = f.food_id
        WHERE ml.user_id=%s ORDER BY ml.meal_date DESC
    """, (user_id,))
    history = cursor.fetchall()
    cursor.close()
    db.close()
    return render_template('profile.html', user=user, history=history)

@app.route('/recharge', methods=['POST'])
def recharge():
    if session.get('role') != 'student':
        flash("Admins do not have wallets.", "error")
        return redirect(url_for('home'))

    user_id = session.get('user_id')
    amount = request.form.get('amount', type=int)
    
    if amount and amount > 0:
        db = get_db_connection()
        cursor = db.cursor()
        try:
            cursor.execute(
                "UPDATE users SET current_balance = COALESCE(current_balance, 0) + %s WHERE user_id = %s",
                (amount, user_id)
            )
            db.commit()
            flash(f"💳 Payment Successful! Added ₹{amount} to your wallet.", "success")
        except Exception as e:
            db.rollback()
            flash(f"Error processing payment: {str(e)}", "error")
        finally:
            cursor.close()
            db.close()
    else:
        flash("Please enter a valid amount.", "error")
        
    return redirect(url_for('profile'))

# ---------------- ADMIN PANEL ----------------
@app.route('/admin')
@admin_required
def admin_dashboard():
    db = get_db_connection()
    cursor = db.cursor(dictionary=True)
    
    cursor.execute("""
        SELECT f.food_name, COUNT(ml.log_id) as expected_plates
        FROM menu m
        JOIN food_item f ON m.food_id = f.food_id
        LEFT JOIN meal_log ml ON f.food_id = ml.food_id AND ml.meal_date = CURDATE()
        WHERE m.date = CURDATE()
        GROUP BY f.food_id
    """)
    headcount = cursor.fetchall()
    
    cursor.close()
    db.close()
    return render_template('admin.html', headcount=headcount)

@app.route('/add_menu', methods=['GET', 'POST'])
@admin_required
def add_menu():
    if request.method == 'POST':
        food_name = request.form['food_name']
        meal_type = request.form['meal_type']
        price = request.form['price'] 
        menu_date = request.form['menu_date']
        diet_type = request.form['diet_type'] 

        db = get_db_connection()
        cursor = db.cursor()
        try:
            cursor.callproc('Schedule_Menu', (food_name, price, meal_type, menu_date, diet_type))
            db.commit()
            flash(f"Scheduled {food_name} for {menu_date}!", "success")
        except Exception as e:
            db.rollback()
            print("Database Error:", e) 
            flash(f"Database Error: {str(e)}", "error")
        finally:
            cursor.close()
            db.close()
        return redirect(url_for('admin_dashboard'))
    return render_template('add_menu.html')

@app.route('/view_menu')
@admin_required
def view_menu():
    db = get_db_connection()
    cursor = db.cursor(dictionary=True)
    cursor.execute("""
        SELECT m.food_id, m.food_name, m.meal_type, m.date, f.price 
        FROM menu m 
        JOIN food_item f ON m.food_id = f.food_id 
        ORDER BY m.date DESC
    """)
    menu_items = cursor.fetchall()
    cursor.close()
    db.close()
    return render_template('view_menu.html', menu=menu_items)

@app.route('/delete_menu/<int:food_id>')
@admin_required
def delete_menu(food_id):
    db = get_db_connection()
    cursor = db.cursor()
    try:
        cursor.execute("DELETE FROM menu WHERE food_id=%s", (food_id,))
        db.commit()
        flash("Item removed from schedule.", "success")
    except Exception as e:
        db.rollback()
        flash(f"Could not delete: {str(e)}", "error")
    finally:
        cursor.close()
        db.close()
    return redirect(url_for('view_menu'))

@app.route('/stats')
@admin_required
def stats():
    db = get_db_connection()
    cursor = db.cursor(dictionary=True)
    cursor.execute("""
        SELECT f.food_name, ROUND(AVG(r.rating_value),1) as avg_rating, COUNT(r.rating_id) as total_ratings 
        FROM food_item f LEFT JOIN rating r ON f.food_id = r.food_id 
        GROUP BY f.food_id HAVING total_ratings > 0 ORDER BY avg_rating DESC LIMIT 5
    """)
    top = cursor.fetchall()
    cursor.execute("""
        SELECT f.food_name, COUNT(ml.log_id) as total_orders 
        FROM food_item f JOIN meal_log ml ON f.food_id = ml.food_id 
        GROUP BY f.food_id ORDER BY total_orders DESC LIMIT 5
    """)
    pop = cursor.fetchall()
    cursor.close()
    db.close()
    return render_template('stats.html', top_foods=top, popular_foods=pop)

@app.route('/manage_students')
@admin_required
def manage_students():
    db = get_db_connection()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT user_id, name, reg_no, email, current_balance FROM users WHERE role = 'student'")
    students = cursor.fetchall()
    cursor.close()
    db.close()
    return render_template('manage_students.html', students=students)

@app.route('/delete_student/<int:student_id>')
@admin_required
def delete_student(student_id):
    db = get_db_connection()
    cursor = db.cursor()
    try:
        cursor.execute("DELETE FROM meal_log WHERE user_id=%s", (student_id,))
        cursor.execute("DELETE FROM rating WHERE user_id=%s", (student_id,))
        cursor.execute("DELETE FROM favorites WHERE user_id=%s", (student_id,))
        cursor.execute("DELETE FROM users WHERE user_id=%s", (student_id,))
        db.commit()
        flash("Student completely removed from system.", "success")
    except Exception as e:
        db.rollback()
        flash(f"Error deleting student: {str(e)}", "error")
    finally:
        cursor.close()
        db.close()
    return redirect(url_for('manage_students'))

if __name__ == '__main__':
    app.run(debug=True)
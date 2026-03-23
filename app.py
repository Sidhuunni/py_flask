from flask import Flask, render_template, request, redirect, session, url_for
import mysql.connector
import uuid
from datetime import date

app = Flask(__name__)
app.secret_key = 'secret123'

ADMIN_KEY = "admin123"

db = mysql.connector.connect(
    host="127.0.0.1",
    user="root",
    password="Kuyimballa2",
    database="smart_mess"
)

cursor = db.cursor()

@app.before_request
def set_user_key():
    if 'user_key' not in session:
        session['user_key'] = str(uuid.uuid4())

@app.route('/')
def home():
    today = date.today()
    cursor.execute("SELECT * FROM menu WHERE date=%s", (today,))
    data = cursor.fetchall()

    menu = {'breakfast': [], 'lunch': [], 'snacks': [], 'dinner': []}

    for item in data:
        menu[item[2]].append(item)

    return render_template('home.html', menu=menu)

@app.route('/admin')
def admin():
    return render_template('admin.html')

@app.route('/add_menu', methods=['GET', 'POST'])
def add_menu():
    key = request.args.get('key')
    if key != ADMIN_KEY:
        return "Access Denied"

    if request.method == 'POST':
        food_name = request.form['food_name']
        meal_type = request.form['meal_type']

        cursor.execute(
            "INSERT INTO menu (food_name, meal_type, date) VALUES (%s, %s, CURDATE())",
            (food_name, meal_type)
        )
        db.commit()
        return redirect('/admin')

    return render_template('add_menu.html')

@app.route('/view_menu')
def view_menu():
    key = request.args.get('key')
    if key != ADMIN_KEY:
        return "Access Denied"

    cursor.execute("SELECT * FROM menu WHERE date=CURDATE()")
    data = cursor.fetchall()
    return render_template('view_menu.html', menu=data)

@app.route('/delete_menu/<int:food_id>')
def delete_menu(food_id):
    key = request.args.get('key')
    if key != ADMIN_KEY:
        return "Access Denied"

    cursor.execute("DELETE FROM menu WHERE food_id=%s", (food_id,))
    db.commit()
    return redirect('/view_menu?key=' + ADMIN_KEY)

@app.route('/clear_menu')
def clear_menu():
    key = request.args.get('key')
    if key != ADMIN_KEY:
        return "Access Denied"

    cursor.execute("DELETE FROM menu WHERE date=CURDATE()")
    db.commit()
    return redirect('/admin')

@app.route('/edit_menu/<int:food_id>', methods=['GET', 'POST'])
def edit_menu(food_id):
    key = request.args.get('key')
    if key != ADMIN_KEY:
        return "Access Denied"

    if request.method == 'POST':
        food_name = request.form['food_name']
        meal_type = request.form['meal_type']

        cursor.execute(
            "UPDATE menu SET food_name=%s, meal_type=%s WHERE food_id=%s",
            (food_name, meal_type, food_id)
        )
        db.commit()
        return redirect('/view_menu?key=' + ADMIN_KEY)

    cursor.execute("SELECT * FROM menu WHERE food_id=%s", (food_id,))
    item = cursor.fetchone()
    return render_template('edit_menu.html', item=item)

@app.route('/rate', methods=['POST'])
def rate_food():
    user_id = request.form['user_id']
    food_id = request.form['food_id']
    rating = request.form['rating']
    comment = request.form['comment']

    user_key = session.get('user_key')

    cursor.execute("""
        INSERT INTO rating (user_id, food_id, rating_value, comment, date, user_key)
        VALUES (%s, %s, %s, %s, CURDATE(), %s)
    """, (user_id, food_id, rating, comment, user_key))

    db.commit()
    return redirect('/')

@app.route('/my_ratings')
def my_ratings():
    user_key = session.get('user_key')

    cursor.execute("""
        SELECT m.food_name, m.meal_type, r.rating_value, r.comment
        FROM rating r
        JOIN menu m ON r.food_id = m.food_id
        WHERE r.user_key = %s
    """, (user_key,))

    data = cursor.fetchall()
    return render_template('my_ratings.html', ratings=data)

@app.route('/stats')
def stats():
    key = request.args.get('key')
    if key != ADMIN_KEY:
        return "Access Denied"

    cursor.execute("""
        SELECT m.food_name, m.meal_type,
               ROUND(AVG(r.rating_value),1),
               COUNT(*)
        FROM rating r
        JOIN menu m ON r.food_id = m.food_id
        GROUP BY r.food_id
        ORDER BY AVG(r.rating_value) DESC
    """)

    data = cursor.fetchall()
    return render_template('stats.html', stats=data)

if __name__ == '__main__':
    app.run(debug=True)
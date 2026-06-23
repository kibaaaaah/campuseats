# app.py
# Main Flask app - CampusEats skeleton (login + home page only for now)

from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = 'supersecretkey123'  # needed for session (login) to work

# helper function - connects to db, lets us run queries
def get_db():
    conn = sqlite3.connect('campuseats.db')
    conn.row_factory = sqlite3.Row  # lets us access columns by name like row['name']
    return conn

# ---------- LOGIN PAGE ----------
@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        name = request.form['name']
        password = request.form['password']

        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE name = ? AND password = ?", (name, password))
        user = cursor.fetchone()
        conn.close()

        if user:
            session['user_id'] = user['id']
            session['name'] = user['name']
            return redirect('/home')
        else:
            return "Login failed. Wrong name or password."

    return render_template('login.html')

# ---------- HOME PAGE ----------
@app.route('/home')
def home():
    if 'user_id' not in session:
        return redirect('/')

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM menu")
    menu_items = cursor.fetchall()
    conn.close()

    return render_template('home.html', menu_items=menu_items, name=session['name'])

# ---------- LOGOUT ----------
@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')

# ---------- PLACE ORDER (shows checkout form) ----------
@app.route('/checkout/<item_name>')
def checkout(item_name):
    if 'user_id' not in session:
        return redirect('/')
    return render_template('checkout.html', item_name=item_name)

# ---------- SAVE ORDER ----------
@app.route('/place_order', methods=['POST'])
def place_order():
    if 'user_id' not in session:
        return redirect('/')

    item_name = request.form['item_name']
    address = request.form['address']
    phone = request.form['phone']
    user_id = session['user_id']

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO orders (user_id, item_name, address, phone) VALUES (?, ?, ?, ?)",
                   (user_id, item_name, address, phone))
    conn.commit()
    new_order_id = cursor.lastrowid   # gets the id of order we just inserted
    conn.close()

    return redirect(f'/order/{new_order_id}')

# ---------- VIEW ORDER (IDOR BUG HERE) ----------
@app.route('/order/<int:order_id>')
def view_order(order_id):
    if 'user_id' not in session:
        return redirect('/')

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM orders WHERE id = ?", (order_id,))
    order = cursor.fetchone()
    conn.close()

    # BUG: no check whether order['user_id'] == session['user_id']
    # any logged in user can view ANY order by changing the id in URL
    if order is None:
        return "Order not found."

    return render_template('order.html', order=order)

# ---------- SEARCH MENU (SQL INJECTION BUG HERE) ----------
@app.route('/search')
def search():
    if 'user_id' not in session:
        return redirect('/')

    q = request.args.get('q', '')

    conn = get_db()
    cursor = conn.cursor()

    # BUG: building SQL query by directly inserting user input into the string
    # safe way would be: cursor.execute("SELECT * FROM menu WHERE item_name LIKE ?", ('%'+q+'%',))
    sql = "SELECT * FROM menu WHERE item_name LIKE '%" + q + "%'"
    cursor.execute(sql)
    results = cursor.fetchall()
    conn.close()

    return render_template('search.html', results=results, query=q)

# ---------- VIEW ITEM + REVIEWS ----------
@app.route('/item/<int:item_id>')
def view_item(item_id):
    if 'user_id' not in session:
        return redirect('/')

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM menu WHERE id = ?", (item_id,))
    item = cursor.fetchone()

    cursor.execute("SELECT reviews.review_text, users.name FROM reviews JOIN users ON reviews.user_id = users.id WHERE item_id = ?", (item_id,))
    reviews = cursor.fetchall()
    conn.close()

    return render_template('item.html', item=item, reviews=reviews)

# ---------- SUBMIT REVIEW (STORED XSS BUG HERE) ----------
@app.route('/add_review/<int:item_id>', methods=['POST'])
def add_review(item_id):
    if 'user_id' not in session:
        return redirect('/')

    review_text = request.form['review_text']
    user_id = session['user_id']

    conn = get_db()
    cursor = conn.cursor()
    # Saving review exactly as typed - no filtering here (that part is fine, saving raw text is normal)
    cursor.execute("INSERT INTO reviews (item_id, user_id, review_text) VALUES (?, ?, ?)",
                   (item_id, user_id, review_text))
    conn.commit()
    conn.close()

    return redirect(f'/item/{item_id}')

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)

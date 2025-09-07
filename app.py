import os
import sqlite3
from flask import Flask, render_template, request, redirect, url_for, session, flash

app = Flask(__name__)
app.secret_key = "your_secret_key"

# ---------------------- DB Helpers ---------------------- #
DB_PATH = os.path.join(os.path.dirname(__file__), 'restaurant.db')

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()

    # Menu table
    conn.execute('''
        CREATE TABLE IF NOT EXISTS menu (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            price REAL NOT NULL,
            description TEXT
        )
    ''')

    # Orders table
    conn.execute('''
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_name TEXT,
            item_name TEXT,
            quantity INTEGER,
            total_price REAL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Reservations table
    conn.execute('''
        CREATE TABLE IF NOT EXISTS reservations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT,
            phone TEXT,
            date TEXT,
            time TEXT,
            guests INTEGER,
            advance REAL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Delivery Orders table
    conn.execute('''
        CREATE TABLE IF NOT EXISTS delivery_orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_name TEXT,
            quantity INTEGER,
            price REAL,
            location TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    conn.commit()
    conn.close()

init_db()

# ---------------------- Home ---------------------- #
@app.route('/')
def index():
    conn = get_db_connection()
    items = conn.execute('SELECT * FROM menu LIMIT 6').fetchall()
    conn.close()
    return render_template('index.html', items=items)

# ---------------------- Menu ---------------------- #
@app.route('/menu')
def menu():
    conn = get_db_connection()
    items = conn.execute('SELECT * FROM menu ORDER BY name').fetchall()
    conn.close()
    return render_template('menu.html', items=items)

# ---------------------- Orders ---------------------- #
@app.route('/order', methods=['POST'])
def place_order():
    if 'user' not in session:
        return redirect(url_for('login'))

    item_name = request.form.get('item_name')
    quantity = int(request.form.get('quantity', 1))

    conn = get_db_connection()
    cur = conn.execute('SELECT price FROM menu WHERE name = ?', (item_name,))
    row = cur.fetchone()
    if not row:
        conn.close()
        flash('Item not found', 'error')
        return redirect(url_for('menu'))

    price = float(row['price'])
    total_price = price * quantity

    conn.execute(
        "INSERT INTO orders (user_name, item_name, quantity, total_price) VALUES (?, ?, ?, ?)",
        (session['user'], item_name, quantity, total_price)
    )
    conn.commit()
    conn.close()

    flash('✅ Order placed successfully!', 'success')
    return redirect(url_for('menu'))

# ---------------------- Reservations ---------------------- #
@app.route('/reservations', methods=['GET', 'POST'])
def reservations():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        phone = request.form['phone']
        date = request.form['date']
        time = request.form['time']
        guests = request.form['guests']
        advance = request.form['advance']

        conn = get_db_connection()
        conn.execute('''
            INSERT INTO reservations (name, email, phone, date, time, guests, advance)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (name, email, phone, date, time, guests, advance))
        conn.commit()
        conn.close()

        flash("✅ Your table has been reserved successfully!", "success")
        return redirect(url_for('index'))

    return render_template('reservations.html')

# ---------------------- Delivery ---------------------- #
@app.route('/delivery')
def delivery():
    conn = get_db_connection()
    items = conn.execute('SELECT * FROM menu').fetchall()
    conn.close()
    return render_template('delivery.html', items=items)

@app.route('/add_to_cart/<int:item_id>')
def add_to_cart(item_id):
    conn = get_db_connection()
    item = conn.execute('SELECT * FROM menu WHERE id = ?', (item_id,)).fetchone()
    conn.close()

    if 'cart' not in session:
        session['cart'] = []

    session['cart'].append({
        'id': item['id'],
        'name': item['name'],
        'price': item['price'],
        'quantity': 1
    })
    flash(f"{item['name']} added to cart", "success")
    return redirect(url_for('delivery'))

@app.route('/cart_delivery', methods=['GET', 'POST'])
def cart_delivery():
    cart = session.get('cart', [])
    total = sum(item['price'] * item['quantity'] for item in cart)

    if request.method == 'POST':
        location = request.form['location']
        conn = get_db_connection()
        for item in cart:
            conn.execute('''
                INSERT INTO delivery_orders (item_name, quantity, price, location)
                VALUES (?, ?, ?, ?)
            ''', (item['name'], item['quantity'], item['price'], location))
        conn.commit()
        conn.close()
        session.pop('cart', None)
        return render_template('delivery_success.html', location=location)

    return render_template('cart_delivery.html', cart=cart, total=total)

# ---------------------- User Auth ---------------------- #
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        if not username:
            flash('Please enter a username', 'error')
            return redirect(url_for('login'))
        session['user'] = username
        flash(f'Welcome, {username}!', 'success')
        return redirect(url_for('index'))
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('user', None)
    flash('Logged out', 'info')
    return redirect(url_for('index'))

# ---------------------- Admin ---------------------- #
@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form.get('username', '')
        password = request.form.get('password', '')
        if username == "admin" and password == "1234":
            session['admin'] = True
            return redirect(url_for('admin_dashboard'))
        flash('❌ Invalid credentials', 'error')
        return redirect(url_for('admin_login'))
    return render_template('admin_login.html')

@app.route('/admin/logout')
def admin_logout():
    session.pop('admin', None)
    return redirect(url_for('index'))

@app.route('/admin')
def admin_dashboard():
    if 'admin' not in session:
        return redirect(url_for('admin_login'))
    conn = get_db_connection()
    items = conn.execute('SELECT * FROM menu ORDER BY id DESC').fetchall()
    conn.close()
    return render_template('admin.html', items=items)

@app.route('/admin/add_menu_item', methods=['GET', 'POST'])
def add_menu_item():
    if 'admin' not in session:
        return redirect(url_for('admin_login'))

    if request.method == 'POST':
        name = request.form['name']
        price = request.form['price']
        description = request.form.get('description', '')
        conn = get_db_connection()
        conn.execute('INSERT INTO menu (name, price, description) VALUES (?, ?, ?)', (name, price, description))
        conn.commit()
        conn.close()
        return redirect(url_for('admin_dashboard'))

    return render_template('add_menu_item.html')

@app.route('/admin/edit_menu_item/<int:item_id>', methods=['GET', 'POST'])
def edit_menu_item(item_id):
    if 'admin' not in session:
        return redirect(url_for('admin_login'))

    conn = get_db_connection()
    item = conn.execute('SELECT * FROM menu WHERE id = ?', (item_id,)).fetchone()

    if request.method == 'POST':
        name = request.form['name']
        price = request.form['price']
        description = request.form.get('description', '')
        conn.execute('UPDATE menu SET name = ?, price = ?, description = ? WHERE id = ?', (name, price, description, item_id))
        conn.commit()
        conn.close()
        return redirect(url_for('admin_dashboard'))

    conn.close()
    return render_template('edit_menu_item.html', item=item)

@app.route('/admin/delete_menu_item/<int:item_id>')
def delete_menu_item(item_id):
    if 'admin' not in session:
        return redirect(url_for('admin_login'))

    conn = get_db_connection()
    conn.execute('DELETE FROM menu WHERE id = ?', (item_id,))
    conn.commit()
    conn.close()
    flash('Menu item deleted', 'info')
    return redirect(url_for('admin_dashboard'))

# ---------------------- Run ---------------------- #
if __name__ == "__main__":
    app.run(debug=True)

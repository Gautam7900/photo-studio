# from flask import Flask, render_template, request, redirect, session, send_file, flash
# import sqlite3, os
# from reportlab.platypus import SimpleDocTemplate, Paragraph
# from reportlab.lib.styles import getSampleStyleSheet
# from datetime import datetime
# from datetime import date

# app = Flask(__name__)
# app.secret_key = "secret123"

# UPLOAD_FOLDER = 'static/uploads'
# os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# # -------------------------------
# # DATABASE
# # -------------------------------
# def init_db():
#     conn = sqlite3.connect('studio.db')
#     c = conn.cursor()

#     c.execute('''CREATE TABLE IF NOT EXISTS users (
#         id INTEGER PRIMARY KEY AUTOINCREMENT,
#         username TEXT,
#         password TEXT
#     )''')

#     c.execute("INSERT OR IGNORE INTO users (id, username, password) VALUES (1, 'admin', 'admin123')")

#     c.execute('''CREATE TABLE IF NOT EXISTS customers (
#         id INTEGER PRIMARY KEY AUTOINCREMENT,
#         name TEXT,
#         phone TEXT UNIQUE,
#         address TEXT,
#         email TEXT
#     )''')

#     c.execute('''CREATE TABLE IF NOT EXISTS orders (
#         id INTEGER PRIMARY KEY AUTOINCREMENT,
#         customer_id INTEGER,
#         shoot_type TEXT,
#         date TEXT,
#         delivery_date TEXT,
#         status TEXT
#     )''')

#     c.execute('''CREATE TABLE IF NOT EXISTS payments (
#         id INTEGER PRIMARY KEY AUTOINCREMENT,
#         order_id INTEGER,
#         total REAL,
#         advance REAL,
#         remaining REAL,
#         payment_mode TEXT
#     )''')

#     c.execute('''CREATE TABLE IF NOT EXISTS photos (
#         id INTEGER PRIMARY KEY AUTOINCREMENT,
#         customer_id INTEGER,
#         filename TEXT
#     )''')

#     conn.commit()
#     conn.close()

# init_db()
# @app.route('/gallery')
# def gallery():
#     return render_template('gallery.html')

# @app.route('/services')
# def services():
#     return render_template('services.html')

# @app.route('/about')
# def about():
#     return render_template('about.html')


# @app.route('/invoice/<int:order_id>')
# def invoice(order_id):
#     conn = sqlite3.connect('studio.db')
#     c = conn.cursor()

#     order = c.execute("SELECT * FROM orders WHERE id=?", (order_id,)).fetchone()
#     payment = c.execute("SELECT * FROM payments WHERE order_id=?", (order_id,)).fetchone()
#     customer = c.execute("SELECT * FROM customers WHERE id=?", (order[1],)).fetchone()

#     conn.close()

#     invoice_number = f"INV-{order_id:04d}"
#     today_date = datetime.now().strftime("%d-%m-%Y")

#     return render_template(
#         'invoice.html',
#         order=order,
#         payment=payment,
#         customer=customer,
#         invoice_number=invoice_number,
#         today_date=today_date
#     )

# # -------------------------------
# # LOGIN
# # -------------------------------
# @app.route('/login', methods=['GET','POST'])
# def login():
#     if request.method == 'POST':
#         conn = sqlite3.connect('studio.db')
#         c = conn.cursor()

#         user = c.execute(
#             "SELECT * FROM users WHERE username=? AND password=?",
#             (request.form['username'], request.form['password'])
#         ).fetchone()

#         conn.close()

#         if user:
#             session['user'] = user[1]
#             return redirect('/')

#     return render_template('login.html')

# # -------------------------------
# # LOGOUT
# # -------------------------------
# @app.route('/logout')
# def logout():
#     session.pop('user', None)
#     return redirect('/login')

# # -------------------------------
# # DASHBOARD + FULL SEARCH
# # -------------------------------
# @app.route('/', methods=['GET','POST'])
# def index():
#     if 'user' not in session:
#         return redirect('/login')

#     conn = sqlite3.connect('studio.db')
#     c = conn.cursor()

#     search = request.form.get('search')
#     customer_result = None
#     customer_orders = []
#     customer_payments = []

#     if search:
#         customer_result = c.execute(
#             "SELECT * FROM customers WHERE phone LIKE ?",
#             ('%'+search+'%',)
#         ).fetchone()

#         if customer_result:
#             customer_id = customer_result[0]

#             customer_orders = c.execute(
#                 "SELECT * FROM orders WHERE customer_id=?",
#                 (customer_id,)
#             ).fetchall()

#             customer_payments = c.execute(
#                 "SELECT * FROM payments WHERE order_id IN (SELECT id FROM orders WHERE customer_id=?)",
#                 (customer_id,)
#             ).fetchall()

#     customers = c.execute("SELECT * FROM customers").fetchall()
#     orders = c.execute("SELECT * FROM orders").fetchall()
#     payments = c.execute("SELECT * FROM payments").fetchall()

#     total_income = sum([p[2] for p in payments]) if payments else 0
#     pending = sum([p[4] for p in payments]) if payments else 0

#     conn.close()

#     return render_template(
#         'index.html',
#         customers=customers,
#         orders=orders,
#         payments=payments,
#         total_income=total_income,
#         pending=pending,
#         customer_result=customer_result,
#         customer_orders=customer_orders,
#         customer_payments=customer_payments
#     )

# # -------------------------------
# # ADD CUSTOMER
# # -------------------------------
# @app.route('/add_customer', methods=['POST'])
# def add_customer():
#     try:
#         conn = sqlite3.connect('studio.db')
#         c = conn.cursor()

#         c.execute(
#             "INSERT INTO customers (name, phone, address, email) VALUES (?, ?, ?, ?)",
#             (request.form['name'], request.form['phone'], request.form['address'], request.form['email'])
#         )

#         conn.commit()
#         conn.close()

#         flash("✅ Customer added successfully!")

#     except:
#         flash("❌ Customer already exists!")

#     return redirect('/')

# # -------------------------------
# # ADD ORDER
# # -------------------------------
# @app.route('/add_order', methods=['POST'])
# def add_order():
#     conn = sqlite3.connect('studio.db')
#     c = conn.cursor()

#     c.execute(
#         "INSERT INTO orders (customer_id, shoot_type, date, delivery_date, status) VALUES (?, ?, ?, ?, ?)",
#         (request.form['customer_id'], request.form['shoot_type'], request.form['date'],
#          request.form['delivery_date'], request.form['status'])
#     )

#     order_id = c.lastrowid
#     total = float(request.form.get('total', 0))

#     c.execute(
#         "INSERT INTO payments (order_id, total, advance, remaining, payment_mode) VALUES (?, ?, ?, ?, ?)",
#         (order_id, total, 0, total, "Pending")
#     )

#     conn.commit()
#     conn.close()

#     flash("✅ Order added successfully!")
#     return redirect('/')   # 🔥 MUST


# from flask import jsonify

# @app.route('/get_due/<int:order_id>')
# def get_due(order_id):
#     conn = sqlite3.connect('studio.db')
#     c = conn.cursor()

#     # payment check
#     payment = c.execute(
#         "SELECT total, advance, remaining FROM payments WHERE order_id=?",
#         (order_id,)
#     ).fetchone()

#     if payment:
#         remaining = payment[2]
#     else:
#         # 👉 agar payment nahi hai to order ka total lo
#         order = c.execute(
#             "SELECT * FROM orders WHERE id=?",
#             (order_id,)
#         ).fetchone()

#         remaining = 0 if not order else 0  # (aap yaha default ya custom logic rakh sakte ho)

#     conn.close()

#     return jsonify({"remaining": remaining})


# # ADD PAYMENT
# # -------------------------------
# @app.route('/add_payment', methods=['POST'])
# def add_payment():
#     order_id = request.form['order_id']
#     new_payment = float(request.form['advance'])

#     conn = sqlite3.connect('studio.db')
#     c = conn.cursor()

#     payment = c.execute(
#         "SELECT * FROM payments WHERE order_id=?",
#         (order_id,)
#     ).fetchone()

#     if payment:
#         total = payment[2]
#         old_paid = payment[3]

#         new_paid = old_paid + new_payment
#         remaining = total - new_paid

#         c.execute(
#             "UPDATE payments SET advance=?, remaining=? WHERE order_id=?",
#             (new_paid, remaining, order_id)
#         )
#     else:
#         # 🔥 agar payment record nahi mila
#         remaining = 0

#     conn.commit()
#     conn.close()

#     # 🔥 message
#     if remaining <= 0:
#         flash("✅ Payment Completed Successfully!")
#     else:
#         flash(f"₹{remaining} Remaining Payment")

#     return redirect('/')



# # -------------------------------
# # PHOTO UPLOAD
# # -------------------------------
# @app.route('/upload', methods=['POST'])
# def upload():
#     file = request.files['photo']
#     customer_id = request.form['customer_id']

#     if file:
#         filepath = os.path.join(UPLOAD_FOLDER, file.filename)
#         file.save(filepath)

#         conn = sqlite3.connect('studio.db')
#         c = conn.cursor()

#         c.execute(
#             "INSERT INTO photos (customer_id, filename) VALUES (?, ?)",
#             (customer_id, file.filename)
#         )

#         conn.commit()
#         flash("✅ Photo added successfully!")
#         conn.close()

#     return redirect('/')

# from flask import jsonify

# @app.route('/customer_details/<int:cid>')
# def customer_details(cid):
#     conn = sqlite3.connect('studio.db')
#     c = conn.cursor()

#     orders = c.execute(
#         "SELECT * FROM orders WHERE customer_id=?",
#         (cid,)
#     ).fetchall()

#     result = []

#     for o in orders:
#         payment = c.execute(
#             "SELECT * FROM payments WHERE order_id=?",
#             (o[0],)
#         ).fetchone()

#         result.append({
#             "order_id": o[0],
#             "service": o[2],
#             "date": o[3],
#             "total": payment[2] if payment else 0,
#             "paid": payment[3] if payment else 0,
#             "remaining": payment[4] if payment else 0
#         })

#     conn.close()

#     return jsonify(result)






# # -------------------------------
# # PDF INVOICE
# # -------------------------------
# @app.route('/invoice_pdf/<int:order_id>')
# def invoice_pdf(order_id):
#     conn = sqlite3.connect('studio.db')
#     c = conn.cursor()

#     order = c.execute("SELECT * FROM orders WHERE id=?", (order_id,)).fetchone()
#     payment = c.execute("SELECT * FROM payments WHERE order_id=?", (order_id,)).fetchone()
#     customer = c.execute("SELECT * FROM customers WHERE id=?", (order[1],)).fetchone()

#     conn.close()

#     if not payment:
#         return "⚠️ Payment not added!"

#     file_path = f"invoice_{order_id}.pdf"

#     doc = SimpleDocTemplate(file_path)
#     styles = getSampleStyleSheet()

#     content = [
#         Paragraph(f"Customer: {customer[1]}", styles['Normal']),
#         Paragraph(f"Phone: {customer[2]}", styles['Normal']),
#         Paragraph(f"Service: {order[2]}", styles['Normal']),
#         Paragraph(f"Total: {payment[2]}", styles['Normal']),
#         Paragraph(f"Advance: {payment[3]}", styles['Normal']),
#         Paragraph(f"Remaining: {payment[4]}", styles['Normal']),
#     ]

#     doc.build(content)

#     return send_file(file_path, as_attachment=True)

# # -------------------------------
# # RUN
# # -------------------------------
# if __name__ == '__main__':
#     app.run(debug=True)






# # -------------------------------
# # DASHBOARD + FULL SEARCH
# # -------------------------------
# @app.route('/', methods=['GET','POST'])
# def index():
#     if 'user' not in session:
#         return redirect('/login')

#     conn = sqlite3.connect('studio.db')
#     c = conn.cursor()

#     # -----------------------
#     # 📱 PHONE SEARCH
#     # -----------------------
#     search = request.form.get('search')
#     customer_result = None
#     customer_orders = []
#     customer_payments = []

#     if search:
#         customer_result = c.execute(
#             "SELECT * FROM customers WHERE phone LIKE ?",
#             ('%'+search+'%',)
#         ).fetchone()

#         if customer_result:
#             customer_id = customer_result[0]

#             customer_orders = c.execute(
#                 "SELECT * FROM orders WHERE customer_id=?",
#                 (customer_id,)
#             ).fetchall()

#             customer_payments = c.execute(
#                 "SELECT * FROM payments WHERE order_id IN (SELECT id FROM orders WHERE customer_id=?)",
#                 (customer_id,)
#             ).fetchall()

#     # -----------------------
#     # 👤 NAME SEARCH (NEW)
#     # -----------------------
#     name_search = request.form.get('name_search')
#     name_customer = None
#     name_orders = []
#     name_payments = []

#     if name_search:
#         name_customer = c.execute(
#             "SELECT * FROM customers WHERE name LIKE ?",
#             ('%'+name_search+'%',)
#         ).fetchone()

#         if name_customer:
#             cid = name_customer[0]

#             name_orders = c.execute(
#                 "SELECT * FROM orders WHERE customer_id=?",
#                 (cid,)
#             ).fetchall()

#             name_payments = c.execute(
#                 "SELECT * FROM payments WHERE order_id IN (SELECT id FROM orders WHERE customer_id=?)",
#                 (cid,)
#             ).fetchall()

#     # -----------------------
#     # DATA LOAD
#     # -----------------------
#     customers = c.execute("SELECT * FROM customers").fetchall()
#     orders = c.execute("SELECT * FROM orders").fetchall()
#     payments = c.execute("SELECT * FROM payments").fetchall()

#     total_income = sum([p[2] for p in payments]) if payments else 0
#     pending = sum([p[4] for p in payments]) if payments else 0

#     daily_income = total_income  # simple version

#     conn.close()

#     # -----------------------
#     # RETURN
#     # -----------------------
#     return render_template(
#         'index.html',
#         customers=customers,
#         orders=orders,
#         payments=payments,
#         total_income=total_income,
#         pending=pending,
#         daily_income=daily_income,

#         # phone search
#         customer_result=customer_result,
#         customer_orders=customer_orders,
#         customer_payments=customer_payments,

#         # name search
#         name_customer=name_customer,
#         name_orders=name_orders,
#         name_payments=name_payments
#     )













# from flask import Flask, render_template, request, redirect, session, send_file, flash, jsonify
# import sqlite3, os
# from reportlab.platypus import SimpleDocTemplate, Paragraph
# from reportlab.lib.styles import getSampleStyleSheet
# from datetime import datetime

# app = Flask(__name__)
# app.secret_key = "secret123"

# UPLOAD_FOLDER = 'static/uploads'
# os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# # -------------------------------
# # DATABASE INIT
# # -------------------------------
# def init_db():
#     conn = sqlite3.connect('studio.db')
#     c = conn.cursor()

#     c.execute('''CREATE TABLE IF NOT EXISTS users (
#         id INTEGER PRIMARY KEY AUTOINCREMENT,
#         username TEXT,
#         password TEXT
#     )''')

#     c.execute("INSERT OR IGNORE INTO users (id, username, password) VALUES (1, 'admin', 'admin123')")

#     c.execute('''CREATE TABLE IF NOT EXISTS customers (
#         id INTEGER PRIMARY KEY AUTOINCREMENT,
#         name TEXT,
#         phone TEXT UNIQUE,
#         address TEXT,
#         email TEXT
#     )''')

#     c.execute('''CREATE TABLE IF NOT EXISTS orders (
#         id INTEGER PRIMARY KEY AUTOINCREMENT,
#         customer_id INTEGER,
#         shoot_type TEXT,
#         date TEXT,
#         delivery_date TEXT,
#         status TEXT
#     )''')

#     c.execute('''CREATE TABLE IF NOT EXISTS payments (
#         id INTEGER PRIMARY KEY AUTOINCREMENT,
#         order_id INTEGER,
#         total REAL,
#         advance REAL,
#         remaining REAL,
#         payment_mode TEXT
#     )''')

#     c.execute('''CREATE TABLE IF NOT EXISTS photos (
#         id INTEGER PRIMARY KEY AUTOINCREMENT,
#         customer_id INTEGER,
#         filename TEXT
#     )''')

#     conn.commit()
#     conn.close()

# init_db()

# # -------------------------------
# # EXTRA PAGES
# # -------------------------------
# @app.route('/gallery')
# def gallery():
#     conn = sqlite3.connect('studio.db')
#     c = conn.cursor()

#     # Fetch only photos whose file actually exists on disk
#     all_photos = c.execute('''
#         SELECT photos.id, photos.filename, photos.customer_id,
#                COALESCE(customers.name, 'Customer') as cname
#         FROM photos
#         LEFT JOIN customers ON photos.customer_id = customers.id
#         ORDER BY photos.id DESC
#     ''').fetchall()

#     # Filter: only show files that exist in uploads folder
#     photos = []
#     seen = set()
#     for p in all_photos:
#         filepath = os.path.join('static/uploads', p[1])
#         if os.path.exists(filepath) and p[1] not in seen:
#             seen.add(p[1])
#             photos.append(p)

#     conn.close()
#     return render_template('gallery.html', photos=photos)

# @app.route('/services')
# def services():
#     return render_template('services.html')

# @app.route('/about')
# def about():
#     return render_template('about.html')

# # -------------------------------
# # LOGIN
# # -------------------------------
# @app.route('/login', methods=['GET', 'POST'])
# def login():
#     if request.method == 'POST':
#         conn = sqlite3.connect('studio.db')
#         c = conn.cursor()
#         user = c.execute(
#             "SELECT * FROM users WHERE username=? AND password=?",
#             (request.form['username'], request.form['password'])
#         ).fetchone()
#         conn.close()
#         if user:
#             session['user'] = user[1]
#             return redirect('/')
#     return render_template('login.html')

# # -------------------------------
# # LOGOUT
# # -------------------------------
# @app.route('/logout')
# def logout():
#     session.pop('user', None)
#     return redirect('/login')

# # -------------------------------
# # DASHBOARD (FIXED - single route with both searches)
# # -------------------------------
# @app.route('/', methods=['GET', 'POST'])
# def index():
#     if 'user' not in session:
#         return redirect('/login')

#     conn = sqlite3.connect('studio.db')
#     c = conn.cursor()

#     # --- Phone Search ---
#     search = request.form.get('search')
#     customer_result = None
#     customer_orders = []
#     customer_payments = []

#     if search:
#         customer_result = c.execute(
#             "SELECT * FROM customers WHERE phone LIKE ?",
#             ('%' + search + '%',)
#         ).fetchone()

#         if customer_result:
#             customer_id = customer_result[0]
#             customer_orders = c.execute(
#                 "SELECT * FROM orders WHERE customer_id=?", (customer_id,)
#             ).fetchall()
#             customer_payments = c.execute(
#                 "SELECT * FROM payments WHERE order_id IN (SELECT id FROM orders WHERE customer_id=?)",
#                 (customer_id,)
#             ).fetchall()

#     # --- Name Search (FIXED - was only in duplicate route before) ---
#     name_search = request.form.get('name_search')
#     name_customer = None
#     name_orders = []
#     name_payments = []

#     if name_search:
#         name_customer = c.execute(
#             "SELECT * FROM customers WHERE name LIKE ?",
#             ('%' + name_search + '%',)
#         ).fetchone()

#         if name_customer:
#             cid = name_customer[0]
#             name_orders = c.execute(
#                 "SELECT * FROM orders WHERE customer_id=?", (cid,)
#             ).fetchall()
#             name_payments = c.execute(
#                 "SELECT * FROM payments WHERE order_id IN (SELECT id FROM orders WHERE customer_id=?)",
#                 (cid,)
#             ).fetchall()

#     # --- Load All Data ---
#     customers = c.execute("SELECT * FROM customers").fetchall()
#     orders = c.execute("SELECT * FROM orders").fetchall()
#     payments = c.execute("SELECT * FROM payments").fetchall()

#     total_income = sum([p[2] for p in payments]) if payments else 0
#     pending = sum([p[4] for p in payments]) if payments else 0

#     conn.close()

#     return render_template(
#         'index.html',
#         customers=customers,
#         orders=orders,
#         payments=payments,
#         total_income=total_income,
#         pending=pending,
#         customer_result=customer_result,
#         customer_orders=customer_orders,
#         customer_payments=customer_payments,
#         name_customer=name_customer,
#         name_orders=name_orders,
#         name_payments=name_payments
#     )

# # -------------------------------
# # ADD CUSTOMER
# # -------------------------------
# @app.route('/add_customer', methods=['POST'])
# def add_customer():
#     try:
#         conn = sqlite3.connect('studio.db')
#         c = conn.cursor()
#         c.execute(
#             "INSERT INTO customers (name, phone, address, email) VALUES (?, ?, ?, ?)",
#             (request.form['name'], request.form['phone'], request.form['address'], request.form['email'])
#         )
#         conn.commit()
#         conn.close()
#         flash("✅ Customer added successfully!")
#     except:
#         flash("❌ Customer already exists!")
#     return redirect('/')

# # -------------------------------
# # ADD ORDER (FIXED - total field now properly handled)
# # -------------------------------
# @app.route('/add_order', methods=['POST'])
# def add_order():
#     conn = sqlite3.connect('studio.db')
#     c = conn.cursor()

#     c.execute(
#         "INSERT INTO orders (customer_id, shoot_type, date, delivery_date, status) VALUES (?, ?, ?, ?, ?)",
#         (request.form['customer_id'], request.form['shoot_type'], request.form['date'],
#          request.form['delivery_date'], request.form['status'])
#     )

#     order_id = c.lastrowid
#     total = float(request.form.get('total', 0))   # total aayega form se
#     advance = float(request.form.get('advance', 0))
#     remaining = total - advance
#     payment_mode = request.form.get('payment_mode', 'Cash')

#     c.execute(
#         "INSERT INTO payments (order_id, total, advance, remaining, payment_mode) VALUES (?, ?, ?, ?, ?)",
#         (order_id, total, advance, remaining, payment_mode)
#     )

#     conn.commit()
#     conn.close()
#     flash("✅ Order added successfully!")
#     return redirect('/')

# # -------------------------------
# # GET DUE (for auto-fill)
# # -------------------------------
# @app.route('/get_due/<int:order_id>')
# def get_due(order_id):
#     conn = sqlite3.connect('studio.db')
#     c = conn.cursor()
#     payment = c.execute(
#         "SELECT total, advance, remaining FROM payments WHERE order_id=?",
#         (order_id,)
#     ).fetchone()
#     conn.close()
#     total     = payment[0] if payment else 0
#     remaining = payment[2] if payment else 0
#     return jsonify({"total": total, "remaining": remaining})

# # -------------------------------
# # ADD PAYMENT
# # -------------------------------
# @app.route('/add_payment', methods=['POST'])
# def add_payment():
#     order_id = request.form['order_id']
#     new_payment = float(request.form['advance'])

#     conn = sqlite3.connect('studio.db')
#     c = conn.cursor()

#     payment = c.execute(
#         "SELECT * FROM payments WHERE order_id=?", (order_id,)
#     ).fetchone()

#     if payment:
#         total = payment[2]
#         old_paid = payment[3]
#         new_paid = old_paid + new_payment
#         remaining = total - new_paid

#         c.execute(
#             "UPDATE payments SET advance=?, remaining=? WHERE order_id=?",
#             (new_paid, remaining, order_id)
#         )

#         # Auto update order status when fully paid
#         if remaining <= 0:
#             c.execute(
#                 "UPDATE orders SET status=? WHERE id=?",
#                 ("Completed", order_id)
#             )
#             flash("✅ Payment Complete! Order status → Completed")
#         else:
#             flash(f"₹{remaining:.0f} abhi baaki hai")

#         conn.commit()
#         conn.close()
#     else:
#         conn.close()
#         flash("❌ Order not found!")

#     return redirect('/')

# # -------------------------------
# # CUSTOMER DETAILS (JSON for dropdown)
# # -------------------------------
# @app.route('/customer_details/<int:cid>')
# def customer_details(cid):
#     conn = sqlite3.connect('studio.db')
#     c = conn.cursor()

#     orders = c.execute(
#         "SELECT * FROM orders WHERE customer_id=?", (cid,)
#     ).fetchall()

#     result = []
#     for o in orders:
#         payment = c.execute(
#             "SELECT * FROM payments WHERE order_id=?", (o[0],)
#         ).fetchone()
#         result.append({
#             "order_id": o[0],
#             "service": o[2],
#             "date": o[3],
#             "total": payment[2] if payment else 0,
#             "paid": payment[3] if payment else 0,
#             "remaining": payment[4] if payment else 0
#         })

#     conn.close()
#     return jsonify(result)

# # -------------------------------
# # INVOICE (HTML view)
# # -------------------------------
# @app.route('/invoice/<int:order_id>')
# def invoice(order_id):
#     conn = sqlite3.connect('studio.db')
#     c = conn.cursor()

#     order = c.execute("SELECT * FROM orders WHERE id=?", (order_id,)).fetchone()
#     if not order:
#         return "❌ Order not found!", 404

#     payment = c.execute("SELECT * FROM payments WHERE order_id=?", (order_id,)).fetchone()
#     customer = c.execute("SELECT * FROM customers WHERE id=?", (order[1],)).fetchone()
#     conn.close()

#     year = datetime.now().strftime("%Y")
#     invoice_number = f"INV-{year}-{order_id:03d}"
#     today_date = datetime.now().strftime("%d-%m-%Y")

#     return render_template(
#         'invoice.html',
#         order=order,
#         payment=payment,
#         customer=customer,
#         invoice_number=invoice_number,
#         today_date=today_date
#     )

# # -------------------------------
# # PHOTO UPLOAD
# # -------------------------------
# @app.route('/upload', methods=['POST'])
# def upload():
#     import time
#     file = request.files['photo']
#     customer_id = request.form['customer_id']

#     if file and file.filename:
#         # Fix double extension — split only on last dot
#         parts = file.filename.rsplit('.', 1)
#         ext = parts[1].lower() if len(parts) > 1 else 'jpg'
#         # Unique name prevents overwriting: cust1_1711980000.jpg
#         unique_name = f"cust{customer_id}_{int(time.time())}.{ext}"
#         filepath = os.path.join(UPLOAD_FOLDER, unique_name)
#         file.save(filepath)

#         conn = sqlite3.connect('studio.db')
#         c = conn.cursor()
#         c.execute(
#             "INSERT INTO photos (customer_id, filename) VALUES (?, ?)",
#             (customer_id, unique_name)
#         )
#         conn.commit()
#         conn.close()
#         flash("✅ Photo uploaded successfully!")
#     else:
#         flash("❌ Koi file select nahi ki!")

#     return redirect('/gallery')

# # -------------------------------
# # PDF INVOICE
# # -------------------------------
# @app.route('/invoice_pdf/<int:order_id>')
# def invoice_pdf(order_id):
#     conn = sqlite3.connect('studio.db')
#     c = conn.cursor()

#     order = c.execute("SELECT * FROM orders WHERE id=?", (order_id,)).fetchone()
#     if not order:
#         return "❌ Order not found!", 404

#     payment = c.execute("SELECT * FROM payments WHERE order_id=?", (order_id,)).fetchone()
#     customer = c.execute("SELECT * FROM customers WHERE id=?", (order[1],)).fetchone()
#     conn.close()

#     if not payment:
#         return "⚠️ Payment not added for this order!"

#     year = datetime.now().strftime("%Y")
#     invoice_number = f"INV-{year}-{order_id:03d}"
#     file_path = f"invoice_{order_id}.pdf"
#     doc = SimpleDocTemplate(file_path)
#     styles = getSampleStyleSheet()

#     content_list = [
#         Paragraph(f"Invoice: {invoice_number}", styles['Title']),
#         Paragraph(f"Customer: {customer[1]}", styles['Normal']),
#         Paragraph(f"Phone: {customer[2]}", styles['Normal']),
#         Paragraph(f"Address: {customer[3]}", styles['Normal']),
#         Paragraph(f"Service: {order[2]}", styles['Normal']),
#         Paragraph(f"Date: {order[3]}", styles['Normal']),
#         Paragraph(f"Delivery Date: {order[4]}", styles['Normal']),
#         Paragraph(f"Status: {order[5]}", styles['Normal']),
#         Paragraph(f"Total: ₹{payment[2]}", styles['Normal']),
#         Paragraph(f"Advance Paid: ₹{payment[3]}", styles['Normal']),
#         Paragraph(f"Remaining: ₹{payment[4]}", styles['Normal']),
#         Paragraph(f"Payment Mode: {payment[5]}", styles['Normal']),
#     ]

#     doc.build(content_list)
#     return send_file(file_path, as_attachment=True)


# # -------------------------------
# # CLEAN BROKEN PHOTO ENTRIES
# # -------------------------------
# @app.route('/clean_photos')
# def clean_photos():
#     if 'user' not in session:
#         return redirect('/login')
#     conn = sqlite3.connect('studio.db')
#     c = conn.cursor()
#     all_photos = c.execute("SELECT id, filename FROM photos").fetchall()
#     deleted = 0
#     for p in all_photos:
#         filepath = os.path.join('static/uploads', p[1])
#         if not os.path.exists(filepath):
#             c.execute("DELETE FROM photos WHERE id=?", (p[0],))
#             deleted += 1
#     conn.commit()
#     conn.close()
#     flash(f"✅ {deleted} broken photo entries removed!")
#     return redirect('/gallery')

# # -------------------------------
# # RUN
# # -------------------------------
# if __name__ == '__main__':
#     app.run(debug=True)


















from flask import Flask, render_template, request, redirect, session, send_file, flash, jsonify
import mysql.connector, os
from reportlab.platypus import SimpleDocTemplate, Paragraph
from reportlab.lib.styles import getSampleStyleSheet
from datetime import datetime

app = Flask(__name__)
app.secret_key = "secret123"

UPLOAD_FOLDER = 'static/uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# -----------------------------------------------
# MYSQL CONFIG — XAMPP default settings
# -----------------------------------------------
DB_CONFIG = {
    'host':     'localhost',
    'user':     'root',
    'password': '',           # XAMPP mein default password blank hota hai
    'database': 'dolly_studio'
}

def get_db():
    conn = mysql.connector.connect(**DB_CONFIG)
    return conn

# -----------------------------------------------
# DATABASE + TABLES INIT
# -----------------------------------------------
def init_db():
    # Pehle database create karo
    conn = mysql.connector.connect(
        host=DB_CONFIG['host'],
        user=DB_CONFIG['user'],
        password=DB_CONFIG['password']
    )
    c = conn.cursor()
    c.execute("CREATE DATABASE IF NOT EXISTS dolly_studio CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
    conn.close()

    # Ab tables banao
    conn = get_db()
    c = conn.cursor()

    c.execute('''CREATE TABLE IF NOT EXISTS users (
        id INT AUTO_INCREMENT PRIMARY KEY,
        username VARCHAR(100),
        password VARCHAR(100)
    )''')

    c.execute("INSERT IGNORE INTO users (id, username, password) VALUES (1, 'admin', 'admin123')")

    c.execute('''CREATE TABLE IF NOT EXISTS customers (
        id INT AUTO_INCREMENT PRIMARY KEY,
        name VARCHAR(200),
        phone VARCHAR(20) UNIQUE,
        address TEXT,
        email VARCHAR(200)
    )''')

    c.execute('''CREATE TABLE IF NOT EXISTS orders (
        id INT AUTO_INCREMENT PRIMARY KEY,
        customer_id INT,
        shoot_type VARCHAR(200),
        date VARCHAR(20),
        delivery_date VARCHAR(20),
        status VARCHAR(50)
    )''')

    c.execute('''CREATE TABLE IF NOT EXISTS payments (
        id INT AUTO_INCREMENT PRIMARY KEY,
        order_id INT,
        total FLOAT,
        advance FLOAT,
        remaining FLOAT,
        payment_mode VARCHAR(50)
    )''')

    c.execute('''CREATE TABLE IF NOT EXISTS photos (
        id INT AUTO_INCREMENT PRIMARY KEY,
        customer_id INT,
        filename VARCHAR(300)
    )''')

    conn.commit()
    conn.close()

init_db()

# -----------------------------------------------
# GALLERY
# -----------------------------------------------
@app.route('/gallery')
def gallery():
    conn = get_db()
    c = conn.cursor()
    c.execute('''
        SELECT photos.id, photos.filename, photos.customer_id,
               COALESCE(customers.name, 'Customer') as cname
        FROM photos
        LEFT JOIN customers ON photos.customer_id = customers.id
        ORDER BY photos.id DESC
    ''')
    all_photos = c.fetchall()
    conn.close()

    photos = []
    seen = set()
    for p in all_photos:
        filepath = os.path.join('static/uploads', p[1])
        if os.path.exists(filepath) and p[1] not in seen:
            seen.add(p[1])
            photos.append(p)

    return render_template('gallery.html', photos=photos)

@app.route('/services')
def services():
    return render_template('services.html')

@app.route('/about')
def about():
    return render_template('about.html')

# -----------------------------------------------
# LOGIN
# -----------------------------------------------
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        conn = get_db()
        c = conn.cursor()
        c.execute(
            "SELECT * FROM users WHERE username=%s AND password=%s",
            (request.form['username'], request.form['password'])
        )
        user = c.fetchone()
        conn.close()
        if user:
            session['user'] = user[1]
            return redirect('/')
    return render_template('login.html')

# -----------------------------------------------
# LOGOUT
# -----------------------------------------------
@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect('/login')

# -----------------------------------------------
# DASHBOARD
# -----------------------------------------------
@app.route('/', methods=['GET', 'POST'])
def index():
    if 'user' not in session:
        return redirect('/login')

    conn = get_db()
    c = conn.cursor()

    # Phone search
    search = request.form.get('search')
    customer_result = None
    customer_orders = []
    customer_payments = []

    if search:
        c.execute("SELECT * FROM customers WHERE phone LIKE %s", ('%' + search + '%',))
        customer_result = c.fetchone()
        if customer_result:
            customer_id = customer_result[0]
            c.execute("SELECT * FROM orders WHERE customer_id=%s", (customer_id,))
            customer_orders = c.fetchall()
            c.execute(
                "SELECT * FROM payments WHERE order_id IN (SELECT id FROM orders WHERE customer_id=%s)",
                (customer_id,)
            )
            customer_payments = c.fetchall()

    # Name search
    name_search = request.form.get('name_search')
    name_customer = None
    name_orders = []
    name_payments = []

    if name_search:
        c.execute("SELECT * FROM customers WHERE name LIKE %s", ('%' + name_search + '%',))
        name_customer = c.fetchone()
        if name_customer:
            cid = name_customer[0]
            c.execute("SELECT * FROM orders WHERE customer_id=%s", (cid,))
            name_orders = c.fetchall()
            c.execute(
                "SELECT * FROM payments WHERE order_id IN (SELECT id FROM orders WHERE customer_id=%s)",
                (cid,)
            )
            name_payments = c.fetchall()

    c.execute("SELECT * FROM customers")
    customers = c.fetchall()
    c.execute("SELECT * FROM orders")
    orders = c.fetchall()
    c.execute("SELECT * FROM payments")
    payments = c.fetchall()

    total_income = sum([p[2] for p in payments]) if payments else 0
    pending      = sum([p[4] for p in payments]) if payments else 0

    conn.close()

    return render_template(
        'index.html',
        customers=customers, orders=orders, payments=payments,
        total_income=total_income, pending=pending,
        customer_result=customer_result,
        customer_orders=customer_orders,
        customer_payments=customer_payments,
        name_customer=name_customer,
        name_orders=name_orders,
        name_payments=name_payments
    )

# -----------------------------------------------
# ADD CUSTOMER
# -----------------------------------------------
@app.route('/add_customer', methods=['POST'])
def add_customer():
    try:
        conn = get_db()
        c = conn.cursor()
        c.execute(
            "INSERT INTO customers (name, phone, address, email) VALUES (%s, %s, %s, %s)",
            (request.form['name'], request.form['phone'], request.form['address'], request.form['email'])
        )
        conn.commit()
        conn.close()
        flash("✅ Customer added successfully!")
    except:
        flash("❌ Customer already exists!")
    return redirect('/')

# -----------------------------------------------
# ADD ORDER
# -----------------------------------------------
@app.route('/add_order', methods=['POST'])
def add_order():
    conn = get_db()
    c = conn.cursor()

    c.execute(
        "INSERT INTO orders (customer_id, shoot_type, date, delivery_date, status) VALUES (%s, %s, %s, %s, %s)",
        (request.form['customer_id'], request.form['shoot_type'], request.form['date'],
         request.form['delivery_date'], request.form['status'])
    )
    order_id     = c.lastrowid
    total        = float(request.form.get('total', 0))
    advance      = float(request.form.get('advance', 0))
    remaining    = total - advance
    payment_mode = request.form.get('payment_mode', 'Cash')

    c.execute(
        "INSERT INTO payments (order_id, total, advance, remaining, payment_mode) VALUES (%s, %s, %s, %s, %s)",
        (order_id, total, advance, remaining, payment_mode)
    )
    conn.commit()
    conn.close()
    flash("✅ Order added successfully!")
    return redirect('/')

# -----------------------------------------------
# GET DUE (auto-fill)
# -----------------------------------------------
@app.route('/get_due/<int:order_id>')
def get_due(order_id):
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT total, advance, remaining FROM payments WHERE order_id=%s", (order_id,))
    payment = c.fetchone()
    conn.close()
    total     = payment[0] if payment else 0
    remaining = payment[2] if payment else 0
    return jsonify({"total": total, "remaining": remaining})

# -----------------------------------------------
# ADD / UPDATE PAYMENT
# -----------------------------------------------
@app.route('/add_payment', methods=['POST'])
def add_payment():
    order_id    = request.form['order_id']
    new_payment = float(request.form['advance'])

    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT * FROM payments WHERE order_id=%s", (order_id,))
    payment = c.fetchone()

    if payment:
        total     = payment[2]
        new_paid  = payment[3] + new_payment
        remaining = total - new_paid

        c.execute(
            "UPDATE payments SET advance=%s, remaining=%s WHERE order_id=%s",
            (new_paid, remaining, order_id)
        )
        if remaining <= 0:
            c.execute("UPDATE orders SET status=%s WHERE id=%s", ("Completed", order_id))
            flash("✅ Payment Complete! Order status → Completed")
        else:
            flash(f"Rs.{remaining:.0f} abhi baaki hai")

        conn.commit()
        conn.close()
    else:
        conn.close()
        flash("❌ Order not found!")

    return redirect('/')

# -----------------------------------------------
# CUSTOMER DETAILS (JSON)
# -----------------------------------------------
@app.route('/customer_details/<int:cid>')
def customer_details(cid):
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT * FROM orders WHERE customer_id=%s", (cid,))
    orders = c.fetchall()

    result = []
    for o in orders:
        c.execute("SELECT * FROM payments WHERE order_id=%s", (o[0],))
        payment = c.fetchone()
        result.append({
            "order_id":  o[0],
            "service":   o[2],
            "date":      o[3],
            "total":     payment[2] if payment else 0,
            "paid":      payment[3] if payment else 0,
            "remaining": payment[4] if payment else 0
        })

    conn.close()
    return jsonify(result)

# -----------------------------------------------
# INVOICE HTML
# -----------------------------------------------
@app.route('/invoice/<int:order_id>')
def invoice(order_id):
    conn = get_db()
    c = conn.cursor()

    c.execute("SELECT * FROM orders WHERE id=%s", (order_id,))
    order = c.fetchone()
    if not order:
        return "❌ Order not found!", 404

    c.execute("SELECT * FROM payments WHERE order_id=%s", (order_id,))
    payment = c.fetchone()
    c.execute("SELECT * FROM customers WHERE id=%s", (order[1],))
    customer = c.fetchone()
    conn.close()

    year           = datetime.now().strftime("%Y")
    invoice_number = f"INV-{year}-{order_id:03d}"
    today_date     = datetime.now().strftime("%d-%m-%Y")

    return render_template(
        'invoice.html',
        order=order, payment=payment, customer=customer,
        invoice_number=invoice_number, today_date=today_date
    )

# -----------------------------------------------
# PHOTO UPLOAD
# -----------------------------------------------
@app.route('/upload', methods=['POST'])
def upload():
    import time
    file        = request.files['photo']
    customer_id = request.form['customer_id']

    if file and file.filename:
        parts       = file.filename.rsplit('.', 1)
        ext         = parts[1].lower() if len(parts) > 1 else 'jpg'
        unique_name = f"cust{customer_id}_{int(time.time())}.{ext}"
        filepath    = os.path.join(UPLOAD_FOLDER, unique_name)
        file.save(filepath)

        conn = get_db()
        c = conn.cursor()
        c.execute(
            "INSERT INTO photos (customer_id, filename) VALUES (%s, %s)",
            (customer_id, unique_name)
        )
        conn.commit()
        conn.close()
        flash("✅ Photo uploaded successfully!")
    else:
        flash("❌ Koi file select nahi ki!")

    return redirect('/gallery')

# -----------------------------------------------
# PDF INVOICE
# -----------------------------------------------
@app.route('/invoice_pdf/<int:order_id>')
def invoice_pdf(order_id):
    conn = get_db()
    c = conn.cursor()

    c.execute("SELECT * FROM orders WHERE id=%s", (order_id,))
    order = c.fetchone()
    if not order:
        return "❌ Order not found!", 404

    c.execute("SELECT * FROM payments WHERE order_id=%s", (order_id,))
    payment = c.fetchone()
    c.execute("SELECT * FROM customers WHERE id=%s", (order[1],))
    customer = c.fetchone()
    conn.close()

    if not payment:
        return "Payment not added for this order!"

    year           = datetime.now().strftime("%Y")
    invoice_number = f"INV-{year}-{order_id:03d}"
    file_path      = f"invoice_{order_id}.pdf"
    doc            = SimpleDocTemplate(file_path)
    styles         = getSampleStyleSheet()

    content_list = [
        Paragraph(f"Invoice: {invoice_number}",     styles['Title']),
        Paragraph(f"Customer: {customer[1]}",       styles['Normal']),
        Paragraph(f"Phone: {customer[2]}",          styles['Normal']),
        Paragraph(f"Address: {customer[3]}",        styles['Normal']),
        Paragraph(f"Service: {order[2]}",           styles['Normal']),
        Paragraph(f"Date: {order[3]}",              styles['Normal']),
        Paragraph(f"Delivery Date: {order[4]}",     styles['Normal']),
        Paragraph(f"Status: {order[5]}",            styles['Normal']),
        Paragraph(f"Total: Rs.{payment[2]}",        styles['Normal']),
        Paragraph(f"Advance Paid: Rs.{payment[3]}", styles['Normal']),
        Paragraph(f"Remaining: Rs.{payment[4]}",    styles['Normal']),
        Paragraph(f"Payment Mode: {payment[5]}",    styles['Normal']),
    ]
    doc.build(content_list)
    return send_file(file_path, as_attachment=True)

# -----------------------------------------------
# CLEAN BROKEN PHOTOS
# -----------------------------------------------
@app.route('/clean_photos')
def clean_photos():
    if 'user' not in session:
        return redirect('/login')
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT id, filename FROM photos")
    all_photos = c.fetchall()
    deleted = 0
    for p in all_photos:
        if not os.path.exists(os.path.join('static/uploads', p[1])):
            c.execute("DELETE FROM photos WHERE id=%s", (p[0],))
            deleted += 1
    conn.commit()
    conn.close()
    flash(f"✅ {deleted} broken photo entries removed!")
    return redirect('/gallery')

# -----------------------------------------------
# RUN
# -----------------------------------------------
if __name__ == '__main__':
    app.run(debug=True, port=80)
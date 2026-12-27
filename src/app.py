# Copyright © 2026 Devin B. Royal. All Rights Reserved.
"""JAVA1KIND™ Inventory Management Platform | J1K-MS-IMP-006 | v1.0.0"""
import os, secrets
from pathlib import Path
from flask import Flask, render_template, redirect, url_for, request, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, date, timezone
from flask_wtf.csrf import CSRFProtect

def _utcnow():
    return datetime.now(timezone.utc).replace(tzinfo=None)

DATA_DIR = Path(os.environ.get('DATA_DIR', Path.home() / '.java1kind' / 'J1K-MS-IMP-006'))
DATA_DIR.mkdir(parents=True, exist_ok=True)
app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', secrets.token_hex(32))
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', f'sqlite:///{DATA_DIR}/app.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['WTF_CSRF_TIME_LIMIT'] = None
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
csrf = CSRFProtect(app)
app.config['BRAND_NAME'] = os.environ.get('BRAND_NAME', 'Inventory Manager')
db = SQLAlchemy(app); login_manager = LoginManager(app); login_manager.login_view = 'login'

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), default='user')
    created_at = db.Column(db.DateTime, default=_utcnow)
    def set_password(self, p): self.password_hash = generate_password_hash(p)
    def check_password(self, p): return check_password_hash(self.password_hash, p)


import csv, io
from flask import Response

class Category(db.Model):
    __tablename__ = 'categories'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), unique=True, nullable=False)

class Supplier(db.Model):
    __tablename__ = 'suppliers'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    email = db.Column(db.String(120))
    phone = db.Column(db.String(40))

class Product(db.Model):
    __tablename__ = 'products'
    id = db.Column(db.Integer, primary_key=True)
    sku = db.Column(db.String(100), unique=True, nullable=False)
    name = db.Column(db.String(200), nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'))
    supplier_id = db.Column(db.Integer, db.ForeignKey('suppliers.id'))
    unit_price = db.Column(db.Float, default=0.0)
    quantity = db.Column(db.Integer, default=0)
    low_stock_threshold = db.Column(db.Integer, default=10)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=_utcnow)

class StockMovement(db.Model):
    __tablename__ = 'stock_movements'
    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'))
    movement_type = db.Column(db.String(20), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    reason = db.Column(db.Text)
    moved_at = db.Column(db.DateTime, default=_utcnow)


@login_manager.user_loader
def load_user(uid): return db.session.get(User, int(uid))
def first_run(): return User.query.count() == 0

@app.before_request
def check_setup():
    if request.endpoint in ('setup','static'): return
    if first_run(): return redirect(url_for('setup'))

@app.route('/setup', methods=['GET','POST'])
def setup():
    if not first_run(): return redirect(url_for('dashboard'))
    if request.method == 'POST':
        u,e,p = request.form.get('username','').strip(), request.form.get('email','').strip(), request.form.get('password','')
        if not (u and e and p): flash('All fields required.','error'); return render_template('setup.html', brand=app.config['BRAND_NAME'])
        if '@' not in e or '.' not in e.rsplit('@',1)[-1]: flash('Enter a valid email address.','error'); return render_template('setup.html', brand=app.config['BRAND_NAME'])
        if len(p) < 8: flash('Password must be at least 8 characters.','error'); return render_template('setup.html', brand=app.config['BRAND_NAME'])
        user=User(username=u,email=e,role='admin'); user.set_password(p); db.session.add(user); db.session.commit()
        flash('Admin created.','success'); return redirect(url_for('login'))
    return render_template('setup.html', brand=app.config['BRAND_NAME'])

@app.route('/login', methods=['GET','POST'])
def login():
    if current_user.is_authenticated: return redirect(url_for('dashboard'))
    if request.method == 'POST':
        user=User.query.filter_by(username=request.form.get('username','').strip()).first()
        if user and user.check_password(request.form.get('password','')): login_user(user); return redirect(url_for('dashboard'))
        flash('Invalid credentials.','error')
    return render_template('login.html', brand=app.config['BRAND_NAME'])

@app.route('/logout', methods=['POST'])
@login_required
def logout(): logout_user(); return redirect(url_for('login'))


@app.route('/')
@login_required
def dashboard():
    total = Product.query.filter_by(is_active=True).count()
    low = Product.query.filter(Product.quantity <= Product.low_stock_threshold, Product.is_active==True).count()
    stats = dict(total=total, low_stock=low, suppliers=Supplier.query.count(),
                 categories=Category.query.count(), movements=StockMovement.query.count())
    low_items = Product.query.filter(Product.quantity <= Product.low_stock_threshold, Product.is_active==True).limit(5).all()
    return render_template('dashboard.html', brand=app.config['BRAND_NAME'], stats=stats, low_items=low_items)

@app.route('/products', methods=['GET','POST'])
@login_required
def products():
    if request.method == 'POST':
        sku, n = request.form.get('sku','').strip(), request.form.get('name','').strip()
        try:
            qty = int(request.form.get('quantity') or 0)
            price = float(request.form.get('unit_price') or 0)
            threshold = int(request.form.get('low_stock_threshold') or 10)
            cat_id = int(request.form['category_id']) if request.form.get('category_id') else None
            sup_id = int(request.form['supplier_id']) if request.form.get('supplier_id') else None
        except (TypeError, ValueError):
            flash('Quantity, price, threshold, category and supplier must be valid numbers.','error')
            return redirect(url_for('products'))
        if not (sku and n):
            flash('SKU and name are required.','error')
        elif qty < 0 or price < 0 or threshold < 0:
            flash('Quantity, price and threshold cannot be negative.','error')
        elif cat_id is not None and db.session.get(Category, cat_id) is None:
            flash('Selected category does not exist.','error')
        elif sup_id is not None and db.session.get(Supplier, sup_id) is None:
            flash('Selected supplier does not exist.','error')
        elif Product.query.filter_by(sku=sku).first() is not None:
            flash('A product with that SKU already exists.','error')
        else:
            db.session.add(Product(sku=sku, name=n, quantity=qty, unit_price=price,
                                   low_stock_threshold=threshold, category_id=cat_id, supplier_id=sup_id))
            try:
                db.session.commit(); flash('Product added.','success')
            except Exception:
                db.session.rollback(); flash('Could not add product (duplicate SKU?).','error')
        return redirect(url_for('products'))
    return render_template('products.html', brand=app.config['BRAND_NAME'],
                           products=Product.query.filter_by(is_active=True).order_by(Product.name).all(),
                           categories=Category.query.all(), suppliers=Supplier.query.all())

@app.route('/categories', methods=['POST'])
@login_required
def add_category():
    n = request.form.get('name','').strip()
    if not n:
        flash('Category name is required.','error')
    elif Category.query.filter_by(name=n).first() is not None:
        flash('That category already exists.','error')
    else:
        db.session.add(Category(name=n))
        try:
            db.session.commit(); flash('Category added.','success')
        except Exception:
            db.session.rollback(); flash('Could not add category.','error')
    return redirect(url_for('products'))

@app.route('/products/<int:pid>/move', methods=['POST'])
@login_required
def stock_move(pid):
    p = db.session.get(Product, pid)
    if not p: flash('Not found.','error'); return redirect(url_for('products'))
    mtype = request.form.get('movement_type','in')
    try:
        qty = int(request.form.get('quantity') or 0)
    except (TypeError, ValueError):
        flash('Quantity must be a whole number.','error'); return redirect(url_for('products'))
    if mtype not in ('in','out'):
        flash('Movement type must be in or out.','error'); return redirect(url_for('products'))
    if qty <= 0:
        flash('Quantity must be greater than zero.','error'); return redirect(url_for('products'))
    if mtype == 'out' and qty > p.quantity:
        flash('Insufficient stock for that movement.','error'); return redirect(url_for('products'))
    if mtype == 'in': p.quantity += qty
    else: p.quantity -= qty
    db.session.add(StockMovement(product_id=pid, movement_type=mtype, quantity=qty, reason=request.form.get('reason','')))
    db.session.commit(); flash(f'Stock updated: {mtype} {qty} units.','success')
    return redirect(url_for('products'))

@app.route('/products/export')
@login_required
def export_products():
    out = io.StringIO(); w = csv.writer(out)
    w.writerow(['SKU','Name','Quantity','Unit Price','Low Stock Threshold'])
    def _safe(v):
        s = str(v)
        return "'" + s if s[:1] in ('=','+','-','@','\t','\r') else s
    for p in Product.query.filter_by(is_active=True).all(): w.writerow([_safe(p.sku),_safe(p.name),p.quantity,p.unit_price,p.low_stock_threshold])
    out.seek(0)
    return Response(out.getvalue(), mimetype='text/csv', headers={'Content-Disposition': 'attachment; filename=inventory.csv'})

@app.route('/suppliers', methods=['GET','POST'])
@login_required
def suppliers():
    if request.method == 'POST':
        n = request.form.get('name','').strip()
        if n: db.session.add(Supplier(name=n, email=request.form.get('email',''), phone=request.form.get('phone',''))); db.session.commit(); flash('Supplier added.','success')
    return render_template('suppliers.html', brand=app.config['BRAND_NAME'], suppliers=Supplier.query.all())


def create_app(testing=False):
    if testing: app.config.update(TESTING=True, SQLALCHEMY_DATABASE_URI='sqlite:///:memory:', WTF_CSRF_ENABLED=False)
    with app.app_context(): db.create_all()
    return app

if __name__ == '__main__':
    with app.app_context(): db.create_all()
    app.run(host=os.environ.get('HOST','127.0.0.1'), port=int(os.environ.get('PORT',5106)), debug=False)
# Copyright © 2026 Devin B. Royal. All Rights Reserved.

# Copyright © 2026 Devin B. Royal. All Rights Reserved.
"""Tests for Inventory Management Platform (J1K-MS-IMP-006)"""
import sys, os, pytest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

@pytest.fixture
def app():
    import sys as _sys
    _sys.modules.pop('app', None)
    os.environ['DATABASE_URL'] = 'sqlite://'
    from app import create_app, db
    application = create_app(testing=True)
    with application.app_context(): db.create_all(); yield application; db.drop_all()

@pytest.fixture
def client(app): return app.test_client()

@pytest.fixture
def auth_client(app, client):
    from app import db, User
    with app.app_context(): u=User(username='admin',email='admin@test.com'); u.set_password('pass123'); db.session.add(u); db.session.commit()
    client.post('/login', data={'username':'admin','password':'pass123'}); return client

def test_app_creates(app): assert app is not None
def test_db_init(app):
    from app import User
    with app.app_context(): assert User.query.count() == 0
def test_login_200(client, app):
    from app import db, User
    with app.app_context(): u=User(username='a',email='a@a.com'); u.set_password('p'); db.session.add(u); db.session.commit()
    assert client.get('/login').status_code == 200
def test_setup_200(client): assert client.get('/setup').status_code == 200
def test_first_run_redirect(client):
    r=client.get('/', follow_redirects=False); assert r.status_code in (301,302) and b'setup' in r.headers.get('Location','').encode()
def test_create_admin(client, app):
    client.post('/setup', data={'username':'admin','email':'a@a.com','password':'password123'}, follow_redirects=True)
    from app import User
    with app.app_context(): assert User.query.count() == 1
def test_authenticate(client, app):
    from app import db, User
    with app.app_context(): u=User(username='admin',email='admin@test.com'); u.set_password('pass'); db.session.add(u); db.session.commit()
    assert client.post('/login', data={'username':'admin','password':'pass'}, follow_redirects=True).status_code == 200
def test_dashboard_requires_auth(client): assert client.get('/', follow_redirects=False).status_code in (301,302)
def test_add_product(auth_client, app):
    auth_client.post('/products', data={'sku':'SKU001','name':'Widget','quantity':'50','unit_price':'9.99'}, follow_redirects=True)
    from app import Product
    with app.app_context(): assert Product.query.filter_by(sku='SKU001').count() == 1
def test_stock_in(auth_client, app):
    from app import db, Product
    with app.app_context(): p=Product(sku='S2',name='G',quantity=10); db.session.add(p); db.session.commit(); pid=p.id
    auth_client.post(f'/products/{pid}/move', data={'movement_type':'in','quantity':'20','reason':''}, follow_redirects=True)
    with app.app_context(): assert db.session.get(Product, pid).quantity == 30
def test_stock_out(auth_client, app):
    from app import db, Product
    with app.app_context(): p=Product(sku='S3',name='T',quantity=20); db.session.add(p); db.session.commit(); pid=p.id
    auth_client.post(f'/products/{pid}/move', data={'movement_type':'out','quantity':'5','reason':''}, follow_redirects=True)
    with app.app_context(): assert db.session.get(Product, pid).quantity == 15
def test_low_stock(app):
    from app import db, Product
    with app.app_context():
        p=Product(sku='S4',name='L',quantity=3,low_stock_threshold=10); db.session.add(p); db.session.commit()
        assert Product.query.filter(Product.quantity <= Product.low_stock_threshold).count() >= 1
def test_add_supplier(auth_client, app):
    auth_client.post('/suppliers', data={'name':'ACME','email':'a@a.com','phone':'555'}, follow_redirects=True)
    from app import Supplier
    with app.app_context(): assert Supplier.query.filter_by(name='ACME').count() == 1
def test_csv_export(auth_client, app):
    from app import db, Product
    with app.app_context(): p=Product(sku='EX1',name='Export',quantity=5); db.session.add(p); db.session.commit()
    r=auth_client.get('/products/export'); assert r.status_code == 200 and b'SKU' in r.data
def test_data_persists(app):
    from app import db, Product
    with app.app_context(): p=Product(sku='P1',name='Persist',quantity=1); db.session.add(p); db.session.commit(); pid=p.id
    with app.app_context(): assert db.session.get(Product, pid).name == 'Persist'

def test_weak_setup_password_rejected(client, app):
    client.post('/setup', data={'username':'admin','email':'a@a.com','password':'p'}, follow_redirects=True)
    from app import User
    with app.app_context(): assert User.query.count() == 0

def test_duplicate_sku_no_500(auth_client, app):
    auth_client.post('/products', data={'sku':'DUP','name':'A','quantity':'1','unit_price':'1'}, follow_redirects=True)
    r = auth_client.post('/products', data={'sku':'DUP','name':'B','quantity':'1','unit_price':'1'}, follow_redirects=True)
    from app import Product
    assert r.status_code == 200
    with app.app_context(): assert Product.query.filter_by(sku='DUP').count() == 1

def test_invalid_product_numbers_no_500(auth_client, app):
    r = auth_client.post('/products', data={'sku':'BAD','name':'B','quantity':'abc','unit_price':'x'}, follow_redirects=True)
    from app import Product
    assert r.status_code == 200
    with app.app_context(): assert Product.query.filter_by(sku='BAD').count() == 0

def test_negative_and_invalid_stock_moves_rejected(auth_client, app):
    from app import db, Product, StockMovement
    with app.app_context(): p=Product(sku='MV',name='M',quantity=10); db.session.add(p); db.session.commit(); pid=p.id
    auth_client.post(f'/products/{pid}/move', data={'movement_type':'in','quantity':'-5'}, follow_redirects=True)
    auth_client.post(f'/products/{pid}/move', data={'movement_type':'sideways','quantity':'5'}, follow_redirects=True)
    auth_client.post(f'/products/{pid}/move', data={'movement_type':'out','quantity':'99'}, follow_redirects=True)
    with app.app_context():
        assert db.session.get(Product, pid).quantity == 10
        assert StockMovement.query.count() == 0

def test_category_supplier_threshold(auth_client, app):
    auth_client.post('/categories', data={'name':'Widgets'}, follow_redirects=True)
    auth_client.post('/suppliers', data={'name':'ACME2'}, follow_redirects=True)
    from app import db, Category, Supplier, Product
    with app.app_context(): cid=Category.query.filter_by(name='Widgets').first().id; sid=Supplier.query.filter_by(name='ACME2').first().id
    auth_client.post('/products', data={'sku':'CS1','name':'C','quantity':'3','unit_price':'2','category_id':str(cid),'supplier_id':str(sid),'low_stock_threshold':'5'}, follow_redirects=True)
    with app.app_context():
        p=Product.query.filter_by(sku='CS1').first()
        assert p.category_id==cid and p.supplier_id==sid and p.low_stock_threshold==5

def test_csv_formula_injection_escaped(auth_client, app):
    from app import db, Product
    with app.app_context(): db.session.add(Product(sku='=cmd',name='@evil',quantity=1)); db.session.commit()
    r=auth_client.get('/products/export')
    assert b"'=cmd" in r.data and b"'@evil" in r.data

def test_csrf_enforced(app, client):
    from app import db, User
    with app.app_context(): u=User(username='a',email='a@a.com'); u.set_password('password123'); db.session.add(u); db.session.commit()
    app.config['WTF_CSRF_ENABLED']=True
    try:
        assert client.post('/login', data={'username':'a','password':'password123'}).status_code == 400
    finally:
        app.config['WTF_CSRF_ENABLED']=False

# Copyright © 2026 Devin B. Royal. All Rights Reserved.

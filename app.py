from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.secret_key = "mysecret"

# MySQL connection (change username/password/dbname)
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:1234m@localhost/product_db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    price = db.Column(db.Float, nullable=False)
    in_stock = db.Column(db.Boolean, default=True)
    description = db.Column(db.Text)

with app.app_context():
    db.create_all()

@app.route('/')
def index():
    products = Product.query.all()
    return render_template('index.html', products=products)

@app.route('/in-stock')
def in_stock():
    products = Product.query.filter_by(in_stock=True).all()
    return render_template('in_stock.html', products=products)

@app.route('/add', methods=['GET', 'POST'])
def add_product():
    if request.method == 'POST':
        new_product = Product(
            name=request.form['name'],
            price=float(request.form['price']),
            in_stock='in_stock' in request.form,
            description=request.form['description']
        )
        db.session.add(new_product)
        db.session.commit()
        flash("Product added successfully!", "success")
        return redirect(url_for('index'))
    return render_template('add_edit.html', action="Add", product=None)

@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit_product(id):
    product = Product.query.get_or_404(id)
    if request.method == 'POST':
        product.name = request.form['name']
        product.price = float(request.form['price'])
        product.in_stock = 'in_stock' in request.form
        product.description = request.form['description']
        db.session.commit()
        flash("Product updated successfully!", "success")
        return redirect(url_for('index'))
    return render_template('add_edit.html', action="Edit", product=product)

@app.route('/delete/<int:id>')
def delete_product(id):
    product = Product.query.get_or_404(id)
    db.session.delete(product)
    db.session.commit()
    flash("Product deleted successfully!", "danger")
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=False)

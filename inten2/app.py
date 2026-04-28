from flask import Flask, render_template, request, redirect, url_for, flash
from config import Config
from models import db, Product, Sale, Supplier

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)

with app.app_context():
    db.create_all()

@app.route('/')
def login():
    return render_template('login.html')


@app.route('/dashboard')
def dashboard():
    total_products = Product.query.count()
    total_sales = Sale.query.count()
    low_stock = Product.query.filter(Product.quantity < 5).count()
    revenue = db.session.query(db.func.sum(Sale.total_price)).scalar() or 0
    return render_template('dashboard.html',
                           total_products=total_products,
                           total_sales=total_sales,
                           low_stock=low_stock,
                           revenue=revenue)


@app.route('/products')
def products():
    products = Product.query.all()
    return render_template('products.html', products=products)


@app.route('/add-product', methods=['GET', 'POST'])
def add_product():
    if request.method == 'POST':
        product = Product(
            name=request.form['name'],
            category=request.form['category'],
            price=request.form['price'],
            quantity=request.form['quantity'],
            supplier=request.form['supplier']
        )
        db.session.add(product)
        db.session.commit()
        flash('Product added successfully!', 'success')
        return redirect(url_for('products'))
    return render_template('add_product.html')


@app.route('/edit-product/<int:id>', methods=['GET', 'POST'])
def edit_product(id):
    product = Product.query.get_or_404(id)
    if request.method == 'POST':
        product.name = request.form['name']
        product.category = request.form['category']
        product.price = request.form['price']
        product.quantity = request.form['quantity']
        product.supplier = request.form['supplier']
        db.session.commit()
        flash('Product updated successfully!', 'warning')
        return redirect(url_for('products'))
    return render_template('add_product.html', product=product)


@app.route('/delete-product/<int:id>')
def delete_product(id):
    product = Product.query.get_or_404(id)
    db.session.delete(product)
    db.session.commit()
    flash('Product deleted successfully!', 'danger')
    return redirect(url_for('products'))

@app.route('/sales')
def sales():
    sales = Sale.query.all()
    return render_template('sales.html', sales=sales)


@app.route('/add-sale', methods=['GET', 'POST'])
def add_sale():
    products = Product.query.all()

    if request.method == 'POST':
        product = Product.query.get(request.form['product_id'])
        quantity_sold = int(request.form['quantity_sold'])

        if product and product.quantity >= quantity_sold:
            total_price = product.price * quantity_sold

            sale = Sale(
                product_name=product.name,
                quantity_sold=quantity_sold,
                total_price=total_price
            )

            product.quantity -= quantity_sold

            db.session.add(sale)
            db.session.commit()

            flash('Sale recorded successfully!', 'success')
            return redirect(url_for('sales'))
        else:
            flash('Not enough stock available!', 'danger')

    return render_template('add_sale.html', products=products)


@app.route('/delete-sale/<int:id>')
def delete_sale(id):
    sale = Sale.query.get_or_404(id)
    db.session.delete(sale)
    db.session.commit()
    flash('Sale deleted successfully!', 'warning')
    return redirect(url_for('sales'))


@app.route('/suppliers')
def suppliers():
    suppliers = Supplier.query.all()
    return render_template('suppliers.html', suppliers=suppliers)


@app.route('/reports')
def reports():
    products = Product.query.all()
    sales = Sale.query.all()
    return render_template('reports.html', products=products, sales=sales)


if __name__ == '__main__':
    app.run(debug=True)
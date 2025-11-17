from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from app import db
from app.models import Product, Category, Sale, Supplier, Purchase
from datetime import datetime

inventory_bp = Blueprint('inventory', __name__)

@inventory_bp.route('/products')
@login_required
def products():
    products = Product.query.filter_by(is_active=True).all()
    categories = Category.query.all()
    return render_template('products.html', products=products, categories=categories)

@inventory_bp.route('/products/add', methods=['GET', 'POST'])
@login_required
def add_product():
    if not current_user.is_admin():
        flash('Access denied! Admin privileges required.', 'error')
        return redirect(url_for('inventory.products'))
    
    if request.method == 'POST':
        name = request.form.get('name')
        description = request.form.get('description')
        sku = request.form.get('sku')
        category_id = request.form.get('category_id')
        price = float(request.form.get('price'))
        cost_price = float(request.form.get('cost_price', 0))
        quantity = int(request.form.get('quantity', 0))
        min_stock_level = int(request.form.get('min_stock_level', 5))
        location = request.form.get('location')
        
        product = Product(
            name=name,
            description=description,
            sku=sku,
            category_id=category_id,
            price=price,
            cost_price=cost_price,
            quantity=quantity,
            min_stock_level=min_stock_level,
            location=location
        )
        
        db.session.add(product)
        db.session.commit()
        
        flash('Product added successfully!', 'success')
        return redirect(url_for('inventory.products'))
    
    categories = Category.query.all()
    suppliers = Supplier.query.all()
    return render_template('add_product.html', categories=categories, suppliers=suppliers)

@inventory_bp.route('/products/edit/<int:product_id>', methods=['GET', 'POST'])
@login_required
def edit_product(product_id):
    if not current_user.is_admin():
        flash('Access denied! Admin privileges required.', 'error')
        return redirect(url_for('inventory.products'))
    
    product = Product.query.get_or_404(product_id)
    
    if request.method == 'POST':
        product.name = request.form.get('name')
        product.description = request.form.get('description')
        product.sku = request.form.get('sku')
        product.category_id = request.form.get('category_id')
        product.price = float(request.form.get('price'))
        product.cost_price = float(request.form.get('cost_price', 0))
        product.quantity = int(request.form.get('quantity', 0))
        product.min_stock_level = int(request.form.get('min_stock_level', 5))
        product.location = request.form.get('location')
        product.updated_at = datetime.utcnow()
        
        db.session.commit()
        flash('Product updated successfully!', 'success')
        return redirect(url_for('inventory.products'))
    
    categories = Category.query.all()
    suppliers = Supplier.query.all()
    return render_template('edit_product.html', product=product, categories=categories, suppliers=suppliers)

@inventory_bp.route('/products/delete/<int:product_id>')
@login_required
def delete_product(product_id):
    if not current_user.is_admin():
        flash('Access denied! Admin privileges required.', 'error')
        return redirect(url_for('inventory.products'))
    
    product = Product.query.get_or_404(product_id)
    product.is_active = False
    db.session.commit()
    
    flash('Product deleted successfully!', 'success')
    return redirect(url_for('inventory.products'))

@inventory_bp.route('/categories')
@login_required
def categories():
    categories = Category.query.all()
    return render_template('categories.html', categories=categories)

@inventory_bp.route('/categories/add', methods=['POST'])
@login_required
def add_category():
    if not current_user.is_admin():
        return jsonify({'success': False, 'message': 'Access denied'})
    
    name = request.form.get('name')
    description = request.form.get('description')
    
    if Category.query.filter_by(name=name).first():
        return jsonify({'success': False, 'message': 'Category already exists'})
    
    category = Category(name=name, description=description)
    db.session.add(category)
    db.session.commit()
    
    return jsonify({'success': True, 'message': 'Category added successfully'})

@inventory_bp.route('/sales')
@login_required
def sales():
    sales = Sale.query.order_by(Sale.sale_date.desc()).all()
    products = Product.query.filter_by(is_active=True).all()
    return render_template('sales.html', sales=sales, products=products)

@inventory_bp.route('/sales/record', methods=['POST'])
@login_required
def record_sale():
    product_id = request.form.get('product_id')
    quantity = int(request.form.get('quantity'))
    sale_price = float(request.form.get('sale_price'))
    customer_name = request.form.get('customer_name', '')
    payment_method = request.form.get('payment_method', 'cash')
    
    product = Product.query.get_or_404(product_id)
    
    if product.quantity < quantity:
        flash('Insufficient stock!', 'error')
        return redirect(url_for('inventory.sales'))
    
    sale = Sale(
        product_id=product_id,
        quantity=quantity,
        sale_price=sale_price,
        total_amount=quantity * sale_price,
        user_id=current_user.id,
        customer_name=customer_name,
        payment_method=payment_method
    )
    
    product.quantity -= quantity
    product.updated_at = datetime.utcnow()
    
    db.session.add(sale)
    db.session.commit()
    
    flash('Sale recorded successfully!', 'success')
    return redirect(url_for('inventory.sales'))

@inventory_bp.route('/low-stock')
@login_required
def low_stock():
    low_stock_items = Product.query.filter(
        Product.quantity <= Product.min_stock_level,
        Product.is_active == True
    ).all()
    return render_template('low_stock.html', low_stock_items=low_stock_items)
from flask import Blueprint, render_template, jsonify
from flask_login import login_required, current_user
from app.models import Product, Sale, User, Category
from sqlalchemy import func, extract
from datetime import datetime, timedelta

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route('/')
@dashboard_bp.route('/dashboard')
@login_required
def index():
    # Basic statistics
    total_products = Product.query.filter_by(is_active=True).count()
    total_categories = Category.query.count()
    total_users = User.query.count()
    
    # Low stock items
    low_stock_items = Product.query.filter(
        Product.quantity <= Product.min_stock_level,
        Product.is_active == True
    ).count()
    
    # Recent sales (last 30 days)
    thirty_days_ago = datetime.utcnow() - timedelta(days=30)
    recent_sales = Sale.query.filter(Sale.sale_date >= thirty_days_ago).count()
    
    # Total revenue (last 30 days)
    total_revenue = db.session.query(func.sum(Sale.total_amount)).filter(
        Sale.sale_date >= thirty_days_ago
    ).scalar() or 0
    
    if current_user.is_admin():
        return render_template('admin_dashboard.html',
                            total_products=total_products,
                            total_categories=total_categories,
                            total_users=total_users,
                            low_stock_items=low_stock_items,
                            recent_sales=recent_sales,
                            total_revenue=total_revenue)
    else:
        return render_template('dashboard.html',
                            total_products=total_products,
                            total_categories=total_categories,
                            low_stock_items=low_stock_items,
                            recent_sales=recent_sales)

@dashboard_bp.route('/api/sales-data')
@login_required
def sales_data():
    # Get sales data for the last 7 days for charts
    seven_days_ago = datetime.utcnow() - timedelta(days=7)
    
    sales_data = db.session.query(
        func.date(Sale.sale_date).label('date'),
        func.sum(Sale.total_amount).label('total')
    ).filter(
        Sale.sale_date >= seven_days_ago
    ).group_by(
        func.date(Sale.sale_date)
    ).all()
    
    dates = [sale.date.strftime('%Y-%m-%d') for sale in sales_data]
    totals = [float(sale.total) for sale in sales_data]
    
    return jsonify({
        'dates': dates,
        'totals': totals
    })
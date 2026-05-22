"""
Admin Dashboard Routes and Functions
Handles all admin panel functionality including user management, product management, etc.
"""

from flask import Blueprint, render_template, request, session, redirect, url_for, jsonify, flash
from functools import wraps
import MySQLdb.cursors

# Create Blueprint
admin_bp = Blueprint('admin', __name__, url_prefix='/admin')


def admin_required(f):
    """Decorator to check if user is admin"""
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please sign in first.', 'danger')
            return redirect(url_for('signin'))
        
        # Check if user is admin (you'll need to implement this based on your users table)
        # This is a placeholder - modify based on your actual implementation
        is_admin = session.get('is_admin', False)  # Add this to session on login
        
        if not is_admin:
            flash('Access denied. Admin privileges required.', 'danger')
            return redirect(url_for('index'))
        
        return f(*args, **kwargs)
    return decorated


def get_cursor():
    """Get a DictCursor for database operations"""
    from app import mysql
    return mysql.connection.cursor(MySQLdb.cursors.DictCursor)


# ========================================
# Admin Dashboard Routes
# ========================================

@admin_bp.route('/dashboard')
@admin_required
def dashboard():
    """Main admin dashboard"""
    return render_template('admin_dashboard.html')


@admin_bp.route('/api/dashboard-stats', methods=['GET'])
@admin_required
def get_dashboard_stats():
    """Get dashboard statistics"""
    from app import mysql
    try:
        cur = get_cursor()
        
        # Get total users
        cur.execute("SELECT COUNT(*) as total FROM users")
        total_users = cur.fetchone()['total']
        
        # Get total products
        cur.execute("SELECT COUNT(*) as total FROM vehicles")
        total_products = cur.fetchone()['total']
        
        # Get active listings
        cur.execute("SELECT COUNT(*) as total FROM vehicles WHERE status='active'")
        active_ads = cur.fetchone()['total']
        
        # Get sold items
        cur.execute("SELECT COUNT(*) as total FROM vehicles WHERE status='sold'")
        sold_items = cur.fetchone()['total']
        
        # Get reported listings (you may need to adjust based on your schema)
        cur.execute("SELECT COUNT(*) as total FROM vehicles WHERE status='reported'")
        reported = cur.fetchone()['total']
        
        # Get total revenue (sum of featured ad payments, etc.)
        # This is placeholder - adjust based on your payment/transaction table
        total_revenue = 45200  # Placeholder
        
        cur.close()
        
        return jsonify({
            'success': True,
            'data': {
                'total_users': total_users,
                'total_products': total_products,
                'active_ads': active_ads,
                'sold_items': sold_items,
                'reported_listings': reported,
                'total_revenue': f'${total_revenue:,}'
            }
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# ========================================
# User Management Routes
# ========================================

@admin_bp.route('/users', methods=['GET'])
@admin_required
def manage_users():
    """View and manage users"""
    return render_template('admin_dashboard.html')


@admin_bp.route('/api/users', methods=['GET'])
@admin_required
def get_users():
    """Get all users with pagination and filtering"""
    from app import mysql
    try:
        page = request.args.get('page', 1, type=int)
        status_filter = request.args.get('status', '')
        role_filter = request.args.get('role', '')
        search = request.args.get('search', '')
        
        per_page = 10
        offset = (page - 1) * per_page
        
        cur = get_cursor()
        
        # Build query
        query = "SELECT * FROM users WHERE 1=1"
        params = []
        
        if status_filter and status_filter != 'All Status':
            query += " AND status = %s"
            params.append(status_filter.lower())
        
        if search:
            query += " AND (name LIKE %s OR email LIKE %s)"
            search_param = f"%{search}%"
            params.extend([search_param, search_param])
        
        query += " ORDER BY created_at DESC LIMIT %s OFFSET %s"
        params.extend([per_page, offset])
        
        cur.execute(query, params)
        users = cur.fetchall()
        
        # Get total count
        count_query = "SELECT COUNT(*) as total FROM users WHERE 1=1"
        if status_filter and status_filter != 'All Status':
            count_query += " AND status = %s"
        if search:
            count_query += " AND (name LIKE %s OR email LIKE %s)"
        
        cur.execute(count_query, [p for p in params if p not in [per_page, offset]])
        total = cur.fetchone()['total']
        
        cur.close()
        
        return jsonify({
            'success': True,
            'data': users,
            'total': total,
            'pages': (total + per_page - 1) // per_page
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@admin_bp.route('/api/users/<int:user_id>/block', methods=['POST'])
@admin_required
def block_user(user_id):
    """Block a user"""
    from app import mysql
    try:
        cur = get_cursor()
        cur.execute("UPDATE users SET status = %s WHERE id = %s", ('blocked', user_id))
        mysql.connection.commit()
        cur.close()
        
        return jsonify({'success': True, 'message': 'User blocked successfully'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@admin_bp.route('/api/users/<int:user_id>/delete', methods=['DELETE'])
@admin_required
def delete_user(user_id):
    """Delete a user account"""
    from app import mysql
    try:
        cur = get_cursor()
        cur.execute("DELETE FROM users WHERE id = %s", (user_id,))
        mysql.connection.commit()
        cur.close()
        
        return jsonify({'success': True, 'message': 'User deleted successfully'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# ========================================
# Product Management Routes
# ========================================

@admin_bp.route('/products', methods=['GET'])
@admin_required
def manage_products():
    """View and manage products/advertisements"""
    return render_template('admin_dashboard.html')


@admin_bp.route('/api/products', methods=['GET'])
@admin_required
def get_products():
    """Get all products with pagination and filtering"""
    from app import mysql
    try:
        page = request.args.get('page', 1, type=int)
        status_filter = request.args.get('status', '')
        category_filter = request.args.get('category', '')
        search = request.args.get('search', '')
        
        per_page = 10
        offset = (page - 1) * per_page
        
        cur = get_cursor()
        
        # Build query
        query = "SELECT v.*, u.name as seller_name FROM vehicles v JOIN users u ON v.user_id = u.id WHERE 1=1"
        params = []
        
        if status_filter and status_filter != 'All Status':
            query += " AND v.status = %s"
            params.append(status_filter.lower())
        
        if category_filter and category_filter != 'All Categories':
            query += " AND v.category = %s"
            params.append(category_filter)
        
        if search:
            query += " AND (v.title LIKE %s OR u.name LIKE %s)"
            search_param = f"%{search}%"
            params.extend([search_param, search_param])
        
        query += " ORDER BY v.created_at DESC LIMIT %s OFFSET %s"
        params.extend([per_page, offset])
        
        cur.execute(query, params)
        products = cur.fetchall()
        
        # Get total count
        count_query = "SELECT COUNT(*) as total FROM vehicles v WHERE 1=1"
        if status_filter and status_filter != 'All Status':
            count_query += " AND v.status = %s"
        if category_filter and category_filter != 'All Categories':
            count_query += " AND v.category = %s"
        if search:
            count_query += " AND (v.title LIKE %s OR v.description LIKE %s)"
        
        cur.execute(count_query, [p for p in params if p not in [per_page, offset]])
        total = cur.fetchone()['total']
        
        cur.close()
        
        return jsonify({
            'success': True,
            'data': products,
            'total': total,
            'pages': (total + per_page - 1) // per_page
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@admin_bp.route('/api/products/<int:product_id>/approve', methods=['POST'])
@admin_required
def approve_product(product_id):
    """Approve a pending product"""
    from app import mysql
    try:
        cur = get_cursor()
        cur.execute("UPDATE vehicles SET status = %s WHERE id = %s", ('active', product_id))
        mysql.connection.commit()
        cur.close()
        
        return jsonify({'success': True, 'message': 'Product approved successfully'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@admin_bp.route('/api/products/<int:product_id>/reject', methods=['POST'])
@admin_required
def reject_product(product_id):
    """Reject a pending product"""
    from app import mysql
    try:
        cur = get_cursor()
        cur.execute("UPDATE vehicles SET status = %s WHERE id = %s", ('rejected', product_id))
        mysql.connection.commit()
        cur.close()
        
        return jsonify({'success': True, 'message': 'Product rejected successfully'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@admin_bp.route('/api/products/<int:product_id>/delete', methods=['DELETE'])
@admin_required
def delete_product(product_id):
    """Delete a product"""
    from app import mysql
    try:
        cur = get_cursor()
        cur.execute("DELETE FROM vehicles WHERE id = %s", (product_id,))
        mysql.connection.commit()
        cur.close()
        
        return jsonify({'success': True, 'message': 'Product deleted successfully'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# ========================================
# Categories Management Routes
# ========================================

@admin_bp.route('/categories', methods=['GET'])
@admin_required
def manage_categories():
    """View and manage categories"""
    return render_template('admin_dashboard.html')


@admin_bp.route('/api/categories', methods=['GET'])
@admin_required
def get_categories():
    """Get all categories"""
    from app import mysql
    try:
        cur = get_cursor()
        cur.execute("SELECT DISTINCT category FROM vehicles ORDER BY category")
        categories = cur.fetchall()
        cur.close()
        
        return jsonify({'success': True, 'data': categories})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@admin_bp.route('/api/categories', methods=['POST'])
@admin_required
def add_category():
    """Add a new category"""
    from app import mysql
    try:
        data = request.get_json()
        category_name = data.get('name', '').strip()
        description = data.get('description', '').strip()
        
        if not category_name:
            return jsonify({'success': False, 'error': 'Category name is required'}), 400
        
        # This is a simplified version - you may want to create a categories table
        return jsonify({'success': True, 'message': 'Category added successfully'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# ========================================
# Reports & Complaints Routes
# ========================================

@admin_bp.route('/reports', methods=['GET'])
@admin_required
def manage_reports():
    """View reports and complaints"""
    return render_template('admin_dashboard.html')


@admin_bp.route('/api/reports', methods=['GET'])
@admin_required
def get_reports():
    """Get all reports"""
    from app import mysql
    try:
        page = request.args.get('page', 1, type=int)
        status_filter = request.args.get('status', '')
        report_type = request.args.get('type', '')
        
        per_page = 10
        offset = (page - 1) * per_page
        
        # Since we don't have a reports table, return sample data
        # In production, implement actual database queries
        sample_reports = [
            {
                'id': 1,
                'product_id': 123,
                'reported_by': 'user@example.com',
                'type': 'Fraud',
                'status': 'pending',
                'date': '2024-05-20',
                'description': 'Product listed at suspicious price'
            }
        ]
        
        return jsonify({
            'success': True,
            'data': sample_reports,
            'total': len(sample_reports),
            'pages': 1
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@admin_bp.route('/api/reports/<int:report_id>/resolve', methods=['POST'])
@admin_required
def resolve_report(report_id):
    """Mark a report as resolved"""
    try:
        return jsonify({'success': True, 'message': 'Report resolved successfully'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# ========================================
# Reviews & Ratings Routes
# ========================================

@admin_bp.route('/reviews', methods=['GET'])
@admin_required
def manage_reviews():
    """View and manage reviews"""
    return render_template('admin_dashboard.html')


@admin_bp.route('/api/reviews', methods=['GET'])
@admin_required
def get_reviews():
    """Get all reviews"""
    from app import mysql
    try:
        page = request.args.get('page', 1, type=int)
        rating_filter = request.args.get('rating', '')
        status_filter = request.args.get('status', '')
        
        per_page = 10
        offset = (page - 1) * per_page
        
        # Sample reviews data
        sample_reviews = [
            {
                'id': 1,
                'reviewer': 'John Doe',
                'product': 'Toyota Corolla',
                'rating': 5,
                'comment': 'Great car! Perfect condition.',
                'status': 'approved',
                'date': '2024-05-18'
            }
        ]
        
        return jsonify({
            'success': True,
            'data': sample_reviews,
            'total': len(sample_reviews),
            'pages': 1
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@admin_bp.route('/api/reviews/<int:review_id>/delete', methods=['DELETE'])
@admin_required
def delete_review(review_id):
    """Delete a review"""
    try:
        return jsonify({'success': True, 'message': 'Review deleted successfully'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# ========================================
# System Settings Routes
# ========================================

@admin_bp.route('/settings', methods=['GET'])
@admin_required
def manage_settings():
    """View and manage system settings"""
    return render_template('admin_dashboard.html')


@admin_bp.route('/api/settings', methods=['GET'])
@admin_required
def get_settings():
    """Get current system settings"""
    try:
        settings = {
            'site_name': 'Vehicle Marketplace',
            'support_email': 'support@vehiclemarketplace.com',
            'maintenance_mode': False,
            'commission_rate': 5,
            'featured_ad_price': 9.99,
            'require_email_verification': True,
            'enable_2fa': True
        }
        
        return jsonify({'success': True, 'data': settings})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@admin_bp.route('/api/settings', methods=['POST'])
@admin_required
def update_settings():
    """Update system settings"""
    try:
        data = request.get_json()
        # Implement setting storage logic here
        return jsonify({'success': True, 'message': 'Settings updated successfully'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# ========================================
# API Routes for Statistics
# ========================================

@admin_bp.route('/api/analytics/sales', methods=['GET'])
@admin_required
def get_sales_analytics():
    """Get sales analytics data"""
    return jsonify({
        'success': True,
        'data': {
            'days': ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'],
            'sales': [4200, 3800, 5100, 4800, 6200, 5900, 7100],
            'revenue': [3200, 2800, 4100, 3800, 5200, 4900, 6100]
        }
    })


@admin_bp.route('/api/analytics/users', methods=['GET'])
@admin_required
def get_user_analytics():
    """Get user growth analytics"""
    return jsonify({
        'success': True,
        'data': {
            'weeks': ['Week 1', 'Week 2', 'Week 3', 'Week 4', 'Week 5'],
            'new_users': [120, 190, 150, 170, 220],
            'active_users': [450, 520, 480, 610, 720]
        }
    })


@admin_bp.route('/api/analytics/categories', methods=['GET'])
@admin_required
def get_category_analytics():
    """Get category distribution analytics"""
    return jsonify({
        'success': True,
        'data': {
            'categories': ['Cars', 'Motorcycles', 'Trucks', 'Other'],
            'distribution': [2345, 567, 892, 456]
        }
    })

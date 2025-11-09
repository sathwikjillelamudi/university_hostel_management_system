from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from werkzeug.security import check_password_hash
from backend.database.db import execute_query
from backend.utils.helpers import validate_email
from backend.utils.decorators import login_required

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """Handle user login"""
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()

        # Validation
        if not username or not password:
            flash('Please enter both username and password.', 'danger')
            return render_template('login.html')

        # Check user credentials - allow login with email or mobile number
        query = """
        SELECT u.user_id, u.username, u.password_hash, u.user_type, u.reference_id,
               CASE
                   WHEN u.user_type = 'Student' THEN s.name
                   WHEN u.user_type = 'Admin' THEN 'Administrator'
                   ELSE 'Unknown'
               END as name
        FROM USER u
        LEFT JOIN STUDENT s ON u.reference_id = s.student_id
        WHERE u.username = %s OR s.email = %s OR s.contact_no = %s
        """
        result = execute_query(query, (username, username, username), fetch=True)

        if not result['success']:
            flash('Database error. Please try again.', 'danger')
            return render_template('login.html')

        user = result['data']
        if not user:
            flash('Invalid username or password.', 'danger')
            return render_template('login.html')

        # Verify password
        stored_hash = user.get('password_hash')
        if not stored_hash or not check_password_hash(stored_hash, password):
            flash('Invalid username or password.', 'danger')
            return render_template('login.html')

        # Set session
        session['user_id'] = user['user_id']
        session['username'] = user['username']
        session['user_type'] = user['user_type']
        session['reference_id'] = user['reference_id']
        session['name'] = user['name']

        # Update last login
        update_query = "UPDATE USER SET last_login = NOW() WHERE user_id = %s"
        execute_query(update_query, (user['user_id'],))

        flash(f'Welcome back, {user["name"]}!', 'success')

        # Redirect based on user type
        next_url = request.args.get('next')
        if next_url:
            return redirect(next_url)

        if user['user_type'] == 'Admin':
            return redirect(url_for('admin.dashboard'))
        else:
            return redirect(url_for('student.dashboard'))

    return render_template('login.html')

@auth_bp.route('/logout')
def logout():
    """Handle user logout"""
    session.clear()
    flash('You have been logged out successfully.', 'info')
    return redirect(url_for('auth.login'))

@auth_bp.route('/profile')
@login_required
def profile():
    """View user profile"""
    user_id = session.get('user_id')
    user_type = session.get('user_type')

    if user_type == 'Student':
        # Get student details
        query = """
        SELECT s.*, u.username, u.created_at as user_created_at
        FROM STUDENT s
        JOIN USER u ON s.student_id = u.reference_id
        WHERE u.user_id = %s
        """
        result = execute_query(query, (user_id,), fetch=True)
        if result['success'] and result['data']:
            user_data = result['data']
            return render_template('profile.html', user=user_data, user_type='Student')
    else:
        # Admin profile
        query = "SELECT * FROM USER WHERE user_id = %s"
        result = execute_query(query, (user_id,), fetch=True)
        if result['success'] and result['data']:
            user_data = result['data']
            return render_template('profile.html', user=user_data, user_type='Admin')

    flash('Profile not found.', 'danger')
    return redirect(url_for('auth.login'))

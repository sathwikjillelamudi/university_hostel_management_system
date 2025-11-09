from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from backend.database.db import execute_query
from backend.utils.decorators import login_required

student_bp = Blueprint('student', __name__, url_prefix='/student')

@student_bp.route('/dashboard')
@login_required
def dashboard():
    """Student dashboard"""
    user_id = session.get('user_id')
    student_id = session.get('reference_id')

    if not student_id:
        flash('Student profile not found.', 'danger')
        return redirect(url_for('auth.logout'))

    # Get student info
    student_query = "SELECT * FROM STUDENT WHERE student_id = %s"
    student_result = execute_query(student_query, (student_id,), fetch=True)

    if not student_result['success'] or not student_result['data']:
        flash('Student profile not found.', 'danger')
        return redirect(url_for('auth.logout'))

    student = student_result['data']

    # Get current allocation
    allocation_query = """
    SELECT a.*, r.room_no, r.floor, b.block_name, b.block_type
    FROM ALLOCATION a
    JOIN ROOM r ON a.room_id = r.room_id
    JOIN BLOCK b ON r.block_id = b.block_id
    WHERE a.student_id = %s AND a.status = 'Active'
    """
    allocation_result = execute_query(allocation_query, (student_id,), fetch=True)
    allocation = allocation_result['data'] if allocation_result['success'] else None

    # Get payment history
    payment_query = """
    SELECT * FROM PAYMENT
    WHERE student_id = %s
    ORDER BY payment_date DESC
    LIMIT 5
    """
    payment_result = execute_query(payment_query, (student_id,), fetch=True, many=True)
    payments = payment_result['data'] if payment_result['success'] else []

    # Calculate total paid this month
    current_month = "MONTH(CURDATE())"
    current_year = "YEAR(CURDATE())"
    total_paid_query = f"""
    SELECT COALESCE(SUM(amount), 0) as total_paid
    FROM PAYMENT
    WHERE student_id = %s AND payment_month = {current_month} AND payment_year = {current_year} AND status = 'Paid'
    """
    total_result = execute_query(total_paid_query, (student_id,), fetch=True)
    total_paid = total_result['data']['total_paid'] if total_result['success'] and total_result['data'] else 0

    return render_template('student/dashboard.html',
                         student=student,
                         allocation=allocation,
                         payments=payments,
                         total_paid=total_paid)

@student_bp.route('/payments')
@login_required
def payments():
    """Student payment history"""
    student_id = session.get('reference_id')

    if not student_id:
        flash('Student profile not found.', 'danger')
        return redirect(url_for('auth.logout'))

    # Get all payments
    query = """
    SELECT * FROM PAYMENT
    WHERE student_id = %s
    ORDER BY payment_date DESC
    """
    result = execute_query(query, (student_id,), fetch=True)

    if not result['success']:
        flash('Error loading payment history.', 'danger')
        return redirect(url_for('student.dashboard'))

    payments = result['data']

    # Calculate totals
    payments = payments or []
    total_paid = sum(p['amount'] for p in payments if p['status'] == 'Paid')
    total_pending = sum(p['amount'] for p in payments if p['status'] == 'Pending')
    total_late = sum(p['late_fee'] for p in payments if p['late_fee'])

    return render_template('student/payments.html',
                         payments=payments,
                         total_paid=total_paid,
                         total_pending=total_pending,
                         total_late=total_late)

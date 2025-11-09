from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from backend.database.db import execute_query
from backend.utils.decorators import admin_required
from backend.utils.helpers import (
    generate_student_id, validate_email, validate_phone, format_date,
    get_room_status_color, get_payment_status_color, get_allocation_status_color,
    format_currency, flash_errors
)
import logging

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

# Set up logger
logger = logging.getLogger(__name__)

@admin_bp.route('/welcome', methods=['GET'])
@admin_required
def welcome():
    """Welcome endpoint that logs requests and returns a JSON response"""
    logger.info(f"Request received: {request.method} {request.path}")
    return jsonify({'message': 'Welcome to the Flask API Service!'})

# Dashboard
@admin_bp.route('/dashboard')
@admin_required
def dashboard():
    """Admin dashboard with statistics"""
    # Get statistics
    stats_queries = {
        'total_students': "SELECT COUNT(*) as count FROM STUDENT WHERE status = 'Active'",
        'total_rooms': "SELECT COUNT(*) as count FROM ROOM",
        'occupied_rooms': "SELECT COUNT(*) as count FROM ROOM WHERE status = 'Occupied'",
        'vacant_rooms': "SELECT COUNT(*) as count FROM ROOM WHERE status = 'Available'",
        'total_allocations': "SELECT COUNT(*) as count FROM ALLOCATION WHERE status = 'Active'",
        'payment_defaulters': """
        SELECT COUNT(DISTINCT student_id) as count FROM PAYMENT
        WHERE status IN ('Pending', 'Late')
        """,
        'current_month_collection': """
        SELECT COALESCE(SUM(amount), 0) as total FROM PAYMENT
        WHERE payment_month = MONTH(CURRENT_DATE())
        AND payment_year = YEAR(CURRENT_DATE())
        AND status = 'Paid'
        """
    }

    stats = {}
    for key, query in stats_queries.items():
        result = execute_query(query, fetch=True)
        if result['success'] and result['data']:
            # Handle different column names returned by queries
            if key == 'current_month_collection':
                stats[key] = result['data'].get('total', 0)
            else:
                stats[key] = result['data'].get('count', 0)
        else:
            stats[key] = 0

    # Recent allocations
    recent_allocations_query = """
    SELECT a.allocation_id, s.name as student_name, r.room_no, b.block_name,
           a.allocation_date, a.status
    FROM ALLOCATION a
    JOIN STUDENT s ON a.student_id = s.student_id
    JOIN ROOM r ON a.room_id = r.room_id
    JOIN BLOCK b ON r.block_id = b.block_id
    ORDER BY a.created_at DESC LIMIT 10
    """
    recent_allocations = execute_query(recent_allocations_query, fetch=True, many=True)
    recent_allocations = recent_allocations['data'] if recent_allocations['success'] else []

    # Get defaulters for payment defaulters section
    defaulters_query = """
    SELECT DISTINCT s.student_id, s.name,
           COALESCE(SUM(CASE WHEN p.status IN ('Pending', 'Late') THEN p.amount ELSE 0 END), 0) as pending_amount
    FROM STUDENT s
    LEFT JOIN PAYMENT p ON s.student_id = p.student_id
    WHERE s.status = 'Active'
    GROUP BY s.student_id, s.name
    HAVING pending_amount > 0
    ORDER BY pending_amount DESC LIMIT 10
    """
    defaulters = execute_query(defaulters_query, fetch=True, many=True)
    defaulters = defaulters['data'] if defaulters['success'] else []

    return render_template('admin/dashboard.html', stats=stats, recent_allocations=recent_allocations, defaulters=defaulters)

# Student Management
@admin_bp.route('/students')
@admin_required
def students():
    """List all students"""
    page = int(request.args.get('page', 1))
    per_page = 10
    offset = (page - 1) * per_page

    search = request.args.get('search', '')
    department_filter = request.args.get('department', '')
    status_filter = request.args.get('status', '')
    allocation_filter = request.args.get('allocation', '')

    # Build query
    query = """
    SELECT s.*, b.block_name, r.room_no,
           CASE WHEN a.status = 'Active' THEN 'Allocated' ELSE 'Not Allocated' END as allocation_status
    FROM STUDENT s
    LEFT JOIN ALLOCATION a ON s.student_id = a.student_id AND a.status = 'Active'
    LEFT JOIN ROOM r ON a.room_id = r.room_id
    LEFT JOIN BLOCK b ON r.block_id = b.block_id
    WHERE 1=1
    """
    params = []

    if search:
        query += " AND (s.name LIKE %s OR s.student_id LIKE %s OR s.email LIKE %s)"
        params.extend([f'%{search}%', f'%{search}%', f'%{search}%'])

    if department_filter:
        query += " AND s.department = %s"
        params.append(department_filter)

    if status_filter:
        query += " AND s.status = %s"
        params.append(status_filter)

    if allocation_filter == 'allocated':
        query += " AND a.status = 'Active'"
    elif allocation_filter == 'unallocated':
        query += " AND (a.status IS NULL OR a.status != 'Active')"

    query += " ORDER BY s.created_at DESC LIMIT %s OFFSET %s"
    params.extend([per_page, offset])

    students_result = execute_query(query, tuple(params), fetch=True, many=True)

    # Get total count for pagination
    count_query = """
    SELECT COUNT(*) as total FROM STUDENT s WHERE 1=1
    """
    count_params = []
    if search:
        count_query += " AND (s.name LIKE %s OR s.student_id LIKE %s OR s.email LIKE %s)"
        count_params.extend([f'%{search}%', f'%{search}%', f'%{search}%'])
    if department_filter:
        count_query += " AND s.department = %s"
        count_params.append(department_filter)
    if status_filter:
        count_query += " AND s.status = %s"
        count_params.append(status_filter)

    count_result = execute_query(count_query, tuple(count_params), fetch=True)
    total_students = count_result['data']['total'] if count_result['success'] else 0

    # Get departments for filter
    dept_query = "SELECT DISTINCT department FROM STUDENT ORDER BY department"
    dept_result = execute_query(dept_query, fetch=True, many=True)
    departments = [row['department'] for row in dept_result['data']] if dept_result['success'] else []

    students_data = students_result['data'] if students_result['success'] else []
    total_pages = (total_students + per_page - 1) // per_page

    # Create pagination object
    class Pagination:
        def __init__(self, page, per_page, total, items):
            self.page = page
            self.per_page = per_page
            self.total = total
            self.items = items

        @property
        def pages(self):
            return (self.total + self.per_page - 1) // self.per_page

        @property
        def has_prev(self):
            return self.page > 1

        @property
        def has_next(self):
            return self.page < self.pages

        @property
        def prev_num(self):
            return self.page - 1

        @property
        def next_num(self):
            return self.page + 1

        def iter_pages(self, left_edge=2, left_current=2, right_current=5, right_edge=2):
            last = 0
            for num in range(1, self.pages + 1):
                if num <= left_edge or \
                   (num > self.page - left_current - 1 and num < self.page + right_current) or \
                   num > self.pages - right_edge:
                    if last + 1 != num:
                        yield None
                    yield num
                    last = num

    pagination = Pagination(page, per_page, total_students, students_data)

    return render_template('admin/students/list.html',
                         students=students_data,
                         pagination=pagination,
                         search=search,
                         department_filter=department_filter,
                         status_filter=status_filter,
                         allocation_filter=allocation_filter,
                         departments=departments)

@admin_bp.route('/students/add', methods=['GET', 'POST'])
@admin_required
def add_student():
    """Add new student"""
    if request.method == 'POST':
        # Get form data
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        contact_no = request.form.get('contact_no', '').strip()
        date_of_birth = request.form.get('date_of_birth')
        gender = request.form.get('gender')
        department = request.form.get('department', '').strip()
        course = request.form.get('course', '').strip()
        enrollment_date = request.form.get('enrollment_date')
        address = request.form.get('address', '').strip()
        emergency_contact = request.form.get('emergency_contact', '').strip()

        # Validation
        errors = []
        if not name:
            errors.append('Name is required')
        if not validate_email(email):
            errors.append('Valid email is required')
        if not validate_phone(contact_no):
            errors.append('Valid contact number is required')
        if not date_of_birth:
            errors.append('Date of birth is required')
        if not gender:
            errors.append('Gender is required')
        if not department:
            errors.append('Department is required')
        if not course:
            errors.append('Course is required')
        if not enrollment_date:
            errors.append('Enrollment date is required')

        if errors:
            for error in errors:
                flash(error, 'danger')
            return render_template('admin/students/add.html')

        # Check if email already exists
        email_check = execute_query("SELECT student_id FROM STUDENT WHERE email = %s", (email,), fetch=True)
        if email_check['success'] and email_check['data']:
            flash('Email already exists', 'danger')
            return render_template('admin/students/add.html')

        # Generate student ID
        student_id = generate_student_id()

        # Insert student
        insert_query = """
        INSERT INTO STUDENT (student_id, name, email, contact_no, date_of_birth, gender,
                           department, course, enrollment_date, address, emergency_contact)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        params = (student_id, name, email, contact_no, date_of_birth, gender,
                 department, course, enrollment_date, address, emergency_contact)

        result = execute_query(insert_query, params)

        if result['success']:
            # Create user account
            from werkzeug.security import generate_password_hash
            default_password = 'student123'  # In production, send email for password setup
            password_hash = generate_password_hash(default_password)

            user_query = """
            INSERT INTO USER (username, password_hash, user_type, reference_id)
            VALUES (%s, %s, 'Student', %s)
            """
            execute_query(user_query, (student_id, password_hash, student_id))

            flash(f'Student added successfully. Student ID: {student_id}', 'success')
            return redirect(url_for('admin.students'))
        else:
            flash('Error adding student. Please try again.', 'danger')

    return render_template('admin/students/add.html')

@admin_bp.route('/students/<student_id>/edit', methods=['GET', 'POST'])
@admin_required
def edit_student(student_id):
    """Edit student details"""
    if request.method == 'POST':
        # Similar to add_student but with UPDATE query
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        contact_no = request.form.get('contact_no', '').strip()
        date_of_birth = request.form.get('date_of_birth')
        gender = request.form.get('gender')
        department = request.form.get('department', '').strip()
        course = request.form.get('course', '').strip()
        enrollment_date = request.form.get('enrollment_date')
        address = request.form.get('address', '').strip()
        emergency_contact = request.form.get('emergency_contact', '').strip()
        status = request.form.get('status')

        # Validation
        errors = []
        if not name:
            errors.append('Name is required')
        if not validate_email(email):
            errors.append('Valid email is required')
        if not validate_phone(contact_no):
            errors.append('Valid contact number is required')

        if errors:
            for error in errors:
                flash(error, 'danger')
            # Get student data for form
            student_query = "SELECT * FROM STUDENT WHERE student_id = %s"
            student_result = execute_query(student_query, (student_id,), fetch=True)
            student = student_result['data'] if student_result['success'] else {}
            return render_template('admin/students/edit.html', student=student)

        # Update student
        update_query = """
        UPDATE STUDENT SET name=%s, email=%s, contact_no=%s, date_of_birth=%s, gender=%s,
                          department=%s, course=%s, enrollment_date=%s, address=%s,
                          emergency_contact=%s, status=%s
        WHERE student_id=%s
        """
        params = (name, email, contact_no, date_of_birth, gender, department, course,
                 enrollment_date, address, emergency_contact, status, student_id)

        result = execute_query(update_query, params)

        if result['success']:
            flash('Student updated successfully', 'success')
            return redirect(url_for('admin.students'))
        else:
            flash('Error updating student', 'danger')

    # GET request - show form
    student_query = "SELECT * FROM STUDENT WHERE student_id = %s"
    student_result = execute_query(student_query, (student_id,), fetch=True)
    if not student_result['success'] or not student_result['data']:
        flash('Student not found', 'danger')
        return redirect(url_for('admin.students'))

    student = student_result['data']
    return render_template('admin/students/edit.html', student=student)

@admin_bp.route('/students/<student_id>/delete', methods=['POST'])
@admin_required
def delete_student(student_id):
    """Delete student"""
    # Check if student has active allocations
    allocation_check = execute_query(
        "SELECT COUNT(*) as count FROM ALLOCATION WHERE student_id = %s AND status = 'Active'",
        (student_id,), fetch=True
    )

    if allocation_check['success'] and allocation_check['data']['count'] > 0:
        flash('Cannot delete student with active room allocation', 'danger')
        return redirect(url_for('admin.students'))

    # Delete user account first
    execute_query("DELETE FROM USER WHERE reference_id = %s AND user_type = 'Student'", (student_id,))

    # Delete student
    result = execute_query("DELETE FROM STUDENT WHERE student_id = %s", (student_id,))

    if result['success']:
        flash('Student deleted successfully', 'success')
    else:
        flash('Error deleting student', 'danger')

    return redirect(url_for('admin.students'))

@admin_bp.route('/students/<student_id>')
@admin_required
def student_details(student_id):
    """View student details"""
    # Get student info
    student_query = "SELECT * FROM STUDENT WHERE student_id = %s"
    student_result = execute_query(student_query, (student_id,), fetch=True)

    if not student_result['success'] or not student_result['data']:
        flash('Student not found', 'danger')
        return redirect(url_for('admin.students'))

    student = student_result['data']

    # Get allocation history
    allocation_query = """
    SELECT a.*, r.room_no, b.block_name, b.block_type
    FROM ALLOCATION a
    JOIN ROOM r ON a.room_id = r.room_id
    JOIN BLOCK b ON r.block_id = b.block_id
    WHERE a.student_id = %s
    ORDER BY a.created_at DESC
    """
    allocation_result = execute_query(allocation_query, (student_id,), fetch=True, many=True)
    allocations = allocation_result['data'] if allocation_result['success'] else []

    # Get payment history
    payment_query = """
    SELECT * FROM PAYMENT WHERE student_id = %s
    ORDER BY payment_date DESC, created_at DESC
    """
    payment_result = execute_query(payment_query, (student_id,), fetch=True, many=True)
    payments = payment_result['data'] if payment_result['success'] else []

    return render_template('admin/students/details.html',
                         student=student,
                         allocations=allocations,
                         payments=payments)

# Room Management
@admin_bp.route('/rooms')
@admin_required
def rooms():
    """List all rooms"""
    page = int(request.args.get('page', 1))
    per_page = 12
    offset = (page - 1) * per_page

    block_filter = request.args.get('block', '')
    status_filter = request.args.get('status', '')
    type_filter = request.args.get('type', '')

    # Build query
    query = """
    SELECT r.*, b.block_name, b.block_type,
           CASE
               WHEN r.status = 'Occupied' THEN s.name
               ELSE NULL
           END as occupant_name,
           CASE
               WHEN r.status = 'Occupied' THEN s.student_id
               ELSE NULL
           END as occupant_id
    FROM ROOM r
    JOIN BLOCK b ON r.block_id = b.block_id
    LEFT JOIN ALLOCATION a ON r.room_id = a.room_id AND a.status = 'Active'
    LEFT JOIN STUDENT s ON a.student_id = s.student_id
    WHERE 1=1
    """
    params = []

    if block_filter:
        query += " AND b.block_id = %s"
        params.append(block_filter)

    if status_filter:
        query += " AND r.status = %s"
        params.append(status_filter)

    if type_filter:
        query += " AND r.room_type = %s"
        params.append(type_filter)

    query += " ORDER BY b.block_name, r.room_no LIMIT %s OFFSET %s"
    params.extend([per_page, offset])

    rooms_result = execute_query(query, tuple(params), fetch=True, many=True)

    # Get total count
    count_query = """
    SELECT COUNT(*) as total FROM ROOM r
    JOIN BLOCK b ON r.block_id = b.block_id
    WHERE 1=1
    """
    count_params = []
    if block_filter:
        count_query += " AND b.block_id = %s"
        count_params.append(block_filter)
    if status_filter:
        count_query += " AND r.status = %s"
        count_params.append(status_filter)
    if type_filter:
        count_query += " AND r.room_type = %s"
        count_params.append(type_filter)

    count_result = execute_query(count_query, tuple(count_params), fetch=True)
    total_rooms = count_result['data']['total'] if count_result['success'] else 0

    # Get blocks for filter
    block_query = "SELECT block_id, block_name FROM BLOCK ORDER BY block_name"
    block_result = execute_query(block_query, fetch=True, many=True)
    blocks = block_result['data'] if block_result['success'] else []

    rooms_data = rooms_result['data'] if rooms_result['success'] else []
    total_pages = (total_rooms + per_page - 1) // per_page

    return render_template('admin/rooms/list.html',
                         rooms=rooms_data,
                         page=page,
                         total_pages=total_pages,
                         block_filter=block_filter,
                         status_filter=status_filter,
                         type_filter=type_filter,
                         blocks=blocks)

@admin_bp.route('/rooms/add', methods=['GET', 'POST'])
@admin_required
def add_room():
    """Add new room"""
    if request.method == 'POST':
        block_id = request.form.get('block_id')
        room_no = request.form.get('room_no', '').strip()
        floor = request.form.get('floor')
        capacity = request.form.get('capacity')
        room_type = request.form.get('room_type')

        # Validation
        errors = []
        if not block_id:
            errors.append('Block is required')
        if not room_no:
            errors.append('Room number is required')
        if not floor or int(floor) < 1:
            errors.append('Valid floor number is required')
        if not capacity or int(capacity) < 1:
            errors.append('Valid capacity is required')
        if not room_type:
            errors.append('Room type is required')

        if errors:
            for error in errors:
                flash(error, 'danger')
            # Get blocks for form
            block_query = "SELECT block_id, block_name FROM BLOCK ORDER BY block_name"
            block_result = execute_query(block_query, fetch=True, many=True)
            blocks = block_result['data'] if block_result['success'] else []
            return render_template('admin/rooms/add.html', blocks=blocks)

        # Check if room number already exists in block
        room_check = execute_query(
            "SELECT room_id FROM ROOM WHERE block_id = %s AND room_no = %s",
            (block_id, room_no), fetch=True
        )
        if room_check['success'] and room_check['data']:
            flash('Room number already exists in this block', 'danger')
            block_query = "SELECT block_id, block_name FROM BLOCK ORDER BY block_name"
            block_result = execute_query(block_query, fetch=True, many=True)
            blocks = block_result['data'] if block_result['success'] else []
            return render_template('admin/rooms/add.html', blocks=blocks)

        # Insert room
        insert_query = """
        INSERT INTO ROOM (room_no, block_id, floor, capacity, room_type)
        VALUES (%s, %s, %s, %s, %s)
        """
        params = (room_no, block_id, floor, capacity, room_type)

        result = execute_query(insert_query, params)

        if result['success']:
            flash('Room added successfully', 'success')
            return redirect(url_for('admin.rooms'))
        else:
            flash('Error adding room', 'danger')

    # GET request
    block_query = "SELECT block_id, block_name FROM BLOCK ORDER BY block_name"
    block_result = execute_query(block_query, fetch=True, many=True)
    blocks = block_result['data'] if block_result['success'] else []

    return render_template('admin/rooms/add.html', blocks=blocks)

@admin_bp.route('/rooms/<int:room_id>/edit', methods=['GET', 'POST'])
@admin_required
def edit_room(room_id):
    """Edit room details"""
    if request.method == 'POST':
        room_no = request.form.get('room_no', '').strip()
        floor = request.form.get('floor')
        capacity = request.form.get('capacity')
        room_type = request.form.get('room_type')
        status = request.form.get('status')

        # Validation
        errors = []
        if not room_no:
            errors.append('Room number is required')
        if not floor or int(floor) < 1:
            errors.append('Valid floor number is required')
        if not capacity or int(capacity) < 1:
            errors.append('Valid capacity is required')
        if not room_type:
            errors.append('Room type is required')

        if errors:
            for error in errors:
                flash(error, 'danger')
            # Get room data
            room_query = "SELECT * FROM ROOM WHERE room_id = %s"
            room_result = execute_query(room_query, (room_id,), fetch=True)
            room = room_result['data'] if room_result['success'] else {}
            return render_template('admin/rooms/edit.html', room=room)

        # Update room
        update_query = """
        UPDATE ROOM SET room_no=%s, floor=%s, capacity=%s, room_type=%s, status=%s
        WHERE room_id=%s
        """
        params = (room_no, floor, capacity, room_type, status, room_id)

        result = execute_query(update_query, params)

        if result['success']:
            flash('Room updated successfully', 'success')
            return redirect(url_for('admin.rooms'))
        else:
            flash('Error updating room', 'danger')

    # GET request
    room_query = "SELECT * FROM ROOM WHERE room_id = %s"
    room_result = execute_query(room_query, (room_id,), fetch=True)
    if not room_result['success'] or not room_result['data']:
        flash('Room not found', 'danger')
        return redirect(url_for('admin.rooms'))

    room = room_result['data']
    return render_template('admin/rooms/edit.html', room=room)

# Allocation Management
@admin_bp.route('/allocations')
@admin_required
def allocations():
    """List all allocations"""
    page = int(request.args.get('page', 1))
    per_page = 10
    offset = (page - 1) * per_page

    status_filter = request.args.get('status', '')

    query = """
    SELECT a.*, s.name as student_name, s.student_id, r.room_no, b.block_name,
           b.block_type, DATEDIFF(COALESCE(a.vacate_date, CURDATE()), a.allocation_date) as days_allocated
    FROM ALLOCATION a
    JOIN STUDENT s ON a.student_id = s.student_id
    JOIN ROOM r ON a.room_id = r.room_id
    JOIN BLOCK b ON r.block_id = b.block_id
    WHERE 1=1
    """
    params = []

    if status_filter:
        query += " AND a.status = %s"
        params.append(status_filter)

    query += " ORDER BY a.created_at DESC LIMIT %s OFFSET %s"
    params.extend([per_page, offset])

    allocations_result = execute_query(query, tuple(params), fetch=True, many=True)

    # Get total count
    count_query = "SELECT COUNT(*) as total FROM ALLOCATION WHERE 1=1"
    count_params = []
    if status_filter:
        count_query += " AND status = %s"
        count_params.append(status_filter)

    count_result = execute_query(count_query, tuple(count_params), fetch=True)
    total_allocations = count_result['data']['total'] if count_result['success'] else 0

    allocations_data = allocations_result['data'] if allocations_result['success'] else []
    total_pages = (total_allocations + per_page - 1) // per_page

    return render_template('admin/allocations/list.html',
                         allocations=allocations_data,
                         page=page,
                         total_pages=total_pages,
                         status_filter=status_filter)

@admin_bp.route('/allocations/add', methods=['GET', 'POST'])
@admin_required
def add_allocation():
    """Add new allocation"""
    if request.method == 'POST':
        student_id = request.form.get('student_id', '').strip()
        room_id = request.form.get('room_id')
        allocation_date = request.form.get('allocation_date')

        # Validation
        errors = []
        if not student_id:
            errors.append('Student ID is required')
        if not room_id:
            errors.append('Room is required')
        if not allocation_date:
            errors.append('Allocation date is required')

        if errors:
            for error in errors:
                flash(error, 'danger')
            return render_template('admin/allocations/add.html')

        # Check if student exists and is active
        student_check = execute_query(
            "SELECT student_id, name FROM STUDENT WHERE student_id = %s AND status = 'Active'",
            (student_id,), fetch=True
        )
        if not student_check['success'] or not student_check['data']:
            flash('Student not found or inactive', 'danger')
            return render_template('admin/allocations/add.html')

        # Check if student already has active allocation
        active_allocation_check = execute_query(
            "SELECT allocation_id FROM ALLOCATION WHERE student_id = %s AND status = 'Active'",
            (student_id,), fetch=True
        )
        if active_allocation_check['success'] and active_allocation_check['data']:
            flash('Student already has an active room allocation', 'danger')
            return render_template('admin/allocations/add.html')

        # Check room availability
        room_check = execute_query(
            """
            SELECT r.room_id, r.capacity, r.current_occupancy, r.status
            FROM ROOM r
            WHERE r.room_id = %s AND r.status = 'Available'
            """,
            (room_id,), fetch=True
        )
        if not room_check['success'] or not room_check['data']:
            flash('Room not found or not available', 'danger')
            return render_template('admin/allocations/add.html')

        room = room_check['data']
        if room['current_occupancy'] >= room['capacity']:
            flash('Room is at full capacity', 'danger')
            return render_template('admin/allocations/add.html')

        # Create allocation
        insert_query = """
        INSERT INTO ALLOCATION (student_id, room_id, allocation_date)
        VALUES (%s, %s, %s)
        """
        result = execute_query(insert_query, (student_id, room_id, allocation_date))

        if result['success']:
            # Update room occupancy (trigger should handle this, but manual update for safety)
            execute_query(
                "UPDATE ROOM SET current_occupancy = current_occupancy + 1, status = 'Occupied' WHERE room_id = %s",
                (room_id,)
            )

            flash('Room allocated successfully', 'success')
            return redirect(url_for('admin.allocations'))
        else:
            flash('Error creating allocation', 'danger')

    # GET request - get available rooms and students without allocation
    available_rooms_query = """
    SELECT r.room_id, r.room_no, b.block_name, r.capacity, r.current_occupancy
    FROM ROOM r
    JOIN BLOCK b ON r.block_id = b.block_id
    WHERE r.status = 'Available' OR (r.status = 'Occupied' AND r.current_occupancy < r.capacity)
    ORDER BY b.block_name, r.room_no
    """
    rooms_result = execute_query(available_rooms_query, fetch=True, many=True)
    available_rooms = rooms_result['data'] if rooms_result['success'] else []

    unallocated_students_query = """
    SELECT s.student_id, s.name, s.department, s.course
    FROM STUDENT s
    WHERE s.status = 'Active'
    AND s.student_id NOT IN (
        SELECT student_id FROM ALLOCATION WHERE status = 'Active'
    )
    ORDER BY s.name
    """
    students_result = execute_query(unallocated_students_query, fetch=True, many=True)
    unallocated_students = students_result['data'] if students_result['success'] else []

    return render_template('admin/allocations/add.html',
                         available_rooms=available_rooms,
                         unallocated_students=unallocated_students)

@admin_bp.route('/allocations/<int:allocation_id>/vacate', methods=['POST'])
@admin_required
def vacate_allocation(allocation_id):
    """Vacate room allocation"""
    vacate_date = request.form.get('vacate_date')

    if not vacate_date:
        flash('Vacate date is required', 'danger')
        return redirect(url_for('admin.allocations'))

    # Update allocation
    update_query = """
    UPDATE ALLOCATION SET vacate_date = %s, status = 'Vacated'
    WHERE allocation_id = %s AND status = 'Active'
    """
    result = execute_query(update_query, (vacate_date, allocation_id))

    if result['success'] and result['data']['affected_rows'] > 0:
        # Update room occupancy (trigger should handle this)
        room_update_query = """
        UPDATE ROOM SET current_occupancy = GREATEST(current_occupancy - 1, 0)
        WHERE room_id = (
            SELECT room_id FROM ALLOCATION WHERE allocation_id = %s
        )
        """
        execute_query(room_update_query, (allocation_id,))

        # Update room status if now empty
        status_update_query = """
        UPDATE ROOM SET status = 'Available'
        WHERE room_id = (
            SELECT room_id FROM ALLOCATION WHERE allocation_id = %s
        ) AND current_occupancy = 0
        """
        execute_query(status_update_query, (allocation_id,))

        flash('Room vacated successfully', 'success')
    else:
        flash('Error vacating allocation or allocation not found', 'danger')

    return redirect(url_for('admin.allocations'))

@admin_bp.route('/students/<student_id>/allocate', methods=['GET', 'POST'])
@admin_required
def allocate_room(student_id):
    """Allocate room to student"""
    # Check if student exists and is active
    student_query = "SELECT * FROM STUDENT WHERE student_id = %s AND status = 'Active'"
    student_result = execute_query(student_query, (student_id,), fetch=True)

    if not student_result['success'] or not student_result['data']:
        flash('Student not found or inactive', 'danger')
        return redirect(url_for('admin.students'))

    student = student_result['data']

    # Check if student already has active allocation
    active_allocation_check = execute_query(
        "SELECT allocation_id FROM ALLOCATION WHERE student_id = %s AND status = 'Active'",
        (student_id,), fetch=True
    )
    if active_allocation_check['success'] and active_allocation_check['data']:
        flash('Student already has an active room allocation', 'danger')
        return redirect(url_for('admin.students'))

    if request.method == 'POST':
        room_id = request.form.get('room_id')
        allocation_date = request.form.get('allocation_date')

        # Validation
        errors = []
        if not room_id:
            errors.append('Room is required')
        if not allocation_date:
            errors.append('Allocation date is required')

        if errors:
            for error in errors:
                flash(error, 'danger')
            # Get available rooms
            available_rooms_query = """
            SELECT r.room_id, r.room_no, b.block_name, r.capacity, r.current_occupancy
            FROM ROOM r
            JOIN BLOCK b ON r.block_id = b.block_id
            WHERE r.status = 'Available' OR (r.status = 'Occupied' AND r.current_occupancy < r.capacity)
            ORDER BY b.block_name, r.room_no
            """
            rooms_result = execute_query(available_rooms_query, fetch=True, many=True)
            available_rooms = rooms_result['data'] if rooms_result['success'] else []
            return render_template('admin/allocations/add.html', student=student, available_rooms=available_rooms)

        # Check room availability
        room_check = execute_query(
            """
            SELECT r.room_id, r.capacity, r.current_occupancy, r.status
            FROM ROOM r
            WHERE r.room_id = %s AND (r.status = 'Available' OR (r.status = 'Occupied' AND r.current_occupancy < r.capacity))
            """,
            (room_id,), fetch=True
        )
        if not room_check['success'] or not room_check['data']:
            flash('Room not found or not available', 'danger')
            available_rooms_query = """
            SELECT r.room_id, r.room_no, b.block_name, r.capacity, r.current_occupancy
            FROM ROOM r
            JOIN BLOCK b ON r.block_id = b.block_id
            WHERE r.status = 'Available' OR (r.status = 'Occupied' AND r.current_occupancy < r.capacity)
            ORDER BY b.block_name, r.room_no
            """
            rooms_result = execute_query(available_rooms_query, fetch=True, many=True)
            available_rooms = rooms_result['data'] if rooms_result['success'] else []
            return render_template('admin/allocations/add.html', student=student, available_rooms=available_rooms)

        room = room_check['data']
        if room['current_occupancy'] >= room['capacity']:
            flash('Room is at full capacity', 'danger')
            available_rooms_query = """
            SELECT r.room_id, r.room_no, b.block_name, r.capacity, r.current_occupancy
            FROM ROOM r
            JOIN BLOCK b ON r.block_id = b.block_id
            WHERE r.status = 'Available' OR (r.status = 'Occupied' AND r.current_occupancy < r.capacity)
            ORDER BY b.block_name, r.room_no
            """
            rooms_result = execute_query(available_rooms_query, fetch=True, many=True)
            available_rooms = rooms_result['data'] if rooms_result['success'] else []
            return render_template('admin/allocations/add.html', student=student, available_rooms=available_rooms)

        # Create allocation
        insert_query = """
        INSERT INTO ALLOCATION (student_id, room_id, allocation_date)
        VALUES (%s, %s, %s)
        """
        result = execute_query(insert_query, (student_id, room_id, allocation_date))

        if result['success']:
            # Update room occupancy
            execute_query(
                "UPDATE ROOM SET current_occupancy = current_occupancy + 1, status = 'Occupied' WHERE room_id = %s",
                (room_id,)
            )

            flash('Room allocated successfully', 'success')
            return redirect(url_for('admin.students'))
        else:
            flash('Error creating allocation', 'danger')

    # GET request - get available rooms
    available_rooms_query = """
    SELECT r.room_id, r.room_no, b.block_name, r.capacity, r.current_occupancy
    FROM ROOM r
    JOIN BLOCK b ON r.block_id = b.block_id
    WHERE r.status = 'Available' OR (r.status = 'Occupied' AND r.current_occupancy < r.capacity)
    ORDER BY b.block_name, r.room_no
    """
    rooms_result = execute_query(available_rooms_query, fetch=True, many=True)
    available_rooms = rooms_result['data'] if rooms_result['success'] else []

    return render_template('admin/allocations/add.html', student=student, available_rooms=available_rooms)

@admin_bp.route('/students/<student_id>/deallocate', methods=['POST'])
@admin_required
def deallocate_room(student_id):
    """Deallocate room from student"""
    # Check if student has active allocation
    allocation_check = execute_query(
        "SELECT allocation_id, room_id FROM ALLOCATION WHERE student_id = %s AND status = 'Active'",
        (student_id,), fetch=True
    )

    if not allocation_check['success'] or not allocation_check['data']:
        flash('Student does not have an active room allocation', 'danger')
        return redirect(url_for('admin.students'))

    allocation = allocation_check['data']
    allocation_id = allocation['allocation_id']
    room_id = allocation['room_id']

    # Update allocation to vacated
    update_query = """
    UPDATE ALLOCATION SET vacate_date = CURDATE(), status = 'Vacated'
    WHERE allocation_id = %s
    """
    result = execute_query(update_query, (allocation_id,))

    if result['success']:
        # Update room occupancy
        execute_query(
            "UPDATE ROOM SET current_occupancy = GREATEST(current_occupancy - 1, 0) WHERE room_id = %s",
            (room_id,)
        )

        # Update room status if now empty
        execute_query(
            "UPDATE ROOM SET status = 'Available' WHERE room_id = %s AND current_occupancy = 0",
            (room_id,)
        )

        flash('Room deallocated successfully', 'success')
    else:
        flash('Error deallocating room', 'danger')

    return redirect(url_for('admin.students'))

# Payment Management
@admin_bp.route('/payments')
@admin_required
def payments():
    """List all payments"""
    page = int(request.args.get('page', 1))
    per_page = 10
    offset = (page - 1) * per_page

    student_filter = request.args.get('student', '')
    status_filter = request.args.get('status', '')
    month_filter = request.args.get('month', '')
    year_filter = request.args.get('year', '')

    query = """
    SELECT p.*, s.name as student_name, s.student_id
    FROM PAYMENT p
    JOIN STUDENT s ON p.student_id = s.student_id
    WHERE 1=1
    """
    params = []

    if student_filter:
        query += " AND p.student_id = %s"
        params.append(student_filter)

    if status_filter:
        query += " AND p.status = %s"
        params.append(status_filter)

    if month_filter:
        query += " AND p.payment_month = %s"
        params.append(month_filter)

    if year_filter:
        query += " AND p.payment_year = %s"
        params.append(year_filter)

    query += " ORDER BY p.payment_date DESC, p.created_at DESC LIMIT %s OFFSET %s"
    params.extend([per_page, offset])

    payments_result = execute_query(query, tuple(params), fetch=True, many=True)

    # Get total count
    count_query = "SELECT COUNT(*) as total FROM PAYMENT p WHERE 1=1"
    count_params = []
    if student_filter:
        count_query += " AND p.student_id = %s"
        count_params.append(student_filter)
    if status_filter:
        count_query += " AND p.status = %s"
        count_params.append(status_filter)
    if month_filter:
        count_query += " AND p.payment_month = %s"
        count_params.append(month_filter)
    if year_filter:
        count_query += " AND p.payment_year = %s"
        count_params.append(year_filter)

    count_result = execute_query(count_query, tuple(count_params), fetch=True)
    total_payments = count_result['data']['total'] if count_result['success'] else 0

    # Get students for filter
    student_query = "SELECT student_id, name FROM STUDENT ORDER BY name"
    student_result = execute_query(student_query, fetch=True, many=True)
    students = student_result['data'] if student_result['success'] else []

    payments_data = payments_result['data'] if payments_result['success'] else []
    total_pages = (total_payments + per_page - 1) // per_page

    # Calculate summary statistics
    total_paid_query = """
    SELECT COALESCE(SUM(amount + COALESCE(late_fee, 0)), 0) as total
    FROM PAYMENT WHERE status = 'Paid'
    """
    total_paid_result = execute_query(total_paid_query, fetch=True)
    total_paid = total_paid_result['data']['total'] if total_paid_result['success'] else 0

    total_pending_query = """
    SELECT COALESCE(SUM(amount + COALESCE(late_fee, 0)), 0) as total
    FROM PAYMENT WHERE status = 'Pending'
    """
    total_pending_result = execute_query(total_pending_query, fetch=True)
    total_pending = total_pending_result['data']['total'] if total_pending_result['success'] else 0

    total_overdue_query = """
    SELECT COALESCE(SUM(amount + COALESCE(late_fee, 0)), 0) as total
    FROM PAYMENT WHERE status = 'Overdue'
    """
    total_overdue_result = execute_query(total_overdue_query, fetch=True)
    total_overdue = total_overdue_result['data']['total'] if total_overdue_result['success'] else 0

    total_late_fees_query = """
    SELECT COALESCE(SUM(late_fee), 0) as total
    FROM PAYMENT WHERE late_fee IS NOT NULL
    """
    total_late_fees_result = execute_query(total_late_fees_query, fetch=True)
    total_late_fees = total_late_fees_result['data']['total'] if total_late_fees_result['success'] else 0

    return render_template('admin/payments/list.html',
                         payments=payments_data,
                         page=page,
                         total_pages=total_pages,
                         student_filter=student_filter,
                         status_filter=status_filter,
                         month_filter=month_filter,
                         year_filter=year_filter,
                         students=students,
                         total_paid=total_paid,
                         total_pending=total_pending,
                         total_overdue=total_overdue,
                         total_late_fees=total_late_fees)

@admin_bp.route('/payments/add', methods=['GET', 'POST'])
@admin_required
def add_payment():
    """Add new payment"""
    if request.method == 'POST':
        student_id = request.form.get('student_id', '').strip()
        amount = request.form.get('amount')
        payment_date = request.form.get('payment_date')
        payment_month = request.form.get('payment_month')
        payment_year = request.form.get('payment_year')
        payment_method = request.form.get('payment_method')
        transaction_id = request.form.get('transaction_id', '').strip()

        # Validation
        errors = []
        if not student_id:
            errors.append('Student is required')
        if not amount or float(amount) <= 0:
            errors.append('Valid amount is required')
        if not payment_date:
            errors.append('Payment date is required')
        if not payment_month:
            errors.append('Payment month is required')
        if not payment_year:
            errors.append('Payment year is required')
        if not payment_method:
            errors.append('Payment method is required')

        if errors:
            for error in errors:
                flash(error, 'danger')
            return render_template('admin/payments/add.html')

        # Check if student exists
        student_check = execute_query(
            "SELECT student_id FROM STUDENT WHERE student_id = %s",
            (student_id,), fetch=True
        )
        if not student_check['success'] or not student_check['data']:
            flash('Student not found', 'danger')
            return render_template('admin/payments/add.html')

        # Insert payment
        insert_query = """
        INSERT INTO PAYMENT (student_id, amount, payment_date, payment_month,
                           payment_year, payment_method, transaction_id)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        """
        params = (student_id, amount, payment_date, payment_month,
                 payment_year, payment_method, transaction_id)

        result = execute_query(insert_query, params)

        if result['success']:
            flash('Payment recorded successfully', 'success')
            return redirect(url_for('admin.payments'))
        else:
            flash('Error recording payment', 'danger')

    # GET request
    student_query = "SELECT student_id, name FROM STUDENT ORDER BY name"
    student_result = execute_query(student_query, fetch=True, many=True)
    students = student_result['data'] if student_result['success'] else []

    return render_template('admin/payments/add.html', students=students)

# Staff Management
@admin_bp.route('/staff')
@admin_required
def staff():
    """List all staff"""
    page = int(request.args.get('page', 1))
    per_page = 10
    offset = (page - 1) * per_page

    role_filter = request.args.get('role', '')
    status_filter = request.args.get('status', '')

    query = """
    SELECT s.*, GROUP_CONCAT(b.block_name SEPARATOR ', ') as assigned_blocks
    FROM STAFF s
    LEFT JOIN STAFF_ASSIGNMENT sa ON s.staff_id = sa.staff_id AND sa.status = 'Active'
    LEFT JOIN BLOCK b ON sa.block_id = b.block_id
    WHERE 1=1
    """
    params = []

    if role_filter:
        query += " AND s.role = %s"
        params.append(role_filter)

    if status_filter:
        query += " AND s.status = %s"
        params.append(status_filter)

    query += " GROUP BY s.staff_id ORDER BY s.created_at DESC LIMIT %s OFFSET %s"
    params.extend([per_page, offset])

    staff_result = execute_query(query, tuple(params), fetch=True, many=True)

    # Get total count
    count_query = "SELECT COUNT(*) as total FROM STAFF WHERE 1=1"
    count_params = []
    if role_filter:
        count_query += " AND role = %s"
        count_params.append(role_filter)
    if status_filter:
        count_query += " AND status = %s"
        count_params.append(status_filter)

    count_result = execute_query(count_query, tuple(count_params), fetch=True)
    total_staff = count_result['data']['total'] if count_result['success'] else 0

    staff_data = staff_result['data'] if staff_result['success'] else []
    total_pages = (total_staff + per_page - 1) // per_page

    # Create pagination object
    class Pagination:
        def __init__(self, page, per_page, total, items):
            self.page = page
            self.per_page = per_page
            self.total = total
            self.items = items

        @property
        def pages(self):
            return (self.total + self.per_page - 1) // self.per_page

        @property
        def has_prev(self):
            return self.page > 1

        @property
        def has_next(self):
            return self.page < self.pages

        @property
        def prev_num(self):
            return self.page - 1

        @property
        def next_num(self):
            return self.page + 1

        def iter_pages(self, left_edge=2, left_current=2, right_current=5, right_edge=2):
            last = 0
            for num in range(1, self.pages + 1):
                if num <= left_edge or \
                   (num > self.page - left_current - 1 and num < self.page + right_current) or \
                   num > self.pages - right_edge:
                    if last + 1 != num:
                        yield None
                    yield num
                    last = num

    pagination = Pagination(page, per_page, total_staff, staff_data)

    return render_template('admin/staff/list.html',
                         staff=staff_data,
                         pagination=pagination,
                         role_filter=role_filter,
                         status_filter=status_filter)

@admin_bp.route('/staff/add', methods=['GET', 'POST'])
@admin_required
def add_staff():
    """Add new staff member"""
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        role = request.form.get('role')
        email = request.form.get('email', '').strip()
        contact_no = request.form.get('contact_no', '').strip()
        date_of_joining = request.form.get('date_of_joining')
        salary = request.form.get('salary')

        # Validation
        errors = {}
        if not name:
            errors['name'] = 'Name is required'
        if not role:
            errors['role'] = 'Role is required'
        if not validate_email(email):
            errors['email'] = 'Valid email is required'
        if not validate_phone(contact_no):
            errors['contact_no'] = 'Valid contact number is required'
        if not date_of_joining:
            errors['date_of_joining'] = 'Date of joining is required'
        if not salary or float(salary) <= 0:
            errors['salary'] = 'Valid salary is required'

        if errors:
            return render_template('admin/staff/add.html', errors=errors)

        # Check if email already exists
        email_check = execute_query("SELECT staff_id FROM STAFF WHERE email = %s", (email,), fetch=True)
        if email_check['success'] and email_check['data']:
            flash('Email already exists', 'danger')
            return render_template('admin/staff/add.html')

        # Insert staff (staff_id is auto-increment)
        insert_query = """
        INSERT INTO STAFF (name, role, email, contact_no, date_of_joining, salary)
        VALUES (%s, %s, %s, %s, %s, %s)
        """
        params = (name, role, email, contact_no, date_of_joining, salary)

        result = execute_query(insert_query, params)

        if result['success']:
            # Get the auto-generated staff_id
            staff_id = result['data']['last_insert_id']

            flash(f'Staff added successfully. Staff ID: {staff_id}', 'success')
            return redirect(url_for('admin.staff'))
        else:
            flash('Error adding staff. Please try again.', 'danger')

    return render_template('admin/staff/add.html')

@admin_bp.route('/staff/<int:staff_id>/edit', methods=['GET', 'POST'])
@admin_required
def edit_staff(staff_id):
    """Edit staff details"""
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        role = request.form.get('role')
        email = request.form.get('email', '').strip()
        contact_no = request.form.get('contact_no', '').strip()
        date_of_joining = request.form.get('date_of_joining')
        salary = request.form.get('salary')
        status = request.form.get('status')

        # Validation
        errors = {}
        if not name:
            errors['name'] = 'Name is required'
        if not role:
            errors['role'] = 'Role is required'
        if not validate_email(email):
            errors['email'] = 'Valid email is required'
        if not validate_phone(contact_no):
            errors['contact_no'] = 'Valid contact number is required'
        if not date_of_joining:
            errors['date_of_joining'] = 'Date of joining is required'
        if not salary or float(salary) <= 0:
            errors['salary'] = 'Valid salary is required'

        if errors:
            # Get staff data for form
            staff_query = "SELECT * FROM STAFF WHERE staff_id = %s"
            staff_result = execute_query(staff_query, (staff_id,), fetch=True)
            staff = staff_result['data'] if staff_result['success'] else {}
            return render_template('admin/staff/edit.html', staff=staff, errors=errors)

        # Update staff
        update_query = """
        UPDATE STAFF SET name=%s, role=%s, email=%s, contact_no=%s,
                        date_of_joining=%s, salary=%s, status=%s
        WHERE staff_id=%s
        """
        params = (name, role, email, contact_no, date_of_joining, salary, status, staff_id)

        result = execute_query(update_query, params)

        if result['success']:
            flash('Staff updated successfully', 'success')
            return redirect(url_for('admin.staff'))
        else:
            flash('Error updating staff', 'danger')

    # GET request - show form
    staff_query = "SELECT * FROM STAFF WHERE staff_id = %s"
    staff_result = execute_query(staff_query, (staff_id,), fetch=True)
    if not staff_result['success'] or not staff_result['data']:
        flash('Staff not found', 'danger')
        return redirect(url_for('admin.staff'))

    staff = staff_result['data']
    return render_template('admin/staff/edit.html', staff=staff)

@admin_bp.route('/staff/<int:staff_id>/delete', methods=['POST'])
@admin_required
def delete_staff(staff_id):
    """Delete staff member"""
    # Check if staff has active assignments
    assignment_check = execute_query(
        "SELECT COUNT(*) as count FROM STAFF_ASSIGNMENT WHERE staff_id = %s AND status = 'Active'",
        (staff_id,), fetch=True
    )

    if assignment_check['success'] and assignment_check['data']['count'] > 0:
        flash('Cannot delete staff with active block assignments', 'danger')
        return redirect(url_for('admin.staff'))

    # Delete staff assignments first
    execute_query("DELETE FROM STAFF_ASSIGNMENT WHERE staff_id = %s", (staff_id,))

    # Delete staff
    result = execute_query("DELETE FROM STAFF WHERE staff_id = %s", (staff_id,))

    if result['success']:
        flash('Staff deleted successfully', 'success')
    else:
        flash('Error deleting staff', 'danger')

    return redirect(url_for('admin.staff'))

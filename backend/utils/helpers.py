import random
import string
from datetime import datetime, date
from flask import flash

def generate_student_id():
    """Generate a unique student ID"""
    # Format: STU + YYYY + 4-digit random number
    year = datetime.now().year
    random_num = ''.join(random.choices(string.digits, k=4))
    return f"STU{year}{random_num}"

def generate_staff_id():
    """Generate a unique staff ID"""
    # Format: STF + YYYY + 4-digit random number
    year = datetime.now().year
    random_num = ''.join(random.choices(string.digits, k=4))
    return f"STF{year}{random_num}"

def format_date(date_obj, format_str='%Y-%m-%d'):
    """Format date object to string"""
    if isinstance(date_obj, (datetime, date)):
        return date_obj.strftime(format_str)
    return date_obj

def parse_date(date_str, format_str='%Y-%m-%d'):
    """Parse string to date object"""
    try:
        return datetime.strptime(date_str, format_str).date()
    except ValueError:
        return None

def calculate_age(birth_date):
    """Calculate age from birth date"""
    if not birth_date:
        return None
    today = date.today()
    return today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))

def validate_email(email):
    """Basic email validation"""
    import re
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_phone(phone):
    """Basic phone number validation"""
    import re
    # Allow digits, spaces, hyphens, parentheses, plus sign
    pattern = r'^[\+]?[1-9][\d\s\-\(\)]{7,15}$'
    return re.match(pattern, phone.strip()) is not None

def format_currency(amount):
    """Format amount as currency"""
    return f"₹{amount:,.2f}"

def get_payment_status_color(status):
    """Get Bootstrap color class for payment status"""
    colors = {
        'Paid': 'success',
        'Pending': 'warning',
        'Late': 'danger'
    }
    return colors.get(status, 'secondary')

def get_room_status_color(status):
    """Get Bootstrap color class for room status"""
    colors = {
        'Available': 'success',
        'Occupied': 'primary',
        'Maintenance': 'warning'
    }
    return colors.get(status, 'secondary')

def get_allocation_status_color(status):
    """Get Bootstrap color class for allocation status"""
    colors = {
        'Active': 'success',
        'Vacated': 'secondary'
    }
    return colors.get(status, 'secondary')

def flash_errors(form):
    """Flash form errors"""
    for field, errors in form.errors.items():
        for error in errors:
            flash(f"{field.title()}: {error}", 'danger')

def get_month_name(month_num):
    """Get month name from number"""
    months = [
        'January', 'February', 'March', 'April', 'May', 'June',
        'July', 'August', 'September', 'October', 'November', 'December'
    ]
    try:
        return months[month_num - 1]
    except IndexError:
        return 'Invalid Month'

def calculate_payment_due_date(payment_month, payment_year):
    """Calculate due date for payment (last day of month)"""
    from calendar import monthrange
    _, last_day = monthrange(payment_year, payment_month)
    return date(payment_year, payment_month, last_day)

def is_payment_overdue(payment_date, due_date):
    """Check if payment is overdue"""
    return payment_date > due_date if payment_date and due_date else False

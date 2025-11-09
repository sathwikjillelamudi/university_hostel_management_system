# University Hostel Management System

A comprehensive web-based application for managing university hostel operations built with Flask, MySQL, and Bootstrap 5.

## 🚀 Features

- **Role-Based Access Control**: Admin and Student dashboards
- **Student Management**: Complete CRUD operations for student records
- **Room Management**: Track room availability and maintenance
- **Allocation System**: Automated room allocation with validation
- **Payment Tracking**: Monthly payment management with late fees
- **Staff Management**: Staff records and block assignments
- **Reporting System**: Comprehensive analytics and reports
- **Responsive Design**: Bootstrap 5 responsive interface

## 🛠️ Technology Stack

- **Backend**: Python Flask 3.0
- **Database**: MySQL 8.0
- **Frontend**: HTML5, CSS3, Bootstrap 5, JavaScript
- **Security**: Password hashing, session management

## 📦 Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd university-hostel-management
```

2. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set up environment variables:
Create a `.env` file with:
```
FLASK_ENV=development
SECRET_KEY=your-secret-key
DB_HOST=localhost
DB_USER=your-db-user
DB_PASSWORD=your-db-password
DB_NAME=hostel_management
```

5. Set up the database:
- Create MySQL database named `hostel_management`
- Run the SQL scripts in `sql/` folder:
  - `sql/schema.sql` - Creates tables, triggers, and views
  - `sql/sample_data.sql` - Inserts sample data

6. Run the application:
```bash
python run.py
```

## 🌐 Deployment

### Free Deployment Options

#### 1. Render (Recommended)
1. Create account at [render.com](https://render.com)
2. Connect your GitHub repository
3. Use the `render.yaml` configuration file
4. Deploy with MySQL database



## 🔐 Test Credentials

- **Admin**: username=`admin`, password=`admin123`
- **Student**: username=`STU001`, password=`student123`

## 📁 Project Structure

```
university-hostel-management/
├── backend/
│   ├── config.py              # Flask configuration
│   ├── database/
│   │   └── db.py             # Database utilities
│   ├── routes/
│   │   ├── auth.py           # Authentication routes
│   │   ├── admin.py          # Admin routes
│   │   └── student.py        # Student routes
│   ├── templates/            # HTML templates
│   └── utils/
│       ├── decorators.py     # Login decorators
│       └── helpers.py        # Helper functions
├── static/                   # CSS, JS, images
├── sql/                      # Database scripts
├── app.py                    # Main Flask app
├── run.py                    # Development server
├── requirements.txt          # Python dependencies
├── render.yaml              # Render deployment
├── vercel.json              # Vercel deployment
├── Procfile                 # Heroku deployment
└── README.md
```

## 📊 Database Schema

The system uses 8 main tables:
- BLOCK, ROOM, STUDENT, ALLOCATION, PAYMENT, STAFF, STAFF_ASSIGNMENT, USER

With triggers, views, and constraints for data integrity

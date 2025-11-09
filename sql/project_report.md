# University Hostel Management System - Project Report

## 1. Project Objective

The University Hostel Management System is a comprehensive web-based application designed to streamline the administration and management of university hostel facilities. The primary objectives of this project are:

### 1.1 Main Objectives
- **Centralized Management**: Provide a unified platform for managing all hostel-related operations including student admissions, room allocations, payment tracking, and staff management.
- **Role-Based Access Control**: Implement secure authentication with different access levels for administrators and students.
- **Real-time Monitoring**: Enable administrators to monitor occupancy rates, payment statuses, and generate comprehensive reports.
- **Automated Processes**: Implement triggers and constraints to maintain data integrity and automate routine tasks like occupancy updates.
- **User-Friendly Interface**: Develop an intuitive web interface using modern technologies (Flask, Bootstrap 5) for easy navigation and operation.

### 1.2 Key Features
- **Student Management**: Complete CRUD operations for student records with detailed profiles.
- **Room Management**: Track room availability, capacity, and maintenance status across multiple blocks.
- **Allocation System**: Automated room allocation with capacity validation and conflict prevention.
- **Payment Tracking**: Monthly payment management with late fee calculations and payment history.
- **Staff Management**: Staff records, role assignments, and block-wise assignments.
- **Reporting System**: Comprehensive analytics and reporting for decision-making.
- **Dashboard Analytics**: Real-time statistics and visualizations for key metrics.

### 1.3 Technology Stack
- **Backend**: Python Flask framework with MySQL database
- **Frontend**: HTML5, CSS3, Bootstrap 5, JavaScript
- **Database**: MySQL with stored procedures, triggers, and views
- **Security**: Password hashing, session management, role-based access control

## 2. Entity-Relationship (ER) Diagram

### 2.1 Conceptual Design

The ER diagram represents the relationships between the main entities in the hostel management system:

```
+----------------+       +----------------+       +----------------+
|     BLOCK      |       |      ROOM      |       |   ALLOCATION   |
+----------------+       +----------------+       +----------------+
| block_id (PK)  |<------| room_id (PK)   |<------| allocation_id  |
| block_name     |       | room_no        |       | student_id (FK)|
| total_floors   |       | block_id (FK)  |       | room_id (FK)   |
| total_rooms    |       | floor          |       | allocation_date|
| block_type     |       | capacity       |       | vacate_date    |
| address        |       | current_occ    |       | status         |
+----------------+       | room_type      |       | remarks        |
          |              | status         |       +----------------+
          |              +----------------+
          |                     |
          |                     |
          v                     v
+----------------+       +----------------+       +----------------+
|     STAFF      |       |STAFF_ASSIGNMENT|       |    STUDENT     |
+----------------+       +----------------+       +----------------+
| staff_id (PK)  |<------| assignment_id  |       | student_id (PK)|
| name           |       | staff_id (FK)  |       | name           |
| role           |       | block_id (FK)  |       | email          |
| email          |       | assignment_date|       | contact_no     |
| contact_no     |       | status         |       | date_of_birth  |
| date_of_joining|       +----------------+       | gender         |
| salary         |                              | department     |
| status         |                              | course         |
+----------------+                              | enrollment_date|
                                               | address        |
                                               | emergency_cont |
                                               | status         |
                                               +----------------+
                                                      |
                                                      |
                                                      v
                                               +----------------+
                                               |    PAYMENT     |
                                               +----------------+
                                               | payment_id (PK)|
                                               | student_id (FK)|
                                               | amount         |
                                               | payment_date   |
                                               | payment_month  |
                                               | payment_year   |
                                               | payment_method |
                                               | transaction_id |
                                               | status         |
                                               | late_fee       |
                                               +----------------+

                                               +----------------+
                                               |      USER      |
                                               +----------------+
                                               | user_id (PK)   |
                                               | username       |
                                               | password_hash  |
                                               | user_type      |
                                               | reference_id   |
                                               +----------------+
```

### 2.2 Relationship Descriptions

1. **BLOCK - ROOM**: One-to-Many (A block can have multiple rooms)
2. **ROOM - ALLOCATION**: One-to-Many (A room can have multiple allocations over time)
3. **STUDENT - ALLOCATION**: One-to-Many (A student can have multiple allocations over time, but only one active)
4. **STUDENT - PAYMENT**: One-to-Many (A student can have multiple payments)
5. **STAFF - STAFF_ASSIGNMENT**: One-to-Many (A staff member can be assigned to multiple blocks)
6. **BLOCK - STAFF_ASSIGNMENT**: One-to-Many (A block can have multiple staff assignments)
7. **USER - STUDENT**: One-to-One (Each student has one user account for authentication)

### 2.3 Cardinality Notations
- **1:1** - One-to-One relationship (USER-STUDENT)
- **1:N** - One-to-Many relationships (BLOCK-ROOM, ROOM-ALLOCATION, STUDENT-ALLOCATION, STUDENT-PAYMENT, STAFF-STAFF_ASSIGNMENT, BLOCK-STAFF_ASSIGNMENT)

## 3. Final Relational Schema

### 3.1 Table Definitions

#### BLOCK Table
```sql
CREATE TABLE BLOCK (
    block_id INT PRIMARY KEY AUTO_INCREMENT,
    block_name VARCHAR(50) NOT NULL UNIQUE,
    total_floors INT NOT NULL,
    total_rooms INT NOT NULL,
    block_type ENUM('Boys', 'Girls', 'Mixed') NOT NULL,
    address TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

#### ROOM Table
```sql
CREATE TABLE ROOM (
    room_id INT PRIMARY KEY AUTO_INCREMENT,
    room_no VARCHAR(20) NOT NULL,
    block_id INT NOT NULL,
    floor INT NOT NULL,
    capacity INT NOT NULL,
    current_occupancy INT DEFAULT 0,
    room_type ENUM('Single', 'Double', 'Shared') NOT NULL,
    status ENUM('Available', 'Occupied', 'Maintenance') DEFAULT 'Available',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (block_id) REFERENCES BLOCK(block_id) ON DELETE CASCADE,
    UNIQUE KEY unique_room_block (room_no, block_id)
);
```

#### STUDENT Table
```sql
CREATE TABLE STUDENT (
    student_id VARCHAR(20) PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    contact_no VARCHAR(15) NOT NULL,
    date_of_birth DATE NOT NULL,
    gender ENUM('Male', 'Female', 'Other') NOT NULL,
    department VARCHAR(100) NOT NULL,
    course VARCHAR(100) NOT NULL,
    enrollment_date DATE NOT NULL,
    address TEXT,
    emergency_contact VARCHAR(15),
    status ENUM('Active', 'Inactive') DEFAULT 'Active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

#### ALLOCATION Table
```sql
CREATE TABLE ALLOCATION (
    allocation_id INT PRIMARY KEY AUTO_INCREMENT,
    student_id VARCHAR(20) NOT NULL,
    room_id INT NOT NULL,
    allocation_date DATE NOT NULL,
    vacate_date DATE NULL,
    status ENUM('Active', 'Vacated') DEFAULT 'Active',
    remarks TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES STUDENT(student_id) ON DELETE CASCADE,
    FOREIGN KEY (room_id) REFERENCES ROOM(room_id) ON DELETE CASCADE
);
```

#### PAYMENT Table
```sql
CREATE TABLE PAYMENT (
    payment_id INT PRIMARY KEY AUTO_INCREMENT,
    student_id VARCHAR(20) NOT NULL,
    amount DECIMAL(10,2) NOT NULL,
    payment_date DATE NOT NULL,
    payment_month INT NOT NULL,
    payment_year INT NOT NULL,
    payment_method ENUM('Cash', 'Card', 'Online', 'UPI') NOT NULL,
    transaction_id VARCHAR(100),
    status ENUM('Paid', 'Pending', 'Late') DEFAULT 'Paid',
    late_fee DECIMAL(10,2) DEFAULT 0.00,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES STUDENT(student_id) ON DELETE CASCADE
);
```

#### STAFF Table
```sql
CREATE TABLE STAFF (
    staff_id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    role ENUM('Warden', 'Janitor', 'Security', 'Maintenance') NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    contact_no VARCHAR(15) NOT NULL,
    date_of_joining DATE NOT NULL,
    salary DECIMAL(10,2) NOT NULL,
    status ENUM('Active', 'Inactive') DEFAULT 'Active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

#### STAFF_ASSIGNMENT Table
```sql
CREATE TABLE STAFF_ASSIGNMENT (
    assignment_id INT PRIMARY KEY AUTO_INCREMENT,
    staff_id INT NOT NULL,
    block_id INT NOT NULL,
    assignment_date DATE NOT NULL,
    status ENUM('Active', 'Inactive') DEFAULT 'Active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (staff_id) REFERENCES STAFF(staff_id) ON DELETE CASCADE,
    FOREIGN KEY (block_id) REFERENCES BLOCK(block_id) ON DELETE CASCADE,
    UNIQUE KEY unique_staff_block (staff_id, block_id)
);
```

#### USER Table
```sql
CREATE TABLE USER (
    user_id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(50) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    user_type ENUM('Admin', 'Student') NOT NULL,
    reference_id VARCHAR(20),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_login TIMESTAMP NULL
);
```

### 3.2 Views

#### vw_current_allocations
```sql
CREATE VIEW vw_current_allocations AS
SELECT
    a.allocation_id,
    s.student_id,
    s.name as student_name,
    s.email,
    s.contact_no,
    r.room_id,
    r.room_no,
    b.block_name,
    b.block_type,
    a.allocation_date,
    a.remarks
FROM ALLOCATION a
JOIN STUDENT s ON a.student_id = s.student_id
JOIN ROOM r ON a.room_id = r.room_id
JOIN BLOCK b ON r.block_id = b.block_id
WHERE a.status = 'Active';
```

#### vw_vacant_rooms
```sql
CREATE VIEW vw_vacant_rooms AS
SELECT
    r.room_id,
    r.room_no,
    b.block_name,
    b.block_type,
    r.floor,
    r.capacity,
    r.room_type,
    (r.capacity - r.current_occupancy) as available_beds
FROM ROOM r
JOIN BLOCK b ON r.block_id = b.block_id
WHERE r.status = 'Available' AND r.current_occupancy < r.capacity;
```

#### vw_payment_defaulters
```sql
CREATE VIEW vw_payment_defaulters AS
SELECT
    s.student_id,
    s.name,
    s.email,
    s.contact_no,
    COUNT(p.payment_id) as total_payments,
    SUM(CASE WHEN p.status IN ('Pending', 'Late') THEN 1 ELSE 0 END) as pending_payments,
    SUM(CASE WHEN p.status = 'Late' THEN p.late_fee ELSE 0 END) as total_late_fees
FROM STUDENT s
LEFT JOIN PAYMENT p ON s.student_id = p.student_id
WHERE s.status = 'Active'
GROUP BY s.student_id, s.name, s.email, s.contact_no
HAVING pending_payments > 0;
```

#### vw_block_occupancy
```sql
CREATE VIEW vw_block_occupancy AS
SELECT
    b.block_id,
    b.block_name,
    b.block_type,
    b.total_rooms,
    COUNT(r.room_id) as total_rooms_count,
    SUM(r.capacity) as total_capacity,
    SUM(r.current_occupancy) as total_occupancy,
    ROUND((SUM(r.current_occupancy) / SUM(r.capacity)) * 100, 2) as occupancy_percentage
FROM BLOCK b
LEFT JOIN ROOM r ON b.block_id = r.block_id
GROUP BY b.block_id, b.block_name, b.block_type, b.total_rooms;
```

## 4. Normalization Details

### 4.0 Normalization Type
The database schema is normalized to **Third Normal Form (3NF)**, ensuring that all non-key attributes are fully functionally dependent on the primary key and there are no transitive dependencies.

### 4.1 Normalization Process

The database schema has been normalized to ensure data integrity, eliminate redundancy, and maintain consistency. The normalization process followed the standard normal forms:

#### First Normal Form (1NF)
- **Eliminated Repeating Groups**: All attributes contain atomic values. For example, contact information is stored as single values, not arrays or lists.
- **Primary Keys Identified**: Each table has a primary key that uniquely identifies each record.
- **No Repeating Columns**: Tables like PAYMENT don't have multiple payment amount columns for different months.

#### Second Normal Form (2NF)
- **1NF Compliance**: All tables already satisfy 1NF requirements.
- **No Partial Dependencies**: All non-key attributes are fully functionally dependent on the entire primary key.
- **Example**: In the ALLOCATION table, attributes like allocation_date and status depend on the composite key (allocation_id), not just part of it.

#### Third Normal Form (3NF)
- **2NF Compliance**: All tables satisfy 2NF.
- **No Transitive Dependencies**: Non-key attributes don't depend on other non-key attributes.
- **Example**: In the ROOM table, block_name is not stored directly; instead, block_id (foreign key) references the BLOCK table, eliminating transitive dependency.

### 4.2 Specific Normalization Examples

#### STUDENT Table Normalization
**Before Normalization (Unnormalized)**:
```
student_id, name, email, contact_no, department, course, room_no, block_name, payment_amount, payment_date
```

**Issues**: Multiple values for payments, redundant block information.

**After Normalization**:
- STUDENT: student_id, name, email, contact_no, department, course, ...
- ALLOCATION: allocation_id, student_id (FK), room_id (FK), ...
- PAYMENT: payment_id, student_id (FK), amount, payment_date, ...
- ROOM: room_id, room_no, block_id (FK), ...
- BLOCK: block_id, block_name, ...

#### STAFF_ASSIGNMENT Junction Table
**Purpose**: Resolves many-to-many relationship between STAFF and BLOCK.
- Eliminates redundancy when a staff member is assigned to multiple blocks.
- Maintains referential integrity with foreign key constraints.

### 4.3 Benefits of Normalization

1. **Data Integrity**: Eliminates data redundancy and ensures consistency.
2. **Efficient Storage**: Reduces storage space by avoiding duplicate data.
3. **Easier Maintenance**: Updates to data (like block names) only need to be made in one place.
4. **Query Performance**: Proper indexing and normalization improve query performance.
5. **Scalability**: Normalized schema can easily accommodate future changes and additions.

### 4.4 Denormalization Considerations

While the schema is fully normalized, some views (like vw_current_allocations) provide denormalized access for performance benefits in read-heavy operations. These views:
- Combine frequently accessed data from multiple tables
- Reduce complex joins in application queries
- Maintain data consistency through underlying normalized tables

### 4.5 Constraints and Triggers

**Referential Integrity Constraints**:
- Foreign key constraints ensure data consistency across related tables.
- CASCADE DELETE operations maintain referential integrity.

**Business Logic Constraints**:
- CHECK constraints on ENUM fields limit values to predefined options.
- UNIQUE constraints prevent duplicate entries (e.g., room numbers within blocks).

**Automated Triggers**:
- update_room_occupancy_after_allocation: Automatically updates room occupancy when allocations are made.
- prevent_over_allocation: Prevents allocating more students than room capacity.
- prevent_duplicate_allocation: Ensures students don't have multiple active allocations.

This normalization approach ensures the database is robust, maintainable, and scalable for the University Hostel Management System requirements.

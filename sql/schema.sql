-- University Hostel Management System - Database Schema
-- DDL Script for creating all tables, triggers, views, and indexes

-- Create database
CREATE DATABASE IF NOT EXISTS hostel_management;
USE hostel_management;

-- ===========================================
-- TABLE CREATION
-- ===========================================

-- BLOCK Table
CREATE TABLE BLOCK (
    block_id INT PRIMARY KEY AUTO_INCREMENT,
    block_name VARCHAR(50) NOT NULL UNIQUE,
    total_floors INT NOT NULL,
    total_rooms INT NOT NULL,
    block_type ENUM('Boys', 'Girls', 'Mixed') NOT NULL,
    address TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ROOM Table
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

-- STUDENT Table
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

-- ALLOCATION Table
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

-- PAYMENT Table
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

-- STAFF Table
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

-- STAFF_ASSIGNMENT Table (Junction Table)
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

-- USER Table (Authentication)
CREATE TABLE USER (
    user_id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(50) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    user_type ENUM('Admin', 'Student') NOT NULL,
    reference_id VARCHAR(20), -- links to student_id for students
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_login TIMESTAMP NULL
);

-- ===========================================
-- TRIGGERS
-- ===========================================

-- Trigger: Auto-update room occupancy on allocation
DELIMITER $$
CREATE TRIGGER update_room_occupancy_after_allocation
AFTER INSERT ON ALLOCATION
FOR EACH ROW
BEGIN
    IF NEW.status = 'Active' THEN
        UPDATE ROOM SET current_occupancy = current_occupancy + 1 WHERE room_id = NEW.room_id;
    END IF;
END$$
DELIMITER ;

-- Trigger: Auto-update room occupancy on de-allocation
DELIMITER $$
CREATE TRIGGER update_room_occupancy_after_deallocation
AFTER UPDATE ON ALLOCATION
FOR EACH ROW
BEGIN
    IF OLD.status = 'Active' AND NEW.status = 'Vacated' THEN
        UPDATE ROOM SET current_occupancy = current_occupancy - 1 WHERE room_id = NEW.room_id;
    END IF;
END$$
DELIMITER ;

-- Trigger: Prevent over-allocation (capacity check)
DELIMITER $$
CREATE TRIGGER prevent_over_allocation
BEFORE INSERT ON ALLOCATION
FOR EACH ROW
BEGIN
    DECLARE room_capacity INT;
    DECLARE current_occ INT;

    SELECT capacity, current_occupancy INTO room_capacity, current_occ
    FROM ROOM WHERE room_id = NEW.room_id;

    IF current_occ >= room_capacity THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Room capacity exceeded';
    END IF;
END$$
DELIMITER ;

-- Trigger: Prevent duplicate active allocations
DELIMITER $$
CREATE TRIGGER prevent_duplicate_allocation
BEFORE INSERT ON ALLOCATION
FOR EACH ROW
BEGIN
    DECLARE existing_allocation INT;

    SELECT COUNT(*) INTO existing_allocation
    FROM ALLOCATION
    WHERE student_id = NEW.student_id AND status = 'Active';

    IF existing_allocation > 0 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Student already has an active allocation';
    END IF;
END$$
DELIMITER ;

-- ===========================================
-- VIEWS
-- ===========================================

-- View: Current allocations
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

-- View: Vacant rooms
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

-- View: Payment defaulters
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

-- View: Block occupancy statistics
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

-- ===========================================
-- INDEXES
-- ===========================================

-- Performance indexes on frequently queried columns
CREATE INDEX idx_student_email ON STUDENT(email);
CREATE INDEX idx_student_department ON STUDENT(department);
CREATE INDEX idx_room_block ON ROOM(block_id);
CREATE INDEX idx_room_status ON ROOM(status);
CREATE INDEX idx_allocation_student ON ALLOCATION(student_id);
CREATE INDEX idx_allocation_room ON ALLOCATION(room_id);
CREATE INDEX idx_allocation_status ON ALLOCATION(status);
CREATE INDEX idx_payment_student ON PAYMENT(student_id);
CREATE INDEX idx_payment_date ON PAYMENT(payment_date);
CREATE INDEX idx_payment_status ON PAYMENT(status);
CREATE INDEX idx_staff_email ON STAFF(email);
CREATE INDEX idx_staff_assignment_staff ON STAFF_ASSIGNMENT(staff_id);
CREATE INDEX idx_staff_assignment_block ON STAFF_ASSIGNMENT(block_id);
CREATE INDEX idx_user_username ON USER(username);
CREATE INDEX idx_user_type ON USER(user_type);

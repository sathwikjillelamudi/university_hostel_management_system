-- University Hostel Management System - Sample Data
-- DML Script for populating the database with sample data

USE hostel_management;

-- ===========================================
-- SAMPLE DATA INSERTION
-- ===========================================

-- Insert BLOCK data
INSERT INTO BLOCK (block_name, total_floors, total_rooms, block_type, address) VALUES
('Block A', 3, 15, 'Boys', 'North Campus, Room 101-115'),
('Block B', 3, 15, 'Boys', 'North Campus, Room 201-215'),
('Block C', 3, 15, 'Girls', 'South Campus, Room 301-315'),
('Block D', 3, 15, 'Girls', 'South Campus, Room 401-415'),
('Block E', 2, 10, 'Mixed', 'East Campus, Room 501-510');

-- Insert ROOM data
INSERT INTO ROOM (room_no, block_id, floor, capacity, room_type, status) VALUES
-- Block A (Boys)
('101', 1, 1, 2, 'Double', 'Available'),
('102', 1, 1, 2, 'Double', 'Available'),
('103', 1, 1, 2, 'Double', 'Available'),
('104', 1, 1, 2, 'Double', 'Available'),
('105', 1, 1, 2, 'Double', 'Available'),
('106', 1, 1, 1, 'Single', 'Available'),
('107', 1, 1, 1, 'Single', 'Available'),
('108', 1, 1, 1, 'Single', 'Available'),
('109', 1, 1, 1, 'Single', 'Available'),
('110', 1, 1, 1, 'Single', 'Available'),
('111', 1, 1, 4, 'Shared', 'Available'),
('112', 1, 1, 4, 'Shared', 'Available'),
('113', 1, 1, 4, 'Shared', 'Available'),
('201', 1, 2, 2, 'Double', 'Available'),
('202', 1, 2, 2, 'Double', 'Available'),
-- Block B (Boys)
('201', 2, 1, 2, 'Double', 'Available'),
('202', 2, 1, 2, 'Double', 'Available'),
('203', 2, 1, 2, 'Double', 'Available'),
('204', 2, 1, 2, 'Double', 'Available'),
('205', 2, 1, 2, 'Double', 'Available'),
('206', 2, 1, 1, 'Single', 'Available'),
('207', 2, 1, 1, 'Single', 'Available'),
('208', 2, 1, 1, 'Single', 'Available'),
('209', 2, 1, 1, 'Single', 'Available'),
('210', 2, 1, 1, 'Single', 'Available'),
('211', 2, 1, 4, 'Shared', 'Available'),
('212', 2, 1, 4, 'Shared', 'Available'),
('213', 2, 1, 4, 'Shared', 'Available'),
('214', 2, 2, 2, 'Double', 'Available'),
('215', 2, 2, 2, 'Double', 'Available'),
-- Block C (Girls)
('301', 3, 1, 2, 'Double', 'Available'),
('302', 3, 1, 2, 'Double', 'Available'),
('303', 3, 1, 2, 'Double', 'Available'),
('304', 3, 1, 2, 'Double', 'Available'),
('305', 3, 1, 2, 'Double', 'Available'),
('306', 3, 1, 1, 'Single', 'Available'),
('307', 3, 1, 1, 'Single', 'Available'),
('308', 3, 1, 1, 'Single', 'Available'),
('309', 3, 1, 1, 'Single', 'Available'),
('310', 3, 1, 1, 'Single', 'Available'),
('311', 3, 1, 4, 'Shared', 'Available'),
('312', 3, 1, 4, 'Shared', 'Available'),
('313', 3, 1, 4, 'Shared', 'Available'),
('314', 3, 2, 2, 'Double', 'Available'),
('315', 3, 2, 2, 'Double', 'Available'),
-- Block D (Girls)
('401', 4, 1, 2, 'Double', 'Available'),
('402', 4, 1, 2, 'Double', 'Available'),
('403', 4, 1, 2, 'Double', 'Available'),
('404', 4, 1, 2, 'Double', 'Available'),
('405', 4, 1, 2, 'Double', 'Available'),
('406', 4, 1, 1, 'Single', 'Available'),
('407', 4, 1, 1, 'Single', 'Available'),
('408', 4, 1, 1, 'Single', 'Available'),
('409', 4, 1, 1, 'Single', 'Available'),
('410', 4, 1, 1, 'Single', 'Available'),
('411', 4, 1, 4, 'Shared', 'Available'),
('412', 4, 1, 4, 'Shared', 'Available'),
('413', 4, 1, 4, 'Shared', 'Available'),
('414', 4, 2, 2, 'Double', 'Available'),
('415', 4, 2, 2, 'Double', 'Available'),
-- Block E (Mixed)
('501', 5, 1, 2, 'Double', 'Available'),
('502', 5, 1, 2, 'Double', 'Available'),
('503', 5, 1, 2, 'Double', 'Available'),
('504', 5, 1, 2, 'Double', 'Available'),
('505', 5, 1, 2, 'Double', 'Available'),
('506', 5, 1, 1, 'Single', 'Available'),
('507', 5, 1, 1, 'Single', 'Available'),
('508', 5, 1, 1, 'Single', 'Available'),
('509', 5, 1, 1, 'Single', 'Available'),
('510', 5, 1, 1, 'Single', 'Available');

-- Insert STUDENT data
INSERT INTO STUDENT (student_id, name, email, contact_no, date_of_birth, gender, department, course, enrollment_date, address, emergency_contact, status) VALUES
('STU001', 'Rahul Kumar', 'rahul.kumar@university.edu', '9876543210', '2000-05-15', 'Male', 'Computer Science', 'B.Tech', '2022-08-01', 'Delhi, India', '9876543211', 'Active'),
('STU002', 'Priya Sharma', 'priya.sharma@university.edu', '9876543212', '2001-03-20', 'Female', 'Information Technology', 'B.Tech', '2022-08-01', 'Mumbai, India', '9876543213', 'Active'),
('STU003', 'Amit Singh', 'amit.singh@university.edu', '9876543214', '2000-07-10', 'Male', 'Mechanical Engineering', 'B.Tech', '2022-08-01', 'Jaipur, India', '9876543215', 'Active'),
('STU004', 'Sneha Patel', 'sneha.patel@university.edu', '9876543216', '2001-01-25', 'Female', 'Electrical Engineering', 'B.Tech', '2022-08-01', 'Ahmedabad, India', '9876543217', 'Active'),
('STU005', 'Vikram Joshi', 'vikram.joshi@university.edu', '9876543218', '2000-09-12', 'Male', 'Civil Engineering', 'B.Tech', '2022-08-01', 'Pune, India', '9876543219', 'Active'),
('STU006', 'Anjali Gupta', 'anjali.gupta@university.edu', '9876543220', '2001-06-08', 'Female', 'Computer Science', 'B.Tech', '2022-08-01', 'Bangalore, India', '9876543221', 'Active'),
('STU007', 'Rohit Verma', 'rohit.verma@university.edu', '9876543222', '2000-11-30', 'Male', 'Information Technology', 'B.Tech', '2022-08-01', 'Chennai, India', '9876543223', 'Active'),
('STU008', 'Kavita Rao', 'kavita.rao@university.edu', '9876543224', '2001-04-18', 'Female', 'Mechanical Engineering', 'B.Tech', '2022-08-01', 'Hyderabad, India', '9876543225', 'Active'),
('STU009', 'Sandeep Kumar', 'sandeep.kumar@university.edu', '9876543226', '2000-08-05', 'Male', 'Electrical Engineering', 'B.Tech', '2022-08-01', 'Kolkata, India', '9876543227', 'Active'),
('STU010', 'Meera Iyer', 'meera.iyer@university.edu', '9876543228', '2001-02-14', 'Female', 'Civil Engineering', 'B.Tech', '2022-08-01', 'Chennai, India', '9876543229', 'Active'),
('STU011', 'Arjun Nair', 'arjun.nair@university.edu', '9876543230', '2000-12-22', 'Male', 'Computer Science', 'M.Tech', '2023-08-01', 'Kochi, India', '9876543231', 'Active'),
('STU012', 'Divya Reddy', 'divya.reddy@university.edu', '9876543232', '2001-07-03', 'Female', 'Information Technology', 'M.Tech', '2023-08-01', 'Hyderabad, India', '9876543233', 'Active'),
('STU013', 'Karan Mehta', 'karan.mehta@university.edu', '9876543234', '2000-10-17', 'Male', 'Mechanical Engineering', 'M.Tech', '2023-08-01', 'Ahmedabad, India', '9876543235', 'Active'),
('STU014', 'Pooja Jain', 'pooja.jain@university.edu', '9876543236', '2001-05-29', 'Female', 'Electrical Engineering', 'M.Tech', '2023-08-01', 'Jaipur, India', '9876543237', 'Active'),
('STU015', 'Nikhil Agarwal', 'nikhil.agarwal@university.edu', '9876543238', '2000-06-11', 'Male', 'Civil Engineering', 'M.Tech', '2023-08-01', 'Delhi, India', '9876543239', 'Active');

-- Insert ALLOCATION data
INSERT INTO ALLOCATION (student_id, room_id, allocation_date, status, remarks) VALUES
('STU001', 1, '2023-08-01', 'Active', 'First year student'),
('STU002', 16, '2023-08-01', 'Active', 'First year student'),
('STU003', 2, '2023-08-01', 'Active', 'First year student'),
('STU004', 17, '2023-08-01', 'Active', 'First year student'),
('STU005', 3, '2023-08-01', 'Active', 'First year student'),
('STU006', 18, '2023-08-01', 'Active', 'First year student'),
('STU007', 4, '2023-08-01', 'Active', 'First year student'),
('STU008', 19, '2023-08-01', 'Active', 'First year student'),
('STU009', 5, '2023-08-01', 'Active', 'First year student'),
('STU010', 20, '2023-08-01', 'Active', 'First year student'),
('STU011', 6, '2023-08-01', 'Active', 'Second year student'),
('STU012', 21, '2023-08-01', 'Active', 'Second year student'),
('STU013', 7, '2023-08-01', 'Active', 'Second year student'),
('STU014', 22, '2023-08-01', 'Active', 'Second year student'),
('STU015', 8, '2023-08-01', 'Active', 'Second year student');

-- Insert PAYMENT data
INSERT INTO PAYMENT (student_id, amount, payment_date, payment_month, payment_year, payment_method, transaction_id, status) VALUES
('STU001', 5000.00, '2023-08-01', 8, 2023, 'Online', 'TXN001', 'Paid'),
('STU001', 5000.00, '2023-09-01', 9, 2023, 'Online', 'TXN002', 'Paid'),
('STU001', 5000.00, '2023-10-01', 10, 2023, 'Online', 'TXN003', 'Paid'),
('STU002', 5000.00, '2023-08-01', 8, 2023, 'Card', 'TXN004', 'Paid'),
('STU002', 5000.00, '2023-09-01', 9, 2023, 'Card', 'TXN005', 'Paid'),
('STU002', 5000.00, '2023-10-01', 10, 2023, 'Card', 'TXN006', 'Paid'),
('STU003', 5000.00, '2023-08-01', 8, 2023, 'Cash', 'TXN007', 'Paid'),
('STU003', 5000.00, '2023-09-01', 9, 2023, 'Cash', 'TXN008', 'Paid'),
('STU003', 5000.00, '2023-10-01', 10, 2023, 'Cash', 'TXN009', 'Paid'),
('STU004', 5000.00, '2023-08-01', 8, 2023, 'UPI', 'TXN010', 'Paid'),
('STU004', 5000.00, '2023-09-01', 9, 2023, 'UPI', 'TXN011', 'Paid'),
('STU004', 5000.00, '2023-10-01', 10, 2023, 'UPI', 'TXN012', 'Paid'),
('STU005', 5000.00, '2023-08-01', 8, 2023, 'Online', 'TXN013', 'Paid'),
('STU005', 5000.00, '2023-09-01', 9, 2023, 'Online', 'TXN014', 'Paid'),
('STU005', 5000.00, '2023-10-01', 10, 2023, 'Online', 'TXN015', 'Paid'),
('STU006', 5000.00, '2023-08-01', 8, 2023, 'Card', 'TXN016', 'Paid'),
('STU006', 5000.00, '2023-09-01', 9, 2023, 'Card', 'TXN017', 'Paid'),
('STU006', 5000.00, '2023-10-01', 10, 2023, 'Card', 'TXN018', 'Paid'),
('STU007', 5000.00, '2023-08-01', 8, 2023, 'Cash', 'TXN019', 'Paid'),
('STU007', 5000.00, '2023-09-01', 9, 2023, 'Cash', 'TXN020', 'Paid'),
('STU007', 5000.00, '2023-10-01', 10, 2023, 'Cash', 'TXN021', 'Paid'),
('STU008', 5000.00, '2023-08-01', 8, 2023, 'UPI', 'TXN022', 'Paid'),
('STU008', 5000.00, '2023-09-01', 9, 2023, 'UPI', 'TXN023', 'Paid'),
('STU008', 5000.00, '2023-10-01', 10, 2023, 'UPI', 'TXN024', 'Paid'),
('STU009', 5000.00, '2023-08-01', 8, 2023, 'Online', 'TXN025', 'Paid'),
('STU009', 5000.00, '2023-09-01', 9, 2023, 'Online', 'TXN026', 'Paid'),
('STU009', 5000.00, '2023-10-01', 10, 2023, 'Online', 'TXN027', 'Paid'),
('STU010', 5000.00, '2023-08-01', 8, 2023, 'Card', 'TXN028', 'Paid'),
('STU010', 5000.00, '2023-09-01', 9, 2023, 'Card', 'TXN029', 'Paid'),
('STU010', 5000.00, '2023-10-01', 10, 2023, 'Card', 'TXN030', 'Paid'),
('STU011', 5500.00, '2023-08-01', 8, 2023, 'Online', 'TXN031', 'Paid'),
('STU011', 5500.00, '2023-09-01', 9, 2023, 'Online', 'TXN032', 'Paid'),
('STU011', 5500.00, '2023-10-01', 10, 2023, 'Online', 'TXN033', 'Paid'),
('STU012', 5500.00, '2023-08-01', 8, 2023, 'Card', 'TXN034', 'Paid'),
('STU012', 5500.00, '2023-09-01', 9, 2023, 'Card', 'TXN035', 'Paid'),
('STU012', 5500.00, '2023-10-01', 10, 2023, 'Card', 'TXN036', 'Paid'),
('STU013', 5500.00, '2023-08-01', 8, 2023, 'Cash', 'TXN037', 'Paid'),
('STU013', 5500.00, '2023-09-01', 9, 2023, 'Cash', 'TXN038', 'Paid'),
('STU013', 5500.00, '2023-10-01', 10, 2023, 'Cash', 'TXN039', 'Paid'),
('STU014', 5500.00, '2023-08-01', 8, 2023, 'UPI', 'TXN040', 'Paid'),
('STU014', 5500.00, '2023-09-01', 9, 2023, 'UPI', 'TXN041', 'Paid'),
('STU014', 5500.00, '2023-10-01', 10, 2023, 'UPI', 'TXN042', 'Paid'),
('STU015', 5500.00, '2023-08-01', 8, 2023, 'Online', 'TXN043', 'Paid'),
('STU015', 5500.00, '2023-09-01', 9, 2023, 'Online', 'TXN044', 'Paid'),
('STU015', 5500.00, '2023-10-01', 10, 2023, 'Online', 'TXN045', 'Paid');

-- Insert STAFF data
INSERT INTO STAFF (name, role, email, contact_no, date_of_joining, salary, status) VALUES
('Dr. Rajesh Khanna', 'Warden', 'rajesh.khanna@university.edu', '9111111111', '2020-01-15', 55000.00, 'Active'),
('Ms. Sunita Devi', 'Warden', 'sunita.devi@university.edu', '9111111112', '2020-03-20', 55000.00, 'Active'),
('Mr. Ramesh Kumar', 'Janitor', 'ramesh.kumar@university.edu', '9111111113', '2021-05-10', 20000.00, 'Active'),
('Ms. Lakshmi Bai', 'Janitor', 'lakshmi.bai@university.edu', '9111111114', '2021-06-15', 20000.00, 'Active'),
('Mr. Suresh Babu', 'Security', 'suresh.babu@university.edu', '9111111115', '2019-08-01', 25000.00, 'Active'),
('Mr. Vijay Kumar', 'Warden', 'vijay.kumar@university.edu', '9874563210', '2000-01-01', 10000.00, 'Active'),
('Test Staff', 'Janitor', 'test.staff@example.com', '1234567890', '2023-01-01', 25000.00, 'Active'),
('Jane Smith', 'Janitor', 'jane.smith@example.com', '9876543210', '2023-01-01', 45000.00, 'Active'),
('Jane Smith', 'Janitor', 'jane.smith2@example.com', '0987654321', '2023-02-01', 30000.00, 'Active'),
('John Doe', 'Warden', 'john.doe@example.com', '1234567890', '2023-01-01', 50000.00, 'Active');

-- Insert STAFF_ASSIGNMENT data
INSERT INTO STAFF_ASSIGNMENT (staff_id, block_id, assignment_date, status) VALUES
(1, 1, '2020-01-15', 'Active'),
(1, 2, '2020-01-15', 'Active'),
(2, 3, '2020-03-20', 'Active'),
(2, 4, '2020-03-20', 'Active'),
(3, 1, '2021-05-10', 'Active'),
(4, 3, '2021-06-15', 'Active'),
(5, 1, '2019-08-01', 'Active'),
(5, 2, '2019-08-01', 'Active'),
(5, 3, '2019-08-01', 'Active'),
(5, 4, '2019-08-01', 'Active'),
(5, 5, '2019-08-01', 'Active');

-- Insert USER data (Authentication)
INSERT INTO USER (username, password_hash, user_type, reference_id) VALUES
('admin', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LeCtj1u7l5zKzQ3m', 'Admin', NULL),
('STU001', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LeCtj1u7l5zKzQ3m', 'Student', 'STU001'),
('STU002', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LeCtj1u7l5zKzQ3m', 'Student', 'STU002'),
('STU003', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LeCtj1u7l5zKzQ3m', 'Student', 'STU003'),
('STU004', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LeCtj1u7l5zKzQ3m', 'Student', 'STU004'),
('STU005', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LeCtj1u7l5zKzQ3m', 'Student', 'STU005'),
('STU006', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LeCtj1u7l5zKzQ3m', 'Student', 'STU006'),
('STU007', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LeCtj1u7l5zKzQ3m', 'Student', 'STU007'),
('STU008', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LeCtj1u7l5zKzQ3m', 'Student', 'STU008'),
('STU009', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LeCtj1u7l5zKzQ3m', 'Student', 'STU009'),
('STU010', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LeCtj1u7l5zKzQ3m', 'Student', 'STU010'),
('STU011', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LeCtj1u7l5zKzQ3m', 'Student', 'STU011'),
('STU012', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LeCtj1u7l5zKzQ3m', 'Student', 'STU012'),
('STU013', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LeCtj1u7l5zKzQ3m', 'Student', 'STU013'),
('STU014', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LeCtj1u7l5zKzQ3m', 'Student', 'STU014'),
('STU015', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LeCtj1u7l5zKzQ3m', 'Student', 'STU015');

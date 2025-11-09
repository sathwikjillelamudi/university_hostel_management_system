-- University Hostel Management System - Test Queries
-- SQL queries to test all system functionalities

USE hostel_management;

-- ===========================================
-- BASIC CRUD OPERATIONS
-- ===========================================

-- 1. Get all students
SELECT * FROM STUDENT ORDER BY student_id;

-- 2. Get all rooms with block information
SELECT r.*, b.block_name, b.block_type
FROM ROOM r
JOIN BLOCK b ON r.block_id = b.block_id
ORDER BY r.room_id;

-- 3. Get all active allocations
SELECT a.*, s.name as student_name, r.room_no, b.block_name
FROM ALLOCATION a
JOIN STUDENT s ON a.student_id = s.student_id
JOIN ROOM r ON a.room_id = r.room_id
JOIN BLOCK b ON r.block_id = b.block_id
WHERE a.status = 'Active'
ORDER BY a.allocation_id;

-- 4. Get all payments
SELECT p.*, s.name as student_name
FROM PAYMENT p
JOIN STUDENT s ON p.student_id = s.student_id
ORDER BY p.payment_date DESC;

-- 5. Get all staff
SELECT * FROM STAFF ORDER BY staff_id;

-- ===========================================
-- AGGREGATION QUERIES
-- ===========================================

-- 6. Count of students by department
SELECT department, COUNT(*) as student_count
FROM STUDENT
WHERE status = 'Active'
GROUP BY department
ORDER BY student_count DESC;

-- 7. Room occupancy statistics
SELECT
    b.block_name,
    COUNT(r.room_id) as total_rooms,
    SUM(r.capacity) as total_capacity,
    SUM(r.current_occupancy) as current_occupancy,
    ROUND((SUM(r.current_occupancy) / SUM(r.capacity)) * 100, 2) as occupancy_percentage
FROM BLOCK b
LEFT JOIN ROOM r ON b.block_id = r.block_id
GROUP BY b.block_id, b.block_name
ORDER BY b.block_name;

-- 8. Payment statistics by month
SELECT
    payment_year,
    payment_month,
    COUNT(*) as total_payments,
    SUM(amount) as total_amount,
    AVG(amount) as average_amount
FROM PAYMENT
WHERE status = 'Paid'
GROUP BY payment_year, payment_month
ORDER BY payment_year DESC, payment_month DESC;

-- 9. Staff count by role
SELECT role, COUNT(*) as staff_count
FROM STAFF
WHERE status = 'Active'
GROUP BY role
ORDER BY staff_count DESC;

-- ===========================================
-- FILTERING AND SEARCH QUERIES
-- ===========================================

-- 10. Find students by department
SELECT * FROM STUDENT
WHERE department = 'Computer Science' AND status = 'Active'
ORDER BY name;

-- 11. Find vacant rooms
SELECT r.room_no, b.block_name, r.capacity, r.room_type
FROM ROOM r
JOIN BLOCK b ON r.block_id = b.block_id
WHERE r.status = 'Available' AND r.current_occupancy < r.capacity
ORDER BY b.block_name, r.room_no;

-- 12. Find students with pending payments
SELECT DISTINCT s.student_id, s.name, s.email, s.contact_no
FROM STUDENT s
JOIN PAYMENT p ON s.student_id = p.student_id
WHERE p.status IN ('Pending', 'Late') AND s.status = 'Active'
ORDER BY s.name;

-- 13. Find rooms by block and floor
SELECT r.*, b.block_name
FROM ROOM r
JOIN BLOCK b ON r.block_id = b.block_id
WHERE b.block_name = 'Block A' AND r.floor = 1
ORDER BY r.room_no;

-- 14. Find staff by role
SELECT * FROM STAFF
WHERE role = 'Warden' AND status = 'Active'
ORDER BY name;

-- ===========================================
-- COMPLEX JOIN QUERIES
-- ===========================================

-- 15. Student allocation details with payment status
SELECT
    s.student_id,
    s.name,
    s.department,
    r.room_no,
    b.block_name,
    a.allocation_date,
    COUNT(p.payment_id) as total_payments,
    SUM(CASE WHEN p.status = 'Paid' THEN 1 ELSE 0 END) as paid_payments,
    SUM(CASE WHEN p.status IN ('Pending', 'Late') THEN 1 ELSE 0 END) as pending_payments
FROM STUDENT s
LEFT JOIN ALLOCATION a ON s.student_id = a.student_id AND a.status = 'Active'
LEFT JOIN ROOM r ON a.room_id = r.room_id
LEFT JOIN BLOCK b ON r.block_id = b.block_id
LEFT JOIN PAYMENT p ON s.student_id = p.student_id
WHERE s.status = 'Active'
GROUP BY s.student_id, s.name, s.department, r.room_no, b.block_name, a.allocation_date
ORDER BY s.name;

-- 16. Block-wise staff assignments
SELECT
    b.block_name,
    b.block_type,
    s.name as staff_name,
    s.role,
    s.contact_no,
    sa.assignment_date
FROM BLOCK b
JOIN STAFF_ASSIGNMENT sa ON b.block_id = sa.block_id AND sa.status = 'Active'
JOIN STAFF s ON sa.staff_id = s.staff_id
ORDER BY b.block_name, s.role, s.name;

-- 17. Payment history for a specific student
SELECT
    p.payment_id,
    p.amount,
    p.payment_date,
    p.payment_month,
    p.payment_year,
    p.payment_method,
    p.transaction_id,
    p.status,
    p.late_fee
FROM PAYMENT p
WHERE p.student_id = 'STU001'
ORDER BY p.payment_year DESC, p.payment_month DESC;

-- ===========================================
-- REPORTING QUERIES
-- ===========================================

-- 18. Monthly revenue report
SELECT
    payment_year,
    payment_month,
    COUNT(DISTINCT student_id) as unique_students,
    COUNT(*) as total_payments,
    SUM(amount) as total_revenue,
    SUM(late_fee) as total_late_fees,
    SUM(amount + late_fee) as net_revenue
FROM PAYMENT
WHERE status = 'Paid'
GROUP BY payment_year, payment_month
ORDER BY payment_year DESC, payment_month DESC;

-- 19. Student demographics report
SELECT
    department,
    course,
    gender,
    COUNT(*) as student_count
FROM STUDENT
WHERE status = 'Active'
GROUP BY department, course, gender
ORDER BY department, course, gender;

-- 20. Room utilization report
SELECT
    b.block_name,
    r.floor,
    r.room_type,
    COUNT(r.room_id) as total_rooms,
    SUM(r.capacity) as total_capacity,
    SUM(r.current_occupancy) as current_occupancy,
    ROUND(AVG(r.current_occupancy), 2) as avg_occupancy_per_room,
    ROUND((SUM(r.current_occupancy) / SUM(r.capacity)) * 100, 2) as utilization_percentage
FROM BLOCK b
JOIN ROOM r ON b.block_id = r.block_id
GROUP BY b.block_id, b.block_name, r.floor, r.room_type
ORDER BY b.block_name, r.floor, r.room_type;

-- ===========================================
-- VALIDATION QUERIES
-- ===========================================

-- 21. Check for duplicate room allocations
SELECT student_id, COUNT(*) as allocation_count
FROM ALLOCATION
WHERE status = 'Active'
GROUP BY student_id
HAVING allocation_count > 1;

-- 22. Check for over-allocated rooms
SELECT
    r.room_id,
    r.room_no,
    r.capacity,
    r.current_occupancy,
    (r.capacity - r.current_occupancy) as available_beds
FROM ROOM r
WHERE r.current_occupancy > r.capacity;

-- 23. Check for students without allocations
SELECT s.student_id, s.name, s.email
FROM STUDENT s
LEFT JOIN ALLOCATION a ON s.student_id = a.student_id AND a.status = 'Active'
WHERE a.allocation_id IS NULL AND s.status = 'Active'
ORDER BY s.name;

-- 24. Check for rooms with invalid status
SELECT r.room_id, r.room_no, r.status
FROM ROOM r
WHERE r.status NOT IN ('Available', 'Occupied', 'Maintenance');

-- ===========================================
-- DASHBOARD STATISTICS QUERIES
-- ===========================================

-- 25. Total students count
SELECT COUNT(*) as total_students FROM STUDENT WHERE status = 'Active';

-- 26. Total rooms count
SELECT COUNT(*) as total_rooms FROM ROOM;

-- 27. Total blocks count
SELECT COUNT(*) as total_blocks FROM BLOCK;

-- 28. Total staff count
SELECT COUNT(*) as total_staff FROM STAFF WHERE status = 'Active';

-- 29. Current occupancy percentage
SELECT
    ROUND((SUM(current_occupancy) / SUM(capacity)) * 100, 2) as overall_occupancy_percentage
FROM ROOM;

-- 30. Monthly revenue
SELECT
    SUM(amount + late_fee) as monthly_revenue
FROM PAYMENT
WHERE payment_year = YEAR(CURDATE()) AND payment_month = MONTH(CURDATE()) AND status = 'Paid';

-- 31. Pending payments count
SELECT COUNT(*) as pending_payments
FROM PAYMENT
WHERE status IN ('Pending', 'Late');

-- 32. Vacant rooms count
SELECT COUNT(*) as vacant_rooms
FROM ROOM
WHERE current_occupancy < capacity AND status = 'Available';

-- ===========================================
-- ADVANCED ANALYTICS QUERIES
-- ===========================================

-- 33. Student retention analysis (simplified)
SELECT
    YEAR(enrollment_date) as enrollment_year,
    COUNT(*) as enrolled_students,
    COUNT(CASE WHEN status = 'Active' THEN 1 END) as active_students,
    ROUND((COUNT(CASE WHEN status = 'Active' THEN 1 END) / COUNT(*)) * 100, 2) as retention_rate
FROM STUDENT
GROUP BY YEAR(enrollment_date)
ORDER BY enrollment_year;

-- 34. Payment trends by department
SELECT
    s.department,
    COUNT(p.payment_id) as total_payments,
    SUM(p.amount) as total_amount,
    AVG(p.amount) as avg_payment,
    MIN(p.payment_date) as first_payment,
    MAX(p.payment_date) as last_payment
FROM STUDENT s
JOIN PAYMENT p ON s.student_id = p.student_id
WHERE p.status = 'Paid'
GROUP BY s.department
ORDER BY total_amount DESC;

-- 35. Staff workload analysis
SELECT
    s.name,
    s.role,
    COUNT(sa.assignment_id) as assigned_blocks,
    s.salary,
    ROUND(s.salary / COUNT(sa.assignment_id), 2) as salary_per_block
FROM STAFF s
LEFT JOIN STAFF_ASSIGNMENT sa ON s.staff_id = sa.staff_id AND sa.status = 'Active'
WHERE s.status = 'Active'
GROUP BY s.staff_id, s.name, s.role, s.salary
ORDER BY assigned_blocks DESC, s.salary DESC;

-- ===========================================
-- MAINTENANCE QUERIES
-- ===========================================

-- 36. Update room status to maintenance
UPDATE ROOM SET status = 'Maintenance' WHERE room_id = 1;

-- 37. Deactivate a student
UPDATE STUDENT SET status = 'Inactive' WHERE student_id = 'STU001';

-- 38. Update staff salary
UPDATE STAFF SET salary = 60000.00 WHERE staff_id = 1;

-- 39. Mark payment as late
UPDATE PAYMENT SET status = 'Late', late_fee = 500.00
WHERE payment_id = 1 AND status = 'Pending';

-- 40. Vacate a student from room
UPDATE ALLOCATION SET status = 'Vacated', vacate_date = CURDATE()
WHERE student_id = 'STU001' AND status = 'Active';

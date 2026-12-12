-- ============================================================
-- File: database/views.sql
-- Purpose: Reusable views for dashboards and reports.
-- Run after database/schema.sql.
-- ============================================================

USE employee_management;

-- Employee details with department information (INNER JOIN).
CREATE OR REPLACE VIEW vw_employee_details AS
SELECT
    e.employee_id,
    e.first_name,
    e.last_name,
    CONCAT(e.first_name, ' ', e.last_name) AS full_name,
    e.email,
    e.phone,
    e.gender,
    e.hire_date,
    e.designation,
    e.salary,
    e.employment_status,
    d.department_id,
    d.department_name,
    d.location
FROM employees e
INNER JOIN departments d ON d.department_id = e.department_id;

-- Department summary with employee count and salary totals.
CREATE OR REPLACE VIEW vw_department_summary AS
SELECT
    d.department_id,
    d.department_name,
    d.location,
    COUNT(e.employee_id) AS employee_count,
    COALESCE(SUM(e.salary), 0) AS total_salary,
    COALESCE(ROUND(AVG(e.salary), 2), 0) AS average_salary
FROM departments d
LEFT JOIN employees e ON e.department_id = d.department_id
GROUP BY d.department_id, d.department_name, d.location;

-- Attendance percentage for every employee.
CREATE OR REPLACE VIEW vw_attendance_summary AS
SELECT
    e.employee_id,
    CONCAT(e.first_name, ' ', e.last_name) AS full_name,
    COUNT(a.attendance_id) AS total_records,
    SUM(CASE WHEN a.attendance_status = 'Present' THEN 1 ELSE 0 END) AS present_days,
    SUM(CASE WHEN a.attendance_status = 'Late' THEN 1 ELSE 0 END) AS late_days,
    SUM(CASE WHEN a.attendance_status = 'Absent' THEN 1 ELSE 0 END) AS absent_days,
    ROUND(
      (SUM(CASE WHEN a.attendance_status IN ('Present','Late') THEN 1 ELSE 0 END)
       / NULLIF(COUNT(a.attendance_id), 0)) * 100, 2
    ) AS attendance_percentage
FROM employees e
LEFT JOIN attendance a ON a.employee_id = e.employee_id
GROUP BY e.employee_id, e.first_name, e.last_name;

-- Employee salary ranking with a window function.
CREATE OR REPLACE VIEW vw_salary_ranking AS
SELECT
    employee_id,
    CONCAT(first_name, ' ', last_name) AS full_name,
    designation,
    salary,
    RANK() OVER (ORDER BY salary DESC) AS salary_rank,
    DENSE_RANK() OVER (ORDER BY salary DESC) AS dense_salary_rank
FROM employees;

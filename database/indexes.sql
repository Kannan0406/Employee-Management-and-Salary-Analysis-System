-- ============================================================
-- File: database/indexes.sql
-- Purpose: Speed up common filters and joins.
-- Run after database/schema.sql.
-- Note: primary, unique and foreign key indexes are created in
-- schema.sql. These are extra indexes for frequent searches.
-- ============================================================

USE employee_management;

-- Search employees by last name.
CREATE INDEX idx_employees_last_name ON employees (last_name);

-- Sort and filter by salary.
CREATE INDEX idx_employees_salary ON employees (salary);

-- Filter employees by status.
CREATE INDEX idx_employees_status ON employees (employment_status);

-- Attendance reports by date and status.
CREATE INDEX idx_attendance_date ON attendance (attendance_date);
CREATE INDEX idx_attendance_status ON attendance (attendance_status);

-- Salary history timeline.
CREATE INDEX idx_salary_history_date ON salary_history (effective_date);

-- A short optional composite index for department + salary reports.
CREATE INDEX idx_employees_department_salary ON employees (department_id, salary);

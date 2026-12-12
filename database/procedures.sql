-- ============================================================
-- File: database/procedures.sql
-- Purpose: Stored procedures used by reports and demonstrated in
-- the SQL Query Library.
-- Run after database/schema.sql.
-- ============================================================

USE employee_management;

DROP PROCEDURE IF EXISTS sp_department_payroll;
DROP PROCEDURE IF EXISTS sp_attendance_percentage;
DROP PROCEDURE IF EXISTS sp_update_salary;

DELIMITER //

-- Total payroll for one department.
CREATE PROCEDURE sp_department_payroll(IN p_department_id INT)
BEGIN
    SELECT
        d.department_name,
        COUNT(e.employee_id) AS employee_count,
        COALESCE(SUM(e.salary), 0) AS total_payroll,
        COALESCE(ROUND(AVG(e.salary), 2), 0) AS average_salary
    FROM departments d
    LEFT JOIN employees e ON e.department_id = d.department_id
    WHERE d.department_id = p_department_id
    GROUP BY d.department_id, d.department_name;
END //

-- Attendance percentage for one employee.
CREATE PROCEDURE sp_attendance_percentage(IN p_employee_id INT)
BEGIN
    SELECT
        e.employee_id,
        CONCAT(e.first_name, ' ', e.last_name) AS full_name,
        COUNT(a.attendance_id) AS total_days,
        ROUND(
          (SUM(CASE WHEN a.attendance_status IN ('Present','Late') THEN 1 ELSE 0 END)
           / NULLIF(COUNT(a.attendance_id), 0)) * 100, 2
        ) AS attendance_percentage
    FROM employees e
    LEFT JOIN attendance a ON a.employee_id = e.employee_id
    WHERE e.employee_id = p_employee_id
    GROUP BY e.employee_id, e.first_name, e.last_name;
END //

-- Update a salary inside a transaction. The trigger on employees
-- records the old and new salary in salary_history automatically.
CREATE PROCEDURE sp_update_salary(
    IN p_employee_id INT,
    IN p_new_salary DECIMAL(10,2),
    OUT p_message VARCHAR(100)
)
BEGIN
    DECLARE v_old_salary DECIMAL(10,2);

    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        SET p_message = 'Salary update failed and was rolled back.';
    END;

    START TRANSACTION;

    SELECT salary INTO v_old_salary
    FROM employees
    WHERE employee_id = p_employee_id
    FOR UPDATE;

    IF p_new_salary <= 0 THEN
        ROLLBACK;
        SET p_message = 'New salary must be greater than zero.';
    ELSE
        UPDATE employees
        SET salary = p_new_salary
        WHERE employee_id = p_employee_id;
        COMMIT;
        SET p_message = CONCAT('Salary updated from ', v_old_salary, ' to ', p_new_salary);
    END IF;
END //

DELIMITER ;

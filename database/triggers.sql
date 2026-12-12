-- ============================================================
-- File: database/triggers.sql
-- Purpose: Record every salary change automatically.
-- Run after database/schema.sql.
-- ============================================================

USE employee_management;

DROP TRIGGER IF EXISTS trg_employees_salary_history;

DELIMITER //

-- BEFORE UPDATE: when the salary column changes, insert one row
-- into salary_history. The application does not need extra code.
CREATE TRIGGER trg_employees_salary_history
BEFORE UPDATE ON employees
FOR EACH ROW
BEGIN
    IF NEW.salary <> OLD.salary THEN
        INSERT INTO salary_history (
            employee_id,
            previous_salary,
            updated_salary,
            effective_date
        )
        VALUES (
            OLD.employee_id,
            OLD.salary,
            NEW.salary,
            CURDATE()
        );
    END IF;
END //

DELIMITER ;

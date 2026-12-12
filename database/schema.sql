-- ============================================================
-- Employee Management and Salary Analysis System
-- File: database/schema.sql
-- Purpose: Create the database and all four tables (3NF).
-- Tested on: MySQL 8.0
-- ============================================================

DROP DATABASE IF EXISTS employee_management;
CREATE DATABASE employee_management
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_0900_ai_ci;
USE employee_management;

-- ------------------------------------------------------------
-- Table 1: departments
-- One department has many employees. Department data is stored
-- once, so the employees table only stores department_id.
-- ------------------------------------------------------------
CREATE TABLE departments (
  department_id   INT           NOT NULL AUTO_INCREMENT,
  department_name VARCHAR(100)  NOT NULL,
  location        VARCHAR(100)  NOT NULL,
  created_at      TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (department_id),
  UNIQUE KEY uq_departments_name (department_name)
) ENGINE=InnoDB;

-- ------------------------------------------------------------
-- Table 2: employees
-- employment_status is added later with ALTER TABLE to show
-- how an existing table can be changed safely.
-- ------------------------------------------------------------
CREATE TABLE employees (
  employee_id     INT           NOT NULL AUTO_INCREMENT,
  first_name      VARCHAR(50)   NOT NULL,
  last_name       VARCHAR(50)   NOT NULL,
  email           VARCHAR(100)  NOT NULL,
  phone           VARCHAR(15)   NOT NULL,
  gender          ENUM('Male','Female','Other') NOT NULL,
  hire_date       DATE          NOT NULL,
  department_id   INT           NOT NULL,
  designation     VARCHAR(100)  NOT NULL,
  salary          DECIMAL(10,2) NOT NULL,
  PRIMARY KEY (employee_id),
  UNIQUE KEY uq_employees_email (email),
  KEY idx_employees_department (department_id),
  CONSTRAINT fk_employees_department
    FOREIGN KEY (department_id) REFERENCES departments (department_id)
    ON UPDATE CASCADE
    ON DELETE RESTRICT
) ENGINE=InnoDB;

-- ALTER TABLE example: add the employment status column.
ALTER TABLE employees
  ADD COLUMN employment_status ENUM('Active','Inactive','On Leave')
  NOT NULL DEFAULT 'Active' AFTER salary;

-- ALTER TABLE example: add a CHECK constraint for valid salaries.
ALTER TABLE employees
  ADD CONSTRAINT chk_employees_salary CHECK (salary > 0);

-- ------------------------------------------------------------
-- Table 3: attendance
-- One row per employee per day. The UNIQUE key stops duplicate
-- attendance for the same employee and date.
-- ------------------------------------------------------------
CREATE TABLE attendance (
  attendance_id     INT      NOT NULL AUTO_INCREMENT,
  employee_id       INT      NOT NULL,
  attendance_date   DATE     NOT NULL,
  check_in          TIME     NULL,
  check_out         TIME     NULL,
  attendance_status ENUM('Present','Absent','Late','Half Day','Leave') NOT NULL,
  PRIMARY KEY (attendance_id),
  UNIQUE KEY uq_attendance_employee_date (employee_id, attendance_date),
  CONSTRAINT fk_attendance_employee
    FOREIGN KEY (employee_id) REFERENCES employees (employee_id)
    ON UPDATE CASCADE
    ON DELETE CASCADE
) ENGINE=InnoDB;

-- ------------------------------------------------------------
-- Table 4: salary_history
-- A trigger fills this table when an employee salary changes.
-- ------------------------------------------------------------
CREATE TABLE salary_history (
  salary_id       INT           NOT NULL AUTO_INCREMENT,
  employee_id     INT           NOT NULL,
  previous_salary DECIMAL(10,2) NOT NULL,
  updated_salary  DECIMAL(10,2) NOT NULL,
  effective_date  DATE          NOT NULL,
  created_at      TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (salary_id),
  KEY idx_salary_history_employee (employee_id),
  CONSTRAINT fk_salary_history_employee
    FOREIGN KEY (employee_id) REFERENCES employees (employee_id)
    ON UPDATE CASCADE
    ON DELETE CASCADE
) ENGINE=InnoDB;

-- ============================================================
-- Employee Management and Salary Analysis System
-- File: database/queries.sql
-- Purpose: 51 practical SQL queries with comments.
-- Run after database/schema.sql, sample_data.sql, views.sql,
-- procedures.sql and triggers.sql.
-- Note: the last five entries are write/DDL examples. Do not
-- run them casually on the demo database.
-- ============================================================

USE employee_management;

-- ============================================================
-- Query 01: Count all employees
-- Concept: COUNT, aggregate function
-- Problem: How many employees are in the company?
-- Explanation: COUNT(*) counts every row in the employees table.
-- Expected output: One row with total_employees = 54 for the sample data.
-- ============================================================
SELECT COUNT(*) AS total_employees
FROM employees;;

-- ============================================================
-- Query 02: Employee list with department names
-- Concept: INNER JOIN
-- Problem: Show each employee with the name of their department.
-- Explanation: INNER JOIN keeps only rows where the department_id matches in both tables. The first ten employees are returned.
-- Expected output: Ten employees, each with a matching department name.
-- ============================================================
SELECT e.employee_id,
       CONCAT(e.first_name, ' ', e.last_name) AS employee_name,
       e.designation,
       d.department_name,
       e.salary
FROM employees e
INNER JOIN departments d ON d.department_id = e.department_id
ORDER BY e.employee_id
LIMIT 10;;

-- ============================================================
-- Query 03: Employees earning more than 100000
-- Concept: WHERE
-- Problem: Which employees have a salary above 100000?
-- Explanation: WHERE filters single rows before grouping. Only rows with salary greater than 100000 remain.
-- Expected output: A list of high earners, highest salary first.
-- ============================================================
SELECT first_name, last_name, designation, salary
FROM employees
WHERE salary > 100000
ORDER BY salary DESC;;

-- ============================================================
-- Query 04: Distinct designations
-- Concept: DISTINCT
-- Problem: Which job titles exist in the company?
-- Explanation: DISTINCT removes duplicate values, so each job title appears once.
-- Expected output: One row per unique designation, sorted alphabetically.
-- ============================================================
SELECT DISTINCT designation
FROM employees
ORDER BY designation;;

-- ============================================================
-- Query 05: Top five highest-paid employees
-- Concept: ORDER BY, LIMIT
-- Problem: Who are the five highest-paid employees?
-- Explanation: ORDER BY salary DESC sorts from highest to lowest. LIMIT 5 keeps only the first five rows.
-- Expected output: Five rows, starting with the highest salary.
-- ============================================================
SELECT first_name, last_name, designation, salary
FROM employees
ORDER BY salary DESC
LIMIT 5;;

-- ============================================================
-- Query 06: Employee count per department
-- Concept: GROUP BY, COUNT
-- Problem: How many employees work in each department?
-- Explanation: GROUP BY creates one group per department. COUNT counts the employees in each group. LEFT JOIN also shows empty departments.
-- Expected output: Six rows, one per department, with 9 employees each in this sample.
-- ============================================================
SELECT d.department_name,
       COUNT(e.employee_id) AS employee_count
FROM departments d
LEFT JOIN employees e ON e.department_id = d.department_id
GROUP BY d.department_id, d.department_name
ORDER BY employee_count DESC;;

-- ============================================================
-- Query 07: Departments with average salary above 70000
-- Concept: GROUP BY, HAVING, AVG
-- Problem: Which departments have an average salary above 70000?
-- Explanation: HAVING filters groups after aggregation. WHERE cannot be used with AVG directly.
-- Expected output: Only the departments whose group average is above 70000.
-- ============================================================
SELECT d.department_name,
       ROUND(AVG(e.salary), 2) AS average_salary
FROM employees e
INNER JOIN departments d ON d.department_id = e.department_id
GROUP BY d.department_id, d.department_name
HAVING AVG(e.salary) > 70000
ORDER BY average_salary DESC;;

-- ============================================================
-- Query 08: Employees hired between two dates
-- Concept: BETWEEN
-- Problem: Who was hired between 1 January 2024 and 31 December 2025?
-- Explanation: BETWEEN includes both end dates, so it is equivalent to hire_date >= start AND hire_date <= end.
-- Expected output: Employees hired in 2024 or 2025, oldest hire date first.
-- ============================================================
SELECT first_name, last_name, hire_date, designation
FROM employees
WHERE hire_date BETWEEN '2024-01-01' AND '2025-12-31'
ORDER BY hire_date;;

-- ============================================================
-- Query 09: Search employees by name pattern
-- Concept: LIKE
-- Problem: Find employees whose last name contains 'sharma'.
-- Explanation: The % wildcard matches any number of characters. LIKE is case-insensitive with this database collation.
-- Expected output: One or more employees with Sharma in the last name.
-- ============================================================
SELECT first_name, last_name, email, designation
FROM employees
WHERE last_name LIKE '%sharma%'
ORDER BY last_name, first_name;;

-- ============================================================
-- Query 10: Employees in selected departments
-- Concept: IN
-- Problem: List employees who work in Engineering or Finance.
-- Explanation: IN checks a value against a list and is cleaner than several OR conditions.
-- Expected output: The 18 Engineering and Finance employees.
-- ============================================================
SELECT e.first_name, e.last_name, d.department_name, e.salary
FROM employees e
INNER JOIN departments d ON d.department_id = e.department_id
WHERE d.department_name IN ('Engineering', 'Finance')
ORDER BY d.department_name, e.salary DESC;;

-- ============================================================
-- Query 11: All departments with employee totals
-- Concept: LEFT JOIN
-- Problem: Show every department, even a department with no employees.
-- Explanation: LEFT JOIN keeps every row from departments. If no employee matches, the employee columns are NULL and COUNT returns 0.
-- Expected output: All six departments, including any with zero employees.
-- ============================================================
SELECT d.department_name, d.location,
       COUNT(e.employee_id) AS employee_count
FROM departments d
LEFT JOIN employees e ON e.department_id = d.department_id
GROUP BY d.department_id, d.department_name, d.location
ORDER BY d.department_name;;

-- ============================================================
-- Query 12: All employees using RIGHT JOIN
-- Concept: RIGHT JOIN
-- Problem: Show every employee and their department using a RIGHT JOIN.
-- Explanation: RIGHT JOIN keeps all rows from the right table (employees). It is the mirror image of the same LEFT JOIN.
-- Expected output: Ten employees, all with a department because department_id is NOT NULL.
-- ============================================================
SELECT e.employee_id,
       CONCAT(e.first_name, ' ', e.last_name) AS employee_name,
       d.department_name
FROM departments d
RIGHT JOIN employees e ON d.department_id = e.department_id
ORDER BY e.employee_id
LIMIT 10;;

-- ============================================================
-- Query 13: Department and status combinations
-- Concept: CROSS JOIN
-- Problem: List every department with every employment status.
-- Explanation: CROSS JOIN returns every combination of rows from both sides: 6 departments x 3 statuses.
-- Expected output: 18 rows, each department paired with each status.
-- ============================================================
SELECT d.department_name, status_options.status
FROM departments d
CROSS JOIN (
    SELECT 'Active' AS status
    UNION ALL SELECT 'On Leave'
    UNION ALL SELECT 'Inactive'
) AS status_options
ORDER BY d.department_name, status_options.status;;

-- ============================================================
-- Query 14: Union of two employee groups
-- Concept: UNION
-- Problem: Combine Engineering employees and employees earning at least 140000 without duplicates.
-- Explanation: UNION stacks two result sets and removes duplicate rows. The column count and types must match.
-- Expected output: Engineering employees plus any high earners, each employee once.
-- ============================================================
SELECT e.employee_id,
       CONCAT(e.first_name, ' ', e.last_name) AS employee_name,
       'Engineering team' AS source
FROM employees e
INNER JOIN departments d ON d.department_id = e.department_id
WHERE d.department_name = 'Engineering'
UNION
SELECT employee_id,
       CONCAT(first_name, ' ', last_name),
       'High earner'
FROM employees
WHERE salary >= 140000
ORDER BY employee_id;;

-- ============================================================
-- Query 15: Union all counts from two groups
-- Concept: UNION ALL
-- Problem: Show the Engineering headcount and the high-earner count in one result.
-- Explanation: UNION ALL keeps all rows, including duplicates, and is faster than UNION because it does no duplicate check.
-- Expected output: Two labelled count rows.
-- ============================================================
SELECT 'Engineering employees' AS label, COUNT(*) AS total
FROM employees e
INNER JOIN departments d ON d.department_id = e.department_id
WHERE d.department_name = 'Engineering'
UNION ALL
SELECT 'Employees earning 140000 or more', COUNT(*)
FROM employees
WHERE salary >= 140000;;

-- ============================================================
-- Query 16: Employees above the company average salary
-- Concept: Nested subquery
-- Problem: Which employees earn more than the average salary?
-- Explanation: The inner query runs once and returns one number. The outer query compares every salary with that number.
-- Expected output: About half the employees, with the highest salaries first.
-- ============================================================
SELECT first_name, last_name, salary
FROM employees
WHERE salary > (SELECT AVG(salary) FROM employees)
ORDER BY salary DESC;;

-- ============================================================
-- Query 17: Highest-paid employee in each department
-- Concept: Correlated subquery
-- Problem: Who earns the most in each department?
-- Explanation: The subquery references e.department_id from the outer row, so it runs once per employee and finds that department's maximum.
-- Expected output: One highest-paid employee for each department.
-- ============================================================
SELECT d.department_name, e.first_name, e.last_name, e.salary
FROM employees e
INNER JOIN departments d ON d.department_id = e.department_id
WHERE e.salary = (
    SELECT MAX(e2.salary)
    FROM employees e2
    WHERE e2.department_id = e.department_id
)
ORDER BY e.salary DESC;;

-- ============================================================
-- Query 18: Company salary statistics
-- Concept: COUNT, SUM, AVG, MIN, MAX
-- Problem: Show the number of employees and the salary total, average, minimum and maximum.
-- Explanation: All five aggregate functions work on the same single group, so the result is one row.
-- Expected output: One row with five salary statistics for all 54 employees.
-- ============================================================
SELECT COUNT(*) AS employee_count,
       SUM(salary) AS total_payroll,
       ROUND(AVG(salary), 2) AS average_salary,
       MIN(salary) AS lowest_salary,
       MAX(salary) AS highest_salary
FROM employees;;

-- ============================================================
-- Query 19: Group employees into salary bands
-- Concept: CASE statement
-- Problem: How many employees fall into each salary band?
-- Explanation: CASE creates a calculated column. GROUP BY can group on that alias in MySQL.
-- Expected output: Four bands with the number of employees in each.
-- ============================================================
SELECT CASE
           WHEN salary < 40000 THEN 'Below 40000'
           WHEN salary BETWEEN 40000 AND 70000 THEN '40000 - 70000'
           WHEN salary BETWEEN 70001 AND 100000 THEN '70001 - 100000'
           ELSE 'Above 100000'
       END AS salary_band,
       COUNT(*) AS employee_count
FROM employees
GROUP BY salary_band
ORDER BY MIN(salary);;

-- ============================================================
-- Query 20: Department salary summary with a CTE
-- Concept: Common Table Expression (CTE)
-- Problem: Build a readable department salary summary.
-- Explanation: The CTE is a named temporary result. It makes a multi-step query easier to read and can be referenced like a table.
-- Expected output: One row per department, sorted by total salary.
-- ============================================================
WITH department_totals AS (
    SELECT department_id,
           COUNT(*) AS employee_count,
           SUM(salary) AS total_salary,
           AVG(salary) AS average_salary
    FROM employees
    GROUP BY department_id
)
SELECT d.department_name,
       t.employee_count,
       t.total_salary,
       ROUND(t.average_salary, 2) AS average_salary
FROM department_totals t
INNER JOIN departments d ON d.department_id = t.department_id
ORDER BY t.total_salary DESC;;

-- ============================================================
-- Query 21: Number every employee by salary
-- Concept: Window function: ROW_NUMBER
-- Problem: Give each employee a unique position when sorted by salary.
-- Explanation: ROW_NUMBER assigns 1, 2, 3... to each row after sorting. Equal salaries still get different numbers.
-- Expected output: Ten employees with row numbers 1 to 10.
-- ============================================================
SELECT ROW_NUMBER() OVER (ORDER BY salary DESC) AS salary_position,
       CONCAT(first_name, ' ', last_name) AS employee_name,
       salary
FROM employees
ORDER BY salary DESC
LIMIT 10;;

-- ============================================================
-- Query 22: RANK and DENSE_RANK compared
-- Concept: Window functions: RANK, DENSE_RANK
-- Problem: Show the difference between RANK and DENSE_RANK for salaries.
-- Explanation: RANK skips numbers after a tie, while DENSE_RANK does not. With unique salaries both values are the same.
-- Expected output: Fifteen employees with both rank columns.
-- ============================================================
SELECT CONCAT(first_name, ' ', last_name) AS employee_name,
       salary,
       RANK() OVER (ORDER BY salary DESC) AS salary_rank,
       DENSE_RANK() OVER (ORDER BY salary DESC) AS dense_rank_value
FROM employees
ORDER BY salary DESC
LIMIT 15;;

-- ============================================================
-- Query 23: Second-highest distinct salary
-- Concept: Subquery, MAX
-- Problem: What is the second-highest distinct salary?
-- Explanation: The inner query finds the highest salary. The outer MAX looks only at salaries below it, which gives the second-highest.
-- Expected output: One row with the second-highest salary.
-- ============================================================
SELECT MAX(salary) AS second_highest_salary
FROM employees
WHERE salary < (SELECT MAX(salary) FROM employees);;

-- ============================================================
-- Query 24: Third-highest distinct salary
-- Concept: DISTINCT, ORDER BY, LIMIT, OFFSET
-- Problem: What is the third-highest distinct salary?
-- Explanation: DISTINCT removes repeated salaries. The result is sorted, then OFFSET 2 skips the first two and LIMIT 1 takes the next.
-- Expected output: One row with the third-highest distinct salary.
-- ============================================================
SELECT DISTINCT salary AS third_highest_salary
FROM employees
ORDER BY salary DESC
LIMIT 1 OFFSET 2;;

-- ============================================================
-- Query 25: Top earner per department with a CTE
-- Concept: CTE, ROW_NUMBER
-- Problem: Find the top earner in every department using a CTE and a window function.
-- Explanation: PARTITION BY restarts the numbering for each department. Filtering position 1 keeps only the top employee per department.
-- Expected output: Six rows, one top earner for each department.
-- ============================================================
WITH ranked_employees AS (
    SELECT e.employee_id,
           CONCAT(e.first_name, ' ', e.last_name) AS employee_name,
           d.department_name,
           e.salary,
           ROW_NUMBER() OVER (
               PARTITION BY e.department_id
               ORDER BY e.salary DESC, e.employee_id
           ) AS position_in_department
    FROM employees e
    INNER JOIN departments d ON d.department_id = e.department_id
)
SELECT department_name, employee_name, salary
FROM ranked_employees
WHERE position_in_department = 1
ORDER BY salary DESC;;

-- ============================================================
-- Query 26: Salary expenditure by department
-- Concept: INNER JOIN, SUM, GROUP BY
-- Problem: How much does each department cost in monthly salaries?
-- Explanation: The join brings department names to the salary rows. SUM adds all salaries inside each department group.
-- Expected output: Six rows with the monthly salary cost per department.
-- ============================================================
SELECT d.department_name,
       COUNT(e.employee_id) AS employees,
       SUM(e.salary) AS monthly_salary_cost
FROM departments d
INNER JOIN employees e ON e.department_id = d.department_id
GROUP BY d.department_id, d.department_name
ORDER BY monthly_salary_cost DESC;;

-- ============================================================
-- Query 27: Total monthly payroll
-- Concept: SUM, aggregate function
-- Problem: What is the total monthly payroll of the company?
-- Explanation: SUM adds every salary. The WHERE clause leaves out inactive employees.
-- Expected output: One row with the monthly payroll for active and on-leave staff.
-- ============================================================
SELECT SUM(salary) AS total_monthly_payroll
FROM employees
WHERE employment_status <> 'Inactive';;

-- ============================================================
-- Query 28: Employees above their own department average
-- Concept: Correlated subquery
-- Problem: Which employees earn more than the average salary of their department?
-- Explanation: The inner query depends on the current outer row's department. It recalculates the department average for each employee.
-- Expected output: Employees above their department average, with that average shown.
-- ============================================================
SELECT d.department_name,
       e.first_name, e.last_name, e.salary,
       ROUND((
           SELECT AVG(e2.salary)
           FROM employees e2
           WHERE e2.department_id = e.department_id
       ), 2) AS department_average
FROM employees e
INNER JOIN departments d ON d.department_id = e.department_id
WHERE e.salary > (
    SELECT AVG(e2.salary)
    FROM employees e2
    WHERE e2.department_id = e.department_id
)
ORDER BY d.department_name, e.salary DESC;;

-- ============================================================
-- Query 29: Recent hires compared with the latest hire date
-- Concept: Subquery, DATE_SUB
-- Problem: Who joined in the two years before the newest hire?
-- Explanation: The subquery finds the newest hire date. DATE_SUB moves it back two years, then the outer query filters that range.
-- Expected output: Employees hired in the last two years of the sample.
-- ============================================================
SELECT first_name, last_name, hire_date, designation
FROM employees
WHERE hire_date >= DATE_SUB(
    (SELECT MAX(hire_date) FROM employees),
    INTERVAL 2 YEAR
)
ORDER BY hire_date DESC;;

-- ============================================================
-- Query 30: Attendance percentage per employee
-- Concept: LEFT JOIN, CASE, NULLIF
-- Problem: What is the attendance percentage of each employee?
-- Explanation: CASE turns statuses into a count of attended days. NULLIF avoids division by zero when an employee has no rows.
-- Expected output: Twenty employees with their attendance percentage.
-- ============================================================
SELECT e.employee_id,
       CONCAT(e.first_name, ' ', e.last_name) AS employee_name,
       COUNT(a.attendance_id) AS total_days,
       SUM(CASE WHEN a.attendance_status IN ('Present', 'Late') THEN 1 ELSE 0 END) AS attended_days,
       ROUND(
           SUM(CASE WHEN a.attendance_status IN ('Present', 'Late') THEN 1 ELSE 0 END)
           / NULLIF(COUNT(a.attendance_id), 0) * 100, 2
       ) AS attendance_percentage
FROM employees e
LEFT JOIN attendance a ON a.employee_id = e.employee_id
GROUP BY e.employee_id, e.first_name, e.last_name
ORDER BY attendance_percentage DESC
LIMIT 20;;

-- ============================================================
-- Query 31: Attendance count by status
-- Concept: GROUP BY, COUNT
-- Problem: How many attendance records exist for each status?
-- Explanation: The rows are grouped by status, then COUNT counts the rows in each group.
-- Expected output: One row for each of the five attendance statuses.
-- ============================================================
SELECT attendance_status, COUNT(*) AS total_records
FROM attendance
GROUP BY attendance_status
ORDER BY total_records DESC;;

-- ============================================================
-- Query 32: Attendance history for a date range
-- Concept: BETWEEN, INNER JOIN
-- Problem: Show attendance between 1 December 2026 and 7 December 2026.
-- Explanation: BETWEEN filters the date column inclusively. The join adds the employee name.
-- Expected output: Attendance rows for the week, ordered by date.
-- ============================================================
SELECT a.attendance_date,
       CONCAT(e.first_name, ' ', e.last_name) AS employee_name,
       a.check_in, a.check_out, a.attendance_status
FROM attendance a
INNER JOIN employees e ON e.employee_id = a.employee_id
WHERE a.attendance_date BETWEEN '2026-12-01' AND '2026-12-07'
ORDER BY a.attendance_date, employee_name
LIMIT 25;;

-- ============================================================
-- Query 33: Employees with no attendance records
-- Concept: LEFT JOIN, IS NULL
-- Problem: Which employees have never had attendance recorded?
-- Explanation: LEFT JOIN gives NULL attendance columns when no record exists. IS NULL keeps only those employees.
-- Expected output: An empty list in the sample data because every employee has attendance.
-- ============================================================
SELECT e.employee_id, CONCAT(e.first_name, ' ', e.last_name) AS employee_name
FROM employees e
LEFT JOIN attendance a ON a.employee_id = e.employee_id
WHERE a.attendance_id IS NULL
ORDER BY e.employee_id;;

-- ============================================================
-- Query 34: Departments with no employees
-- Concept: LEFT JOIN, IS NULL
-- Problem: Are there any empty departments?
-- Explanation: The LEFT JOIN keeps all departments. The NULL check finds departments that have no matching employee.
-- Expected output: An empty list because all six departments have employees.
-- ============================================================
SELECT d.department_id, d.department_name
FROM departments d
LEFT JOIN employees e ON e.department_id = d.department_id
WHERE e.employee_id IS NULL
ORDER BY d.department_id;;

-- ============================================================
-- Query 35: Salary change history with employee names
-- Concept: INNER JOIN, ORDER BY
-- Problem: Show every recorded salary change with the employee name.
-- Explanation: The join adds the employee name. The difference between the two salary columns shows the raise amount.
-- Expected output: Twenty most recent salary changes.
-- ============================================================
SELECT sh.salary_id,
       CONCAT(e.first_name, ' ', e.last_name) AS employee_name,
       sh.previous_salary,
       sh.updated_salary,
       sh.updated_salary - sh.previous_salary AS increase_amount,
       sh.effective_date
FROM salary_history sh
INNER JOIN employees e ON e.employee_id = sh.employee_id
ORDER BY sh.effective_date DESC, sh.salary_id DESC
LIMIT 20;;

-- ============================================================
-- Query 36: Average raise percentage
-- Concept: AVG, arithmetic expression
-- Problem: What is the average salary increase percentage?
-- Explanation: Each row's raise percentage is calculated first, then AVG averages those values.
-- Expected output: One row with the number of changes and the average raise percentage.
-- ============================================================
SELECT COUNT(*) AS recorded_changes,
       ROUND(AVG((updated_salary - previous_salary) / previous_salary * 100), 2)
           AS average_raise_percentage
FROM salary_history;;

-- ============================================================
-- Query 37: Employees earning 1.5 times the company average
-- Concept: Subquery, AVG
-- Problem: Who earns more than 1.5 times the company average salary?
-- Explanation: The subquery calculates the threshold once. The outer query returns employees above that threshold.
-- Expected output: A short list of very high earners.
-- ============================================================
SELECT first_name, last_name, designation, salary
FROM employees
WHERE salary > (SELECT AVG(salary) * 1.5 FROM employees)
ORDER BY salary DESC;;

-- ============================================================
-- Query 38: Departments with payroll above 700000
-- Concept: HAVING
-- Problem: Which departments have a monthly salary bill above 700000?
-- Explanation: HAVING filters the grouped totals, while WHERE would filter rows before grouping.
-- Expected output: Only departments whose total salary is above 700000.
-- ============================================================
SELECT d.department_name, SUM(e.salary) AS monthly_payroll
FROM departments d
INNER JOIN employees e ON e.department_id = d.department_id
GROUP BY d.department_id, d.department_name
HAVING SUM(e.salary) > 700000
ORDER BY monthly_payroll DESC;;

-- ============================================================
-- Query 39: Years of service for each employee
-- Concept: TIMESTAMPDIFF
-- Problem: How many years has each employee worked here?
-- Explanation: TIMESTAMPDIFF returns the complete years between the hire date and today.
-- Expected output: Fifteen employees with the longest service first.
-- ============================================================
SELECT CONCAT(first_name, ' ', last_name) AS employee_name,
       hire_date,
       TIMESTAMPDIFF(YEAR, hire_date, CURDATE()) AS years_of_service
FROM employees
ORDER BY years_of_service DESC, employee_name
LIMIT 15;;

-- ============================================================
-- Query 40: Employee count by gender
-- Concept: GROUP BY
-- Problem: How many employees are in each gender group?
-- Explanation: GROUP BY creates one group per gender value and COUNT counts each group.
-- Expected output: One row per gender value present in the data (Male and Female in the sample).
-- ============================================================
SELECT gender, COUNT(*) AS employee_count
FROM employees
GROUP BY gender
ORDER BY employee_count DESC;;

-- ============================================================
-- Query 41: Query the employee details view
-- Concept: VIEW
-- Problem: Read employee data from a reusable database view.
-- Explanation: A view stores a SELECT query. The application can read it like a table and the join logic stays in one place.
-- Expected output: Ten highly paid employees with department names.
-- ============================================================
SELECT employee_id, full_name, department_name, designation, salary
FROM vw_employee_details
ORDER BY salary DESC
LIMIT 10;;

-- ============================================================
-- Query 42: Query the department summary view
-- Concept: VIEW
-- Problem: Use the department summary view to compare departments.
-- Explanation: vw_department_summary already contains the GROUP BY and joins, so this query stays simple.
-- Expected output: Six departments with headcount and salary totals.
-- ============================================================
SELECT department_name, employee_count, total_salary, average_salary
FROM vw_department_summary
ORDER BY total_salary DESC;;

-- ============================================================
-- Query 43: Call a stored procedure for payroll
-- Concept: STORED PROCEDURE
-- Problem: Get the payroll for Engineering with a stored procedure.
-- Explanation: The procedure takes a department id and returns that department's payroll. The SQL stays on the server.
-- Expected output: One row: Engineering, 9 employees, total payroll and average salary.
-- ============================================================
CALL sp_department_payroll(1);;

-- ============================================================
-- Query 44: Call a stored procedure for attendance
-- Concept: STORED PROCEDURE
-- Problem: Get the attendance percentage for employee 1.
-- Explanation: The procedure calculates the attended-day ratio inside the database.
-- Expected output: One row with employee 1's total days and attendance percentage.
-- ============================================================
CALL sp_attendance_percentage(1);;

-- ============================================================
-- Query 45: Running payroll total inside each department
-- Concept: Window function, SUM OVER
-- Problem: Show a running total of salaries inside each department.
-- Explanation: SUM(...) OVER keeps every row and adds a running total. PARTITION BY restarts the total for each department.
-- Expected output: Twenty rows with a running department payroll and salary share.
-- ============================================================
SELECT d.department_name,
       CONCAT(e.first_name, ' ', e.last_name) AS employee_name,
       e.salary,
       SUM(e.salary) OVER (
           PARTITION BY e.department_id
           ORDER BY e.salary DESC, e.employee_id
       ) AS running_department_total,
       ROUND(
           100 * e.salary / SUM(e.salary) OVER (PARTITION BY e.department_id), 2
       ) AS percent_of_department
FROM employees e
INNER JOIN departments d ON d.department_id = e.department_id
ORDER BY d.department_name, e.salary DESC
LIMIT 20;;

-- ============================================================
-- Query 46: Hires and average salary by year
-- Concept: YEAR, GROUP BY
-- Problem: How many employees were hired each year, and at what average salary?
-- Explanation: YEAR extracts the year from the date. The query groups by that calculated year.
-- Expected output: One row per hire year from 2019 to 2026.
-- ============================================================
SELECT YEAR(hire_date) AS hire_year,
       COUNT(*) AS employees_hired,
       ROUND(AVG(salary), 2) AS average_salary
FROM employees
GROUP BY YEAR(hire_date)
ORDER BY hire_year;;

-- ============================================================
-- Query 47: Insert a new employee
-- Concept: INSERT
-- Problem: Add one employee inside a transaction.
-- Explanation: INSERT adds one row. The transaction makes the change permanent only when COMMIT runs. This is an example and is not executed from the browser.
-- Expected output: One new employee row. The run button is disabled for write queries.
-- ============================================================
-- Write/DDL example only. It is commented out so this file
-- can be executed without changing the demo data.
-- START TRANSACTION;
--
-- INSERT INTO employees
--     (first_name, last_name, email, phone, gender, hire_date,
--      department_id, designation, salary, employment_status)
-- VALUES
--     ('Nisha', 'Rao', 'nisha.rao@company.com', '9876500011', 'Female',
--      '2026-12-01', 1, 'Software Engineer', 72000.00, 'Active');
--
-- COMMIT;

-- ============================================================
-- Query 48: Update a salary and let the trigger log it
-- Concept: UPDATE, TRIGGER
-- Problem: Give employee 1 a raise and keep a salary history record.
-- Explanation: UPDATE changes the salary. The trigger on employees inserts a salary_history row, so the history is never forgotten.
-- Expected output: The employee salary changes and one new salary history row exists.
-- ============================================================
-- Write/DDL example only. It is commented out so this file
-- can be executed without changing the demo data.
-- START TRANSACTION;
--
-- UPDATE employees
-- SET salary = 95000.00
-- WHERE employee_id = 1;
--
-- -- The BEFORE UPDATE trigger writes the old and new salary
-- -- into salary_history automatically.
-- COMMIT;
--
-- SELECT * FROM salary_history WHERE employee_id = 1 ORDER BY salary_id DESC;

-- ============================================================
-- Query 49: Delete an employee inside a transaction
-- Concept: DELETE, ROLLBACK
-- Problem: Delete an employee safely, with a rollback example.
-- Explanation: DELETE removes rows. ROLLBACK cancels the whole transaction. The foreign keys cascade attendance and salary history.
-- Expected output: 0 rows deleted and a safe rollback. Not runnable from the browser.
-- ============================================================
-- Write/DDL example only. It is commented out so this file
-- can be executed without changing the demo data.
-- START TRANSACTION;
--
-- DELETE FROM employees
-- WHERE employee_id = 1000;
--
-- -- The employee does not exist, so 0 rows are deleted.
-- -- ROLLBACK proves that the transaction can be undone.
-- ROLLBACK;

-- ============================================================
-- Query 50: Change a table with ALTER TABLE
-- Concept: ALTER TABLE
-- Problem: Add a column to employees without losing data.
-- Explanation: ALTER TABLE changes an existing table. Existing rows keep their data and the new column starts as NULL.
-- Expected output: The employees table has a new date_of_birth column.
-- ============================================================
-- Write/DDL example only. It is commented out so this file
-- can be executed without changing the demo data.
-- ALTER TABLE employees
-- ADD COLUMN date_of_birth DATE NULL AFTER phone;

-- ============================================================
-- Query 51: Create the salary history trigger
-- Concept: TRIGGER
-- Problem: Automatically save every salary change.
-- Explanation: The trigger runs before each employee update. It compares the old and new salary and writes a history row only when the salary changed.
-- Expected output: The trigger is created and runs on every salary update. Shown for learning only.
-- ============================================================
-- Write/DDL example only. It is commented out so this file
-- can be executed without changing the demo data.
-- DELIMITER //
--
-- CREATE TRIGGER trg_employees_salary_history
-- BEFORE UPDATE ON employees
-- FOR EACH ROW
-- BEGIN
--     IF NEW.salary <> OLD.salary THEN
--         INSERT INTO salary_history
--             (employee_id, previous_salary, updated_salary, effective_date)
--         VALUES
--             (OLD.employee_id, OLD.salary, NEW.salary, CURDATE());
--     END IF;
-- END //
--
-- DELIMITER ;

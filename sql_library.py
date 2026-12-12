"""The SQL Query Library shown in the browser.

Each entry has a title, the SQL concept, a problem statement, the SQL,
an explanation and the expected output. Only entries marked runnable
can be executed, and the run endpoint never accepts SQL from the client.
"""

QUERIES = [
    {
        "id": 1,
        "category": "Employees",
        "title": "Count all employees",
        "concept": "COUNT, aggregate function",
        "problem": "How many employees are in the company?",
        "sql": """SELECT COUNT(*) AS total_employees
FROM employees;""",
        "explanation": "COUNT(*) counts every row in the employees table.",
        "expected": "One row with total_employees = 54 for the sample data.",
        "runnable": True,
    },
    {
        "id": 2,
        "category": "Employees",
        "title": "Employee list with department names",
        "concept": "INNER JOIN",
        "problem": "Show each employee with the name of their department.",
        "sql": """SELECT e.employee_id,
       CONCAT(e.first_name, ' ', e.last_name) AS employee_name,
       e.designation,
       d.department_name,
       e.salary
FROM employees e
INNER JOIN departments d ON d.department_id = e.department_id
ORDER BY e.employee_id
LIMIT 10;""",
        "explanation": "INNER JOIN keeps only rows where the department_id matches in both tables. The first ten employees are returned.",
        "expected": "Ten employees, each with a matching department name.",
        "runnable": True,
    },
    {
        "id": 3,
        "category": "Salary",
        "title": "Employees earning more than 100000",
        "concept": "WHERE",
        "problem": "Which employees have a salary above 100000?",
        "sql": """SELECT first_name, last_name, designation, salary
FROM employees
WHERE salary > 100000
ORDER BY salary DESC;""",
        "explanation": "WHERE filters single rows before grouping. Only rows with salary greater than 100000 remain.",
        "expected": "A list of high earners, highest salary first.",
        "runnable": True,
    },
    {
        "id": 4,
        "category": "Employees",
        "title": "Distinct designations",
        "concept": "DISTINCT",
        "problem": "Which job titles exist in the company?",
        "sql": """SELECT DISTINCT designation
FROM employees
ORDER BY designation;""",
        "explanation": "DISTINCT removes duplicate values, so each job title appears once.",
        "expected": "One row per unique designation, sorted alphabetically.",
        "runnable": True,
    },
    {
        "id": 5,
        "category": "Salary",
        "title": "Top five highest-paid employees",
        "concept": "ORDER BY, LIMIT",
        "problem": "Who are the five highest-paid employees?",
        "sql": """SELECT first_name, last_name, designation, salary
FROM employees
ORDER BY salary DESC
LIMIT 5;""",
        "explanation": "ORDER BY salary DESC sorts from highest to lowest. LIMIT 5 keeps only the first five rows.",
        "expected": "Five rows, starting with the highest salary.",
        "runnable": True,
    },
    {
        "id": 6,
        "category": "Departments",
        "title": "Employee count per department",
        "concept": "GROUP BY, COUNT",
        "problem": "How many employees work in each department?",
        "sql": """SELECT d.department_name,
       COUNT(e.employee_id) AS employee_count
FROM departments d
LEFT JOIN employees e ON e.department_id = d.department_id
GROUP BY d.department_id, d.department_name
ORDER BY employee_count DESC;""",
        "explanation": "GROUP BY creates one group per department. COUNT counts the employees in each group. LEFT JOIN also shows empty departments.",
        "expected": "Six rows, one per department, with 9 employees each in this sample.",
        "runnable": True,
    },
    {
        "id": 7,
        "category": "Salary",
        "title": "Departments with average salary above 70000",
        "concept": "GROUP BY, HAVING, AVG",
        "problem": "Which departments have an average salary above 70000?",
        "sql": """SELECT d.department_name,
       ROUND(AVG(e.salary), 2) AS average_salary
FROM employees e
INNER JOIN departments d ON d.department_id = e.department_id
GROUP BY d.department_id, d.department_name
HAVING AVG(e.salary) > 70000
ORDER BY average_salary DESC;""",
        "explanation": "HAVING filters groups after aggregation. WHERE cannot be used with AVG directly.",
        "expected": "Only the departments whose group average is above 70000.",
        "runnable": True,
    },
    {
        "id": 8,
        "category": "Employees",
        "title": "Employees hired between two dates",
        "concept": "BETWEEN",
        "problem": "Who was hired between 1 January 2024 and 31 December 2025?",
        "sql": """SELECT first_name, last_name, hire_date, designation
FROM employees
WHERE hire_date BETWEEN '2024-01-01' AND '2025-12-31'
ORDER BY hire_date;""",
        "explanation": "BETWEEN includes both end dates, so it is equivalent to hire_date >= start AND hire_date <= end.",
        "expected": "Employees hired in 2024 or 2025, oldest hire date first.",
        "runnable": True,
    },
    {
        "id": 9,
        "category": "Employees",
        "title": "Search employees by name pattern",
        "concept": "LIKE",
        "problem": "Find employees whose last name contains 'sharma'.",
        "sql": """SELECT first_name, last_name, email, designation
FROM employees
WHERE last_name LIKE '%sharma%'
ORDER BY last_name, first_name;""",
        "explanation": "The % wildcard matches any number of characters. LIKE is case-insensitive with this database collation.",
        "expected": "One or more employees with Sharma in the last name.",
        "runnable": True,
    },
    {
        "id": 10,
        "category": "Departments",
        "title": "Employees in selected departments",
        "concept": "IN",
        "problem": "List employees who work in Engineering or Finance.",
        "sql": """SELECT e.first_name, e.last_name, d.department_name, e.salary
FROM employees e
INNER JOIN departments d ON d.department_id = e.department_id
WHERE d.department_name IN ('Engineering', 'Finance')
ORDER BY d.department_name, e.salary DESC;""",
        "explanation": "IN checks a value against a list and is cleaner than several OR conditions.",
        "expected": "The 18 Engineering and Finance employees.",
        "runnable": True,
    },
    {
        "id": 11,
        "category": "Departments",
        "title": "All departments with employee totals",
        "concept": "LEFT JOIN",
        "problem": "Show every department, even a department with no employees.",
        "sql": """SELECT d.department_name, d.location,
       COUNT(e.employee_id) AS employee_count
FROM departments d
LEFT JOIN employees e ON e.department_id = d.department_id
GROUP BY d.department_id, d.department_name, d.location
ORDER BY d.department_name;""",
        "explanation": "LEFT JOIN keeps every row from departments. If no employee matches, the employee columns are NULL and COUNT returns 0.",
        "expected": "All six departments, including any with zero employees.",
        "runnable": True,
    },
    {
        "id": 12,
        "category": "Employees",
        "title": "All employees using RIGHT JOIN",
        "concept": "RIGHT JOIN",
        "problem": "Show every employee and their department using a RIGHT JOIN.",
        "sql": """SELECT e.employee_id,
       CONCAT(e.first_name, ' ', e.last_name) AS employee_name,
       d.department_name
FROM departments d
RIGHT JOIN employees e ON d.department_id = e.department_id
ORDER BY e.employee_id
LIMIT 10;""",
        "explanation": "RIGHT JOIN keeps all rows from the right table (employees). It is the mirror image of the same LEFT JOIN.",
        "expected": "Ten employees, all with a department because department_id is NOT NULL.",
        "runnable": True,
    },
    {
        "id": 13,
        "category": "Departments",
        "title": "Department and status combinations",
        "concept": "CROSS JOIN",
        "problem": "List every department with every employment status.",
        "sql": """SELECT d.department_name, status_options.status
FROM departments d
CROSS JOIN (
    SELECT 'Active' AS status
    UNION ALL SELECT 'On Leave'
    UNION ALL SELECT 'Inactive'
) AS status_options
ORDER BY d.department_name, status_options.status;""",
        "explanation": "CROSS JOIN returns every combination of rows from both sides: 6 departments x 3 statuses.",
        "expected": "18 rows, each department paired with each status.",
        "runnable": True,
    },
    {
        "id": 14,
        "category": "Advanced",
        "title": "Union of two employee groups",
        "concept": "UNION",
        "problem": "Combine Engineering employees and employees earning at least 140000 without duplicates.",
        "sql": """SELECT e.employee_id,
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
ORDER BY employee_id;""",
        "explanation": "UNION stacks two result sets and removes duplicate rows. The column count and types must match.",
        "expected": "Engineering employees plus any high earners, each employee once.",
        "runnable": True,
    },
    {
        "id": 15,
        "category": "Advanced",
        "title": "Union all counts from two groups",
        "concept": "UNION ALL",
        "problem": "Show the Engineering headcount and the high-earner count in one result.",
        "sql": """SELECT 'Engineering employees' AS label, COUNT(*) AS total
FROM employees e
INNER JOIN departments d ON d.department_id = e.department_id
WHERE d.department_name = 'Engineering'
UNION ALL
SELECT 'Employees earning 140000 or more', COUNT(*)
FROM employees
WHERE salary >= 140000;""",
        "explanation": "UNION ALL keeps all rows, including duplicates, and is faster than UNION because it does no duplicate check.",
        "expected": "Two labelled count rows.",
        "runnable": True,
    },
    {
        "id": 16,
        "category": "Salary",
        "title": "Employees above the company average salary",
        "concept": "Nested subquery",
        "problem": "Which employees earn more than the average salary?",
        "sql": """SELECT first_name, last_name, salary
FROM employees
WHERE salary > (SELECT AVG(salary) FROM employees)
ORDER BY salary DESC;""",
        "explanation": "The inner query runs once and returns one number. The outer query compares every salary with that number.",
        "expected": "About half the employees, with the highest salaries first.",
        "runnable": True,
    },
    {
        "id": 17,
        "category": "Salary",
        "title": "Highest-paid employee in each department",
        "concept": "Correlated subquery",
        "problem": "Who earns the most in each department?",
        "sql": """SELECT d.department_name, e.first_name, e.last_name, e.salary
FROM employees e
INNER JOIN departments d ON d.department_id = e.department_id
WHERE e.salary = (
    SELECT MAX(e2.salary)
    FROM employees e2
    WHERE e2.department_id = e.department_id
)
ORDER BY e.salary DESC;""",
        "explanation": "The subquery references e.department_id from the outer row, so it runs once per employee and finds that department's maximum.",
        "expected": "One highest-paid employee for each department.",
        "runnable": True,
    },
    {
        "id": 18,
        "category": "Salary",
        "title": "Company salary statistics",
        "concept": "COUNT, SUM, AVG, MIN, MAX",
        "problem": "Show the number of employees and the salary total, average, minimum and maximum.",
        "sql": """SELECT COUNT(*) AS employee_count,
       SUM(salary) AS total_payroll,
       ROUND(AVG(salary), 2) AS average_salary,
       MIN(salary) AS lowest_salary,
       MAX(salary) AS highest_salary
FROM employees;""",
        "explanation": "All five aggregate functions work on the same single group, so the result is one row.",
        "expected": "One row with five salary statistics for all 54 employees.",
        "runnable": True,
    },
    {
        "id": 19,
        "category": "Salary",
        "title": "Group employees into salary bands",
        "concept": "CASE statement",
        "problem": "How many employees fall into each salary band?",
        "sql": """SELECT CASE
           WHEN salary < 40000 THEN 'Below 40000'
           WHEN salary BETWEEN 40000 AND 70000 THEN '40000 - 70000'
           WHEN salary BETWEEN 70001 AND 100000 THEN '70001 - 100000'
           ELSE 'Above 100000'
       END AS salary_band,
       COUNT(*) AS employee_count
FROM employees
GROUP BY salary_band
ORDER BY MIN(salary);""",
        "explanation": "CASE creates a calculated column. GROUP BY can group on that alias in MySQL.",
        "expected": "Four bands with the number of employees in each.",
        "runnable": True,
    },
    {
        "id": 20,
        "category": "Departments",
        "title": "Department salary summary with a CTE",
        "concept": "Common Table Expression (CTE)",
        "problem": "Build a readable department salary summary.",
        "sql": """WITH department_totals AS (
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
ORDER BY t.total_salary DESC;""",
        "explanation": "The CTE is a named temporary result. It makes a multi-step query easier to read and can be referenced like a table.",
        "expected": "One row per department, sorted by total salary.",
        "runnable": True,
    },
    {
        "id": 21,
        "category": "Salary",
        "title": "Number every employee by salary",
        "concept": "Window function: ROW_NUMBER",
        "problem": "Give each employee a unique position when sorted by salary.",
        "sql": """SELECT ROW_NUMBER() OVER (ORDER BY salary DESC) AS salary_position,
       CONCAT(first_name, ' ', last_name) AS employee_name,
       salary
FROM employees
ORDER BY salary DESC
LIMIT 10;""",
        "explanation": "ROW_NUMBER assigns 1, 2, 3... to each row after sorting. Equal salaries still get different numbers.",
        "expected": "Ten employees with row numbers 1 to 10.",
        "runnable": True,
    },
    {
        "id": 22,
        "category": "Salary",
        "title": "RANK and DENSE_RANK compared",
        "concept": "Window functions: RANK, DENSE_RANK",
        "problem": "Show the difference between RANK and DENSE_RANK for salaries.",
        "sql": """SELECT CONCAT(first_name, ' ', last_name) AS employee_name,
       salary,
       RANK() OVER (ORDER BY salary DESC) AS salary_rank,
       DENSE_RANK() OVER (ORDER BY salary DESC) AS dense_rank_value
FROM employees
ORDER BY salary DESC
LIMIT 15;""",
        "explanation": "RANK skips numbers after a tie, while DENSE_RANK does not. With unique salaries both values are the same.",
        "expected": "Fifteen employees with both rank columns.",
        "runnable": True,
    },
    {
        "id": 23,
        "category": "Salary",
        "title": "Second-highest distinct salary",
        "concept": "Subquery, MAX",
        "problem": "What is the second-highest distinct salary?",
        "sql": """SELECT MAX(salary) AS second_highest_salary
FROM employees
WHERE salary < (SELECT MAX(salary) FROM employees);""",
        "explanation": "The inner query finds the highest salary. The outer MAX looks only at salaries below it, which gives the second-highest.",
        "expected": "One row with the second-highest salary.",
        "runnable": True,
    },
    {
        "id": 24,
        "category": "Salary",
        "title": "Third-highest distinct salary",
        "concept": "DISTINCT, ORDER BY, LIMIT, OFFSET",
        "problem": "What is the third-highest distinct salary?",
        "sql": """SELECT DISTINCT salary AS third_highest_salary
FROM employees
ORDER BY salary DESC
LIMIT 1 OFFSET 2;""",
        "explanation": "DISTINCT removes repeated salaries. The result is sorted, then OFFSET 2 skips the first two and LIMIT 1 takes the next.",
        "expected": "One row with the third-highest distinct salary.",
        "runnable": True,
    },
    {
        "id": 25,
        "category": "Salary",
        "title": "Top earner per department with a CTE",
        "concept": "CTE, ROW_NUMBER",
        "problem": "Find the top earner in every department using a CTE and a window function.",
        "sql": """WITH ranked_employees AS (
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
ORDER BY salary DESC;""",
        "explanation": "PARTITION BY restarts the numbering for each department. Filtering position 1 keeps only the top employee per department.",
        "expected": "Six rows, one top earner for each department.",
        "runnable": True,
    },
    {
        "id": 26,
        "category": "Departments",
        "title": "Salary expenditure by department",
        "concept": "INNER JOIN, SUM, GROUP BY",
        "problem": "How much does each department cost in monthly salaries?",
        "sql": """SELECT d.department_name,
       COUNT(e.employee_id) AS employees,
       SUM(e.salary) AS monthly_salary_cost
FROM departments d
INNER JOIN employees e ON e.department_id = d.department_id
GROUP BY d.department_id, d.department_name
ORDER BY monthly_salary_cost DESC;""",
        "explanation": "The join brings department names to the salary rows. SUM adds all salaries inside each department group.",
        "expected": "Six rows with the monthly salary cost per department.",
        "runnable": True,
    },
    {
        "id": 27,
        "category": "Salary",
        "title": "Total monthly payroll",
        "concept": "SUM, aggregate function",
        "problem": "What is the total monthly payroll of the company?",
        "sql": """SELECT SUM(salary) AS total_monthly_payroll
FROM employees
WHERE employment_status <> 'Inactive';""",
        "explanation": "SUM adds every salary. The WHERE clause leaves out inactive employees.",
        "expected": "One row with the monthly payroll for active and on-leave staff.",
        "runnable": True,
    },
    {
        "id": 28,
        "category": "Salary",
        "title": "Employees above their own department average",
        "concept": "Correlated subquery",
        "problem": "Which employees earn more than the average salary of their department?",
        "sql": """SELECT d.department_name,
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
ORDER BY d.department_name, e.salary DESC;""",
        "explanation": "The inner query depends on the current outer row's department. It recalculates the department average for each employee.",
        "expected": "Employees above their department average, with that average shown.",
        "runnable": True,
    },
    {
        "id": 29,
        "category": "Employees",
        "title": "Recent hires compared with the latest hire date",
        "concept": "Subquery, DATE_SUB",
        "problem": "Who joined in the two years before the newest hire?",
        "sql": """SELECT first_name, last_name, hire_date, designation
FROM employees
WHERE hire_date >= DATE_SUB(
    (SELECT MAX(hire_date) FROM employees),
    INTERVAL 2 YEAR
)
ORDER BY hire_date DESC;""",
        "explanation": "The subquery finds the newest hire date. DATE_SUB moves it back two years, then the outer query filters that range.",
        "expected": "Employees hired in the last two years of the sample.",
        "runnable": True,
    },
    {
        "id": 30,
        "category": "Attendance",
        "title": "Attendance percentage per employee",
        "concept": "LEFT JOIN, CASE, NULLIF",
        "problem": "What is the attendance percentage of each employee?",
        "sql": """SELECT e.employee_id,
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
LIMIT 20;""",
        "explanation": "CASE turns statuses into a count of attended days. NULLIF avoids division by zero when an employee has no rows.",
        "expected": "Twenty employees with their attendance percentage.",
        "runnable": True,
    },
    {
        "id": 31,
        "category": "Attendance",
        "title": "Attendance count by status",
        "concept": "GROUP BY, COUNT",
        "problem": "How many attendance records exist for each status?",
        "sql": """SELECT attendance_status, COUNT(*) AS total_records
FROM attendance
GROUP BY attendance_status
ORDER BY total_records DESC;""",
        "explanation": "The rows are grouped by status, then COUNT counts the rows in each group.",
        "expected": "One row for each of the five attendance statuses.",
        "runnable": True,
    },
    {
        "id": 32,
        "category": "Attendance",
        "title": "Attendance history for a date range",
        "concept": "BETWEEN, INNER JOIN",
        "problem": "Show attendance between 1 December 2026 and 7 December 2026.",
        "sql": """SELECT a.attendance_date,
       CONCAT(e.first_name, ' ', e.last_name) AS employee_name,
       a.check_in, a.check_out, a.attendance_status
FROM attendance a
INNER JOIN employees e ON e.employee_id = a.employee_id
WHERE a.attendance_date BETWEEN '2026-12-01' AND '2026-12-07'
ORDER BY a.attendance_date, employee_name
LIMIT 25;""",
        "explanation": "BETWEEN filters the date column inclusively. The join adds the employee name.",
        "expected": "Attendance rows for the week, ordered by date.",
        "runnable": True,
    },
    {
        "id": 33,
        "category": "Attendance",
        "title": "Employees with no attendance records",
        "concept": "LEFT JOIN, IS NULL",
        "problem": "Which employees have never had attendance recorded?",
        "sql": """SELECT e.employee_id, CONCAT(e.first_name, ' ', e.last_name) AS employee_name
FROM employees e
LEFT JOIN attendance a ON a.employee_id = e.employee_id
WHERE a.attendance_id IS NULL
ORDER BY e.employee_id;""",
        "explanation": "LEFT JOIN gives NULL attendance columns when no record exists. IS NULL keeps only those employees.",
        "expected": "An empty list in the sample data because every employee has attendance.",
        "runnable": True,
    },
    {
        "id": 34,
        "category": "Departments",
        "title": "Departments with no employees",
        "concept": "LEFT JOIN, IS NULL",
        "problem": "Are there any empty departments?",
        "sql": """SELECT d.department_id, d.department_name
FROM departments d
LEFT JOIN employees e ON e.department_id = d.department_id
WHERE e.employee_id IS NULL
ORDER BY d.department_id;""",
        "explanation": "The LEFT JOIN keeps all departments. The NULL check finds departments that have no matching employee.",
        "expected": "An empty list because all six departments have employees.",
        "runnable": True,
    },
    {
        "id": 35,
        "category": "Salary",
        "title": "Salary change history with employee names",
        "concept": "INNER JOIN, ORDER BY",
        "problem": "Show every recorded salary change with the employee name.",
        "sql": """SELECT sh.salary_id,
       CONCAT(e.first_name, ' ', e.last_name) AS employee_name,
       sh.previous_salary,
       sh.updated_salary,
       sh.updated_salary - sh.previous_salary AS increase_amount,
       sh.effective_date
FROM salary_history sh
INNER JOIN employees e ON e.employee_id = sh.employee_id
ORDER BY sh.effective_date DESC, sh.salary_id DESC
LIMIT 20;""",
        "explanation": "The join adds the employee name. The difference between the two salary columns shows the raise amount.",
        "expected": "Twenty most recent salary changes.",
        "runnable": True,
    },
    {
        "id": 36,
        "category": "Salary",
        "title": "Average raise percentage",
        "concept": "AVG, arithmetic expression",
        "problem": "What is the average salary increase percentage?",
        "sql": """SELECT COUNT(*) AS recorded_changes,
       ROUND(AVG((updated_salary - previous_salary) / previous_salary * 100), 2)
           AS average_raise_percentage
FROM salary_history;""",
        "explanation": "Each row's raise percentage is calculated first, then AVG averages those values.",
        "expected": "One row with the number of changes and the average raise percentage.",
        "runnable": True,
    },
    {
        "id": 37,
        "category": "Salary",
        "title": "Employees earning 1.5 times the company average",
        "concept": "Subquery, AVG",
        "problem": "Who earns more than 1.5 times the company average salary?",
        "sql": """SELECT first_name, last_name, designation, salary
FROM employees
WHERE salary > (SELECT AVG(salary) * 1.5 FROM employees)
ORDER BY salary DESC;""",
        "explanation": "The subquery calculates the threshold once. The outer query returns employees above that threshold.",
        "expected": "A short list of very high earners.",
        "runnable": True,
    },
    {
        "id": 38,
        "category": "Departments",
        "title": "Departments with payroll above 700000",
        "concept": "HAVING",
        "problem": "Which departments have a monthly salary bill above 700000?",
        "sql": """SELECT d.department_name, SUM(e.salary) AS monthly_payroll
FROM departments d
INNER JOIN employees e ON e.department_id = d.department_id
GROUP BY d.department_id, d.department_name
HAVING SUM(e.salary) > 700000
ORDER BY monthly_payroll DESC;""",
        "explanation": "HAVING filters the grouped totals, while WHERE would filter rows before grouping.",
        "expected": "Only departments whose total salary is above 700000.",
        "runnable": True,
    },
    {
        "id": 39,
        "category": "Employees",
        "title": "Years of service for each employee",
        "concept": "TIMESTAMPDIFF",
        "problem": "How many years has each employee worked here?",
        "sql": """SELECT CONCAT(first_name, ' ', last_name) AS employee_name,
       hire_date,
       TIMESTAMPDIFF(YEAR, hire_date, CURDATE()) AS years_of_service
FROM employees
ORDER BY years_of_service DESC, employee_name
LIMIT 15;""",
        "explanation": "TIMESTAMPDIFF returns the complete years between the hire date and today.",
        "expected": "Fifteen employees with the longest service first.",
        "runnable": True,
    },
    {
        "id": 40,
        "category": "Employees",
        "title": "Employee count by gender",
        "concept": "GROUP BY",
        "problem": "How many employees are in each gender group?",
        "sql": """SELECT gender, COUNT(*) AS employee_count
FROM employees
GROUP BY gender
ORDER BY employee_count DESC;""",
        "explanation": "GROUP BY creates one group per gender value and COUNT counts each group.",
        "expected": "One row per gender value present in the data (Male and Female in the sample).",
        "runnable": True,
    },
    {
        "id": 41,
        "category": "Advanced",
        "title": "Query the employee details view",
        "concept": "VIEW",
        "problem": "Read employee data from a reusable database view.",
        "sql": """SELECT employee_id, full_name, department_name, designation, salary
FROM vw_employee_details
ORDER BY salary DESC
LIMIT 10;""",
        "explanation": "A view stores a SELECT query. The application can read it like a table and the join logic stays in one place.",
        "expected": "Ten highly paid employees with department names.",
        "runnable": True,
    },
    {
        "id": 42,
        "category": "Advanced",
        "title": "Query the department summary view",
        "concept": "VIEW",
        "problem": "Use the department summary view to compare departments.",
        "sql": """SELECT department_name, employee_count, total_salary, average_salary
FROM vw_department_summary
ORDER BY total_salary DESC;""",
        "explanation": "vw_department_summary already contains the GROUP BY and joins, so this query stays simple.",
        "expected": "Six departments with headcount and salary totals.",
        "runnable": True,
    },
    {
        "id": 43,
        "category": "Advanced",
        "title": "Call a stored procedure for payroll",
        "concept": "STORED PROCEDURE",
        "problem": "Get the payroll for Engineering with a stored procedure.",
        "sql": """CALL sp_department_payroll(1);""",
        "explanation": "The procedure takes a department id and returns that department's payroll. The SQL stays on the server.",
        "expected": "One row: Engineering, 9 employees, total payroll and average salary.",
        "runnable": True,
    },
    {
        "id": 44,
        "category": "Advanced",
        "title": "Call a stored procedure for attendance",
        "concept": "STORED PROCEDURE",
        "problem": "Get the attendance percentage for employee 1.",
        "sql": """CALL sp_attendance_percentage(1);""",
        "explanation": "The procedure calculates the attended-day ratio inside the database.",
        "expected": "One row with employee 1's total days and attendance percentage.",
        "runnable": True,
    },
    {
        "id": 45,
        "category": "Advanced",
        "title": "Running payroll total inside each department",
        "concept": "Window function, SUM OVER",
        "problem": "Show a running total of salaries inside each department.",
        "sql": """SELECT d.department_name,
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
LIMIT 20;""",
        "explanation": "SUM(...) OVER keeps every row and adds a running total. PARTITION BY restarts the total for each department.",
        "expected": "Twenty rows with a running department payroll and salary share.",
        "runnable": True,
    },
    {
        "id": 46,
        "category": "Employees",
        "title": "Hires and average salary by year",
        "concept": "YEAR, GROUP BY",
        "problem": "How many employees were hired each year, and at what average salary?",
        "sql": """SELECT YEAR(hire_date) AS hire_year,
       COUNT(*) AS employees_hired,
       ROUND(AVG(salary), 2) AS average_salary
FROM employees
GROUP BY YEAR(hire_date)
ORDER BY hire_year;""",
        "explanation": "YEAR extracts the year from the date. The query groups by that calculated year.",
        "expected": "One row per hire year from 2019 to 2026.",
        "runnable": True,
    },
    {
        "id": 47,
        "category": "Write examples",
        "title": "Insert a new employee",
        "concept": "INSERT",
        "problem": "Add one employee inside a transaction.",
        "sql": """START TRANSACTION;

INSERT INTO employees
    (first_name, last_name, email, phone, gender, hire_date,
     department_id, designation, salary, employment_status)
VALUES
    ('Nisha', 'Rao', 'nisha.rao@company.com', '9876500011', 'Female',
     '2026-12-01', 1, 'Software Engineer', 72000.00, 'Active');

COMMIT;""",
        "explanation": "INSERT adds one row. The transaction makes the change permanent only when COMMIT runs. This is an example and is not executed from the browser.",
        "expected": "One new employee row. The run button is disabled for write queries.",
        "runnable": False,
    },
    {
        "id": 48,
        "category": "Write examples",
        "title": "Update a salary and let the trigger log it",
        "concept": "UPDATE, TRIGGER",
        "problem": "Give employee 1 a raise and keep a salary history record.",
        "sql": """START TRANSACTION;

UPDATE employees
SET salary = 95000.00
WHERE employee_id = 1;

-- The BEFORE UPDATE trigger writes the old and new salary
-- into salary_history automatically.
COMMIT;

SELECT * FROM salary_history WHERE employee_id = 1 ORDER BY salary_id DESC;""",
        "explanation": "UPDATE changes the salary. The trigger on employees inserts a salary_history row, so the history is never forgotten.",
        "expected": "The employee salary changes and one new salary history row exists.",
        "runnable": False,
    },
    {
        "id": 49,
        "category": "Write examples",
        "title": "Delete an employee inside a transaction",
        "concept": "DELETE, ROLLBACK",
        "problem": "Delete an employee safely, with a rollback example.",
        "sql": """START TRANSACTION;

DELETE FROM employees
WHERE employee_id = 1000;

-- The employee does not exist, so 0 rows are deleted.
-- ROLLBACK proves that the transaction can be undone.
ROLLBACK;""",
        "explanation": "DELETE removes rows. ROLLBACK cancels the whole transaction. The foreign keys cascade attendance and salary history.",
        "expected": "0 rows deleted and a safe rollback. Not runnable from the browser.",
        "runnable": False,
    },
    {
        "id": 50,
        "category": "Write examples",
        "title": "Change a table with ALTER TABLE",
        "concept": "ALTER TABLE",
        "problem": "Add a column to employees without losing data.",
        "sql": """ALTER TABLE employees
ADD COLUMN date_of_birth DATE NULL AFTER phone;""",
        "explanation": "ALTER TABLE changes an existing table. Existing rows keep their data and the new column starts as NULL.",
        "expected": "The employees table has a new date_of_birth column.",
        "runnable": False,
    },
    {
        "id": 51,
        "category": "Write examples",
        "title": "Create the salary history trigger",
        "concept": "TRIGGER",
        "problem": "Automatically save every salary change.",
        "sql": """DELIMITER //

CREATE TRIGGER trg_employees_salary_history
BEFORE UPDATE ON employees
FOR EACH ROW
BEGIN
    IF NEW.salary <> OLD.salary THEN
        INSERT INTO salary_history
            (employee_id, previous_salary, updated_salary, effective_date)
        VALUES
            (OLD.employee_id, OLD.salary, NEW.salary, CURDATE());
    END IF;
END //

DELIMITER ;""",
        "explanation": "The trigger runs before each employee update. It compares the old and new salary and writes a history row only when the salary changed.",
        "expected": "The trigger is created and runs on every salary update. Shown for learning only.",
        "runnable": False,
    },
]

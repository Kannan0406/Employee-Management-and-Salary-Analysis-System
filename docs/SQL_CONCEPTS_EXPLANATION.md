# SQL Concepts Explanation

Every concept below is used in the Employee Management and Salary Analysis System. Each section gives a short definition, the project example and the expected result. All examples run on MySQL 8.0.

The database is `employee_management` with four tables: `departments`, `employees`, `attendance` and `salary_history`.

---

## 1. CREATE DATABASE

A database is a container for tables, views, procedures and other objects.

```sql
CREATE DATABASE employee_management
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_0900_ai_ci;
USE employee_management;
```

`utf8mb4` stores all Unicode characters, including the rupee symbol. `USE` selects the database for later statements.

**Project file:** `database/schema.sql`

---

## 2. CREATE TABLE, primary keys, foreign keys and constraints

A table stores rows with a fixed column structure.

```sql
CREATE TABLE employees (
  employee_id     INT           NOT NULL AUTO_INCREMENT,
  first_name      VARCHAR(50)   NOT NULL,
  email           VARCHAR(100)  NOT NULL,
  department_id   INT           NOT NULL,
  salary          DECIMAL(10,2) NOT NULL,
  PRIMARY KEY (employee_id),
  UNIQUE KEY uq_employees_email (email),
  CONSTRAINT fk_employees_department
    FOREIGN KEY (department_id) REFERENCES departments (department_id)
    ON DELETE RESTRICT
);
```

- **Primary key:** uniquely identifies a row. It cannot be NULL.
- **Foreign key:** points to a primary key in another table and keeps relationships valid.
- **UNIQUE:** stops duplicate emails.
- **NOT NULL:** requires a value.
- **DECIMAL(10,2):** exact money storage with two decimal places (not `FLOAT`, which can round badly).
- **ON DELETE RESTRICT:** a department with employees cannot be deleted.

**Project file:** `database/schema.sql`

---

## 3. ALTER TABLE

`ALTER TABLE` changes an existing table without dropping it.

```sql
ALTER TABLE employees
  ADD COLUMN employment_status ENUM('Active','Inactive','On Leave')
  NOT NULL DEFAULT 'Active' AFTER salary;

ALTER TABLE employees
  ADD CONSTRAINT chk_employees_salary CHECK (salary > 0);
```

Existing rows receive the default status. The CHECK constraint rejects zero or negative salaries.

---

## 4. INSERT

`INSERT` adds rows.

```sql
INSERT INTO departments (department_name, location)
VALUES ('Engineering', 'Bengaluru');
```

The application uses placeholders:

```python
db.execute(
    "INSERT INTO departments (department_name, location) VALUES (%s, %s)",
    (name, location),
)
```

The sample file inserts six departments and 54 employees. Attendance is inserted in batches of 100 rows.

**Project files:** `database/sample_data.sql`, `app.py`

---

## 5. UPDATE

`UPDATE` changes existing rows. The `WHERE` clause is essential; without it, every row changes.

```sql
UPDATE employees
SET salary = 95000.00
WHERE employee_id = 1;
```

In the application, a salary update also fires the history trigger.

**Project file:** `app.py` (`employee_edit`)

---

## 6. DELETE

`DELETE` removes rows.

```sql
DELETE FROM employees WHERE employee_id = 1000;
```

Deleting an employee cascades to `attendance` and `salary_history` because those foreign keys use `ON DELETE CASCADE`. A department delete is blocked when employees still reference it.

**Project file:** `app.py` (`employee_delete`, `department_delete`)

---

## 7. SELECT and WHERE

`SELECT` reads columns; `WHERE` filters rows before any grouping.

```sql
SELECT first_name, last_name, salary
FROM employees
WHERE salary > 100000;
```

Sample result: 11 employees earn more than 100000.

---

## 8. DISTINCT

`DISTINCT` removes duplicate result rows.

```sql
SELECT DISTINCT designation
FROM employees
ORDER BY designation;
```

Sample result: 20 unique job titles.

---

## 9. ORDER BY

`ORDER BY` sorts the result. `ASC` is the default; `DESC` is highest to lowest.

```sql
SELECT first_name, last_name, salary
FROM employees
ORDER BY salary DESC;
```

The application also uses a whitelist to choose the sort column in the employee list, so the browser cannot inject SQL into `ORDER BY`.

---

## 10. LIMIT and OFFSET

`LIMIT` caps the number of rows. `OFFSET` skips rows, which enables pagination.

```sql
SELECT first_name, last_name, salary
FROM employees
ORDER BY salary DESC
LIMIT 5;
```

The employee list uses `LIMIT 12 OFFSET n`. The third-highest salary uses `LIMIT 1 OFFSET 2`.

---

## 11. BETWEEN

`BETWEEN` checks an inclusive range.

```sql
SELECT first_name, last_name, hire_date
FROM employees
WHERE hire_date BETWEEN '2024-01-01' AND '2025-12-31';
```

This is the same as `hire_date >= '2024-01-01' AND hire_date <= '2025-12-31'`.

---

## 12. LIKE

`LIKE` matches text patterns. `%` matches any number of characters; `_` matches one character.

```sql
SELECT first_name, last_name
FROM employees
WHERE last_name LIKE '%sharma%';
```

The employee search uses `CONCAT(first_name, ' ', last_name) LIKE %s`, plus a separate exact ID check.

---

## 13. IN

`IN` compares a value with a list.

```sql
SELECT first_name, last_name
FROM employees e
INNER JOIN departments d ON d.department_id = e.department_id
WHERE d.department_name IN ('Engineering', 'Finance');
```

Sample result: 18 employees.

---

## 14. GROUP BY and aggregate functions

`GROUP BY` makes one result row per group. Aggregates summarize each group:

| Function | Meaning |
|---|---|
| `COUNT` | Number of rows |
| `SUM` | Total |
| `AVG` | Average |
| `MIN` | Lowest value |
| `MAX` | Highest value |

```sql
SELECT d.department_name,
       COUNT(e.employee_id) AS employee_count,
       SUM(e.salary) AS total_salary,
       ROUND(AVG(e.salary), 2) AS average_salary
FROM departments d
LEFT JOIN employees e ON e.department_id = d.department_id
GROUP BY d.department_id, d.department_name;
```

Every selected non-aggregate column must appear in `GROUP BY` when `ONLY_FULL_GROUP_BY` is enabled (the default in MySQL 8).

---

## 15. HAVING

`HAVING` filters **groups**, after aggregation. `WHERE` filters rows, before aggregation.

```sql
SELECT d.department_name, SUM(e.salary) AS monthly_payroll
FROM departments d
INNER JOIN employees e ON e.department_id = d.department_id
GROUP BY d.department_id, d.department_name
HAVING SUM(e.salary) > 700000;
```

Sample result: 2 departments.

You cannot write `WHERE SUM(e.salary) > 700000`, because the sum does not exist until after grouping.

---

## 16. INNER JOIN

`INNER JOIN` keeps rows that match in both tables.

```sql
SELECT e.first_name, e.last_name, d.department_name
FROM employees e
INNER JOIN departments d ON d.department_id = e.department_id;
```

All 54 employees have a department, so the result has 54 rows.

---

## 17. LEFT JOIN

`LEFT JOIN` keeps every row from the left table, even when the right side has no match. Missing right-side columns become `NULL`.

```sql
SELECT d.department_name, COUNT(e.employee_id) AS employee_count
FROM departments d
LEFT JOIN employees e ON e.department_id = d.department_id
GROUP BY d.department_id, d.department_name;
```

All six departments appear, even if one has no employees. `COUNT(e.employee_id)` returns 0 for an empty department because `COUNT` ignores NULLs.

---

## 18. RIGHT JOIN

`RIGHT JOIN` keeps every row from the right table.

```sql
SELECT e.employee_id, d.department_name
FROM departments d
RIGHT JOIN employees e ON d.department_id = e.department_id;
```

This returns all employees. It is the mirror image of a `LEFT JOIN` with the tables swapped. Most teams prefer `LEFT JOIN` for readability.

---

## 19. CROSS JOIN

`CROSS JOIN` returns every combination of rows.

```sql
SELECT d.department_name, status_options.status
FROM departments d
CROSS JOIN (
  SELECT 'Active' AS status
  UNION ALL SELECT 'On Leave'
  UNION ALL SELECT 'Inactive'
) AS status_options;
```

Sample result: 6 departments × 3 statuses = 18 rows. Without a join condition, row counts multiply quickly: 54 × 6 = 324.

---

## 20. UNION and UNION ALL

`UNION` combines two result sets and removes duplicates. `UNION ALL` keeps everything and is faster.

```sql
SELECT employee_id, first_name FROM employees WHERE salary > 150000
UNION
SELECT employee_id, first_name FROM employees WHERE department_id = 1;

SELECT department_id FROM employees
UNION ALL
SELECT department_id FROM employees;
```

Rules: both queries need the same number of columns and compatible types. `UNION ALL` on two 54-row selects returns 108 rows.

---

## 21. Nested subquery

A nested (non-correlated) subquery runs once and returns a value used by the outer query.

```sql
SELECT first_name, last_name, salary
FROM employees
WHERE salary > (SELECT AVG(salary) FROM employees);
```

Sample result: 23 employees are above the company average of 67088.89.

---

## 22. Correlated subquery

A correlated subquery references a column from the current outer row, so it can run once per outer row.

```sql
SELECT d.department_name, e.first_name, e.last_name, e.salary
FROM employees e
INNER JOIN departments d ON d.department_id = e.department_id
WHERE e.salary = (
  SELECT MAX(e2.salary)
  FROM employees e2
  WHERE e2.department_id = e.department_id
);
```

For each employee, the inner query finds the maximum salary in that employee's department. The result is one top earner per department.

---

## 23. CASE statement

`CASE` returns a value based on conditions, similar to if/else.

```sql
SELECT CASE
         WHEN salary < 40000 THEN 'Below 40000'
         WHEN salary BETWEEN 40000 AND 70000 THEN '40000 - 70000'
         WHEN salary BETWEEN 70001 AND 100000 THEN '70001 - 100000'
         ELSE 'Above 100000'
       END AS salary_band,
       COUNT(*) AS employee_count
FROM employees
GROUP BY salary_band;
```

CASE is also used to count attended days:

```sql
SUM(CASE WHEN attendance_status IN ('Present','Late') THEN 1 ELSE 0 END)
```

---

## 24. Common Table Expression (CTE)

A CTE is a named temporary result used by the main query. It makes complex queries easier to read.

```sql
WITH department_totals AS (
  SELECT department_id, COUNT(*) AS employee_count, SUM(salary) AS total_salary
  FROM employees
  GROUP BY department_id
)
SELECT d.department_name, t.employee_count, t.total_salary
FROM department_totals t
INNER JOIN departments d ON d.department_id = t.department_id
ORDER BY t.total_salary DESC;
```

A CTE exists only for one statement. A view is stored in the database and can be reused by many statements.

---

## 25. Window function: ROW_NUMBER

A window function does not collapse rows. `ROW_NUMBER()` gives a unique number after sorting.

```sql
SELECT ROW_NUMBER() OVER (ORDER BY salary DESC) AS position,
       employee_id,
       CONCAT(first_name, ' ', last_name) AS employee_name,
       salary
FROM employees;
```

`PARTITION BY` restarts the numbering within each department:

```sql
ROW_NUMBER() OVER (PARTITION BY department_id ORDER BY salary DESC)
```

Filtering a window result requires a CTE or subquery, because window functions run after `WHERE`.

---

## 26. Window functions: RANK and DENSE_RANK

- `RANK()` skips numbers after a tie: 1, 2, 2, 4.
- `DENSE_RANK()` does not skip: 1, 2, 2, 3.
- `ROW_NUMBER()` is always unique: 1, 2, 3, 4.

```sql
SELECT CONCAT(first_name, ' ', last_name) AS employee_name,
       salary,
       RANK() OVER (ORDER BY salary DESC) AS salary_rank,
       DENSE_RANK() OVER (ORDER BY salary DESC) AS dense_rank
FROM employees;
```

The sample salaries are mostly unique, so the two columns often match. The view `vw_salary_ranking` exposes both.

---

## 27. Window function: running SUM

```sql
SELECT department_id,
       CONCAT(first_name, ' ', last_name) AS employee_name,
       salary,
       SUM(salary) OVER (
         PARTITION BY department_id
         ORDER BY salary DESC
       ) AS running_department_total
FROM employees;
```

Each row keeps its salary and also shows the cumulative salary in that department. A `GROUP BY` would collapse the rows and lose the individual salaries.

---

## 28. Views

A view is a saved `SELECT` that behaves like a table.

```sql
CREATE OR REPLACE VIEW vw_department_summary AS
SELECT d.department_id, d.department_name, d.location,
       COUNT(e.employee_id) AS employee_count,
       COALESCE(SUM(e.salary), 0) AS total_salary,
       COALESCE(ROUND(AVG(e.salary), 2), 0) AS average_salary
FROM departments d
LEFT JOIN employees e ON e.department_id = d.department_id
GROUP BY d.department_id, d.department_name, d.location;
```

The dashboard and reports read `vw_department_summary`. The join and grouping logic live in one place.

A view does not store data (unless it is a materialized view, which MySQL does not support natively). It runs its query when selected.

---

## 29. Stored procedures

A stored procedure is named SQL with parameters, saved on the server.

```sql
DELIMITER //
CREATE PROCEDURE sp_department_payroll(IN p_department_id INT)
BEGIN
  SELECT d.department_name, COUNT(e.employee_id) AS employee_count,
         SUM(e.salary) AS total_payroll
  FROM departments d
  LEFT JOIN employees e ON e.department_id = d.department_id
  WHERE d.department_id = p_department_id
  GROUP BY d.department_id, d.department_name;
END //
DELIMITER ;
```

Call it with `CALL sp_department_payroll(1);`.

`DELIMITER //` is a MySQL client command, not SQL. It tells the client to send the whole procedure body instead of stopping at the first semicolon.

The project also has `sp_attendance_percentage` and a transactional `sp_update_salary` with an `OUT` message parameter.

---

## 30. Triggers

A trigger runs automatically when a table changes.

```sql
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
END;
```

- `BEFORE UPDATE` can read `OLD` and `NEW` values.
- If the salary is unchanged, no history row is inserted.
- The trigger is transactional: if the update rolls back, the history insert also rolls back.
- The application does not need extra code to log the change.

---

## 31. Indexes

An index is a lookup structure that speeds up filters, joins and sorting. It costs storage and slightly slows down writes.

Project indexes:

```sql
CREATE INDEX idx_employees_last_name ON employees (last_name);
CREATE INDEX idx_employees_salary ON employees (salary);
CREATE INDEX idx_attendance_date ON attendance (attendance_date);
CREATE INDEX idx_employees_department_salary ON employees (department_id, salary);
```

Rules of thumb:

- Index columns used in `WHERE`, `JOIN`, `ORDER BY` and `GROUP BY`.
- A composite index `(department_id, salary)` helps queries that filter by department and sort by salary.
- Column order in a composite index matters.
- Primary keys and unique keys are indexed automatically.
- Do not index every column. Small tables may not benefit.

---

## 32. Transactions: COMMIT and ROLLBACK

A transaction groups statements into one all-or-nothing unit.

```sql
START TRANSACTION;

UPDATE employees SET salary = 95000 WHERE employee_id = 1;

-- Optional: cancel everything
ROLLBACK;

-- Or save everything
COMMIT;
```

If any statement fails inside a transaction, the application calls `ROLLBACK`. The procedure `sp_update_salary` uses an `EXIT HANDLER FOR SQLEXCEPTION` that rolls back and sets a message.

The trigger history row is part of the same transaction: it is removed if the update is rolled back.

---

## 33. Normalization up to 3NF

| Normal form | Rule | Project evidence |
|---|---|---|
| 1NF | Atomic values, no repeating groups | Separate attendance rows; first and last name columns |
| 2NF | No partial dependency on part of a composite key | Each table uses a single-column primary key |
| 3NF | No transitive dependency between non-key columns | Department name/location only in `departments` |

Without 3NF, every employee row would repeat the department name and location. Renaming a department would require many updates and could create mixed values. With 3NF, one update to `departments` changes the name everywhere.

---

## 34. Parameterized queries (application security)

The application never puts user text directly into SQL:

```python
db.query_all(
    "SELECT * FROM employees WHERE department_id = %s AND salary > %s",
    (department_id, minimum_salary),
)
```

The driver sends the values separately from the SQL text, so a value like `' OR 1=1 --` stays a value.

Dynamic parts that cannot be parameterized, such as `ORDER BY`, use a fixed whitelist:

```python
sort_options = {
    "name": "e.first_name ASC, e.last_name ASC",
    "salary_desc": "e.salary DESC",
}
order_by = sort_options.get(sort, sort_options["name"])
```

The SQL Query Library also accepts only a query ID; the browser cannot send SQL.

---

## Concept checklist

- [x] CREATE DATABASE
- [x] CREATE TABLE
- [x] ALTER TABLE
- [x] INSERT
- [x] UPDATE
- [x] DELETE
- [x] SELECT
- [x] WHERE
- [x] DISTINCT
- [x] ORDER BY
- [x] GROUP BY
- [x] HAVING
- [x] LIMIT
- [x] BETWEEN
- [x] LIKE
- [x] IN
- [x] INNER JOIN
- [x] LEFT JOIN
- [x] RIGHT JOIN
- [x] CROSS JOIN
- [x] UNION
- [x] UNION ALL
- [x] Nested subquery
- [x] Correlated subquery
- [x] COUNT, SUM, AVG, MIN, MAX
- [x] CASE
- [x] Common Table Expression
- [x] ROW_NUMBER, RANK, DENSE_RANK
- [x] Views
- [x] Stored procedures
- [x] Triggers
- [x] Indexes
- [x] COMMIT and ROLLBACK
- [x] Primary and foreign keys
- [x] Third normal form

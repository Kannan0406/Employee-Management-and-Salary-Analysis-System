# SQL Interview Questions and Answers

Thirty-five questions based on this project. The answers use the real schema and queries, so you can point to the code during an interview.

---

## Database design

### 1. Why is this database in third normal form?

Because department data is stored once in `departments`, and employees store only `department_id`. There is no repeated department name and no transitive dependency such as `employee_id → department_id → department_name`. That removes update anomalies: renaming a department is one `UPDATE`.

### 2. What is the difference between a primary key and a foreign key?

A primary key uniquely identifies a row in its own table, for example `employees.employee_id`. A foreign key is a column that references a primary key in another table, for example `employees.department_id → departments.department_id`. The foreign key enforces referential integrity.

### 3. What is the difference between a primary key and a unique key?

Both prevent duplicates. A primary key cannot be `NULL` and there is only one per table. A table can have several unique keys, and a unique column can hold `NULL` (MySQL allows multiple `NULL`s in a unique index). In this project `email` is unique but not the primary key.

### 4. Why is salary stored as DECIMAL and not FLOAT?

`DECIMAL(10,2)` stores exact decimal values, which is required for money. `FLOAT` is binary floating point and can produce small rounding errors such as `49999.999999`. Salary calculations and payroll totals must be exact.

### 5. Why does attendance have a unique key on (employee_id, attendance_date)?

It prevents two attendance records for the same employee on the same day. The database enforces the business rule, not only the application. The Python route also catches MySQL error 1062 and shows a friendly message.

### 6. What does ON DELETE RESTRICT mean here?

A department cannot be deleted while employees still reference it. MySQL rejects the delete. The app checks first and shows a helpful message. This protects data from becoming orphaned.

### 7. Why do attendance and salary history use ON DELETE CASCADE?

Those rows have no meaning without the employee. When an employee is deleted, their attendance and salary history are removed automatically. This is a deliberate business choice; in a real payroll system you might archive employees instead of deleting them.

---

## Querying and filtering

### 8. What is the difference between WHERE and HAVING?

`WHERE` filters individual rows before grouping. `HAVING` filters groups after aggregation. `WHERE salary > 50000` is valid; `HAVING SUM(salary) > 700000` is valid. You cannot use an aggregate in `WHERE`.

### 9. What is the difference between INNER JOIN and LEFT JOIN?

`INNER JOIN` returns only matching rows from both tables. `LEFT JOIN` returns every row from the left table, with `NULL` on the right when there is no match. The department list uses `LEFT JOIN` so an empty department still appears with a count of 0.

### 10. When would you use a RIGHT JOIN?

When you want to keep every row from the right table. `A RIGHT JOIN B` is the same as `B LEFT JOIN A`. This project uses it in the query library to return all employees, but `LEFT JOIN` is usually easier to read.

### 11. What is a CROSS JOIN and when is it useful?

It returns every combination of rows from both tables. The project uses it to list all 6 departments × 3 employment statuses = 18 combinations. It is useful for building a complete matrix, but dangerous on large tables because the row count multiplies.

### 12. What is the difference between UNION and UNION ALL?

`UNION` combines two result sets and removes duplicate rows, which requires sorting or hashing. `UNION ALL` keeps duplicates and is faster. Use `UNION ALL` when duplicates are impossible or wanted.

### 13. What is the difference between LIKE '%sharma%' and LIKE 'sharma%'?

`%sharma%` matches the text anywhere in the column. `sharma%` matches only values that start with "sharma". A leading `%` usually prevents a normal index from helping, so it can be slower on large tables.

### 14. How does pagination work in the employee list?

The app counts matching rows, calculates `LIMIT 12 OFFSET (page-1)*12`, and passes the page number in the URL. The sort column is chosen from a fixed whitelist, never directly from user input.

---

## Aggregation

### 15. What is the difference between COUNT(*) and COUNT(column)?

`COUNT(*)` counts rows. `COUNT(column)` counts only non-NULL values in that column. `COUNT(e.employee_id)` after a `LEFT JOIN` returns 0 for an empty group because the missing employee id is NULL.

### 16. How do you calculate department-wise average salary?

```sql
SELECT d.department_name, ROUND(AVG(e.salary), 2) AS average_salary
FROM departments d
INNER JOIN employees e ON e.department_id = d.department_id
GROUP BY d.department_id, d.department_name;
```

The join adds department names, `GROUP BY` creates one group per department, and `AVG` calculates each group.

### 17. How do you find departments with total payroll above 700000?

Add `HAVING SUM(e.salary) > 700000`. The sample data returns two departments. Using `WHERE` would fail because the sum does not exist before grouping.

### 18. Why is every selected non-aggregate column in GROUP BY?

MySQL 8 enables `ONLY_FULL_GROUP_BY` by default. If you select `d.department_name` without grouping by it (and without a functional dependency), MySQL rejects the query because it cannot know which name to return. Grouping by `d.department_id, d.department_name` is correct.

### 19. How do you calculate the average raise percentage?

```sql
SELECT AVG((updated_salary - previous_salary) / previous_salary * 100)
       AS average_raise_percentage
FROM salary_history;
```

The percentage is calculated per row first, then averaged. Do not average the two salaries first; that gives a different number.

### 20. How is attendance percentage calculated?

```sql
ROUND(
  SUM(CASE WHEN attendance_status IN ('Present','Late') THEN 1 ELSE 0 END)
  / NULLIF(COUNT(attendance_id), 0) * 100, 2
)
```

Present and late days count as attended. `NULLIF` turns a zero count into `NULL`, so division by zero does not happen.

---

## Subqueries and CTEs

### 21. What is a nested subquery? Give an example.

It is an inner query that does not depend on the outer query. Example: employees earning more than the company average.

```sql
SELECT first_name, last_name, salary
FROM employees
WHERE salary > (SELECT AVG(salary) FROM employees);
```

The inner query runs once and returns one value.

### 22. What is a correlated subquery?

The inner query references a column from the current outer row, so it may run once per row.

```sql
SELECT d.department_name, e.first_name, e.last_name, e.salary
FROM employees e
JOIN departments d ON d.department_id = e.department_id
WHERE e.salary = (
  SELECT MAX(e2.salary) FROM employees e2
  WHERE e2.department_id = e.department_id
);
```

This returns the highest-paid employee in each department. The inner query uses `e.department_id` from the outer row.

### 23. How do you find the second-highest salary?

```sql
SELECT MAX(salary) AS second_highest
FROM employees
WHERE salary < (SELECT MAX(salary) FROM employees);
```

The inner query finds the highest. The outer `MAX` looks only below it, which gives the second-highest.

### 24. How do you find the third-highest distinct salary?

```sql
SELECT DISTINCT salary
FROM employees
ORDER BY salary DESC
LIMIT 1 OFFSET 2;
```

`DISTINCT` removes ties, sorting puts the highest first, `OFFSET 2` skips two salaries, and `LIMIT 1` returns the third. With the sample data the answer is 121400.00.

### 25. How would you find the top earner per department with a CTE and a window function?

```sql
WITH ranked AS (
  SELECT e.*, d.department_name,
         ROW_NUMBER() OVER (
           PARTITION BY e.department_id ORDER BY e.salary DESC
         ) AS position_in_department
  FROM employees e
  JOIN departments d ON d.department_id = e.department_id
)
SELECT department_name, first_name, last_name, salary
FROM ranked
WHERE position_in_department = 1;
```

`PARTITION BY` restarts the numbering for each department. The outer query keeps only position 1.

### 26. Why use a CTE instead of a derived table?

A CTE gives the intermediate result a name, so long queries are easier to read and the same result can be referenced more than once in one statement. MySQL 8 also supports recursive CTEs. A view is better when many queries need the same result.

---

## Window functions

### 27. What is a window function and how is it different from GROUP BY?

A window function calculates across related rows but keeps every row. `GROUP BY` collapses rows into one row per group. `RANK() OVER (ORDER BY salary DESC)` keeps all 54 employees and adds a rank to each.

### 28. What is the difference between ROW_NUMBER, RANK and DENSE_RANK?

For salaries 100, 90, 90, 80:

| Salary | ROW_NUMBER | RANK | DENSE_RANK |
|---:|---:|---:|---:|
| 100 | 1 | 1 | 1 |
| 90 | 2 | 2 | 2 |
| 90 | 3 | 2 | 2 |
| 80 | 4 | 4 | 3 |

`ROW_NUMBER` is always unique, `RANK` skips after a tie, `DENSE_RANK` does not skip.

### 29. How do you calculate a running total of department salaries?

```sql
SUM(salary) OVER (
  PARTITION BY department_id
  ORDER BY salary DESC
) AS running_total
```

Each row keeps its own salary and also shows the cumulative total within its department.

### 30. Why can't you filter a window function in WHERE?

Window functions are evaluated after `WHERE`, `GROUP BY` and `HAVING`. Use a CTE or subquery, then filter the window result in the outer query.

---

## Triggers, procedures, views and indexes

### 31. What is the salary history trigger and why is it useful?

```sql
CREATE TRIGGER trg_employees_salary_history
BEFORE UPDATE ON employees
FOR EACH ROW
BEGIN
  IF NEW.salary <> OLD.salary THEN
    INSERT INTO salary_history (employee_id, previous_salary, updated_salary, effective_date)
    VALUES (OLD.employee_id, OLD.salary, NEW.salary, CURDATE());
  END IF;
END;
```

It records every salary change automatically, even if someone updates the table from MySQL Workbench. The application cannot forget it. If the salary is unchanged, no row is written. If the update rolls back, the history row also rolls back.

### 32. Why BEFORE UPDATE instead of AFTER UPDATE?

`BEFORE` gives direct access to both `OLD` and `NEW` values and allows the trigger to change `NEW` if needed. `AFTER` can also read both, but it runs after the row is written. `BEFORE` is the natural place for validation or history logging.

### 33. What is the difference between a stored procedure and a function?

A procedure is called with `CALL`, can perform DML, can have `IN`, `OUT` and `INOUT` parameters, and can return several result sets. A function returns one value and is used inside expressions such as `SELECT my_function(x)`. MySQL functions have more restrictions on transactions and result sets.

### 34. What is a view and why use one?

A view is a saved `SELECT` that behaves like a table. The project uses `vw_department_summary` so the dashboard and reports share the same join and grouping logic. A view does not store data in MySQL; it runs its query when used. It can also hide complexity or restrict columns.

### 35. What is an index and what is the trade-off?

An index speeds up lookups, joins and sorting, but uses disk space and adds work to every `INSERT`, `UPDATE` and `DELETE`. The project indexes `last_name`, `salary`, `department_id`, attendance dates/status and salary effective date. A composite index `(department_id, salary)` helps department salary reports; column order matters.

### 36. How do transactions help in this project?

`sp_update_salary` starts a transaction, reads the current salary with `FOR UPDATE`, updates the row and commits. If an error occurs, an `EXIT HANDLER` rolls back both the update and the trigger-written history row. This keeps the salary and its history consistent.

### 37. How does the application prevent SQL injection?

All user values use `%s` placeholders. Dynamic sort columns come from a whitelist. The query runner accepts only a fixed query ID and only statements starting with `SELECT`, `WITH` or `CALL`; the browser cannot send SQL. No SQL string is built from user input.

### 38. Why does the query runner block semicolons?

A semicolon can separate statements, which could allow a second statement to run. The run endpoint strips a single trailing semicolon and rejects any statement that still contains one. The MySQL connector also does not enable multi-statement execution.

---

## Project and testing

### 39. How did you test the database?

- Unit/feature tests with pytest against a separate `employee_management_test` database.
- A script (`tools/check_queries.py`) that runs all 46 read-only library queries.
- The standalone SQL script was executed in MySQL 8.0.44 to confirm the order of schema, data, views, procedures, triggers and indexes.
- The trigger was tested inside a transaction and checked after rollback.

### 40. What would you improve next?

Add authentication and role-based access, leave approval, payroll deductions, pagination for attendance, an audit log and a Docker setup. I would also add a proper API and use `EXPLAIN` to review query plans as data grows.

### 41. What was the hardest part of the project?

Keeping the salary history correct. The solution was a database trigger, so the history is written even outside the web app. Testing it inside a rolled-back transaction proved that it is atomic with the salary update.

### 42. How would you explain this project in 60 seconds?

"I built an employee management and salary analysis system with Flask and MySQL. It stores 54 employees in six departments, tracks attendance and records every salary change with a trigger. The salary page answers questions such as second-highest salary, highest earner per department, department averages and payroll using joins, subqueries, CTEs and window functions. The SQL library documents 51 queries and can safely run the 46 read-only ones. I tested the app with 12 automated tests and verified the standalone SQL script on MySQL 8.0."

### 43. Why did you not use an ORM?

The goal is to demonstrate SQL. With raw parameterized queries, every join and window function is visible in the code and in `database/queries.sql`. For a larger application, an ORM can improve productivity, but it can hide expensive queries.

### 44. What is the most expensive query in the project?

The correlated subqueries that compare each employee with their department maximum or average can run once per employee. With 54 rows this is instant. On a large table, I would rewrite them with a CTE and `ROW_NUMBER`, or add a composite index on `(department_id, salary)`. The employee table already has that index.

### 45. How would you add a new department and move employees?

Create the department, then update employees with the new `department_id` inside a transaction. The foreign key checks that the target department exists. Only after moving all employees can the old department be deleted.

---

## Quick revision sheet

| Question | Short answer |
|---|---|
| Second-highest salary | `MAX(salary) WHERE salary < (SELECT MAX(salary)...)` |
| Third-highest distinct | `DISTINCT ... ORDER BY salary DESC LIMIT 1 OFFSET 2` |
| Highest per department | Correlated `MAX` or `ROW_NUMBER() OVER (PARTITION BY ...)` |
| Above company average | Nested `AVG` subquery |
| Attendance % | `CASE` + `NULLIF(COUNT(...), 0)` |
| Running payroll | `SUM() OVER (PARTITION BY department ORDER BY salary)` |
| Salary audit | `BEFORE UPDATE` trigger |
| Group filter | `HAVING`, not `WHERE` |
| Empty departments | `LEFT JOIN ... WHERE e.employee_id IS NULL` |
| Injection prevention | `%s` parameters + whitelist |

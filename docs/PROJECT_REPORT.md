# Project Report — Employee Management and Salary Analysis System

## Abstract

The Employee Management and Salary Analysis System is a web application that manages employee records, departments, attendance and salary revisions. It uses Python Flask for the web layer and MySQL 8.0 for storage and analysis. The main goal is to show practical SQL skills: the application answers salary questions with joins, subqueries, CTEs, window functions, views, stored procedures and triggers.

The database holds 54 fictional employees in six departments, 1,620 attendance rows and 42 starting salary revisions. A database trigger records every future salary change, so history cannot be lost. The user interface is a responsive dashboard built with Bootstrap and Chart.js, with dedicated pages for employees, departments, attendance, salary analysis, SQL queries and CSV reports.

The system was tested on Windows with MySQL 8.0.44 and Python 3.11.9. Twelve automated feature tests and all 46 read-only SQL library queries pass.

---

## 1. Introduction

Companies need accurate employee data. A spreadsheet works for a few people, but it fails when the company needs salary history, department totals, attendance records and reliable reports. A relational database solves these problems through keys, constraints and structured queries.

This project builds a small but complete employee management system. It is intentionally simple enough for a fresher to explain in a technical interview, while still covering the SQL topics that interviewers ask about: joins, aggregation, subqueries, CTEs, window functions, procedures and triggers.

## 2. Problem statement

Manual employee records have four common problems:

1. **Repeated data.** The department name is typed in every row. A rename creates inconsistent records.
2. **No salary history.** When a salary changes, the old value is overwritten.
3. **Slow reporting.** Headcount, payroll and attendance totals are calculated by hand.
4. **No validation.** Duplicate emails, negative salaries and invalid dates enter the data.

The project replaces this process with a normalized database and a web interface.

## 3. Objectives

- Design a relational database up to third normal form.
- Provide complete employee and department CRUD operations.
- Record attendance and calculate attendance percentages.
- Track every salary change automatically.
- Implement at least 40 documented SQL queries.
- Use SQL to answer salary analysis questions.
- Generate CSV reports from live data.
- Prevent SQL injection and validate user input.
- Keep the code modular and easy to understand.

## 4. Scope

### Included

- Employee and department management
- Attendance recording and reporting
- Salary analysis and salary history
- Dashboard with charts
- 51-query SQL library with safe execution
- Five CSV reports
- Documentation and automated tests

### Not included

- User login and role-based permissions
- Payroll payment processing, tax and deductions
- Leave approval workflow
- Public REST API
- Cloud deployment

These are listed in the future scope.

## 5. Technology stack

| Area | Technology | Reason |
|---|---|---|
| Frontend | HTML5, CSS3, JavaScript | Standard, no build step |
| CSS framework | Bootstrap 5.3 | Responsive layout, fast development |
| Charts | Chart.js 4 | Free, simple canvas charts |
| Icons | Bootstrap Icons | Consistent icon set |
| Backend | Python 3.11, Flask 3.1 | Small, readable, beginner friendly |
| Database | MySQL 8.0 | Window functions, CTEs, strong constraints |
| DB driver | mysql-connector-python | Official MySQL driver with parameters |
| DB tool | MySQL Workbench | Script execution and schema inspection |
| Testing | pytest | Clear, simple tests |

No paid services are used.

## 6. System analysis

### 6.1 Functional requirements

| ID | Requirement |
|---|---|
| FR-1 | Show headcount, payroll and salary statistics on a dashboard |
| FR-2 | Add, view, edit, search, filter, sort and delete employees |
| FR-3 | Add, edit, view and delete departments, with protection when employees exist |
| FR-4 | Record attendance and prevent duplicate records for the same day |
| FR-5 | Calculate attendance percentages |
| FR-6 | Show highest, second-highest and third-highest salary |
| FR-7 | Show department averages, rankings and salary history |
| FR-8 | Provide 51 documented SQL queries, with run buttons for read-only queries |
| FR-9 | Download five CSV reports |
| FR-10 | Validate every input and show success/error messages |

### 6.2 Non-functional requirements

| ID | Requirement |
|---|---|
| NFR-1 | Responsive layout for desktop, tablet and mobile |
| NFR-2 | Parameterized SQL for every user value |
| NFR-3 | Credentials stored in environment variables |
| NFR-4 | Clear empty, loading and error states |
| NFR-5 | Response time under one second for normal pages on local data |
| NFR-6 | Code readable by a fresher |

## 7. System design

### 7.1 Architecture

The application uses a three-layer design:

1. **Presentation layer:** Jinja templates, Bootstrap, Chart.js.
2. **Application layer:** Flask routes, validation, report generation, query whitelist.
3. **Data layer:** MySQL tables, views, procedures, triggers and indexes.

`db.py` is the only module that opens database connections. It stores one connection per Flask request on `g`, uses `%s` placeholders, commits write operations and rolls back on error. This keeps the routes short and consistent.

### 7.2 Modules

| Module | File | Responsibility |
|---|---|---|
| Configuration | `config.py` | Read environment variables |
| Database access | `db.py` | Connections, queries, transactions, errors |
| Routes | `app.py` | Pages, CRUD, analysis, reports, query runner |
| Query library | `sql_library.py` | 51 query definitions |
| Installer | `init_db.py` | Run SQL files, including DELIMITER blocks |
| UI | `templates/` | Pages and layouts |
| Styling / interaction | `static/` | Theme, charts, copy/run/filter behaviour |
| Tests | `tests/` | Isolated database tests |

## 8. Database design

### 8.1 Entities

- **departments** — a team with a unique name and a location.
- **employees** — a person with contact details, department, designation and salary.
- **attendance** — one row per employee per working day.
- **salary_history** — a log of salary changes.

### 8.2 Relationships

- One department has many employees (`departments.department_id` → `employees.department_id`).
- One employee has many attendance records.
- One employee has many salary history records.

The employee foreign key uses `ON DELETE RESTRICT` from departments, so a department cannot be removed while it still has employees. Attendance and salary history use `ON DELETE CASCADE`, so deleting an employee removes their private records.

### 8.3 Normalization

**First normal form:** every column is atomic. A full name is split into `first_name` and `last_name`; there is no list inside a column.

**Second normal form:** each table has a single-column primary key, and all non-key columns depend on that key.

**Third normal form:** department data is stored once in `departments`. Employees hold only `department_id`. There is no transitive dependency such as `employee_id → department_name → location`.

### 8.4 Constraints and indexes

- Primary keys on all four tables.
- Unique email and unique department name.
- Unique `(employee_id, attendance_date)` to stop duplicate attendance.
- CHECK constraint `salary > 0`.
- ENUM columns for fixed values.
- Indexes on employee last name, salary, status, department, attendance date/status and salary effective date.
- Composite index `(department_id, salary)` for department salary reports.

### 8.5 Trigger

`trg_employees_salary_history` is a `BEFORE UPDATE` trigger on `employees`. When the new salary differs from the old salary, it inserts a row into `salary_history` with the old value, new value and current date. The application therefore cannot forget to log a raise.

### 8.6 Views

| View | Purpose |
|---|---|
| `vw_employee_details` | Employee plus department, used for reports |
| `vw_department_summary` | Headcount, total salary and average salary |
| `vw_attendance_summary` | Present, late, absent and percentage per employee |
| `vw_salary_ranking` | Salary order with `RANK` and `DENSE_RANK` |

### 8.7 Stored procedures

| Procedure | Purpose |
|---|---|
| `sp_department_payroll(department_id)` | Payroll summary for one department |
| `sp_attendance_percentage(employee_id)` | Attendance percentage for one employee |
| `sp_update_salary(employee_id, new_salary, OUT message)` | Transactional salary update with rollback |

## 9. Implementation

### 9.1 Employee module

The employee list supports:

- name, email or exact ID search with `LIKE`,
- department and status filters,
- sorting through a whitelist of column names,
- pagination with `LIMIT` and `OFFSET`.

Add and edit share a form template. A server-side function validates names, email, phone, gender, hire date, department, designation, salary and status. Duplicate emails are caught from MySQL error 1062 and shown as a field error. The edit page shows salary history, which proves that the trigger works.

### 9.2 Department module

The department page uses a `LEFT JOIN` so a department with zero employees still appears. The detail page shows members, headcount, payroll, average salary and highest salary. Delete is blocked in application logic and by the `RESTRICT` foreign key.

### 9.3 Attendance module

Attendance uses an `INSERT` with validation:

- employee must exist,
- date cannot be in the future,
- status must be one of five values,
- check-in is required for Present, Late and Half Day,
- check-out must be later than check-in,
- times are ignored for Absent and Leave.

The unique key prevents a second record for the same employee and date. The percentage view counts Present and Late as attended days.

### 9.4 Salary analysis module

The page runs these analyses on every request:

1. Company average, highest, lowest and payroll
2. Highest-paid employee
3. Second-highest distinct salary with a subquery
4. Third-highest distinct salary with `LIMIT 1 OFFSET 2`
5. Top five employees
6. Department averages and totals
7. Employees above the company average
8. Highest-paid employee in each department with a correlated subquery
9. Salary ranking with `RANK()`
10. Salary changes with raise percentages
11. Salary bands with `CASE`

### 9.5 SQL Query Library

`sql_library.py` stores 51 entries. Each entry has an ID, category, title, concept, problem, SQL, explanation, expected output and a `runnable` flag.

The run endpoint does not accept SQL text. It accepts an ID, finds the statement on the server, rejects non-runnable entries, strips a trailing semicolon, and allows only statements starting with `SELECT`, `WITH` or `CALL`. Results are returned as JSON and rendered with DOM methods, which also avoids HTML injection.

### 9.6 Reports

Five report definitions contain a fixed SQL statement and a fixed column list. The download route checks the report name against this dictionary, runs the query and streams a UTF-8 CSV file. A byte-order mark helps Excel display the rupee symbol.

## 10. SQL implementation summary

| Business question | SQL technique |
|---|---|
| How many employees? | `COUNT(*)` |
| Who works in which department? | `INNER JOIN` |
| Are any departments empty? | `LEFT JOIN ... IS NULL` |
| Which departments cost more than 700000? | `GROUP BY`, `SUM`, `HAVING` |
| Who earns more than average? | Nested subquery with `AVG` |
| Who is the top earner in each department? | Correlated subquery / CTE with `ROW_NUMBER` |
| What are the second and third highest salaries? | Subquery, `DISTINCT`, `LIMIT OFFSET` |
| What is each employee's rank? | `RANK()` window function |
| What is the running payroll by department? | `SUM() OVER (PARTITION BY ...)` |
| How many days did each employee attend? | `CASE`, `COUNT`, `NULLIF` |
| What is the average raise? | Arithmetic inside `AVG` |
| How long has each employee worked here? | `TIMESTAMPDIFF` |
| Which employees have no attendance? | `LEFT JOIN ... IS NULL` |
| What changed after a raise? | Trigger + `salary_history` query |

## 11. Testing

### 11.1 Test environment

- Windows 11
- Python 3.11.9
- MySQL 8.0.44 (local server)
- Flask 3.1.3
- pytest 8.4.2

### 11.2 Automated tests

Command:

```bat
python -m pytest tests -q
```

Result:

```text
12 passed in 3.03s
```

| Test | Result |
|---|---|
| Dashboard and all main pages return 200 | Pass |
| Employee search and filters | Pass |
| Employee add, edit and delete | Pass |
| Trigger records previous and updated salary | Pass |
| Invalid employee input rejected | Pass |
| Duplicate email handled | Pass |
| Department add, edit, view, delete | Pass |
| Department with employees protected | Pass |
| Attendance duplicate protection | Pass |
| Attendance validation | Pass |
| Query runner returns data and blocks writes | Pass |
| Salary analysis values match SQL | Pass |
| Five CSV reports | Pass |
| 404 page | Pass |

The test database is `employee_management_test`. It is created from the same SQL files and dropped after the session, so demo data is untouched.

### 11.3 SQL verification

- All 46 runnable queries were executed against MySQL 8.0.44 with `tools/check_queries.py`.
- The standalone `Employee_Management_SQL_Project.sql` ran from start to finish with exit code 0.
- After the standalone run: 54 employees, 6 departments, 1,620 attendance rows, 42 salary rows, 4 views, 3 procedures and 1 trigger.
- A salary update inside a rolled-back transaction created a history row and the rollback removed it, proving the trigger works inside transactions.

### 11.4 UI verification

All pages returned HTTP 200 in the Flask test client, and CSV downloads returned the expected headers. The layout is responsive through Bootstrap breakpoints and a mobile sidebar toggle.

## 12. Results

The system meets its objectives:

- The database is normalized and protected by keys and constraints.
- Employee, department and attendance workflows are complete.
- Every salary change is recorded automatically.
- Salary questions are answered with live SQL, not hardcoded numbers.
- 51 queries are documented and 46 can be executed safely.
- Five reports download as CSV.
- The test suite passes.

## 13. Limitations

- No authentication; the app is for local demonstration.
- Single MySQL user; no role separation.
- No pagination for attendance records (latest 50 shown).
- Reports are generated fully in memory, which is fine for small data.
- Salary history is created only when the salary column changes.
- Currency is fixed to INR formatting.
- Charts load from a CDN, so the browser needs internet access for the chart and icon libraries.

## 14. Future scope

1. Login with HR, manager and viewer roles.
2. Leave application and approval workflow.
3. Payroll processing with deductions, bonuses and tax.
4. Employee documents and profile photos.
5. REST API with token authentication.
6. Docker Compose for MySQL and Flask.
7. Excel reports with multiple sheets.
8. Email or in-app alerts for salary revisions.
9. Attendance import from a biometric device.
10. Audit log for all data changes.

## 15. Conclusion

The project converts a manual employee spreadsheet into a normalized MySQL application. It demonstrates the full path from schema design to constraints, joins, subqueries, CTEs, window functions, views, procedures, triggers, indexes, transactions, a Flask web layer and automated tests.

The code stays small enough for a fresher to read and explain. Each SQL query has a clear business purpose. The result is a GitHub-ready portfolio project that shows practical database skills, not only a user interface.

## 16. References

- MySQL 8.0 Reference Manual — <https://dev.mysql.com/doc/refman/8.0/en/>
- Flask Documentation — <https://flask.palletsprojects.com/>
- Bootstrap 5 Documentation — <https://getbootstrap.com/docs/5.3/>
- Chart.js Documentation — <https://www.chartjs.org/docs/latest/>
- mysql-connector-python Documentation — <https://dev.mysql.com/doc/connector-python/en/>

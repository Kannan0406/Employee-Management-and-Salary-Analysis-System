# Employee Management and Salary Analysis System

A full-stack web application for employee records, departments, attendance and salary history. It provides a centralized platform to add, update, delete, search and manage employee information, and uses real SQL for salary analysis. Built with **Python Flask**, **MySQL 8.0**, **Bootstrap 5** and **Chart.js**.

![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.1-000000?logo=flask&logoColor=white)
![MySQL](https://img.shields.io/badge/MySQL-8.0-4479A1?logo=mysql&logoColor=white)
![Bootstrap](https://img.shields.io/badge/Bootstrap-5.3-7952B3?logo=bootstrap&logoColor=white)
![Tests](https://img.shields.io/badge/tests-12%20passed-2ea44f)

---

## Table of contents

- [Project overview](#project-overview)
- [Problem statement](#problem-statement)
- [Objectives](#objectives)
- [Features](#features)
- [Technologies used](#technologies-used)
- [System architecture](#system-architecture)
- [Database schema](#database-schema)
- [ER diagram](#er-diagram)
- [SQL concepts implemented](#sql-concepts-implemented)
- [Sample queries and outputs](#sample-queries-and-outputs)
- [Installation on Windows](#installation-on-windows)
- [MySQL database configuration](#mysql-database-configuration)
- [How to run the project](#how-to-run-the-project)
- [Testing](#testing)
- [Reports](#reports)
- [Security and code quality](#security-and-code-quality)
- [Project folder structure](#project-folder-structure)
- [Documentation](#documentation)
- [Future enhancements](#future-enhancements)

---

## Project overview

The system stores 54 fictional employees in six departments, 1,620 attendance records and 42 starting salary revisions. It gives the user:

- a live dashboard with headcount, payroll and department charts,
- complete employee and department management,
- daily attendance with percentages,
- salary analysis for the highest, second-highest and third-highest earners, department averages, rankings and payroll,
- a library of 51 commented SQL queries with a safe run button,
- five downloadable CSV reports.

The project is small on purpose. There is no ORM and no JavaScript framework, so every SQL statement is visible and easy to explain in an interview.

## Problem statement

Small companies often keep employee details in spreadsheets. When the same department name is typed in every row, reports become inconsistent and salary history is lost. Managers cannot quickly answer questions such as:

- Which department costs the most in salaries?
- Who is the second-highest paid employee?
- Which employees earn more than their department average?
- How many days did each employee attend?
- What was the salary before the last revision?

This project replaces the spreadsheet with a normalized MySQL database, a web interface and practical SQL queries.

## Objectives

1. Design a normalized relational database up to 3NF.
2. Implement CRUD operations for employees and departments with validation.
3. Record attendance and calculate attendance percentages.
4. Track every salary change automatically with a trigger.
5. Answer 15+ salary analysis questions with SQL.
6. Demonstrate 30+ SQL concepts, including CTEs, window functions and procedures.
7. Generate CSV reports from live data.
8. Keep the code beginner-friendly and safe against SQL injection.

## Features

### Dashboard
- Total employees, departments, active employees
- Average, highest and lowest salary
- Total monthly payroll
- Department-wise employee doughnut chart
- Department-wise salary bar chart
- Recent hires and latest salary changes

### Employee management
- Add, view, update and delete employees (with confirmation)
- Search by name, email or employee ID
- Filter by department and employment status
- Sort by name, salary, hire date or ID
- Paginated table
- Server-side validation with clear error messages
- Salary history shown on the edit page

### Department management
- Add, edit, view and delete departments
- Department-wise employee list
- Monthly salary expenditure, average salary and highest salary
- Protected delete: a department with employees cannot be removed

### Attendance management
- Record attendance with date, check-in, check-out and status
- Duplicate protection per employee and date
- Filter by date, department and status
- Attendance percentage per employee with progress bars
- Summary cards for present, late and absent records

### Salary analysis
- Highest salary and highest-paid employee
- Second-highest and third-highest **distinct** salary
- Top five earners
- Company average salary and total payroll
- Department-wise average salary and payroll
- Employees earning above the company average
- Highest-paid employee in each department
- Employee salary ranking with `RANK()`
- Salary change history with raise percentages
- Salary band chart built with `CASE`

### SQL Query Library
- 51 queries: 46 read-only, 5 write/DDL examples
- Each entry shows title, concept, problem, SQL, explanation and expected output
- Run button for predefined read-only queries only
- Copy button
- Live result table with row count and execution time
- Search and category filters

### Reports
- Employee records
- Department-wise salary analysis
- Attendance records
- Salary history
- Monthly payroll

All reports are CSV files generated from live SQL, with UTF-8 support for the rupee symbol.

## Technologies used

| Layer | Technology | Purpose |
|---|---|---|
| Frontend | HTML5, CSS3, JavaScript | Structure, theme, interaction |
| UI | Bootstrap 5.3, Bootstrap Icons | Responsive layout and components |
| Charts | Chart.js 4 | Dashboard and salary charts |
| Backend | Python 3.11, Flask 3.1 | Routes, validation, templates |
| Database | MySQL 8.0 | Storage, constraints, analysis |
| DB driver | mysql-connector-python 9.4 | Parameterized SQL access |
| DB tool | MySQL Workbench | Running and checking SQL scripts |
| Testing | pytest 8.4 | Feature and database tests |

Everything is free and open source. No paid APIs or external AI services are used.

## System architecture

```mermaid
flowchart LR
    U[Browser] -->|HTML, CSS, JS| F[Flask app.py]
    F -->|Parameterized SQL| D[(MySQL 8.0<br/>employee_management)]
    F --> V[Jinja templates]
    F --> R[CSV reports]
    D --> T[Tables, views,<br/>procedures, triggers, indexes]
    U -->|Chart.js| C[Charts]
```

Request flow:

1. The browser requests a page from Flask.
2. Flask validates input and runs a parameterized query through `db.py`.
3. MySQL executes the query and returns dictionaries.
4. Jinja renders the page; Chart.js draws the charts from JSON data.

## Database schema

Database name: `employee_management`

### departments

| Column | Type | Notes |
|---|---|---|
| department_id | INT | Primary key, auto increment |
| department_name | VARCHAR(100) | Unique, not null |
| location | VARCHAR(100) | Not null |
| created_at | TIMESTAMP | Default current timestamp |

### employees

| Column | Type | Notes |
|---|---|---|
| employee_id | INT | Primary key, auto increment |
| first_name | VARCHAR(50) | Not null |
| last_name | VARCHAR(50) | Not null |
| email | VARCHAR(100) | Unique, not null |
| phone | VARCHAR(15) | Not null |
| gender | ENUM | Male, Female, Other |
| hire_date | DATE | Not null |
| department_id | INT | Foreign key → departments |
| designation | VARCHAR(100) | Not null |
| salary | DECIMAL(10,2) | Check: salary > 0 |
| employment_status | ENUM | Active, On Leave, Inactive |

### attendance

| Column | Type | Notes |
|---|---|---|
| attendance_id | INT | Primary key |
| employee_id | INT | Foreign key → employees, cascade delete |
| attendance_date | DATE | Not null |
| check_in | TIME | Nullable |
| check_out | TIME | Nullable |
| attendance_status | ENUM | Present, Absent, Late, Half Day, Leave |

Unique key: `(employee_id, attendance_date)` — one record per employee per day.

### salary_history

| Column | Type | Notes |
|---|---|---|
| salary_id | INT | Primary key |
| employee_id | INT | Foreign key → employees, cascade delete |
| previous_salary | DECIMAL(10,2) | Old salary |
| updated_salary | DECIMAL(10,2) | New salary |
| effective_date | DATE | Date of the change |
| created_at | TIMESTAMP | Insert time |

### Normalization

- **1NF:** every column holds one atomic value.
- **2NF:** all non-key columns depend on the whole primary key.
- **3NF:** department name and location are stored only in `departments`; employees store `department_id`. No transitive dependency remains.

## ER diagram

```mermaid
erDiagram
    DEPARTMENTS ||--o{ EMPLOYEES : "has"
    EMPLOYEES ||--o{ ATTENDANCE : "records"
    EMPLOYEES ||--o{ SALARY_HISTORY : "has"

    DEPARTMENTS {
        int department_id PK
        varchar department_name UK
        varchar location
        timestamp created_at
    }
    EMPLOYEES {
        int employee_id PK
        varchar first_name
        varchar last_name
        varchar email UK
        varchar phone
        enum gender
        date hire_date
        int department_id FK
        varchar designation
        decimal salary
        enum employment_status
    }
    ATTENDANCE {
        int attendance_id PK
        int employee_id FK
        date attendance_date
        time check_in
        time check_out
        enum attendance_status
    }
    SALARY_HISTORY {
        int salary_id PK
        int employee_id FK
        decimal previous_salary
        decimal updated_salary
        date effective_date
        timestamp created_at
    }
```

## SQL concepts implemented

| Concept | Where it is used |
|---|---|
| CREATE DATABASE / TABLE | `database/schema.sql` |
| ALTER TABLE | Adds `employment_status` and a CHECK constraint |
| INSERT / UPDATE / DELETE | Employee, department and attendance routes |
| SELECT / WHERE / DISTINCT | Lists, searches and filters |
| ORDER BY / LIMIT / OFFSET | Top earners, pagination, second/third highest |
| BETWEEN / LIKE / IN | Date filters, name search, department list |
| GROUP BY / HAVING | Department counts, salary summaries |
| Aggregate functions | `COUNT`, `SUM`, `AVG`, `MIN`, `MAX` |
| INNER JOIN | Employee + department details |
| LEFT JOIN / RIGHT JOIN | Departments with zero employees; all employees |
| CROSS JOIN | Department × status combinations |
| UNION / UNION ALL | Combined employee groups and counts |
| Nested subquery | Employees above company average |
| Correlated subquery | Highest-paid employee per department |
| CASE | Salary bands, attendance counts |
| CTE (`WITH`) | Department totals, top earner per department |
| Window functions | `ROW_NUMBER`, `RANK`, `DENSE_RANK`, running `SUM` |
| Views | `vw_employee_details`, `vw_department_summary`, `vw_attendance_summary`, `vw_salary_ranking` |
| Stored procedures | Payroll, attendance percentage, salary update |
| Triggers | Salary change history |
| Indexes | Name, salary, department, date, status |
| Transactions | `sp_update_salary`, write examples, rollback |
| Primary / foreign keys | All four tables |
| 3NF | Separate departments table, no repeated data |

The full list is in [`docs/SQL_CONCEPTS_EXPLANATION.md`](docs/SQL_CONCEPTS_EXPLANATION.md) and the library page.

## Sample queries and outputs

### 1. Second-highest distinct salary

```sql
SELECT MAX(salary) AS second_highest_salary
FROM employees
WHERE salary < (SELECT MAX(salary) FROM employees);
```

Output (sample data, one row):

| second_highest_salary |
|---:|
| 131300.00 |

### 2. Highest-paid employee per department

```sql
SELECT d.department_name, e.first_name, e.last_name, e.salary
FROM employees e
INNER JOIN departments d ON d.department_id = e.department_id
WHERE e.salary = (
    SELECT MAX(e2.salary)
    FROM employees e2
    WHERE e2.department_id = e.department_id
)
ORDER BY e.salary DESC;
```

Output: six rows — one top earner for each department.

### 3. Department payroll with HAVING

```sql
SELECT d.department_name, SUM(e.salary) AS monthly_payroll
FROM departments d
INNER JOIN employees e ON e.department_id = d.department_id
GROUP BY d.department_id, d.department_name
HAVING SUM(e.salary) > 700000
ORDER BY monthly_payroll DESC;
```

Output: only departments whose total salary is above 700000.

### 4. Attendance percentage with CASE

```sql
SELECT e.employee_id,
       ROUND(
         SUM(CASE WHEN a.attendance_status IN ('Present', 'Late') THEN 1 ELSE 0 END)
         / NULLIF(COUNT(a.attendance_id), 0) * 100, 2
       ) AS attendance_percentage
FROM employees e
LEFT JOIN attendance a ON a.employee_id = e.employee_id
GROUP BY e.employee_id;
```

Output: one percentage per employee. `NULLIF` prevents division by zero.

### 5. Salary change trigger

```sql
UPDATE employees SET salary = 95000.00 WHERE employee_id = 1;
```

The `BEFORE UPDATE` trigger writes one row to `salary_history` with the old salary, the new salary and today's date. No extra application code is needed.

All 51 queries appear in the **SQL Query Library** page and in [`database/queries.sql`](database/queries.sql).

## Installation on Windows

### Prerequisites

- Windows 10 or 11
- Python 3.11 or newer
- MySQL 8.0 with MySQL Workbench
- Git (optional)

### Step 1 — Install Python

Download Python from <https://www.python.org/downloads/windows/>. During setup, tick **Add python.exe to PATH**.

Check it:

```bat
python --version
```

### Step 2 — Install MySQL 8.0

1. Download **MySQL Installer** from <https://dev.mysql.com/downloads/installer/>.
2. Choose **Developer Default** or select **MySQL Server 8.0** and **MySQL Workbench**.
3. Keep the default port **3306**.
4. Set a root password and remember it. It goes in `.env`, never in the code.
5. Let the installer start the Windows service **MySQL80**.

Check the server:

```bat
sc query MySQL80
```

### Step 3 — Get the project

```bat
cd D:\projects
git clone <your-repository-url>
cd "Employee Management and Salary Analysis System"
```

If you downloaded a ZIP, extract it and open a terminal in that folder.

### Step 4 — Create a virtual environment

```bat
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

### Step 5 — Create the database

Option A — Python installer (recommended):

```bat
copy .env.example .env
notepad .env
```

Set `DB_PASSWORD` to your MySQL root password, then run:

```bat
python init_db.py
```

Expected output:

```text
OK  database/schema.sql: 9 statements
OK  database/sample_data.sql: 21 statements
...
Database ready.
  departments: 6
  employees: 54
  attendance: 1620
  salary_history: 42
```

Option B — MySQL Workbench:

1. Open MySQL Workbench and connect to your local server.
2. Open `Employee_Management_SQL_Project.sql`.
3. Run the whole script with the lightning icon.
4. Refresh the SCHEMAS panel and open `employee_management`.

### Step 6 — Run the app

```bat
python app.py
```

Open <http://127.0.0.1:5000> in a browser.

## MySQL database configuration

The app reads these values from `.env`:

```env
SECRET_KEY=change-this-to-a-random-string
DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=employee_management
FLASK_DEBUG=1
```

Rules:

- Copy `.env.example` to `.env`. `.env` is ignored by Git.
- Never commit a real password.
- The app uses `mysql-connector-python` with `%s` placeholders, not string formatting.
- If MySQL is on a different port, update `DB_PORT`.

## How to run the project

```bat
.venv\Scripts\activate
python app.py
```

Then open <http://127.0.0.1:5000>.

Pages:

| URL | Page |
|---|---|
| `/` | Dashboard |
| `/employees` | Employee directory |
| `/departments` | Departments |
| `/attendance` | Attendance |
| `/salary-analysis` | Salary analysis |
| `/sql-library` | SQL Query Library |
| `/reports` | CSV reports |
| `/about` | About project |

## Testing

The test suite uses a **separate database** named `employee_management_test`. It never changes the demo data. The MySQL user needs `CREATE` and `DROP` privileges.

```bat
.venv\Scripts\activate
python -m pytest tests -q
```

Result on the development machine (MySQL 8.0.44, Python 3.11.9):

```text
12 passed in 3.03s
```

What is tested:

- Every page loads (200)
- Employee search, filter and pagination
- Employee add, edit, delete
- Salary trigger writes the correct old and new salary
- Salary analysis values match independent SQL calculations
- Input validation and duplicate email handling
- Department add, edit, view and delete
- A department with employees cannot be deleted
- Attendance record, duplicate protection and validation
- Query runner returns real rows and blocks write queries
- All five CSV reports have the correct headers
- 404 page

Extra checks used during development:

- `python tools/check_queries.py` runs all 46 read-only library queries against MySQL.
- The standalone `Employee_Management_SQL_Project.sql` was executed in MySQL 8.0 without errors.

The test suite creates and drops `employee_management_test` automatically. If you do not want that, do not run the tests against a shared server.

## Reports

| Report | Contents |
|---|---|
| Employee records | Full directory with contact and department details |
| Department salary analysis | Headcount, total, average and highest salary |
| Attendance records | All attendance rows with employee and department |
| Salary history | Old salary, new salary, increase and date |
| Monthly payroll | Salary cost per department, inactive staff excluded |

Files are generated on demand with `SELECT` queries and a fixed column list.

## Security and code quality

- **SQL injection:** all values use `%s` placeholders. `ORDER BY` uses a whitelist.
- **No arbitrary SQL endpoint:** the run route accepts a query ID and checks a server-side library. Only `SELECT`, `WITH` and `CALL` of fixed queries are allowed.
- **Input validation:** names, email, phone, dates, salary, status, department and attendance times are checked on the server.
- **Credentials:** stored in `.env`; `.env` is gitignored.
- **Foreign keys:** prevent orphan rows; delete rules are explicit.
- **Transactions:** salary procedure uses `START TRANSACTION`, `COMMIT` and a rollback handler.
- **Error handling:** a database error shows a helpful setup page instead of a stack trace.
- **Code structure:** small helper layer (`db.py`), validation functions, comments and clear names.

This is a local portfolio project without user accounts. Add authentication and CSRF protection before exposing it on the public internet.

## Project folder structure

```text
Employee Management and Salary Analysis System/
├── app.py
├── config.py
├── db.py
├── init_db.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
├── Employee_Management_SQL_Project.sql
├── database/
│   ├── schema.sql
│   ├── sample_data.sql
│   ├── queries.sql
│   ├── views.sql
│   ├── procedures.sql
│   ├── triggers.sql
│   └── indexes.sql
├── templates/
│   ├── base.html
│   ├── dashboard.html
│   ├── employees/
│   │   ├── list.html
│   │   └── form.html
│   ├── departments/
│   │   ├── list.html
│   │   ├── form.html
│   │   └── detail.html
│   ├── attendance.html
│   ├── salary_analysis.html
│   ├── sql_library.html
│   ├── reports.html
│   ├── about.html
│   └── errors/
│       ├── 404.html
│       └── 500.html
├── static/
│   ├── css/style.css
│   └── js/main.js
├── tests/
│   ├── conftest.py
│   └── test_app.py
├── docs/
│   ├── PROJECT_REPORT.md
│   ├── SQL_CONCEPTS_EXPLANATION.md
│   └── INTERVIEW_QUESTIONS.md
└── tools/
    ├── generate_sample_data.py
    ├── export_queries.py
    ├── build_standalone_sql.py
    ├── check_queries.py
    └── smoke_test.py
```

## Documentation

- [`docs/PROJECT_REPORT.md`](docs/PROJECT_REPORT.md) — full academic-style project report
- [`docs/SQL_CONCEPTS_EXPLANATION.md`](docs/SQL_CONCEPTS_EXPLANATION.md) — every SQL concept with project examples
- [`docs/INTERVIEW_QUESTIONS.md`](docs/INTERVIEW_QUESTIONS.md) — 32 interview questions with answers

## Future enhancements

- Login and role-based access (HR admin, manager, viewer)
- Employee profile photo and document upload
- Leave request workflow with approval
- Monthly payroll processing with deductions and taxes
- Attendance check-in/check-out API from a device
- Excel export with formatting
- Pagination and server-side filtering for attendance
- Automated email alerts for salary revisions
- Docker Compose setup for one-command startup
- REST API documented with OpenAPI

---

Built as a fresher-friendly portfolio project to demonstrate practical MySQL and Flask skills. The sample data is fictional.

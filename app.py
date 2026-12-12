"""Employee Management and Salary Analysis System - Flask application.

Run:
    python app.py
Requires a configured .env and a database created with init_db.py.
"""
import csv
import io
import re
from datetime import date, datetime
from decimal import Decimal, InvalidOperation

from flask import (
    Flask,
    Response,
    flash,
    jsonify,
    redirect,
    render_template,
    request,
    url_for,
)

import db
from config import Config
from db import DatabaseError
from sql_library import QUERIES

app = Flask(__name__)
app.config.from_object(Config)

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[A-Za-z]{2,}$")
NAME_RE = re.compile(r"^[A-Za-z][A-Za-z .'-]{1,49}$")
PHONE_RE = re.compile(r"^[0-9+\-\s]{10,15}$")
STATUSES = ("Active", "Inactive", "On Leave")
GENDERS = ("Male", "Female", "Other")
ATTENDANCE_STATUSES = ("Present", "Absent", "Late", "Half Day", "Leave")
QUERY_BY_ID = {query["id"]: query for query in QUERIES}
CATEGORIES = ["Employees", "Departments", "Attendance", "Salary", "Advanced", "Write examples"]

app.teardown_appcontext(db.close_db)


# ------------------------------------------------------------------
# Template helpers
# ------------------------------------------------------------------
def format_inr(value):
    """Format a number with Indian digit grouping, e.g. 1254000 -> ₹12,54,000."""
    if value is None:
        return "—"
    try:
        amount = int(round(float(value)))
    except (TypeError, ValueError):
        return "—"
    negative = amount < 0
    digits = str(abs(amount))
    if len(digits) > 3:
        head, tail = digits[:-3], digits[-3:]
        groups = []
        while len(head) > 2:
            groups.insert(0, head[-2:])
            head = head[:-2]
        if head:
            groups.insert(0, head)
        digits = ",".join(groups) + "," + tail
    return ("-₹" if negative else "₹") + digits


def format_date(value, pattern="%d %b %Y"):
    if not value:
        return "—"
    if isinstance(value, str):
        try:
            value = datetime.strptime(value, "%Y-%m-%d")
        except ValueError:
            return value
    return value.strftime(pattern)


def initials(first_name="", last_name=""):
    return f"{first_name[:1]}{last_name[:1]}".upper()


app.jinja_env.filters["inr"] = format_inr
app.jinja_env.filters["nice_date"] = format_date
app.jinja_env.filters["initials"] = initials


@app.context_processor
def inject_globals():
    return {"current_year": date.today().year, "today_iso": date.today().isoformat()}


# ------------------------------------------------------------------
# Validation
# ------------------------------------------------------------------
def parse_employee_form(form):
    """Return clean employee values and a dictionary of errors."""
    data = {
        "first_name": form.get("first_name", "").strip(),
        "last_name": form.get("last_name", "").strip(),
        "email": form.get("email", "").strip().lower(),
        "phone": form.get("phone", "").strip(),
        "gender": form.get("gender", "").strip(),
        "hire_date": form.get("hire_date", "").strip(),
        "department_id": form.get("department_id", "").strip(),
        "designation": form.get("designation", "").strip(),
        "salary": form.get("salary", "").strip(),
        "employment_status": form.get("employment_status", "").strip(),
    }
    errors = {}

    for field, label in (("first_name", "First name"), ("last_name", "Last name")):
        if not data[field]:
            errors[field] = f"{label} is required."
        elif not NAME_RE.match(data[field]):
            errors[field] = f"{label} must be 2-50 letters, spaces, dots, hyphens or apostrophes."

    if not data["email"]:
        errors["email"] = "Email is required."
    elif len(data["email"]) > 100 or not EMAIL_RE.match(data["email"]):
        errors["email"] = "Enter a valid email address, for example name@company.com."

    digits = re.sub(r"\D", "", data["phone"])
    if not data["phone"]:
        errors["phone"] = "Phone is required."
    elif not PHONE_RE.match(data["phone"]) or not 10 <= len(digits) <= 13:
        errors["phone"] = "Phone must contain 10-13 digits. Spaces, + and - are allowed."

    if data["gender"] not in GENDERS:
        errors["gender"] = "Choose a valid gender."

    hire_date = None
    if not data["hire_date"]:
        errors["hire_date"] = "Hire date is required."
    else:
        try:
            hire_date = datetime.strptime(data["hire_date"], "%Y-%m-%d").date()
            if hire_date > date.today():
                errors["hire_date"] = "Hire date cannot be in the future."
        except ValueError:
            errors["hire_date"] = "Use a valid date (YYYY-MM-DD)."

    department_id = None
    if not data["department_id"]:
        errors["department_id"] = "Choose a department."
    else:
        try:
            department_id = int(data["department_id"])
        except ValueError:
            errors["department_id"] = "Choose a valid department."

    if not data["designation"]:
        errors["designation"] = "Designation is required."
    elif not 2 <= len(data["designation"]) <= 100:
        errors["designation"] = "Designation must be 2-100 characters."

    salary = None
    if not data["salary"]:
        errors["salary"] = "Salary is required."
    else:
        try:
            salary = Decimal(data["salary"])
            if salary <= 0:
                errors["salary"] = "Salary must be greater than zero."
            elif salary > Decimal("10000000"):
                errors["salary"] = "Salary looks too large. Use a value below 1,00,00,000."
            else:
                salary = salary.quantize(Decimal("0.01"))
        except InvalidOperation:
            errors["salary"] = "Salary must be a number."

    if data["employment_status"] not in STATUSES:
        errors["employment_status"] = "Choose a valid employment status."

    data["hire_date"] = hire_date
    data["department_id"] = department_id
    data["salary"] = salary
    return data, errors


def parse_department_form(form):
    data = {
        "department_name": form.get("department_name", "").strip(),
        "location": form.get("location", "").strip(),
    }
    errors = {}
    if not 2 <= len(data["department_name"]) <= 100:
        errors["department_name"] = "Department name must be 2-100 characters."
    if not 2 <= len(data["location"]) <= 100:
        errors["location"] = "Location must be 2-100 characters."
    return data, errors


def employee_to_form(employee):
    if not employee:
        return {}
    return {
        key: "" if employee.get(key) is None else str(employee.get(key))
        for key in (
            "first_name", "last_name", "email", "phone", "gender", "hire_date",
            "department_id", "designation", "salary", "employment_status",
        )
    }


# ------------------------------------------------------------------
# Dashboard
# ------------------------------------------------------------------
@app.route("/")
def dashboard():
    stats = db.query_one(
        """SELECT COUNT(*) AS total_employees,
                  SUM(employment_status = 'Active') AS active_employees,
                  ROUND(AVG(salary), 2) AS average_salary,
                  MAX(salary) AS highest_salary,
                  MIN(salary) AS lowest_salary,
                  COALESCE(SUM(CASE WHEN employment_status <> 'Inactive'
                                    THEN salary ELSE 0 END), 0) AS total_payroll
           FROM employees"""
    )
    department_count = db.query_one("SELECT COUNT(*) AS total FROM departments")
    departments = db.query_all(
        """SELECT d.department_name,
                  COUNT(e.employee_id) AS employee_count,
                  COALESCE(SUM(CASE WHEN e.employment_status <> 'Inactive'
                                    THEN e.salary ELSE 0 END), 0) AS total_salary,
                  COALESCE(ROUND(AVG(e.salary), 2), 0) AS average_salary
           FROM departments d
           LEFT JOIN employees e ON e.department_id = d.department_id
           GROUP BY d.department_id, d.department_name
           ORDER BY employee_count DESC, d.department_name"""
    )
    recent_hires = db.query_all(
        """SELECT e.employee_id, e.first_name, e.last_name, e.designation,
                  e.hire_date, d.department_name
           FROM employees e
           INNER JOIN departments d ON d.department_id = e.department_id
           ORDER BY e.hire_date DESC
           LIMIT 5"""
    )
    recent_changes = db.query_all(
        """SELECT sh.previous_salary, sh.updated_salary, sh.effective_date,
                  e.first_name, e.last_name
           FROM salary_history sh
           INNER JOIN employees e ON e.employee_id = sh.employee_id
           ORDER BY sh.effective_date DESC, sh.salary_id DESC
           LIMIT 5"""
    )
    return render_template(
        "dashboard.html",
        page_title="Dashboard",
        active_page="dashboard",
        stats=stats,
        department_count=department_count["total"],
        departments=departments,
        recent_hires=recent_hires,
        recent_changes=recent_changes,
    )


# ------------------------------------------------------------------
# Employees
# ------------------------------------------------------------------
@app.route("/employees")
def employees():
    q = request.args.get("q", "").strip()
    department_id = request.args.get("department", type=int)
    status = request.args.get("status", "").strip()
    sort = request.args.get("sort", "name")
    page = max(request.args.get("page", 1, type=int), 1)
    per_page = 12

    sort_options = {
        "name": "e.first_name ASC, e.last_name ASC",
        "salary_desc": "e.salary DESC",
        "salary_asc": "e.salary ASC",
        "hire_date": "e.hire_date DESC",
        "employee_id": "e.employee_id ASC",
    }
    order_by = sort_options.get(sort, sort_options["name"])

    conditions = ["1 = 1"]
    params = []
    if q:
        conditions.append(
            "(CONCAT(e.first_name, ' ', e.last_name) LIKE %s OR e.email LIKE %s "
            "OR e.employee_id = %s)"
        )
        numeric_id = int(q) if q.isdigit() else -1
        params.extend([f"%{q}%", f"%{q}%", numeric_id])
    if department_id:
        conditions.append("e.department_id = %s")
        params.append(department_id)
    if status in STATUSES:
        conditions.append("e.employment_status = %s")
        params.append(status)
    where_sql = " AND ".join(conditions)

    total_row = db.query_one(
        f"""SELECT COUNT(*) AS total
            FROM employees e
            INNER JOIN departments d ON d.department_id = e.department_id
            WHERE {where_sql}""",
        tuple(params),
    )
    total = total_row["total"]
    total_pages = max((total + per_page - 1) // per_page, 1)
    page = min(page, total_pages)
    offset = (page - 1) * per_page

    employees_rows = db.query_all(
        f"""SELECT e.employee_id, e.first_name, e.last_name, e.email, e.phone,
                   e.designation, e.salary, e.hire_date, e.employment_status,
                   e.department_id, d.department_name
            FROM employees e
            INNER JOIN departments d ON d.department_id = e.department_id
            WHERE {where_sql}
            ORDER BY {order_by}
            LIMIT %s OFFSET %s""",
        tuple(params + [per_page, offset]),
    )
    departments_list = db.query_all(
        "SELECT department_id, department_name FROM departments ORDER BY department_name"
    )
    return render_template(
        "employees/list.html",
        page_title="Employees",
        active_page="employees",
        employees=employees_rows,
        departments=departments_list,
        q=q,
        selected_department=department_id,
        selected_status=status,
        sort=sort,
        page=page,
        total_pages=total_pages,
        total=total,
        per_page=per_page,
        start_index=offset + 1 if total else 0,
        end_index=min(offset + len(employees_rows), total),
    )


@app.route("/employees/add", methods=["GET", "POST"])
def employee_add():
    departments_list = db.query_all(
        "SELECT department_id, department_name FROM departments ORDER BY department_name"
    )
    errors = {}
    form = {}
    if request.method == "POST":
        form = request.form.to_dict()
        data, errors = parse_employee_form(request.form)
        if not errors and not db.query_one(
            "SELECT department_id FROM departments WHERE department_id = %s",
            (data["department_id"],),
        ):
            errors["department_id"] = "That department does not exist."
        if not errors:
            try:
                employee_id = db.execute(
                    """INSERT INTO employees
                       (first_name, last_name, email, phone, gender, hire_date,
                        department_id, designation, salary, employment_status)
                       VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)""",
                    (
                        data["first_name"], data["last_name"], data["email"],
                        data["phone"], data["gender"], data["hire_date"],
                        data["department_id"], data["designation"],
                        data["salary"], data["employment_status"],
                    ),
                )
                flash(f"Employee added successfully (ID {employee_id}).", "success")
                return redirect(url_for("employees"))
            except DatabaseError as exc:
                if exc.errno == 1062:
                    errors["email"] = "That email address is already used."
                else:
                    raise

    return render_template(
        "employees/form.html",
        page_title="Add employee",
        active_page="employees",
        form=form,
        errors=errors,
        employee=None,
        departments=departments_list,
        salary_history=[],
    )


@app.route("/employees/<int:employee_id>/edit", methods=["GET", "POST"])
def employee_edit(employee_id):
    employee = db.query_one(
        "SELECT * FROM employees WHERE employee_id = %s", (employee_id,)
    )
    if not employee:
        flash("Employee not found.", "danger")
        return redirect(url_for("employees"))

    departments_list = db.query_all(
        "SELECT department_id, department_name FROM departments ORDER BY department_name"
    )
    errors = {}
    form = employee_to_form(employee)

    if request.method == "POST":
        form = request.form.to_dict()
        data, errors = parse_employee_form(request.form)
        if not errors and not db.query_one(
            "SELECT department_id FROM departments WHERE department_id = %s",
            (data["department_id"],),
        ):
            errors["department_id"] = "That department does not exist."
        if not errors:
            try:
                db.execute(
                    """UPDATE employees
                       SET first_name = %s, last_name = %s, email = %s, phone = %s,
                           gender = %s, hire_date = %s, department_id = %s,
                           designation = %s, salary = %s, employment_status = %s
                       WHERE employee_id = %s""",
                    (
                        data["first_name"], data["last_name"], data["email"],
                        data["phone"], data["gender"], data["hire_date"],
                        data["department_id"], data["designation"],
                        data["salary"], data["employment_status"], employee_id,
                    ),
                )
                if data["salary"] != employee["salary"]:
                    flash(
                        "Employee updated. The salary change was saved in salary history.",
                        "success",
                    )
                else:
                    flash("Employee updated successfully.", "success")
                return redirect(url_for("employees"))
            except DatabaseError as exc:
                if exc.errno == 1062:
                    errors["email"] = "That email address is already used."
                else:
                    raise

    salary_history = db.query_all(
        """SELECT previous_salary, updated_salary, effective_date
           FROM salary_history
           WHERE employee_id = %s
           ORDER BY effective_date DESC, salary_id DESC""",
        (employee_id,),
    )
    return render_template(
        "employees/form.html",
        page_title="Edit employee",
        active_page="employees",
        form=form,
        errors=errors,
        employee=employee,
        departments=departments_list,
        salary_history=salary_history,
    )


@app.route("/employees/<int:employee_id>/delete", methods=["POST"])
def employee_delete(employee_id):
    employee = db.query_one(
        "SELECT employee_id, first_name, last_name FROM employees WHERE employee_id = %s",
        (employee_id,),
    )
    if not employee:
        flash("Employee not found.", "danger")
    else:
        db.execute("DELETE FROM employees WHERE employee_id = %s", (employee_id,))
        flash(
            f"{employee['first_name']} {employee['last_name']} was deleted. "
            "Attendance and salary history were removed by the foreign key cascade.",
            "success",
        )
    return redirect(url_for("employees"))


# ------------------------------------------------------------------
# Departments
# ------------------------------------------------------------------
@app.route("/departments")
def departments():
    rows = db.query_all(
        """SELECT d.department_id, d.department_name, d.location,
                  COUNT(e.employee_id) AS employee_count,
                  COALESCE(SUM(CASE WHEN e.employment_status <> 'Inactive'
                                    THEN e.salary ELSE 0 END), 0) AS total_salary,
                  COALESCE(ROUND(AVG(e.salary), 2), 0) AS average_salary
           FROM departments d
           LEFT JOIN employees e ON e.department_id = d.department_id
           GROUP BY d.department_id, d.department_name, d.location
           ORDER BY d.department_name"""
    )
    totals = db.query_one(
        """SELECT COUNT(*) AS department_count,
                  COALESCE(SUM(employee_count), 0) AS employee_count,
                  COALESCE(SUM(total_salary), 0) AS total_payroll
           FROM (
               SELECT d.department_id,
                      COUNT(e.employee_id) AS employee_count,
                      COALESCE(SUM(CASE WHEN e.employment_status <> 'Inactive'
                                        THEN e.salary ELSE 0 END), 0) AS total_salary
               FROM departments d
               LEFT JOIN employees e ON e.department_id = d.department_id
               GROUP BY d.department_id
           ) AS summary"""
    )
    return render_template(
        "departments/list.html",
        page_title="Departments",
        active_page="departments",
        departments=rows,
        totals=totals,
    )


@app.route("/departments/add", methods=["GET", "POST"])
def department_add():
    form = {}
    errors = {}
    if request.method == "POST":
        form = request.form.to_dict()
        data, errors = parse_department_form(request.form)
        if not errors:
            try:
                db.execute(
                    "INSERT INTO departments (department_name, location) VALUES (%s, %s)",
                    (data["department_name"], data["location"]),
                )
                flash("Department added successfully.", "success")
                return redirect(url_for("departments"))
            except DatabaseError as exc:
                if exc.errno == 1062:
                    errors["department_name"] = "That department name already exists."
                else:
                    raise
    return render_template(
        "departments/form.html",
        page_title="Add department",
        active_page="departments",
        form=form,
        errors=errors,
        department=None,
    )


@app.route("/departments/<int:department_id>/edit", methods=["GET", "POST"])
def department_edit(department_id):
    department = db.query_one(
        "SELECT * FROM departments WHERE department_id = %s", (department_id,)
    )
    if not department:
        flash("Department not found.", "danger")
        return redirect(url_for("departments"))

    form = {"department_name": department["department_name"], "location": department["location"]}
    errors = {}
    if request.method == "POST":
        form = request.form.to_dict()
        data, errors = parse_department_form(request.form)
        if not errors:
            try:
                db.execute(
                    "UPDATE departments SET department_name = %s, location = %s "
                    "WHERE department_id = %s",
                    (data["department_name"], data["location"], department_id),
                )
                flash("Department updated successfully.", "success")
                return redirect(url_for("departments"))
            except DatabaseError as exc:
                if exc.errno == 1062:
                    errors["department_name"] = "That department name already exists."
                else:
                    raise
    return render_template(
        "departments/form.html",
        page_title="Edit department",
        active_page="departments",
        form=form,
        errors=errors,
        department=department,
    )


@app.route("/departments/<int:department_id>")
def department_detail(department_id):
    department = db.query_one(
        "SELECT * FROM departments WHERE department_id = %s", (department_id,)
    )
    if not department:
        flash("Department not found.", "danger")
        return redirect(url_for("departments"))

    stats = db.query_one(
        """SELECT COUNT(*) AS employee_count,
                  COALESCE(SUM(CASE WHEN employment_status <> 'Inactive'
                                    THEN salary ELSE 0 END), 0) AS total_salary,
                  COALESCE(ROUND(AVG(salary), 2), 0) AS average_salary,
                  COALESCE(MAX(salary), 0) AS highest_salary
           FROM employees WHERE department_id = %s""",
        (department_id,),
    )
    members = db.query_all(
        """SELECT employee_id, first_name, last_name, email, designation,
                  salary, hire_date, employment_status
           FROM employees WHERE department_id = %s
           ORDER BY salary DESC""",
        (department_id,),
    )
    return render_template(
        "departments/detail.html",
        page_title=department["department_name"],
        active_page="departments",
        department=department,
        stats=stats,
        members=members,
    )


@app.route("/departments/<int:department_id>/delete", methods=["POST"])
def department_delete(department_id):
    department = db.query_one(
        "SELECT department_name FROM departments WHERE department_id = %s",
        (department_id,),
    )
    if not department:
        flash("Department not found.", "danger")
        return redirect(url_for("departments"))

    count = db.query_one(
        "SELECT COUNT(*) AS total FROM employees WHERE department_id = %s",
        (department_id,),
    )["total"]
    if count:
        flash(
            f"Cannot delete {department['department_name']}. "
            f"It still has {count} employee(s). Move them first.",
            "danger",
        )
    else:
        db.execute("DELETE FROM departments WHERE department_id = %s", (department_id,))
        flash("Department deleted.", "success")
    return redirect(url_for("departments"))


# ------------------------------------------------------------------
# Attendance
# ------------------------------------------------------------------
@app.route("/attendance")
def attendance():
    attendance_date = request.args.get("date", "").strip()
    department_id = request.args.get("department", type=int)
    status = request.args.get("status", "").strip()

    conditions = ["1 = 1"]
    params = []
    if attendance_date:
        try:
            datetime.strptime(attendance_date, "%Y-%m-%d")
            conditions.append("a.attendance_date = %s")
            params.append(attendance_date)
        except ValueError:
            flash("Invalid date filter. Showing recent records.", "warning")
            attendance_date = ""
    if department_id:
        conditions.append("e.department_id = %s")
        params.append(department_id)
    if status in ATTENDANCE_STATUSES:
        conditions.append("a.attendance_status = %s")
        params.append(status)
    where_sql = " AND ".join(conditions)

    records = db.query_all(
        f"""SELECT a.attendance_id, a.attendance_date, a.check_in, a.check_out,
                   a.attendance_status, e.employee_id, e.first_name, e.last_name,
                   d.department_name
            FROM attendance a
            INNER JOIN employees e ON e.employee_id = a.employee_id
            INNER JOIN departments d ON d.department_id = e.department_id
            WHERE {where_sql}
            ORDER BY a.attendance_date DESC, e.first_name, e.last_name
            LIMIT 50""",
        tuple(params),
    )
    summary = db.query_one(
        f"""SELECT COUNT(*) AS total_records,
                   COALESCE(SUM(a.attendance_status = 'Present'), 0) AS present,
                   COALESCE(SUM(a.attendance_status = 'Late'), 0) AS late,
                   COALESCE(SUM(a.attendance_status = 'Absent'), 0) AS absent
            FROM attendance a
            INNER JOIN employees e ON e.employee_id = a.employee_id
            WHERE {where_sql}""",
        tuple(params),
    )
    percentages = db.query_all(
        """SELECT employee_id, full_name, total_records, present_days, late_days,
                  absent_days, attendance_percentage
           FROM vw_attendance_summary
           WHERE total_records > 0
           ORDER BY attendance_percentage DESC, full_name
           LIMIT 100"""
    )
    employee_options = db.query_all(
        """SELECT employee_id, first_name, last_name, employment_status
           FROM employees
           WHERE employment_status <> 'Inactive'
           ORDER BY first_name, last_name"""
    )
    departments_list = db.query_all(
        "SELECT department_id, department_name FROM departments ORDER BY department_name"
    )
    return render_template(
        "attendance.html",
        page_title="Attendance",
        active_page="attendance",
        records=records,
        summary=summary,
        percentages=percentages,
        employees=employee_options,
        departments=departments_list,
        selected_date=attendance_date,
        selected_department=department_id,
        selected_status=status,
    )


@app.route("/attendance/record", methods=["POST"])
def attendance_record():
    employee_id = request.form.get("employee_id", "").strip()
    attendance_date = request.form.get("attendance_date", "").strip()
    status = request.form.get("attendance_status", "").strip()
    check_in = request.form.get("check_in", "").strip()
    check_out = request.form.get("check_out", "").strip()
    errors = []

    if not employee_id.isdigit() or not db.query_one(
        "SELECT employee_id FROM employees WHERE employee_id = %s", (employee_id,)
    ):
        errors.append("Choose a valid employee.")
    try:
        parsed_date = datetime.strptime(attendance_date, "%Y-%m-%d").date()
        if parsed_date > date.today():
            errors.append("Attendance date cannot be in the future.")
    except ValueError:
        errors.append("Choose a valid attendance date.")
    if status not in ATTENDANCE_STATUSES:
        errors.append("Choose a valid attendance status.")

    for value, label in ((check_in, "Check-in"), (check_out, "Check-out")):
        if value:
            try:
                datetime.strptime(value, "%H:%M")
            except ValueError:
                errors.append(f"{label} must use HH:MM.")

    if status in ("Present", "Late", "Half Day") and not check_in:
        errors.append("Check-in time is required for this status.")
    if check_in and check_out:
        try:
            if datetime.strptime(check_out, "%H:%M") <= datetime.strptime(check_in, "%H:%M"):
                errors.append("Check-out must be later than check-in.")
        except ValueError:
            pass

    if status in ("Absent", "Leave"):
        check_in = ""
        check_out = ""

    if errors:
        for message in errors:
            flash(message, "danger")
        return redirect(url_for("attendance"))

    try:
        db.execute(
            """INSERT INTO attendance
               (employee_id, attendance_date, check_in, check_out, attendance_status)
               VALUES (%s, %s, %s, %s, %s)""",
            (
                int(employee_id), attendance_date, check_in or None,
                check_out or None, status,
            ),
        )
        flash("Attendance recorded successfully.", "success")
    except DatabaseError as exc:
        if exc.errno == 1062:
            flash("Attendance for that employee and date already exists.", "warning")
        else:
            raise
    return redirect(url_for("attendance", date=attendance_date))


# ------------------------------------------------------------------
# Salary analysis
# ------------------------------------------------------------------
@app.route("/salary-analysis")
def salary_analysis():
    stats = db.query_one(
        """SELECT COUNT(*) AS employee_count,
                  ROUND(AVG(salary), 2) AS average_salary,
                  SUM(CASE WHEN employment_status <> 'Inactive' THEN salary ELSE 0 END)
                      AS total_payroll,
                  MAX(salary) AS highest_salary,
                  MIN(salary) AS lowest_salary
           FROM employees"""
    )
    highest = db.query_one(
        """SELECT e.employee_id, e.first_name, e.last_name, e.designation,
                  e.salary, d.department_name
           FROM employees e
           INNER JOIN departments d ON d.department_id = e.department_id
           ORDER BY e.salary DESC
           LIMIT 1"""
    )
    second = db.query_one(
        "SELECT DISTINCT salary FROM employees ORDER BY salary DESC LIMIT 1 OFFSET 1"
    )
    third = db.query_one(
        "SELECT DISTINCT salary FROM employees ORDER BY salary DESC LIMIT 1 OFFSET 2"
    )
    top_five = db.query_all(
        """SELECT e.first_name, e.last_name, e.designation, e.salary,
                  d.department_name
           FROM employees e
           INNER JOIN departments d ON d.department_id = e.department_id
           ORDER BY e.salary DESC
           LIMIT 5"""
    )
    department_salaries = db.query_all(
        """SELECT d.department_name,
                  COUNT(e.employee_id) AS employee_count,
                  ROUND(AVG(e.salary), 2) AS average_salary,
                  SUM(CASE WHEN e.employment_status <> 'Inactive'
                           THEN e.salary ELSE 0 END) AS total_salary
           FROM departments d
           INNER JOIN employees e ON e.department_id = d.department_id
           GROUP BY d.department_id, d.department_name
           ORDER BY average_salary DESC"""
    )
    above_average = db.query_all(
        """SELECT e.employee_id, e.first_name, e.last_name, e.designation,
                  e.salary, d.department_name
           FROM employees e
           INNER JOIN departments d ON d.department_id = e.department_id
           WHERE e.salary > (SELECT AVG(salary) FROM employees)
           ORDER BY e.salary DESC
           LIMIT 10"""
    )
    highest_per_department = db.query_all(
        """SELECT d.department_name, e.first_name, e.last_name, e.salary
           FROM employees e
           INNER JOIN departments d ON d.department_id = e.department_id
           WHERE e.salary = (
               SELECT MAX(e2.salary) FROM employees e2
               WHERE e2.department_id = e.department_id
           )
           ORDER BY e.salary DESC"""
    )
    ranking = db.query_all(
        """SELECT RANK() OVER (ORDER BY salary DESC) AS salary_rank,
                  employee_id,
                  CONCAT(first_name, ' ', last_name) AS employee_name,
                  salary
           FROM employees
           ORDER BY salary DESC
           LIMIT 15"""
    )
    changes = db.query_all(
        """SELECT CONCAT(e.first_name, ' ', e.last_name) AS employee_name,
                  sh.previous_salary, sh.updated_salary, sh.effective_date,
                  ROUND((sh.updated_salary - sh.previous_salary)
                        / sh.previous_salary * 100, 2) AS raise_percentage
           FROM salary_history sh
           INNER JOIN employees e ON e.employee_id = sh.employee_id
           ORDER BY sh.effective_date DESC, sh.salary_id DESC
           LIMIT 15"""
    )
    bands = db.query_all(
        """SELECT CASE
                    WHEN salary < 40000 THEN 'Below 40000'
                    WHEN salary BETWEEN 40000 AND 70000 THEN '40000 - 70000'
                    WHEN salary BETWEEN 70001 AND 100000 THEN '70001 - 100000'
                    ELSE 'Above 100000'
                END AS salary_band,
                COUNT(*) AS employee_count
           FROM employees
           GROUP BY salary_band
           ORDER BY MIN(salary)"""
    )
    return render_template(
        "salary_analysis.html",
        page_title="Salary analysis",
        active_page="salary",
        stats=stats,
        highest=highest,
        second=second,
        third=third,
        top_five=top_five,
        department_salaries=department_salaries,
        above_average=above_average,
        highest_per_department=highest_per_department,
        ranking=ranking,
        changes=changes,
        bands=bands,
    )


# ------------------------------------------------------------------
# SQL Query Library
# ------------------------------------------------------------------
@app.route("/sql-library")
def sql_library():
    return render_template(
        "sql_library.html",
        page_title="SQL query library",
        active_page="sql",
        queries=QUERIES,
        categories=CATEGORIES,
        runnable_count=sum(1 for query in QUERIES if query["runnable"]),
    )


@app.route("/sql-library/<int:query_id>/run", methods=["POST"])
def sql_library_run(query_id):
    query = QUERY_BY_ID.get(query_id)
    if not query:
        return jsonify({"error": "Query not found."}), 404
    if not query["runnable"]:
        return jsonify({"error": "This write query cannot run in the browser."}), 403

    statement = query["sql"].strip().rstrip(";").strip()
    first_word = statement.split(None, 1)[0].upper() if statement else ""
    # Only server-side, read-only statements can run. No client SQL is accepted.
    if first_word not in ("SELECT", "WITH", "CALL") or ";" in statement:
        return jsonify({"error": "Only one read-only statement is allowed."}), 400

    try:
        columns, rows, elapsed = db.run_read_query(statement)
    except DatabaseError as exc:
        return jsonify({"error": str(exc)}), 400

    clean_rows = [
        {key: db.json_value(value) for key, value in row.items()} for row in rows
    ]
    return jsonify(
        {
            "columns": columns,
            "rows": clean_rows,
            "row_count": len(clean_rows),
            "execution_ms": elapsed,
        }
    )


# ------------------------------------------------------------------
# CSV reports
# ------------------------------------------------------------------
REPORTS = {
    "employees": {
        "title": "Employee records",
        "filename": "employees",
        "columns": [
            "employee_id", "first_name", "last_name", "email", "phone", "gender",
            "hire_date", "designation", "salary", "employment_status",
            "department_name", "location",
        ],
        "sql": """SELECT e.employee_id, e.first_name, e.last_name, e.email, e.phone,
                         e.gender, e.hire_date, e.designation, e.salary,
                         e.employment_status, d.department_name, d.location
                  FROM employees e
                  INNER JOIN departments d ON d.department_id = e.department_id
                  ORDER BY e.employee_id""",
    },
    "departments": {
        "title": "Department salary analysis",
        "filename": "department_salary_analysis",
        "columns": [
            "department_id", "department_name", "location", "employee_count",
            "total_salary", "average_salary", "highest_salary",
        ],
        "sql": """SELECT d.department_id, d.department_name, d.location,
                         COUNT(e.employee_id) AS employee_count,
                         COALESCE(SUM(CASE WHEN e.employment_status <> 'Inactive'
                                    THEN e.salary ELSE 0 END), 0) AS total_salary,
                         COALESCE(ROUND(AVG(e.salary), 2), 0) AS average_salary,
                         COALESCE(MAX(e.salary), 0) AS highest_salary
                  FROM departments d
                  LEFT JOIN employees e ON e.department_id = d.department_id
                  GROUP BY d.department_id, d.department_name, d.location
                  ORDER BY d.department_name""",
    },
    "attendance": {
        "title": "Attendance records",
        "filename": "attendance_records",
        "columns": [
            "attendance_id", "employee_id", "employee_name", "department_name",
            "attendance_date", "check_in", "check_out", "attendance_status",
        ],
        "sql": """SELECT a.attendance_id, e.employee_id,
                         CONCAT(e.first_name, ' ', e.last_name) AS employee_name,
                         d.department_name, a.attendance_date, a.check_in,
                         a.check_out, a.attendance_status
                  FROM attendance a
                  INNER JOIN employees e ON e.employee_id = a.employee_id
                  INNER JOIN departments d ON d.department_id = e.department_id
                  ORDER BY a.attendance_date DESC, e.employee_id""",
    },
    "salary-history": {
        "title": "Salary history",
        "filename": "salary_history",
        "columns": [
            "salary_id", "employee_id", "employee_name", "previous_salary",
            "updated_salary", "increase_amount", "effective_date",
        ],
        "sql": """SELECT sh.salary_id, e.employee_id,
                         CONCAT(e.first_name, ' ', e.last_name) AS employee_name,
                         sh.previous_salary, sh.updated_salary,
                         sh.updated_salary - sh.previous_salary AS increase_amount,
                         sh.effective_date
                  FROM salary_history sh
                  INNER JOIN employees e ON e.employee_id = sh.employee_id
                  ORDER BY sh.effective_date DESC, sh.salary_id DESC""",
    },
    "monthly-payroll": {
        "title": "Monthly payroll",
        "filename": "monthly_payroll",
        "columns": [
            "department_name", "employee_count", "monthly_payroll",
            "average_salary", "highest_salary",
        ],
        "sql": """SELECT d.department_name,
                         COUNT(e.employee_id) AS employee_count,
                         COALESCE(SUM(CASE WHEN e.employment_status <> 'Inactive'
                                           THEN e.salary ELSE 0 END), 0) AS monthly_payroll,
                         COALESCE(ROUND(AVG(e.salary), 2), 0) AS average_salary,
                         COALESCE(MAX(e.salary), 0) AS highest_salary
                  FROM departments d
                  LEFT JOIN employees e ON e.department_id = d.department_id
                  GROUP BY d.department_id, d.department_name
                  ORDER BY d.department_name""",
    },
}


@app.route("/reports")
def reports():
    counts = db.query_one(
        """SELECT (SELECT COUNT(*) FROM employees) AS employees,
                  (SELECT COUNT(*) FROM departments) AS departments,
                  (SELECT COUNT(*) FROM attendance) AS attendance,
                  (SELECT COUNT(*) FROM salary_history) AS salary_history"""
    )
    report_cards = []
    for key, report in REPORTS.items():
        count = counts["salary_history"] if key == "salary-history" else None
        if key == "employees":
            count = counts["employees"]
        elif key == "departments":
            count = counts["departments"]
        elif key == "attendance":
            count = counts["attendance"]
        elif key == "monthly-payroll":
            count = counts["departments"]
        report_cards.append({**report, "key": key, "count": count})
    return render_template(
        "reports.html",
        page_title="Reports",
        active_page="reports",
        reports=report_cards,
    )


@app.route("/reports/<report_name>.csv")
def report_download(report_name):
    report = REPORTS.get(report_name)
    if not report:
        flash("Report not found.", "danger")
        return redirect(url_for("reports"))
    rows = db.query_all(report["sql"])
    output = io.StringIO()
    output.write("\ufeff")  # Helps Excel read UTF-8 and the rupee symbol.
    writer = csv.writer(output)
    writer.writerow(report["columns"])
    for row in rows:
        writer.writerow(["" if row.get(column) is None else row.get(column)
                         for column in report["columns"]])
    filename = f"{report['filename']}_{date.today().isoformat()}.csv"
    return Response(
        output.getvalue(),
        mimetype="text/csv; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


# ------------------------------------------------------------------
# About and errors
# ------------------------------------------------------------------
@app.route("/about")
def about():
    table_info = [
        ("departments", ["department_id", "department_name", "location"]),
        ("employees", ["employee_id", "first_name", "last_name", "email", "phone",
                       "gender", "hire_date", "department_id", "designation",
                       "salary", "employment_status"]),
        ("attendance", ["attendance_id", "employee_id", "attendance_date",
                        "check_in", "check_out", "attendance_status"]),
        ("salary_history", ["salary_id", "employee_id", "previous_salary",
                            "updated_salary", "effective_date"]),
    ]
    concepts = [
        ("CREATE DATABASE / TABLE / ALTER TABLE", "database/schema.sql"),
        ("INSERT / UPDATE / DELETE", "app.py and employees routes"),
        ("SELECT / WHERE / DISTINCT / ORDER BY / LIMIT", "Employee list and filters"),
        ("BETWEEN / LIKE / IN", "Search and report pages"),
        ("INNER / LEFT / RIGHT / CROSS JOIN", "Dashboard and departments"),
        ("UNION / UNION ALL", "SQL Query Library, queries 14-15"),
        ("GROUP BY / HAVING / aggregates", "Salary analysis"),
        ("Nested and correlated subqueries", "Salary analysis"),
        ("CASE statements", "Salary bands and attendance"),
        ("CTEs and window functions", "Salary ranking and payroll"),
        ("Views / procedures / triggers / indexes", "database/ SQL files"),
        ("Transactions (COMMIT / ROLLBACK)", "Stored procedure and write examples"),
    ]
    return render_template(
        "about.html",
        page_title="About project",
        active_page="about",
        table_info=table_info,
        concepts=concepts,
        query_count=len(QUERIES),
    )


@app.errorhandler(DatabaseError)
def handle_database_error(error):
    if request.path.startswith("/sql-library/"):
        return jsonify({"error": str(error)}), 500
    return render_template("errors/500.html", error=str(error)), 500


@app.errorhandler(404)
def not_found(_error):
    return render_template("errors/404.html"), 404


@app.errorhandler(500)
def server_error(_error):
    return render_template("errors/500.html", error=None), 500


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=Config.FLASK_DEBUG)

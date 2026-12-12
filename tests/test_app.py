"""Feature tests for the Flask app and the MySQL layer."""
import io
import uuid


def employee_payload(email, salary="72000.00", **overrides):
    payload = {
        "first_name": "Test",
        "last_name": "Employee",
        "email": email,
        "phone": "9876500001",
        "gender": "Female",
        "hire_date": "2025-01-15",
        "department_id": "1",
        "designation": "QA Engineer",
        "salary": salary,
        "employment_status": "Active",
    }
    payload.update(overrides)
    return payload


def test_dashboard_and_main_pages(client):
    pages = [
        "/", "/employees", "/employees/add", "/departments", "/departments/1",
        "/attendance", "/salary-analysis", "/sql-library", "/reports", "/about",
    ]
    for path in pages:
        response = client.get(path)
        assert response.status_code == 200, path
    assert b"Total employees" in client.get("/").data


def test_employee_search_and_filters(client):
    response = client.get("/employees?q=sharma")
    assert response.status_code == 200
    assert b"Sharma" in response.data or b"No employees found" in response.data

    response = client.get("/employees?department=1&sort=salary_desc")
    assert response.status_code == 200
    assert b"Engineering" in response.data


def test_employee_crud_and_salary_trigger(client, query):
    email = f"test.{uuid.uuid4().hex[:8]}@company.com"
    response = client.post(
        "/employees/add", data=employee_payload(email), follow_redirects=True
    )
    assert response.status_code == 200
    assert b"Employee added successfully" in response.data

    employee = query["one"]("SELECT * FROM employees WHERE email = %s", (email,))
    assert employee is not None
    employee_id = employee["employee_id"]
    assert employee["designation"] == "QA Engineer"

    history_before = query["one"](
        "SELECT COUNT(*) AS total FROM salary_history WHERE employee_id = %s",
        (employee_id,),
    )["total"]

    response = client.post(
        f"/employees/{employee_id}/edit",
        data=employee_payload(email, salary="80000.00", designation="Senior QA Engineer"),
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"salary change was saved" in response.data

    updated = query["one"](
        "SELECT salary, designation FROM employees WHERE employee_id = %s",
        (employee_id,),
    )
    assert float(updated["salary"]) == 80000.0
    assert updated["designation"] == "Senior QA Engineer"

    history_after = query["one"](
        "SELECT COUNT(*) AS total FROM salary_history WHERE employee_id = %s",
        (employee_id,),
    )["total"]
    assert history_after == history_before + 1

    last_change = query["one"](
        """SELECT previous_salary, updated_salary FROM salary_history
           WHERE employee_id = %s ORDER BY salary_id DESC LIMIT 1""",
        (employee_id,),
    )
    assert float(last_change["previous_salary"]) == 72000.0
    assert float(last_change["updated_salary"]) == 80000.0

    response = client.post(f"/employees/{employee_id}/delete", follow_redirects=True)
    assert response.status_code == 200
    assert query["one"](
        "SELECT employee_id FROM employees WHERE employee_id = %s", (employee_id,)
    ) is None
    assert query["one"](
        "SELECT COUNT(*) AS total FROM salary_history WHERE employee_id = %s",
        (employee_id,),
    )["total"] == 0


def test_employee_validation_and_duplicate_email(client, query):
    before = query["one"]("SELECT COUNT(*) AS total FROM employees")["total"]
    response = client.post(
        "/employees/add",
        data=employee_payload("not-an-email", salary="-5", first_name=""),
    )
    assert response.status_code == 200
    assert b"Please fix these fields" in response.data
    assert query["one"]("SELECT COUNT(*) AS total FROM employees")["total"] == before

    existing = query["one"]("SELECT email FROM employees LIMIT 1")["email"]
    response = client.post(
        "/employees/add", data=employee_payload(existing), follow_redirects=True
    )
    assert response.status_code == 200
    assert b"already used" in response.data


def test_department_crud(client, query):
    name = f"Test Department {uuid.uuid4().hex[:6]}"
    response = client.post(
        "/departments/add",
        data={"department_name": name, "location": "Pune"},
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"Department added successfully" in response.data

    dept = query["one"]("SELECT * FROM departments WHERE department_name = %s", (name,))
    assert dept is not None

    response = client.post(
        f"/departments/{dept['department_id']}/edit",
        data={"department_name": name + " Updated", "location": "Mumbai"},
        follow_redirects=True,
    )
    assert response.status_code == 200

    updated = query["one"](
        "SELECT department_name, location FROM departments WHERE department_id = %s",
        (dept["department_id"],),
    )
    assert updated["location"] == "Mumbai"

    response = client.get(f"/departments/{dept['department_id']}")
    assert response.status_code == 200

    response = client.post(
        f"/departments/{dept['department_id']}/delete", follow_redirects=True
    )
    assert response.status_code == 200
    assert query["one"](
        "SELECT department_id FROM departments WHERE department_id = %s",
        (dept["department_id"],),
    ) is None


def test_department_with_employees_cannot_be_deleted(client, query):
    response = client.post("/departments/1/delete", follow_redirects=True)
    assert response.status_code == 200
    assert b"Cannot delete" in response.data
    assert query["one"](
        "SELECT department_id FROM departments WHERE department_id = 1"
    ) is not None


def test_attendance_record_and_duplicate(client, query):
    attendance_date = "2026-12-12"
    query["one"]("SELECT 1")
    response = client.post(
        "/attendance/record",
        data={
            "employee_id": "1", "attendance_date": attendance_date,
            "check_in": "09:10", "check_out": "18:00",
            "attendance_status": "Present",
        },
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"Attendance recorded successfully" in response.data

    record = query["one"](
        "SELECT * FROM attendance WHERE employee_id = 1 AND attendance_date = %s",
        (attendance_date,),
    )
    assert record is not None
    assert record["attendance_status"] == "Present"

    response = client.post(
        "/attendance/record",
        data={
            "employee_id": "1", "attendance_date": attendance_date,
            "check_in": "09:10", "check_out": "18:00",
            "attendance_status": "Present",
        },
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"already exists" in response.data


def test_attendance_validation(client, query):
    response = client.post(
        "/attendance/record",
        data={
            "employee_id": "1", "attendance_date": "2026-12-10",
            "check_in": "", "check_out": "18:00",
            "attendance_status": "Present",
        },
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"Check-in time is required" in response.data


def test_query_library_runner(client):
    response = client.post("/sql-library/1/run")
    assert response.status_code == 200
    data = response.get_json()
    assert data["row_count"] == 1
    assert data["columns"] == ["total_employees"]

    response = client.post("/sql-library/21/run")
    assert response.status_code == 200
    assert response.get_json()["row_count"] == 10

    # Write examples must never run from the browser.
    response = client.post("/sql-library/47/run")
    assert response.status_code == 403

    response = client.post("/sql-library/999/run")
    assert response.status_code == 404


def test_salary_analysis_values(client, query):
    from app import format_inr

    stats = query["one"](
        """SELECT ROUND(AVG(salary), 2) AS average_salary,
                  SUM(CASE WHEN employment_status <> 'Inactive' THEN salary ELSE 0 END)
                      AS total_payroll,
                  MAX(salary) AS highest_salary
           FROM employees"""
    )
    second = query["one"](
        "SELECT MAX(salary) AS salary FROM employees "
        "WHERE salary < (SELECT MAX(salary) FROM employees)"
    )
    third = query["one"](
        "SELECT DISTINCT salary FROM employees ORDER BY salary DESC LIMIT 1 OFFSET 2"
    )
    html = client.get("/salary-analysis").data.decode()
    assert format_inr(stats["average_salary"]) in html
    assert format_inr(stats["total_payroll"]) in html
    assert format_inr(stats["highest_salary"]) in html
    assert format_inr(second["salary"]) in html
    assert format_inr(third["salary"]) in html


def test_reports_csv(client):
    cases = {
        "/reports/employees.csv": b"employee_id,first_name",
        "/reports/departments.csv": b"department_id,department_name",
        "/reports/attendance.csv": b"attendance_id,employee_id",
        "/reports/salary-history.csv": b"salary_id,employee_id",
        "/reports/monthly-payroll.csv": b"department_name,employee_count",
    }
    for path, header in cases.items():
        response = client.get(path)
        assert response.status_code == 200, path
        assert response.mimetype == "text/csv"
        assert "attachment; filename=" in response.headers["Content-Disposition"]
        assert header in response.data, path
        assert len(response.data) > 100


def test_404_page(client):
    response = client.get("/page-that-does-not-exist")
    assert response.status_code == 404
    assert b"does not exist" in response.data

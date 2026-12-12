"""HTTP smoke test against the running MySQL demo database."""
import sys

from app import app


def main():
    app.config.update(TESTING=True)
    client = app.test_client()
    failures = []
    pages = [
        "/", "/employees", "/employees?q=sharma", "/employees?department=1&status=Active&sort=salary_desc&page=2",
        "/employees/add", "/employees/1/edit", "/departments", "/departments/1",
        "/departments/add", "/departments/1/edit", "/attendance",
        "/attendance?date=2026-12-01&status=Present", "/salary-analysis",
        "/sql-library", "/reports", "/about", "/reports/employees.csv",
        "/reports/departments.csv", "/reports/attendance.csv",
        "/reports/salary-history.csv", "/reports/monthly-payroll.csv",
    ]
    for path in pages:
        response = client.get(path)
        status = response.status_code
        print(f"{status}  GET {path}  ({len(response.data)} bytes)")
        if status != 200:
            failures.append((path, status, response.data[:800]))

    for query_id in (1, 5, 21, 23, 30, 43, 44, 45):
        response = client.post(f"/sql-library/{query_id}/run")
        ok = response.status_code == 200 and "rows" in response.get_json()
        print(f"{response.status_code}  RUN query {query_id}  rows={response.get_json().get('row_count') if response.is_json else '?'}")
        if not ok:
            failures.append((f"run {query_id}", response.status_code, response.data[:500]))

    blocked = client.post("/sql-library/47/run")
    print(f"{blocked.status_code}  RUN write query 47 (should be 403)")
    if blocked.status_code != 403:
        failures.append(("write query", blocked.status_code, blocked.data[:300]))

    not_found = client.get("/does-not-exist")
    print(f"{not_found.status_code}  GET /does-not-exist (should be 404)")
    if not_found.status_code != 404:
        failures.append(("404", not_found.status_code, b""))

    if failures:
        print("\nFAILURES:")
        for path, status, body in failures:
            print(f"- {path}: {status}\n  {body!r}")
        return 1
    print("\nAll smoke checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

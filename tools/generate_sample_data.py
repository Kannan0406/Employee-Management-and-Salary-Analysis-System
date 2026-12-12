"""One-off generator for database/sample_data.sql (deterministic)."""
import random
from datetime import date, timedelta

random.seed(20261212)

DEPARTMENTS = [
    (1, "Engineering", "Bengaluru"),
    (2, "Human Resources", "Mumbai"),
    (3, "Sales", "Delhi"),
    (4, "Finance", "Pune"),
    (5, "Marketing", "Hyderabad"),
    (6, "IT Support", "Chennai"),
]

ROLES = {
    "Engineering": [
        ("Junior Software Engineer", 35000, 50000),
        ("Software Engineer", 55000, 90000),
        ("Senior Software Engineer", 95000, 135000),
        ("QA Engineer", 45000, 70000),
        ("Tech Lead", 130000, 180000),
    ],
    "Human Resources": [
        ("HR Executive", 28000, 45000),
        ("Recruiter", 30000, 50000),
        ("HR Manager", 75000, 110000),
    ],
    "Sales": [
        ("Sales Executive", 28000, 50000),
        ("Account Manager", 50000, 80000),
        ("Sales Manager", 85000, 130000),
    ],
    "Finance": [
        ("Accountant", 35000, 60000),
        ("Financial Analyst", 50000, 85000),
        ("Finance Manager", 95000, 150000),
    ],
    "Marketing": [
        ("Marketing Executive", 30000, 50000),
        ("Content Writer", 28000, 45000),
        ("Marketing Manager", 80000, 120000),
    ],
    "IT Support": [
        ("IT Support Engineer", 30000, 50000),
        ("System Administrator", 45000, 70000),
        ("Network Engineer", 50000, 80000),
    ],
}

FIRST_NAMES = [
    "Aarav", "Aditi", "Ajay", "Akash", "Ananya", "Anil", "Anjali", "Arjun",
    "Ayesha", "Bhavna", "Chetan", "Deepa", "Dev", "Divya", "Farhan", "Gaurav",
    "Geeta", "Harish", "Ishita", "Jatin", "Kabir", "Kavya", "Kiran", "Lakshmi",
    "Manish", "Meera", "Mohit", "Nandini", "Naveen", "Neha", "Nikhil", "Nisha",
    "Pallavi", "Pankaj", "Pooja", "Pranav", "Priya", "Rahul", "Rajesh", "Rakesh",
    "Ramesh", "Riya", "Rohan", "Rohit", "Sakshi", "Sameer", "Sandeep", "Sangeeta",
    "Sanjay", "Shreya", "Sneha", "Sourav", "Sunita", "Tanvi", "Uday", "Varun",
    "Vidya", "Vikram", "Vinay", "Yash",
]

LAST_NAMES = [
    "Sharma", "Verma", "Patel", "Reddy", "Nair", "Iyer", "Gupta", "Singh",
    "Kulkarni", "Joshi", "Mehta", "Desai", "Chopra", "Malhotra", "Bose",
    "Chatterjee", "Rao", "Pillai", "Kapoor", "Agarwal", "Mishra", "Pandey",
    "Saxena", "Bhat", "Menon", "Kaur", "Yadav", "Das", "Banerjee", "Naidu",
]

FEMALE = {"Aditi", "Ananya", "Anjali", "Ayesha", "Bhavna", "Deepa", "Divya",
          "Geeta", "Ishita", "Kavya", "Lakshmi", "Meera", "Nandini", "Neha",
          "Nisha", "Pallavi", "Pooja", "Priya", "Riya", "Sakshi", "Sangeeta",
          "Shreya", "Sneha", "Sunita", "Tanvi", "Vidya"}

used_emails = set()
used_names = set()
employees = []
emp_id = 0
for dept_id, dept_name, _ in DEPARTMENTS:
    roles = ROLES[dept_name]
    for i in range(9):
        emp_id += 1
        while True:
            first = random.choice(FIRST_NAMES)
            last = random.choice(LAST_NAMES)
            if (first, last) not in used_names:
                used_names.add((first, last))
                break
        email = f"{first.lower()}.{last.lower()}@company.com"
        n = 2
        while email in used_emails:
            email = f"{first.lower()}.{last.lower()}{n}@company.com"
            n += 1
        used_emails.add(email)
        role, lo, hi = roles[i % len(roles)] if i >= 3 else roles[min(i, len(roles) - 1)]
        if i < len(roles):
            role, lo, hi = roles[i]
        salary = round(random.randint(lo, hi), -2)
        hire = date(2019, 1, 1) + timedelta(days=random.randint(0, 2840))
        status = "Active"
        r = random.random()
        if r > 0.94:
            status = "Inactive"
        elif r > 0.87:
            status = "On Leave"
        employees.append({
            "id": emp_id,
            "first": first,
            "last": last,
            "email": email,
            "phone": f"9{random.randint(100000000, 899999999)}",
            "gender": "Female" if first in FEMALE else "Male",
            "hire": hire,
            "dept": dept_id,
            "designation": role,
            "salary": salary,
            "status": status,
        })

out = []
out.append("-- ============================================================")
out.append("-- File: database/sample_data.sql")
out.append("-- Purpose: Fictional sample data for the demo.")
out.append("-- Contents: 6 departments, 54 employees, 42 salary history")
out.append("--           rows and 1,620 attendance rows.")
out.append("-- Run after database/schema.sql.")
out.append("-- ============================================================")
out.append("")
out.append("USE employee_management;")
out.append("")
out.append("-- Six departments.")
out.append("INSERT INTO departments (department_id, department_name, location) VALUES")
rows = [f"  ({d[0]}, '{d[1]}', '{d[2]}')" for d in DEPARTMENTS]
out.append(",\n".join(rows) + ";")
out.append("")
out.append("-- 54 employees across the six departments.")
out.append("INSERT INTO employees")
out.append("  (employee_id, first_name, last_name, email, phone, gender, hire_date,")
out.append("   department_id, designation, salary, employment_status)")
out.append("VALUES")
rows = []
for e in employees:
    rows.append(
        f"  ({e['id']}, '{e['first']}', '{e['last']}', '{e['email']}', "
        f"'{e['phone']}', '{e['gender']}', '{e['hire']}', {e['dept']}, "
        f"'{e['designation']}', {e['salary']:.2f}, '{e['status']}')"
    )
out.append(",\n".join(rows) + ";")
out.append("")

# Salary history: 27 employees got one raise, 5 got two raises.
out.append("-- Salary history: past revisions (the trigger records future changes).")
history = []
change_emp = random.sample(employees, 34)
for e in change_emp:
    first_prev = round(e["salary"] * random.uniform(0.72, 0.86), -2)
    first_new = round(first_prev * random.uniform(1.08, 1.22), -2)
    if first_new >= e["salary"]:
        first_new = round(e["salary"] * 0.9, -2)
    history.append((e["id"], first_prev, first_new, date(2024, 4, 1)))
    if random.random() < 0.18:
        history.append((e["id"], first_new, e["salary"], date(2025, 10, 1)))
out.append("INSERT INTO salary_history")
out.append("  (employee_id, previous_salary, updated_salary, effective_date)")
out.append("VALUES")
rows = []
for h in sorted(history, key=lambda x: (x[3], x[0])):
    rows.append(f"  ({h[0]}, {h[1]:.2f}, {h[2]:.2f}, '{h[3]}')")
out.append(",\n".join(rows) + ";")
out.append("")

# Attendance for the last 30 weekdays before 2026-12-12.
out.append("-- Attendance for the last 30 weekdays (2 Nov 2026 - 11 Dec 2026).")
days = []
d = date(2026, 11, 2)
while d <= date(2026, 12, 11):
    if d.weekday() < 5:
        days.append(d)
    d += timedelta(days=1)
out.append("INSERT INTO attendance")
out.append("  (employee_id, attendance_date, check_in, check_out, attendance_status)")
out.append("VALUES")
rows = []
for e in employees:
    for day in days:
        r = random.random()
        if r < 0.86:
            status = "Present"
            ci = f"{random.randint(8, 9):02d}:{random.randint(0, 59):02d}:00"
            co = f"{random.randint(17, 18):02d}:{random.randint(0, 59):02d}:00"
        elif r < 0.91:
            status = "Late"
            ci = f"{random.randint(10, 11):02d}:{random.randint(0, 30):02d}:00"
            co = f"{random.randint(17, 18):02d}:{random.randint(0, 59):02d}:00"
        elif r < 0.94:
            status = "Half Day"
            ci = "09:00:00"
            co = "13:00:00"
        elif r < 0.96:
            status = "Leave"
            ci = co = None
        else:
            status = "Absent"
            ci = co = None
        ci_sql = f"'{ci}'" if ci else "NULL"
        co_sql = f"'{co}'" if co else "NULL"
        rows.append(f"  ({e['id']}, '{day}', {ci_sql}, {co_sql}, '{status}')")
for i in range(0, len(rows), 100):
    out.append(",\n".join(rows[i:i + 100]) + ";")
    if i + 100 < len(rows):
        out.append("INSERT INTO attendance")
        out.append("  (employee_id, attendance_date, check_in, check_out, attendance_status)")
        out.append("VALUES")

out.append("")
out.append("-- Quick check after loading:")
out.append("-- SELECT COUNT(*) AS employees FROM employees;       -- 54")
out.append("-- SELECT COUNT(*) AS departments FROM departments;   -- 6")
out.append("-- SELECT COUNT(*) AS attendance FROM attendance;     -- " + str(len(rows) + 0) + " (approx)")
out.append("")

with open("database/sample_data.sql", "w", encoding="utf-8") as f:
    f.write("\n".join(out) + "\n")

print("employees:", len(employees))
print("attendance:", len(rows))
print("history:", len(history))
print("dept counts:", {d[1]: sum(1 for e in employees if e["dept"] == d[0]) for d in DEPARTMENTS})

from datetime import date

from app.database import Base, SessionLocal, engine
from app.models import Employee

SAMPLE_EMPLOYEES = [
    ("Rahul Sharma", "rahul.sharma@company.com", "Engineering", "Software Engineer", "2021-06-14"),
    ("Rahul Verma", "rahul.verma@company.com", "Data Science", "Data Scientist", "2022-01-10"),
    ("Priya Nair", "priya.nair@company.com", "Engineering", "Senior Software Engineer", "2019-03-02"),
    ("Priya Iyer", "priya.iyer@company.com", "Human Resources", "HR Executive", "2020-11-23"),
    ("Amit Kumar", "amit.kumar@company.com", "Sales", "Sales Manager", "2018-07-30"),
    ("Sneha Rao", "sneha.rao@company.com", "Marketing", "Marketing Analyst", "2023-02-17"),
    ("Vikram Singh", "vikram.singh@company.com", "Engineering", "Engineering Manager", "2017-05-08"),
    ("Ananya Das", "ananya.das@company.com", "Finance", "Financial Analyst", "2021-09-12"),
    ("Karthik Subramanian", "karthik.s@company.com", "Engineering", "Backend Developer", "2022-08-01"),
    ("Meera Krishnan", "meera.k@company.com", "Data Science", "ML Engineer", "2023-04-21"),
    ("Neha Joshi", "neha.joshi@company.com", "Marketing", "Content Strategist", "2021-12-05"),
    ("Arjun Patel", "arjun.patel@company.com", "Engineering", "Frontend Developer", "2022-06-27"),
]

Base.metadata.create_all(engine)

with SessionLocal() as db:
    if db.query(Employee).count() == 0:
        for name, email, department, designation, joining in SAMPLE_EMPLOYEES:
            db.add(
                Employee(
                    name=name,
                    email=email,
                    department=department,
                    designation=designation,
                    date_of_joining=date.fromisoformat(joining),
                )
            )
        db.commit()
        print(f"Seeded {len(SAMPLE_EMPLOYEES)} employees.")
    else:
        print("Employees already exist. Nothing to seed.")

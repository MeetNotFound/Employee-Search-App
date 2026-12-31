from datetime import date

from app.core.database import Base, SessionLocal, engine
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
    ("Rohit Gupta", "rohit.gupta@company.com", "Sales", "Sales Executive", "2020-01-15"),
    ("Neha Joshi", "neha.joshi@company.com", "Marketing", "Content Strategist", "2021-12-05"),
    ("Arjun Patel", "arjun.patel@company.com", "Engineering", "Frontend Developer", "2022-06-27"),
    ("Divya Menon", "divya.menon@company.com", "Human Resources", "Recruiter", "2019-10-19"),
    ("Suresh Reddy", "suresh.reddy@company.com", "Finance", "Accountant", "2018-02-26"),
    ("Kavya Pillai", "kavya.pillai@company.com", "Engineering", "QA Engineer", "2023-07-03"),
    ("Rahul Mehta", "rahul.mehta@company.com", "Marketing", "Growth Manager", "2020-05-11"),
    ("Tanvi Desai", "tanvi.desai@company.com", "Data Science", "Data Engineer", "2021-03-29"),
    ("Aditya Bose", "aditya.bose@company.com", "Sales", "Regional Sales Head", "2016-09-08"),
    ("Ishita Kapoor", "ishita.kapoor@company.com", "Engineering", "DevOps Engineer", "2022-11-14"),
]


def init_database() -> None:
    Base.metadata.create_all(engine)

    with SessionLocal() as db:
        existing = db.query(Employee).count()
        if existing:
            print(f"Database already contains {existing} employees. Skipping seed.")
            return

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


if __name__ == "__main__":
    init_database()

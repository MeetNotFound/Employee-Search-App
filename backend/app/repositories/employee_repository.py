from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.models import Employee


def escape_like(value: str) -> str:
    return value.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


class EmployeeRepository:
    def __init__(self, db: Session):
        self.db = db

    def search(self, term: str | None) -> list[Employee]:
        stmt = select(Employee)

        if term:
            pattern = f"%{escape_like(term)}%"
            stmt = stmt.where(
                or_(
                    Employee.name.like(pattern, escape="\\"),
                    Employee.department.like(pattern, escape="\\"),
                )
            )

        stmt = stmt.order_by(Employee.name, Employee.id)
        return list(self.db.scalars(stmt).all())

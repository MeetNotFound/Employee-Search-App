from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.models.employee import Employee


def _escape_like(value: str) -> str:
    return value.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


class EmployeeRepository:
    def __init__(self, db: Session):
        self.db = db

    def search(self, term: str | None, limit: int, offset: int) -> tuple[list[Employee], int]:
        conditions = []
        if term:
            pattern = f"%{_escape_like(term)}%"
            conditions.append(
                or_(
                    Employee.name.like(pattern, escape="\\"),
                    Employee.department.like(pattern, escape="\\"),
                )
            )

        total = self.db.scalar(
            select(func.count()).select_from(Employee).where(*conditions)
        )

        rows = self.db.scalars(
            select(Employee)
            .where(*conditions)
            .order_by(Employee.name, Employee.id)
            .limit(limit)
            .offset(offset)
        ).all()

        return list(rows), total or 0

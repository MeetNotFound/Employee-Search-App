from datetime import date

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, ConfigDict

from app.services.employee_service import EmployeeService, get_employee_service

router = APIRouter(prefix="/employees", tags=["employees"])


class EmployeeOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: str
    department: str
    designation: str
    date_of_joining: date


@router.get("", response_model=list[EmployeeOut])
def list_employees(
    search: str | None = Query(
        default=None,
        max_length=100,
        description="Search by name or department",
    ),
    service: EmployeeService = Depends(get_employee_service),
) -> list[EmployeeOut]:
    return service.search(search)

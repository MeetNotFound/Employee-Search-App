from fastapi import APIRouter, Depends, Query

from app.schemas.employee import EmployeeListResponse
from app.services.employee_service import EmployeeService, get_employee_service

router = APIRouter(prefix="/employees", tags=["employees"])


@router.get("", response_model=EmployeeListResponse)
def list_employees(
    search: str | None = Query(
        default=None,
        description="Substring to match against employee name or department.",
    ),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    service: EmployeeService = Depends(get_employee_service),
) -> EmployeeListResponse:
    items, total = service.search_employees(search, limit, offset)
    return EmployeeListResponse(
        items=items, total=total, limit=limit, offset=offset
    )

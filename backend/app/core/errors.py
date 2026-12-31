class BusinessError(Exception):
    def __init__(self, status_code: int, code: str, detail: str):
        super().__init__(detail)
        self.status_code = status_code
        self.code = code
        self.detail = detail


class EmptySearchError(BusinessError):
    def __init__(self):
        super().__init__(
            status_code=400,
            code="empty_search",
            detail="Search query cannot be empty. Provide a non-empty 'search' parameter.",
        )


class DatabaseUnavailableError(BusinessError):
    def __init__(self):
        super().__init__(
            status_code=503,
            code="database_unavailable",
            detail="The employee data service is temporarily unavailable. Please try again shortly.",
        )

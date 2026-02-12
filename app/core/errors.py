from fastapi import HTTPException


def api_error(status_code: int, code: str, message: str) -> HTTPException:
    return HTTPException(
        status_code=status_code,
        detail={"code": code, "message": message},
    )


def normalize_error_detail(detail: object, default_code: str) -> dict[str, str]:
    if isinstance(detail, dict):
        code = detail.get("code")
        message = detail.get("message")
        if isinstance(code, str) and isinstance(message, str):
            return {"code": code, "message": message}

    return {"code": default_code, "message": str(detail)}

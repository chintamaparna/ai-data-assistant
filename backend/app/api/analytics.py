from fastapi import APIRouter, Query, HTTPException
from app.services.sql_service import get_top_customers

router = APIRouter(prefix="/api/analytics", tags=["Analytics"])


@router.get("/top-customers")
def top_customers(limit: int = Query(default=5, ge=1, le=20)):
    try:
        customers = get_top_customers(limit)

        return {
            "success": True,
            "count": len(customers),
            "data": customers,
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve customer analytics",
        ) from error
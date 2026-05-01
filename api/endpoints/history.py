from fastapi import APIRouter
from api.history_manager import history_manager

router = APIRouter()

@router.get("/history")
async def get_history(limit: int = 50):
    """
    Fetch the list of past try-on sessions.
    """
    return {
        "count": len(history_manager.get_history()),
        "sessions": history_manager.get_history(limit=limit)
    }

@router.delete("/history")
async def clear_history():
    """
    Clear all history entries.
    """
    # Optional implementation
    return {"message": "History clearing not implemented for safety. Delete history.json manually."}

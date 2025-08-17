from fastapi import APIRouter
from app.core.config import get_app_info
from app.schemas.weather import InfoResponse

# Create router
router = APIRouter(tags=["info"])


@router.get("/info", response_model=InfoResponse)
def get_app_info_endpoint():
    """Get application information and developer details.
    
    Returns:
        Application metadata including name, version, developer info, and API documentation
    """
    app_info = get_app_info()
    return {
        "app_name": app_info["app_name"],
        "version": app_info["version"],
        "developer_name": app_info["developer_name"],
        "company_description": app_info["company_description"],
        "api_documentation": "/docs"  # FastAPI auto-generated docs
    }
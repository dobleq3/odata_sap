from fastapi import APIRouter, HTTPException
from services.sap_service import fetch_sap_metrics

router = APIRouter(
    prefix="/metrics",
    tags=["SAP Metrics"]
)

@router.get("/", summary="Obtener métricas desde SAP", response_description="Lista de métricas SAP")
async def get_metrics():
    """
    Recupera métricas desde el sistema SAP a través de OData.
    """
    try:
        metrics = fetch_sap_metrics()
        return {"metrics": metrics}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener métricas: {str(e)}")

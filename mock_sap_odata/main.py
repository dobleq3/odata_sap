from fastapi import FastAPI, Query
from typing import Optional
from models import ODataResponse
from data import mock_metrics
import uvicorn

app = FastAPI(title="Mock SAP OData Server")

@app.get("/sap/opu/odata/sap/ZMETRICAS_SRV/MetricasSet", response_model=ODataResponse)
def get_metricas(
    top: Optional[int] = Query(default=10, alias="$top"),
    skip: Optional[int] = Query(default=0, alias="$skip"),
    nombre: Optional[str] = Query(default=None, alias="Nombre"),
    unidad: Optional[str] = Query(default=None, alias="Unidad"),
    fecha: Optional[str] = Query(default=None, alias="Fecha"),
    orderby: Optional[str] = Query(default=None, alias="$orderby"),
    select: Optional[str] = Query(default=None, alias="$select")
):
    # Filtrado
    filtered = mock_metrics
    if nombre:
        filtered = [m for m in filtered if m["Nombre"] == nombre]
    if unidad:
        filtered = [m for m in filtered if m["Unidad"] == unidad]
    if fecha:
        filtered = [m for m in filtered if m["Fecha"] == fecha]

    # Ordenamiento
    if orderby:
        parts = orderby.split()
        field = parts[0]
        reverse = len(parts) > 1 and parts[1].lower() == "desc"
        filtered.sort(key=lambda x: x.get(field), reverse=reverse)

    # Selección de campos
    if select:
        fields = [f.strip() for f in select.split(",")]
        filtered = [{k: v for k, v in m.items() if k in fields} for m in filtered]

    # Paginación
    paginated = filtered[skip:skip + top]

    return {
        "d": {
            "results": paginated
        }
    }


# --- Mantener el servidor escuchando ---
if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8004, reload=True)

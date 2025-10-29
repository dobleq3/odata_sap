from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api import metrics, ws_metrics
import uvicorn

app = FastAPI(
    title="SAP Metrics API",
    description="API escalable para exponer métricas desde SAP vía OData",
    version="1.0.0"
)

# Configuración CORS (puedes ajustar los orígenes permitidos)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Cambia esto en producción
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Registro de routers
app.include_router(metrics.router)
app.include_router(ws_metrics.router)

# Endpoint de salud
@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "ok"}

# --- Mantener el servidor escuchando ---
if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8003, reload=True)

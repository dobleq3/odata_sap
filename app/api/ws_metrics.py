from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query
from typing import List, Dict
import asyncio
import json
import httpx
from core.config import SAP_BASE_URL


router = APIRouter()

# Store connected WebSocket clients and their background tasks
clients: List[WebSocket] = []
_tasks: Dict[WebSocket, asyncio.Task] = {}

SAP_ODATA_URL = f"{SAP_BASE_URL}/MetricasSet?"

async def fetch_metrics_from_sap(params: dict = None, timeout: float = 5.0):
    """
    Llama al endpoint mock SAP OData y devuelve la lista de métricas (d.results)
    """
    params = params or {}
    async with httpx.AsyncClient(timeout=timeout) as client:
        resp = await client.get(SAP_ODATA_URL, params=params)
        resp.raise_for_status()
        data = resp.json()
        # intentamos extraer d.results si existe, si no devolvemos el JSON completo
        return data.get("d", {}).get("results", data)

async def send_metrics_loop(websocket: WebSocket, interval: float, params: dict = None):
    try:
        while True:
            try:
                metrics = await fetch_metrics_from_sap(params=params)
                # Enviamos JSON plano (string) con las métricas
                payload = json.dumps({"metrics": metrics})
                await websocket.send_text(payload)
            except Exception as e:
                # Enviar error al cliente como JSON para visibilidad
                err_payload = json.dumps({"error": str(e)})
                try:
                    await websocket.send_text(err_payload)
                except Exception:
                    # si no se puede enviar, romper el loop y cerrar
                    break
            # Espera no bloqueante entre envíos
            await asyncio.sleep(interval)
    finally:
        # limpiar si el loop termina
        if websocket in clients:
            clients.remove(websocket)
        task = _tasks.pop(websocket, None)
        if task and not task.done():
            task.cancel()
        try:
            await websocket.close()
        except Exception:
            pass

@router.websocket("/ws/metrics")
async def websocket_endpoint(websocket: WebSocket, interval: float = Query(5.0), top: int = Query(10, alias="$top")):
    """
    WebSocket que envia métricas periódicamente como JSON plano.
    Query params aceptados:
      - interval: segundos entre envíos (default 5.0)
      - $top: cantidad de registros a solicitar al endpoint OData (default 10)
    """
    await websocket.accept()
    clients.append(websocket)

    # Parámetros que se pasarán al endpoint OData
    params = {"$top": top}

    # Iniciar tarea en background para enviar métricas periódicamente
    task = asyncio.create_task(send_metrics_loop(websocket, interval, params=params))
    _tasks[websocket] = task

    try:
        # Mantener la conexión leyendo mensajes del cliente (si envía alguno, se ignora)
        while True:
            try:
                msg = await websocket.receive_text()
                # Si el cliente envía JSON con updates, permitir cambiar intervalo o top
                # Ejemplo esperado: {"interval": 2.0, "$top": 5}
                try:
                    obj = json.loads(msg)
                    new_interval = obj.get("interval")
                    new_top = obj.get("$top")
                    if new_interval is not None:
                        # recrear la tarea con el nuevo interval
                        task.cancel()
                        task = asyncio.create_task(send_metrics_loop(websocket, float(new_interval), params={"$top": new_top or top}))
                        _tasks[websocket] = task
                        interval = float(new_interval)
                        if new_top is not None:
                            top = int(new_top)
                    elif new_top is not None:
                        # solo cambiar top param
                        top = int(new_top)
                        # restart task to pick new params
                        task.cancel()
                        task = asyncio.create_task(send_metrics_loop(websocket, interval, params={"$top": top}))
                        _tasks[websocket] = task
                except Exception:
                    # no es JSON válido -> ignorar / eco
                    await websocket.send_text(f"Echo: {msg}")
            except WebSocketDisconnect:
                break
    finally:
        # limpieza (si no ya hecha en send_metrics_loop)
        if websocket in clients:
            clients.remove(websocket)
        task = _tasks.pop(websocket, None)
        if task and not task.done():
            task.cancel()
        try:
            await websocket.close()
        except Exception:
            pass
import requests
from requests.auth import HTTPBasicAuth
from core.config import SAP_BASE_URL, SAP_USERNAME, SAP_PASSWORD, PROXIES, VERIFY_SSL

def get_sap_metrics():
    """
    Realiza una solicitud GET al servicio OData de SAP para obtener métricas.

    Retorna:
        Lista de métricas en formato JSON.
    Lanza:
        Exception si la solicitud falla.
    """
    endpoint = f"{SAP_BASE_URL}/MetricasSet?Unidad=USD&Fecha=2025-10-24"
    headers = {
        "Accept": "application/json"
    }

    try:
        response = requests.get(
            endpoint,
            auth=HTTPBasicAuth(SAP_USERNAME, SAP_PASSWORD),
            headers=headers,
            proxies=PROXIES,
            verify=VERIFY_SSL
        )

        if response.status_code == 200:
            return response.json().get("d", {}).get("results", [])
        else:
            raise Exception(f"Error SAP {response.status_code}: {response.text}")

    except requests.exceptions.RequestException as e:
        raise Exception(f"Error de conexión con SAP: {str(e)}")

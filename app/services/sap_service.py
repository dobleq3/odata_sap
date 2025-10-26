from clients.sap_client import get_sap_metrics

def fetch_sap_metrics():
    """
    Lógica de negocio para recuperar métricas desde SAP.

    Esta función puede incluir transformaciones, validaciones o filtrado adicional
    antes de devolver los datos a la capa de presentación (API).
    """
    raw_metrics = get_sap_metrics()

    # Ejemplo de transformación: filtrar campos relevantes
    processed_metrics = [
        {
            "id": metric.get("ID"),
            "nombre": metric.get("Nombre"),
            "valor": metric.get("Valor"),
            "unidad": metric.get("Unidad"),
            "fecha": metric.get("Fecha")
        }
        for metric in raw_metrics
    ]

    return processed_metrics

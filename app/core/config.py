import os
from dotenv import load_dotenv

# Carga variables desde el archivo .env
load_dotenv()

# SAP Gateway
SAP_BASE_URL = os.getenv("SAP_BASE_URL")
SAP_USERNAME = os.getenv("SAP_USERNAME")
SAP_PASSWORD = os.getenv("SAP_PASSWORD")

# Red corporativa
CORP_PROXY = os.getenv("CORP_PROXY")
VERIFY_SSL = os.getenv("VERIFY_SSL", "true").lower() == "true"

# Configuración de proxy para requests
PROXIES = {
    "http": CORP_PROXY,
    "https": CORP_PROXY
} if CORP_PROXY else None

# Validación básica
if not SAP_BASE_URL or not SAP_USERNAME or not SAP_PASSWORD:
    raise ValueError("Faltan variables de entorno críticas para la conexión SAP.")

from datetime import datetime, timedelta

# Simula 50 métricas con datos variados
mock_metrics = [
    {
        "ID": f"M{str(i).zfill(3)}",
        "Nombre": f"Metrica {i % 5}",
        "Valor": 1000 + i * 10,
        "Unidad": "CLP" if i % 2 == 0 else "USD",
        "Fecha": (datetime.now() - timedelta(days=i)).strftime("%Y-%m-%d")
    }
    for i in range(50)
]

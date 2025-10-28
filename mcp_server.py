from fastapi import FastAPI
from mcp.server.fastmcp import FastMCP
import httpx
from typing import Any

# --------------------------------------------------------------------------
# 1. CREAR LAS APLICACIONES
# --------------------------------------------------------------------------

# 'app' es el servidor web real (FastAPI) que uvicorn ejecutará
app = FastAPI(
    title="Mi Servidor MCP",
    description="Un servidor HTTP que expone herramientas MCP"
)

# 'mcp' sigue siendo el administrador de herramientas de la biblioteca
mcp = FastMCP("weather")


# --------------------------------------------------------------------------
# 2. CÓDIGO DEL TUTORIAL (El "Weather Server")
# --------------------------------------------------------------------------

# (Constantes y funciones de ayuda... todo esto es idéntico a antes)
NWS_API_BASE = "https://api.weather.gov"
USER_AGENT = "weather-app/1.0"

async def make_nws_request(url: str) -> dict[str, Any] | None:
    headers = { "User-Agent": USER_AGENT, "Accept": "application/geo+json" }
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(url, headers=headers, timeout=30.0)
            response.raise_for_status()
            return response.json()
        except Exception:
            return None

def format_alert(feature: dict) -> str:
    props = feature["properties"]
    return f"""
Event: {props.get('event', 'Unknown')}
Area: {props.get('areaDesc', 'Unknown')}
"""

# (Definición de herramientas... todo esto es idéntico a antes)
@mcp.tool()
async def get_alerts(state: str) -> str:
    """Get weather alerts for a US state."""
    url = f"{NWS_API_BASE}/alerts/active/area/{state}"
    data = await make_nws_request(url)
    if not data or "features" not in data:
        return "Unable to fetch alerts or no alerts found."
    if not data["features"]:
        return "No active alerts for this state."
    alerts = [format_alert(feature) for feature in data["features"]]
    return "\n---\n".join(alerts)

@mcp.tool()
async def get_forecast(latitude: float, longitude: float) -> str:
    """Get weather forecast for a location."""
    points_url = f"{NWS_API_BASE}/points/{latitude},{longitude}"
    points_data = await make_nws_request(points_url)
    if not points_data:
        return "Unable to fetch forecast data for this location."
    
    forecast_url = points_data["properties"]["forecast"]
    forecast_data = await make_nws_request(forecast_url)
    if not forecast_data:
        return "Unable to fetch detailed forecast."
    
    periods = forecast_data["properties"]["periods"]
    forecasts = []
    for period in periods[:5]:
        forecast = f"{period['name']}: {period['temperature']}°{period['temperatureUnit']}"
        forecasts.append(forecast)
    return "\n---\n".join(forecasts)


# --------------------------------------------------------------------------
# 3. EXponer las herramientas MCP como endpoints HTTP (¡ESTO ES LO NUEVO!)
# --------------------------------------------------------------------------

# Creamos rutas en nuestro servidor 'app' que "envuelven"
# y llaman a las funciones que ya decoramos con @mcp.tool().
# Esto nos da control total y n8n podrá llamarlas.

@app.get("/tools/get_alerts")
async def http_get_alerts(state: str):
    # Llama a la función original
    return await get_alerts(state)

@app.get("/tools/get_forecast")
async def http_get_forecast(latitude: float, longitude: float):
    # Llama a la función original
    return await get_forecast(latitude, longitude)

@app.get("/")
def read_root():
    return {"message": "Servidor MCP de Clima está funcionando."}
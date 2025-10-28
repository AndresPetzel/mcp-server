# 1. Usar una imagen base ligera de Python
FROM python:3.11-slim

# 2. Instalar 'uv'
RUN pip install uv

# 3. Establecer el directorio de trabajo
WORKDIR /usr/src/app

# 4. Instalar las dependencias (fastapi es clave)
RUN uv pip install --system "mcp[cli]" httpx uvicorn fastapi

# 5. Copiar tu script de python
COPY . .

# 6. Exponer el puerto 8080
EXPOSE 8080

# 7. El comando para arrancar el servidor con UVICORN
# Lógica: "uvicorn mcp_server:app"
# ¡Esto ahora es 100% correcto!
CMD ["uvicorn", "mcp_server:app", "--host", "0.0.0.0", "--port", "8080"]
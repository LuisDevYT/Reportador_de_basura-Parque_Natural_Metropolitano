# Guía de despliegue

## Servicios requeridos

Para publicar el proyecto se necesitan tres componentes:

- Servicio web para la API FastAPI y la app móvil.
- Servicio web para el dashboard Streamlit.
- Base de datos PostgreSQL con PostGIS.

## Variables de ambiente

API/app móvil:

```env
DATABASE_URL=postgresql+psycopg://usuario:password@host:5432/base
PUBLIC_BASE_URL=https://url-publica-api
UPLOAD_DIR=uploads
```

Dashboard:

```env
API_URL=https://url-publica-api
```

## Comandos de producción

API:

```bash
uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

Dashboard:

```bash
streamlit run app/dashboard.py --server.address 0.0.0.0 --server.port $PORT
```

## Revisión antes de entregar

- La app móvil abre desde una URL pública.
- El dashboard abre desde una URL pública.
- Un reporte creado desde el celular aparece en el dashboard.
- El mapa muestra coordenadas reales.
- Funcionan los filtros por tipo, cantidad y fecha.
- Se ven los dos gráficos y los indicadores.
- La base de datos tiene habilitada la extensión PostGIS.

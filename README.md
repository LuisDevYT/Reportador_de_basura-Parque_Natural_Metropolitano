# Reportador de basura: aplicación móvil y dashboard para el monitoreo ciudadano de residuos sólidos en el Parque Natural Metropolitano

Proyecto integrado para **Tópicos Especiales II** e **Ingeniería Ambiental**.

**Reportador de basura** permite que visitantes, guardaparques o voluntarios reporten residuos sólidos desde el celular. Los reportes se almacenan en PostgreSQL/PostGIS y se visualizan en un dashboard con mapa interactivo, filtros, indicadores y gráficos.

## Qué incluye

- Aplicación web móvil tipo app para capturar foto con cámara, GPS, tipo de residuo, cantidad y comentario.
- API en Python con FastAPI.
- Base de datos PostgreSQL/PostGIS.
- Procesamiento geoespacial con Python y Shapely.
- Dashboard en Streamlit.
- Mapa interactivo, indicadores, filtros y gráficos.
- Límite oficial del parque en GeoJSON obtenido del STRI GIS Data Portal.
- Heatmap y agrupación espacial simple para identificar concentración de reportes.
- Datos de prueba para demostración.
- Docker Compose para correr API, dashboard y PostGIS.

## Arquitectura

```mermaid
flowchart LR
    A["Visitante / guardaparque"] --> B["App móvil web"]
    B --> C["API FastAPI"]
    C --> D["PostgreSQL + PostGIS"]
    C --> E["Procesamiento geoespacial"]
    E --> F["Validación espacial / heatmap"]
    D --> G["Dashboard Streamlit"]
    C --> G
```

## Uso local con Docker

1. Copia las variables de ambiente:

```bash
cp .env.example .env
```

2. Levanta los servicios:

```bash
docker compose up --build
```

3. Carga datos de ejemplo en otra terminal:

```bash
docker compose exec api python -m app.seed
```

4. Abre:

- App móvil: [http://localhost:8000](http://localhost:8000)
- Dashboard: [http://localhost:8501](http://localhost:8501)
- Documentación API: [http://localhost:8000/docs](http://localhost:8000/docs)

## Uso local sin Docker

Necesitas tener PostgreSQL con PostGIS activo.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

En otra terminal:

```bash
streamlit run app/dashboard.py
```

Para datos de ejemplo:

```bash
python -m app.seed
```

## Endpoints principales

- `GET /`: app móvil.
- `POST /api/reports`: crear reporte ciudadano.
- `GET /api/reports`: listar reportes con filtros.
- `GET /api/stats`: estadísticas generales.
- `GET /api/hotspots`: puntos calientes calculados con agrupación espacial simple.
- `GET /api/park-boundary`: límite oficial del Parque Natural Metropolitano en GeoJSON.

## Cumplimiento técnico

| Requisito | Implementación |
| --- | --- |
| Python | FastAPI, Streamlit y servicios geoespaciales |
| PostgreSQL/PostGIS | Tabla `reports` con geometría `POINT` SRID 4326 |
| Procesamiento geoespacial | Validación de coordenadas, límite STRI del parque y hotspots |
| Dashboard | Streamlit |
| Mapa interactivo | Leaflet/OpenStreetMap embebido en Streamlit |
| Dos gráficos | Barras por tipo y línea temporal diaria |
| Indicadores | Total, dentro del parque, residuo principal, cantidad alta |
| Tres filtros | Tipo, cantidad, fecha; también cobertura espacial |

## Fuente del límite del parque

El archivo [data/pnm_limits_stri.geojson](data/pnm_limits_stri.geojson) proviene del dataset **Metropolitan Natural Park Multi-Layer**, publicado por STRI GIS Office en el STRI GIS Data Portal. Se usa para mostrar el límite del parque y calcular si un reporte cae dentro o fuera del área protegida.

## Despliegue público

Para entregar el link público, despliega:

- API/app móvil como servicio web Python o Docker.
- Dashboard como servicio web Streamlit.
- Base de datos PostgreSQL con extensión PostGIS.

Variables mínimas:

```env
DATABASE_URL=postgresql+psycopg://usuario:password@host:5432/db
PUBLIC_BASE_URL=https://url-publica-api
API_URL=https://url-publica-api
UPLOAD_DIR=uploads
```

El enlace de la app móvil será la URL pública de la API. El enlace del dashboard será la URL pública del servicio Streamlit.

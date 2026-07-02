# Propuesta del proyecto final

## Título

Reportador de basura: aplicación móvil y dashboard para el monitoreo ciudadano de residuos sólidos en el Parque Natural Metropolitano.

## Introducción

El Parque Natural Metropolitano es un área protegida urbana con alto valor ecológico, educativo y recreativo. Su cercanía con la ciudad facilita la visita de estudiantes, turistas y residentes, pero también aumenta la presión ambiental asociada a residuos sólidos mal dispuestos en senderos, áreas de descanso y zonas de acceso.

La propuesta integra Ingeniería Ambiental y Tópicos Especiales II mediante **Reportador de basura**, una solución digital que registra reportes ciudadanos georreferenciados, almacena la información en una base de datos espacial y presenta resultados en un dashboard para apoyar la toma de decisiones del parque.

## Planteamiento del problema

La gestión de residuos sólidos en áreas naturales urbanas requiere información frecuente, localizada y accionable. Si los reportes se realizan de forma manual o dispersa, es difícil identificar zonas críticas, tipos de residuos predominantes, cambios temporales y necesidades de limpieza o educación ambiental.

El problema central es la falta de un sistema digital accesible que permita recolectar, organizar y analizar reportes de residuos sólidos dentro del Parque Natural Metropolitano.

## Pregunta guía

¿Cómo puede una aplicación móvil con georreferenciación y un dashboard web mejorar el monitoreo ciudadano de residuos sólidos en el Parque Natural Metropolitano?

## Objetivo general

Diseñar e implementar un sistema web móvil y un dashboard interactivo para registrar, almacenar, visualizar y analizar reportes ciudadanos de residuos sólidos en el Parque Natural Metropolitano.

## Objetivos específicos

- Desarrollar una aplicación web móvil para capturar fotografía, ubicación GPS, tipo de residuo, cantidad aproximada y comentario.
- Implementar un backend en Python conectado a PostgreSQL/PostGIS para almacenar reportes georreferenciados.
- Aplicar procesamiento geoespacial para validar ubicaciones y detectar zonas de concentración de residuos.
- Crear un dashboard interactivo con mapa, filtros, indicadores y gráficos estadísticos.
- Proponer indicadores ambientales y de gestión que apoyen acciones de limpieza, educación ambiental y prevención.

## Alcance

El prototipo permite crear reportes ciudadanos desde un navegador móvil y consultarlos en un dashboard administrativo. La solución está preparada para desplegarse en un servidor público y puede ampliarse con autenticación, rutas oficiales del parque y campañas de limpieza.

## Arquitectura funcional

1. El usuario abre la app móvil.
2. Toma o selecciona una fotografía.
3. El navegador obtiene la ubicación GPS.
4. El usuario selecciona tipo de residuo y cantidad aproximada.
5. La API recibe el reporte y lo guarda en PostgreSQL/PostGIS.
6. Python procesa la coordenada, valida si está dentro del límite oficial del parque en GeoJSON y alimenta análisis de concentración.
7. El dashboard consulta la API y actualiza mapa, filtros, indicadores y gráficos.

## Datos recolectados

- Fotografía del residuo.
- Latitud y longitud.
- Tipo de residuo: plástico, vidrio, metal, papel, orgánico u otro.
- Cantidad aproximada: poco, medio o mucho.
- Comentario opcional.
- Fecha y hora del reporte.
- Indicador espacial: dentro o fuera del límite oficial del parque.

## Indicadores propuestos

- Número total de reportes.
- Reportes dentro del parque.
- Tipo de residuo predominante.
- Cantidad de reportes clasificados como "Mucho".
- Reportes por día.
- Reportes por tipo de residuo.
- Zonas calientes de acumulación.

## Impacto ambiental esperado

El sistema facilita una respuesta más rápida ante acumulaciones de residuos, mejora la priorización de rutas de limpieza y permite identificar patrones de generación o disposición inadecuada. También fomenta la participación ciudadana y fortalece la educación ambiental mediante evidencia visual y espacial.

## Relación con los ODS

- ODS 11: Ciudades y comunidades sostenibles, al mejorar la gestión de un espacio natural urbano.
- ODS 12: Producción y consumo responsables, al visibilizar residuos y promover disposición adecuada.
- ODS 13: Acción por el clima, al apoyar prácticas de conservación y monitoreo ambiental.
- ODS 15: Vida de ecosistemas terrestres, al reducir presión sobre biodiversidad y hábitats.
- ODS 17: Alianzas para lograr objetivos, al integrar ciudadanía, administración del parque y tecnología.

## Componentes técnicos

- Backend: Python con FastAPI.
- Base de datos: PostgreSQL/PostGIS.
- Dashboard: Streamlit.
- Mapa: Leaflet/OpenStreetMap embebido en Streamlit.
- Procesamiento geoespacial: Shapely y funciones espaciales PostGIS.
- Límite del parque: GeoJSON del STRI GIS Data Portal.
- Hotspots: agrupación espacial simple y heatmap de concentración.

## Limitaciones

- El límite del parque depende de la vigencia del archivo GeoJSON obtenido del STRI GIS Data Portal.
- La precisión del GPS depende del dispositivo del usuario y de la cobertura disponible.
- El análisis de concentración mejora cuando existe mayor cantidad de reportes.

## Recomendaciones

- Validar la herramienta con guardaparques o voluntarios.
- Mantener actualizado el GeoJSON oficial del límite del Parque Natural Metropolitano.
- Agregar roles de usuario para administradores y brigadas de limpieza.
- Incorporar capas de senderos, puntos de acceso y zonas de uso público.
- Usar los datos para campañas educativas sobre residuos predominantes.

## Entregables

- Link público de la aplicación móvil.
- Link público del dashboard.
- Código fuente del backend, app móvil y dashboard.
- Base de datos geoespacial configurada.
- Documentación técnica y ambiental del proyecto.

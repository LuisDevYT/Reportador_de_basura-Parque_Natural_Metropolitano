# Transcript para presentar el proyecto final

## Diapositiva 1. Portada

Buenos días. Somos Luis Gan, Jose Torres, Samuel Bósquez y Emanuel Martinez. Nuestro proyecto se llama **Reportador de basura** y consiste en una aplicación móvil y un dashboard para el monitoreo ciudadano de residuos sólidos en el Parque Natural Metropolitano. Este trabajo integra dos enfoques: por un lado, el problema ambiental que queremos atender; y por otro, la solución técnica que construimos para recolectar, organizar y visualizar datos.

## Diapositiva 2. Idea central

La idea central del proyecto es sencilla: si una persona ve basura durante su visita al parque, ese hallazgo no debería quedarse solo como una queja o una foto aislada. Queremos convertir esa observación en un dato útil: con foto, ubicación, tipo de residuo, cantidad aproximada y fecha. Así, el parque puede pasar de reaccionar de forma general a tomar decisiones con evidencia.

## Diapositiva 3. Contexto ambiental

El Parque Natural Metropolitano es un área protegida urbana con valor ecológico, educativo y recreativo. Al estar dentro de una ciudad, recibe visitantes, estudiantes, turistas y voluntarios. Esa cercanía es una fortaleza, porque conecta a la ciudadanía con la naturaleza; pero también genera presión ambiental. Uno de esos problemas es la presencia de residuos sólidos en senderos, miradores o zonas de acceso.

## Diapositiva 4. Planteamiento del problema

El problema no es solamente que exista basura. El problema de gestión es que muchas veces la información sobre esos residuos llega dispersa, tarde o sin ubicación exacta. Si alguien avisa por mensaje, si otra persona toma una foto, o si el guardaparque lo observa durante un recorrido, esa información puede no quedar organizada. Entonces se vuelve difícil saber dónde se repite el problema, qué residuo aparece más y qué zonas requieren intervención.

## Diapositiva 5. Pregunta y objetivos

La pregunta guía del proyecto es: **¿cómo puede una aplicación móvil con georreferenciación y un dashboard web mejorar el monitoreo ciudadano de residuos sólidos en el Parque Natural Metropolitano?** A partir de eso, el objetivo general fue diseñar e implementar un sistema que permita registrar, almacenar, visualizar y analizar reportes ciudadanos. Los objetivos específicos fueron construir la app móvil, conectar el backend con una base geoespacial y crear un dashboard con mapa, filtros, indicadores y gráficos.

## Diapositiva 6. Propuesta ambiental

La propuesta ambiental no depende solo de construir una app. También necesitamos que las personas sepan que existe y que puedan acceder fácilmente en el momento correcto. Por eso proponemos imprimir carteles con códigos QR y colocarlos en entradas, senderos, miradores y áreas de descanso. El cartel convierte el punto físico donde aparece el problema en una puerta de entrada al sistema digital.

## Diapositiva 7. Flujo de participación

El flujo completo empieza con el visitante, guardaparque o voluntario. La persona escanea el QR, abre la app, toma una foto, permite obtener la ubicación GPS, selecciona el tipo de residuo y la cantidad aproximada, y envía el reporte. Ese dato se guarda y luego aparece en el dashboard para los administradores. Es decir, el visitante aporta la observación y el parque recibe información organizada para actuar.

## Diapositiva 8. Aplicación móvil

En la aplicación móvil quisimos evitar que se sintiera como un formulario largo. La acción principal es tomar la foto. Luego se localiza el punto, se selecciona el tipo de residuo, se indica la cantidad y se puede escribir un comentario opcional. La experiencia está pensada para que el reporte se pueda hacer rápido, incluso durante una caminata.

## Diapositiva 9. Demo en vivo

En esta parte mostramos el sistema funcionando. Primero abrimos la app pública, revisamos la pantalla de reporte y explicamos qué datos se capturan. Luego mostramos el dashboard público y enseñamos cómo aparece la información recolectada. La idea de la demo no es explicar código, sino mostrar que el flujo completo existe: reporte, almacenamiento y visualización.

## Diapositiva 10. Dashboard administrativo

El dashboard está pensado para administradores del parque. Muestra indicadores generales, un mapa interactivo, puntos de reporte, heatmap de concentración, filtros y gráficos. También permite revisar la evidencia fotográfica. Esto es importante porque no basta con saber cuántos reportes existen; se necesita entender dónde están, qué tipo de residuo predomina y qué zonas requieren prioridad.

## Diapositiva 11. Datos que se convierten en decisiones

Cada reporte genera datos ambientales útiles. La ubicación permite identificar zonas críticas; el tipo de residuo permite diseñar campañas específicas; la cantidad aproximada ayuda a priorizar respuesta; y la fecha permite observar cambios en el tiempo. Con suficientes reportes, el dashboard puede apoyar rutas de limpieza, señalización y educación ambiental.

## Diapositiva 12. Impactos esperados

Esperamos tres tipos de impacto. El impacto ambiental es responder más rápido a acumulaciones de residuos y reducir presión sobre los senderos. El impacto educativo es que los visitantes participen activamente y comprendan el problema con evidencia. El impacto institucional es que el parque tenga datos para planificar limpieza, campañas y reportes internos.

## Diapositiva 13. Relación con ODS

El proyecto se relaciona con varios Objetivos de Desarrollo Sostenible. Contribuye al ODS 11 porque mejora la gestión de un espacio natural urbano. Se relaciona con el ODS 12 porque visibiliza residuos y promueve disposición responsable. Apoya el ODS 15 porque ayuda a proteger ecosistemas terrestres. Y también se vincula con el ODS 17 porque une ciudadanía, administración del parque, universidad y tecnología.

## Diapositiva 14. Implementación técnica

La implementación técnica se puede explicar por capas. La primera capa es la app móvil, que captura foto y datos del reporte. La segunda es la API en Python, que recibe y valida la información. La tercera es PostgreSQL con PostGIS, donde se guardan los reportes como puntos geográficos. La cuarta es el dashboard, que muestra mapas, gráficos e indicadores. Todo puede correr en Docker para facilitar el despliegue.

## Diapositiva 15. Despliegue y aprendizaje

El sistema ya está pensado para acceso público. La app y el dashboard pueden abrirse desde el navegador, sin instalar nada. Para implementarlo en el parque, proponemos un piloto con carteles QR, capacitación breve a guardaparques y revisión semanal de los datos. A partir de esa revisión se pueden ajustar categorías, ubicación de carteles y acciones de limpieza.

## Diapositiva 16. Conclusión

En conclusión, Reportador de basura no es solamente una app. Es una propuesta de monitoreo ciudadano que conecta participación, evidencia y gestión ambiental. Su aporte principal es transformar observaciones dispersas en información georreferenciada que puede apoyar decisiones reales dentro del Parque Natural Metropolitano.

## Diapositiva 17. Fuentes

Las fuentes de apoyo incluyen información del Parque Natural Metropolitano, el Plan de Uso Público, referencias sobre ciencia ciudadana y documentación técnica de PostGIS, FastAPI, Streamlit, Leaflet, Docker y Caddy. La bibliografía completa está incluida en el documento escrito del proyecto.

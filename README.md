# AgroConecta - CRUD de cosechas

Basado en el CRUD de peliculas que se vio en clases (simple-crud-django), adaptado a la cooperativa: lotes de cosecha, productos y productores.

## Como correrlo

1. Crear entorno virtual: `python -m venv .venv` y activarlo con `.venv\Scripts\activate`
2. Instalar dependencias: `pip install -r requirements.txt`
3. Migraciones: `python manage.py migrate`
4. Cargar datos de prueba: `python manage.py cargar_demo`
5. Correr servidor: `python manage.py runserver` y entrar a http://127.0.0.1:8000

Usuarios de prueba:
- admin / agro2026 (administrador, puede validar lotes)
- productor / cosecha2026

Pruebas: `python manage.py test`

## Despliegue en la nube (Render)

El repositorio trae `render.yaml` y `build.sh`, así que Render lo configura solo:

1. En https://dashboard.render.com elegir **New > Blueprint** y conectar este repositorio.
2. Render instala las dependencias, ejecuta `collectstatic`, las migraciones y `cargar_demo`, y levanta la app con gunicorn.
3. La app queda en https://agroconecta-crud.onrender.com

En el plan gratuito la app se duerme sin visitas (la primera carga tarda cerca de un minuto) y la base SQLite se reinicia en cada despliegue.

## API para la app móvil

- `GET /api/productos/` productos con stock validado (pública)
- `GET /api/lotes/?estado=pendiente` lotes (requiere sesión)

## Mockups de la app móvil

Abrir `mockups/index.html` en el navegador para ver las seis pantallas. Con `mockups/index.html?nav` se recorren de a una, como la app.

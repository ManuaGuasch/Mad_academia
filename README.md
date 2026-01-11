# Mad Academia - Gestión

Proyecto Flask + SQLite para gestión de alumnos, tutor, documentos, cuotas y pagos.

Comandos rápidos:

1) Crear entorno virtual

   python -m venv .venv
   .\.venv\Scripts\activate

2) Instalar dependencias

   pip install -r requirements.txt

3) Crear la base y migraciones

   set FLASK_APP=run.py
   flask db init    # sólo la primera vez
   flask db migrate -m "initial"
   flask db upgrade

4) Cargar seeds (admin y categorías)

   python seeds.py

6) Ejecutar tests

   .\.venv\Scripts\activate
   pytest -q

7) Ejecutar

   flask run


Tests y CI

- Ejecutar toda la suite de tests local:

   .\.venv\Scripts\activate
   pytest -q

- Ejecutar tests individuales:

   pytest tests/test_alumnos.py::test_create_alumno_generates_cuotas -q

- El workflow de CI está en `.github/workflows/ci.yml` y se ejecuta en cada push/PR en `main`.

Notas:
- Configuración en `config.py`. Cambia `DATABASE_URL` para Postgres.
- Uploads en carpeta `uploads`.
- Recibos con serie `RECEIPT_SERIES` en config.
- Rutas protegidas por roles: para crear categorías o aranceles se necesita un usuario con `rol="admin"`.
- Tests adicionales cubren: roles, subida de archivos inválidos, numeración de recibos.

Si querés, agrego más tests de edge cases (archivos grandes, validación de montos, integración completa de caja).

Notas:
- Configuración en `config.py`. Cambia `DATABASE_URL` para Postgres.
- Uploads en carpeta `uploads`.
- Recibos con serie `RECEIPT_SERIES` en config.

---

## Release final ✅

- Fecha: 2026-01-10
- Estado: pruebas unitarias ejecutadas localmente (todas pasan) y flujo principal implementado (alumnos, pagos, recibos, uploads, roles).
- Próximos pasos recomendados: añadir pre-commit hooks, linters y configurar almacenamiento de archivos en producción (S3) y variables de entorno para secretos.

Si quieres, puedo crear el commit final, ejecutar una prueba de humo automática contra el servidor de desarrollo y preparar el PR para revisión.

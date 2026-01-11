# Changelog

## 2026-01-10 - Final commit
- Aplicación base implementada: alumnos, tutores, documentos, cuotas, pagos y recibos.
- Roles: admin/operador; decorador `require_role` implementado.
- Subida de archivos validada y guardada en `uploads/` con nombre único.
- Generación de cuotas al crear alumno, prevención de pagos duplicados.
- Numeración de recibos correlativa implementada (`generar_numero_recibo`).
- Tests: pytest suite añadida y verde localmente.
- CI: GitHub Actions workflow `.github/workflows/ci.yml` ejecuta tests en push/PR.
- README actualizado con instrucciones de uso y 'Release final'.

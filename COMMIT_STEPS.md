# Pasos para el commit final y push (explicados)

A continuación tienes los pasos exactos para crear el commit final, etiquetarlo y subirlo al remoto. Cada paso incluye un breve comentario en español.

1) Verificar que `git` esté instalado
   - Windows: descarga e instala desde https://git-scm.com/
   - Verificar: `git --version`

2) (Opcional) Configurar usuario git localmente si no lo hiciste antes
   - `git config user.name "Tu Nombre"`  # para que los commits estén firmados con tu nombre
   - `git config user.email "tu@correo"`

3) Inicializar repositorio (si aún no hay `.git`)
   - `git init`  # crea el repositorio local
   - `git branch -M main`  # crea/renombra la rama principal a `main`

4) Revisar cambios y añadirlos a staging area
   - `git status`  # ver archivos modificados
   - `git add .`  # agregar todos los cambios (o seleccionar archivos)

5) Crear commit final
   - `git commit -m "Release: final app with migrations, tests and CI"`
   - Comentario sugerido: explica brevemente los puntos clave (migraciones aplicadas, tests verdes, CI configurado)

6) Crear tag de release (opcional pero recomendado)
   - `git tag -a v0.1.0 -m "Initial release"`

7) Añadir remote y subir
   - `git remote add origin git@github.com:<tu_usuario>/<repo>.git`  # o usa https
   - `git push -u origin main --follow-tags`

8) Abrir PR / crear release
   - En GitHub, ve a tu repositorio y crea un Pull Request desde `main` (si trabajas en una rama, usa esa rama).
   - Opcional: crear Release usando el tag `v0.1.0` y pegar el contenido de `CHANGELOG.md`.

Consejos y seguridad
- No compartas claves ni tokens en texto plano. Usa `gh auth login` o variables de entorno para CI.
- Si quieres que haga el push por ti desde aquí, instala `git` en la máquina y configura el remoto; te lo ejecuto cuando confirmes.

Script incluido
- `scripts\git_release.ps1`: script que automatiza los pasos anteriores (ver variables al principio). Ejecuta en PowerShell: `.\ash\scripts\git_release.ps1` o abre PowerShell y ejecuta `.\unctions\git_release.ps1` desde la raíz del proyecto.

Si prefieres, puedo guiarte paso a paso por terminal mientras lo ejecutas y verificar los resultados.

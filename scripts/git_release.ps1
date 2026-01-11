<#
Simple PowerShell helper to create a release commit, tag and push.
Usage:
  1) Edit the variables below (or pass REMOTE_URL env var)
  2) Run: .\scripts\git_release.ps1
#>

param(
  [string]$CommitMessage = "Release: final app with migrations, tests and CI",
  [string]$Tag = "v0.1.0",
  [string]$RemoteUrl = $env:REMOTE_URL
)

Write-Host "== Git Release Script ==" -ForegroundColor Cyan

# Check git
if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
  Write-Host "ERROR: git no está instalado o no está en PATH. Instálalo y vuelve a correr este script." -ForegroundColor Red
  exit 1
}

# Show status
Write-Host "Mostrando estado actual (git status):" -ForegroundColor Yellow
git status --porcelain

# Init repo if needed
if (-not (Test-Path -Path .git)) {
  Write-Host "Inicializando repo git (git init)..." -ForegroundColor Green
  git init
  git branch -M main
}

# Configure user if missing
$cfgName = git config user.name
if (-not $cfgName) {
  Write-Host "Configura tu usuario git (git config user.name 'Tu Nombre') y email (git config user.email 'tu@correo')" -ForegroundColor Yellow
}

# Add remote if provided
if ($RemoteUrl) {
  $existing = git remote get-url origin 2>$null
  if (-not $existing) {
    Write-Host "Agregando remote origin: $RemoteUrl" -ForegroundColor Green
    git remote add origin $RemoteUrl
  } else {
    Write-Host "Remote origin ya configurado: $existing" -ForegroundColor Gray
  }
} else {
  Write-Host "No se proporcionó REMOTE_URL; el script no hará push automático. Puedes pasar REMOTE_URL como variable de entorno." -ForegroundColor Yellow
}

# Stage, commit
Write-Host "Agregando todos los cambios..." -ForegroundColor Green
git add .

Write-Host "Creando commit: $CommitMessage" -ForegroundColor Green
git commit -m "$CommitMessage"

# Tag
Write-Host "Creando tag: $Tag" -ForegroundColor Green
git tag -a $Tag -m "Release $Tag"

# Push (only if remote configured)
$remoteUrlNow = git remote get-url origin 2>$null
if ($remoteUrlNow) {
  Write-Host "Haciendo push a origin main y tags..." -ForegroundColor Green
  git push -u origin main
  git push origin $Tag
  Write-Host "Push completado." -ForegroundColor Cyan
} else {
  Write-Host "No hay remote origin configurado. Para enviar a un repo remoto ejecuta: git remote add origin <url> && git push -u origin main --follow-tags" -ForegroundColor Yellow
}

Write-Host "Hecho. Verifica en tu hosting (GitHub/GitLab) que el commit y tag estén presentes." -ForegroundColor Cyan

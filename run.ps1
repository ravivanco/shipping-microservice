# Script para ejecutar el microservicio localmente
# Uso: .\run.ps1

Write-Host "🚀 Iniciando Microservicio de Gestión de Envíos" -ForegroundColor Green
Write-Host ""
Write-Host "📋 Arquitectura Limpia + DDD + Flask" -ForegroundColor Cyan
Write-Host ""

# Verificar que estamos en el directorio correcto
if (-not (Test-Path "src/presentation/app.py")) {
    Write-Host "❌ Error: No se encuentra el archivo src/presentation/app.py" -ForegroundColor Red
    Write-Host "   Asegurate de estar en el directorio raíz del proyecto" -ForegroundColor Yellow
    exit 1
}

Write-Host "✅ Verificando dependencias..." -ForegroundColor Yellow

# Verificar si pip está instalado
try {
    pip --version | Out-Null
} catch {
    Write-Host "❌ Error: pip no está instalado" -ForegroundColor Red
    exit 1
}

# Instalar dependencias si es necesario
if (Test-Path "requirements.txt") {
    Write-Host "📦 Instalando dependencias..." -ForegroundColor Yellow
    pip install -r requirements.txt --quiet
    Write-Host "✅ Dependencias instaladas" -ForegroundColor Green
    Write-Host ""
}

# Ejecutar la aplicación
Write-Host "🌟 Iniciando servidor Flask..." -ForegroundColor Green
Write-Host ""
Write-Host "📍 Endpoints disponibles:" -ForegroundColor Cyan
Write-Host "   - Health:      http://localhost:5000/health" -ForegroundColor White
Write-Host "   - API Docs:    http://localhost:5000/" -ForegroundColor White
Write-Host "   - Envíos:      http://localhost:5000/api/envios/" -ForegroundColor White
Write-Host "   - Seguimiento: http://localhost:5000/api/envios/seguimiento/{codigo}" -ForegroundColor White
Write-Host ""
Write-Host "💡 Presiona Ctrl+C para detener el servidor" -ForegroundColor Yellow
Write-Host ""
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host ""

python -m src.presentation.app

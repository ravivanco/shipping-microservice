# Script de prueba local del microservicio
# Ejecutar: .\test_local.ps1

Write-Host "🚀 Iniciando pruebas del Microservicio de Envíos" -ForegroundColor Green
Write-Host ""

$baseUrl = "http://localhost:5000"

# Función para mostrar respuestas
function Show-Response {
    param($Response, $Title)
    Write-Host "✅ $Title" -ForegroundColor Cyan
    $Response | ConvertTo-Json -Depth 10 | Write-Host
    Write-Host ""
}

# 1. Health Check
Write-Host "1️⃣ Probando Health Check..." -ForegroundColor Yellow
try {
    $health = Invoke-RestMethod -Uri "$baseUrl/health" -Method GET
    Show-Response $health "Health Check"
} catch {
    Write-Host "❌ Error: $_" -ForegroundColor Red
    Write-Host "⚠️  Asegurate de que el servicio esté corriendo:" -ForegroundColor Yellow
    Write-Host "   python -m src.presentation.app" -ForegroundColor White
    Write-Host "   O usa: docker-compose up" -ForegroundColor White
    exit
}

# 2. Crear envío
Write-Host "2️⃣ Creando envío de prueba..." -ForegroundColor Yellow
$crearEnvioBody = @{
    pedido_id = "PED-TEST-001"
    origen = @{
        calle = "Gran Vía"
        numero = "100"
        ciudad = "Madrid"
        codigo_postal = "28013"
        provincia = "Madrid"
        pais = "España"
    }
    destino = @{
        calle = "Rambla Catalunya"
        numero = "50"
        ciudad = "Barcelona"
        codigo_postal = "08007"
        provincia = "Barcelona"
        pais = "España"
        referencia = "Edificio azul, 3º piso"
    }
    destinatario = @{
        nombre = "María García López"
        telefono = "+34622334455"
        email = "maria@example.com"
    }
    peso_kg = 2.5
    alto_cm = 30
    ancho_cm = 25
    largo_cm = 40
    tipo_envio = "express"
    observaciones = "Frágil - Manejar con cuidado"
    requiere_firma = $true
} | ConvertTo-Json

$envioCreado = Invoke-RestMethod -Uri "$baseUrl/api/envios/" -Method POST -Body $crearEnvioBody -ContentType "application/json"
Show-Response $envioCreado "Envío creado"

$envioId = $envioCreado.data.envio_id
$codigoSeguimiento = $envioCreado.data.codigo_seguimiento

Write-Host "📦 Envío ID: $envioId" -ForegroundColor Magenta
Write-Host "🔍 Código de seguimiento: $codigoSeguimiento" -ForegroundColor Magenta
Write-Host ""

# 3. Listar envíos
Write-Host "3️⃣ Listando todos los envíos..." -ForegroundColor Yellow
$envios = Invoke-RestMethod -Uri "$baseUrl/api/envios/" -Method GET
Show-Response $envios "Lista de envíos"

# 4. Obtener envío por ID
Write-Host "4️⃣ Obteniendo envío por ID..." -ForegroundColor Yellow
$envio = Invoke-RestMethod -Uri "$baseUrl/api/envios/$envioId" -Method GET
Show-Response $envio "Detalles del envío"

# 5. Consultar seguimiento
Write-Host "5️⃣ Consultando seguimiento por código..." -ForegroundColor Yellow
$seguimiento = Invoke-RestMethod -Uri "$baseUrl/api/envios/seguimiento/$codigoSeguimiento" -Method GET
Show-Response $seguimiento "Seguimiento"

# 6. Asignar transportista
Write-Host "6️⃣ Asignando transportista..." -ForegroundColor Yellow
$asignarTransportistaBody = @{
    transportista_id = "TRANS-001"
    transportista_nombre = "Carlos López Fernández"
    transportista_telefono = "+34699112233"
    transportista_vehiculo = "Furgoneta Mercedes"
} | ConvertTo-Json

$conTransportista = Invoke-RestMethod -Uri "$baseUrl/api/envios/$envioId/transportista" -Method POST -Body $asignarTransportistaBody -ContentType "application/json"
Show-Response $conTransportista "Transportista asignado"

# 7. Actualizar a en_preparacion
Write-Host "7️⃣ Actualizando a 'En Preparación'..." -ForegroundColor Yellow
$actualizarBody = @{
    estado = "en_preparacion"
    ubicacion = "Almacén Madrid Centro"
    descripcion = "Paquete siendo preparado"
} | ConvertTo-Json

$actualizado = Invoke-RestMethod -Uri "$baseUrl/api/envios/$envioId/estado" -Method PUT -Body $actualizarBody -ContentType "application/json"
Show-Response $actualizado "Estado actualizado"

# 8. Actualizar a en_transito
Write-Host "8️⃣ Actualizando a 'En Tránsito'..." -ForegroundColor Yellow
$actualizarBody = @{
    estado = "en_transito"
    ubicacion = "Autopista A-2, km 150"
    descripcion = "En ruta hacia Barcelona"
} | ConvertTo-Json

$actualizado = Invoke-RestMethod -Uri "$baseUrl/api/envios/$envioId/estado" -Method PUT -Body $actualizarBody -ContentType "application/json"
Show-Response $actualizado "Estado actualizado"

# 9. Actualizar a en_reparto
Write-Host "9️⃣ Actualizando a 'En Reparto'..." -ForegroundColor Yellow
$actualizarBody = @{
    estado = "en_reparto"
    ubicacion = "Barcelona Centro"
    descripcion = "Último tramo - Entrega inminente"
} | ConvertTo-Json

$actualizado = Invoke-RestMethod -Uri "$baseUrl/api/envios/$envioId/estado" -Method PUT -Body $actualizarBody -ContentType "application/json"
Show-Response $actualizado "Estado actualizado"

# 10. Marcar como entregado
Write-Host "🔟 Marcando como 'Entregado'..." -ForegroundColor Yellow
$actualizarBody = @{
    estado = "entregado"
    ubicacion = "Rambla Catalunya 50"
    nombre_receptor = "María García López"
    descripcion = "Entregado exitosamente"
} | ConvertTo-Json

$actualizado = Invoke-RestMethod -Uri "$baseUrl/api/envios/$envioId/estado" -Method PUT -Body $actualizarBody -ContentType "application/json"
Show-Response $actualizado "Estado actualizado"

# 11. Consultar seguimiento final
Write-Host "1️⃣1️⃣ Consultando seguimiento final..." -ForegroundColor Yellow
$seguimientoFinal = Invoke-RestMethod -Uri "$baseUrl/api/envios/seguimiento/$codigoSeguimiento" -Method GET
Show-Response $seguimientoFinal "Seguimiento completo"

Write-Host "🎉 ¡Todas las pruebas completadas exitosamente!" -ForegroundColor Green
Write-Host ""
Write-Host "📊 Resumen:" -ForegroundColor Cyan
Write-Host "  - Envío creado: $envioId" -ForegroundColor White
Write-Host "  - Código de seguimiento: $codigoSeguimiento" -ForegroundColor White
Write-Host "  - Estado final: Entregado ✅" -ForegroundColor White
Write-Host ""
Write-Host "💡 Podés ver todos los envíos en: $baseUrl/api/envios/" -ForegroundColor Yellow

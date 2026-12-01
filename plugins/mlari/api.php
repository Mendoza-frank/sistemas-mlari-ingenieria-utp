<?php
include_once '../../include/auth.php';
require_once __DIR__.'/lib/client.php';
require_once __DIR__.'/lib/auth.php';
require_once __DIR__.'/lib/data.php';
$action=$_GET['action'] ?? 'snapshot';

if ($action === 'exportar_proxy') {
    if (!api_plugin_user_realm_auth('exportacion.php')) { http_response_code(403); exit('Acceso denegado'); }
    $tipo = get_nfilter_request_var('tipo');
    $formato = get_nfilter_request_var('formato') ?: 'csv';
    $desde = get_nfilter_request_var('desde');
    $hasta = get_nfilter_request_var('hasta');
    $ruta = '/exportar?tipo=' . rawurlencode($tipo) . '&formato=' . rawurlencode($formato);
    if ($desde) $ruta .= '&desde=' . rawurlencode($desde . 'T00:00:00');
    if ($hasta) $ruta .= '&hasta=' . rawurlencode($hasta . 'T23:59:59');

    $ch = curl_init(mlari_api_base() . $ruta);
    curl_setopt_array($ch, array(
        CURLOPT_HTTPHEADER => array('X-MLARI-Token: ' . mlari_api_token(), 'X-MLARI-Role: ' . mlari_rol_actual(), 'X-MLARI-User: ' . mlari_usuario_actual()),
        CURLOPT_RETURNTRANSFER => true, CURLOPT_CONNECTTIMEOUT => 3, CURLOPT_TIMEOUT => 30,
    ));
    $cuerpo = curl_exec($ch);
    curl_close($ch);
    header('Content-Type: ' . ($formato === 'xlsx' ? 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' : 'text/csv'));
    header('Content-Disposition: attachment; filename="' . $tipo . '.' . $formato . '"');
    echo $cuerpo;
    exit;
}

if (!api_plugin_user_realm_auth('api.php')) { http_response_code(403); echo json_encode(['error'=>'Acceso denegado']); exit; }

if ($action === 'mlari_get') {
    $ruta = get_nfilter_request_var('ruta');
    $rutas_permitidas = array(
        '#^/elementos$#', '#^/mediciones\?[\w=&]*$#', '#^/calidad/(fallos|ventanas)(\?[\w=&]*)?$#',
        '#^/modelo/(versiones|activo/metricas)$#', '#^/predicciones(\?[\w=&]*)?$#', '#^/umbral/resultados(\?[\w=&]*)?$#',
        '#^/alertas(\?[\w=&]*)?$#', '#^/episodios(\?[\w=&]*)?$#', '#^/episodios/\d+$#', '#^/acciones$#',
        '#^/intervenciones(\?[\w=&]*)?$#', '#^/incidentes(\?[\w=&]*)?$#', '#^/auditoria(\?[\w=&]*)?$#',
        '#^/configuracion$#', '#^/health$#', '#^/lab/verificar$#',
    );
    $permitida = false;
    foreach ($rutas_permitidas as $patron) { if (preg_match($patron, $ruta)) { $permitida = true; break; } }
    header('Content-Type: application/json; charset=utf-8');
    header('Cache-Control: no-store');
    if (!$permitida) { http_response_code(400); echo json_encode(['error'=>'Ruta no permitida']); exit; }
    $respuesta = mlari_api_get($ruta);
    http_response_code($respuesta['ok'] ? 200 : ($respuesta['codigo'] ?: 502));
    echo json_encode($respuesta['datos'] ?? ['error'=>$respuesta['error'] ?? 'Sin respuesta de MLARI Core'], JSON_UNESCAPED_UNICODE);
    exit;
}

if ($action === 'report') {
    header('Content-Type: text/csv; charset=utf-8');
    header('Content-Disposition: attachment; filename="mlari-dispositivos.csv"');
    $salida = fopen('php://output', 'w');
    fputcsv($salida, array('ID', 'Dispositivo', 'IP registrada', 'Estado', 'Último sondeo', 'Disponibilidad %'));
    foreach (mlari_hosts() as $host) {
        fputcsv($salida, array($host['id'], $host['name'], $host['hostname'], $host['state'], $host['last_updated'], $host['availability_percent']));
    }
    fclose($salida);
    exit;
}

header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: no-store');

try {
    if ($action === 'snapshot') {
        $data = mlari_snapshot();
    } elseif ($action === 'device') {
        $data = mlari_host_detail((int) get_filter_request_var('id'));
        if ($data === null) { http_response_code(404); $data = ['error'=>'Dispositivo no encontrado']; }
    } else { http_response_code(404); $data=['error'=>'Acción desconocida']; }
    echo json_encode($data, JSON_UNESCAPED_UNICODE|JSON_INVALID_UTF8_SUBSTITUTE);
} catch (Throwable $e) { http_response_code(500); echo json_encode(['error'=>'No se pudo consultar MLARI']); }

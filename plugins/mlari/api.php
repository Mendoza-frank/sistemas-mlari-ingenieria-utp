<?php
include_once '../../include/auth.php';
require_once __DIR__.'/lib/client.php';
require_once __DIR__.'/lib/auth.php';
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
        CURLOPT_HTTPHEADER => array('X-MLARI-Token: ' . mlari_api_token(), 'X-MLARI-Role: ' . mlari_rol_actual()),
        CURLOPT_RETURNTRANSFER => true, CURLOPT_CONNECTTIMEOUT => 3, CURLOPT_TIMEOUT => 30,
    ));
    $cuerpo = curl_exec($ch);
    curl_close($ch);
    header('Content-Type: ' . ($formato === 'xlsx' ? 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' : 'text/csv'));
    header('Content-Disposition: attachment; filename="' . $tipo . '.' . $formato . '"');
    echo $cuerpo;
    exit;
}

header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: no-store');
if (!api_plugin_user_realm_auth('api.php')) { http_response_code(403); echo json_encode(['error'=>'Acceso denegado']); exit; }

try {
    if ($action === 'snapshot') {
        $r = mlari_api_get('/elementos');
        $data = $r['ok'] ? $r['datos'] : ['error'=>'MLARI Core no respondió'];
    } else { http_response_code(404); $data=['error'=>'Acción desconocida']; }
    echo json_encode($data, JSON_UNESCAPED_UNICODE|JSON_INVALID_UTF8_SUBSTITUTE);
} catch (Throwable $e) { http_response_code(500); echo json_encode(['error'=>'No se pudo consultar MLARI']); }

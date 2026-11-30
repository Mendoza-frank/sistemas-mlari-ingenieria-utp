<?php
/* Cliente HTTP PHP -> FastAPI (mlari-core). Nunca expone el token al navegador. */

function mlari_api_base(): string {
    return getenv('MLARI_API_BASE') ?: 'http://127.0.0.1:8000';
}

function mlari_api_token(): string {
    static $token = null;
    if ($token !== null) return $token;
    $env_path = dirname(__DIR__, 3) . '/.env';
    $token = '';
    if (is_file($env_path)) {
        foreach (file($env_path) as $linea) {
            if (preg_match('/^MLARI_API_TOKEN=(.+)$/', trim($linea), $m)) { $token = trim($m[1]); break; }
        }
    }
    return $token;
}

function mlari_api_request(string $metodo, string $ruta, array $datos = null): array {
    $ch = curl_init(mlari_api_base() . $ruta);
    $headers = array(
        'X-MLARI-Token: ' . mlari_api_token(),
        'X-MLARI-Role: ' . mlari_rol_actual(),
        'Content-Type: application/json',
    );
    curl_setopt_array($ch, array(
        CURLOPT_CUSTOMREQUEST => $metodo,
        CURLOPT_HTTPHEADER => $headers,
        CURLOPT_RETURNTRANSFER => true,
        CURLOPT_CONNECTTIMEOUT => 3,
        CURLOPT_TIMEOUT => str_starts_with($ruta, '/lab/verificar') ? 70 : 20,
        CURLOPT_PROTOCOLS => CURLPROTO_HTTP | CURLPROTO_HTTPS,
        CURLOPT_FOLLOWLOCATION => false,
    ));
    if ($datos !== null) {
        curl_setopt($ch, CURLOPT_POSTFIELDS, json_encode($datos, JSON_UNESCAPED_UNICODE));
    }
    $cruda = curl_exec($ch);
    $codigo = (int) curl_getinfo($ch, CURLINFO_HTTP_CODE);
    $fallo = curl_errno($ch);
    curl_close($ch);

    if ($fallo || $cruda === false) {
        return array('ok'=>false, 'codigo'=>0, 'error'=>'No se pudo conectar con MLARI Core (FastAPI). ¿Está corriendo?');
    }
    $json = json_decode($cruda, true);
    return array('ok'=>$codigo >= 200 && $codigo < 300, 'codigo'=>$codigo, 'datos'=>$json);
}

function mlari_api_get(string $ruta): array { return mlari_api_request('GET', $ruta); }
function mlari_api_post(string $ruta, array $datos = array()): array { return mlari_api_request('POST', $ruta, $datos); }
function mlari_api_put(string $ruta, array $datos = array()): array { return mlari_api_request('PUT', $ruta, $datos); }

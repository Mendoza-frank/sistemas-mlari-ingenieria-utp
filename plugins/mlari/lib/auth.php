<?php
/* Rol MLARI actual del usuario, a partir de los realms registrados en setup.php. */

function mlari_rol_actual(): string {
    if (isset($_SESSION['sess_user_id']) && (int)$_SESSION['sess_user_id'] === (int)read_config_option('admin_user')) return 'Administrador';
    if (api_plugin_user_realm_auth('mlari_administrador.php')) return 'Administrador';
    if (api_plugin_user_realm_auth('mlari_tecnico.php')) return 'Tecnico';
    if (api_plugin_user_realm_auth('mlari_operador.php')) return 'Operador';
    return 'Investigador';
}

function mlari_requiere_rol(string $minimo): void {
    $orden = array('Investigador'=>0, 'Operador'=>1, 'Tecnico'=>2, 'Administrador'=>3);
    $actual = mlari_rol_actual();
    if ($orden[$actual] < $orden[$minimo]) {
        http_response_code(403);
        exit('Acceso denegado: esta sección requiere el rol ' . html_escape($minimo) . ' o superior.');
    }
}

function mlari_usuario_actual(): string {
    if (!empty($_SESSION['sess_user_id_name'])) {
        return $_SESSION['sess_user_id_name'];
    }
    $uid = $_SESSION['sess_user_id'] ?? 0;
    $nombre = $uid ? db_fetch_cell_prepared('SELECT username FROM user_auth WHERE id = ?', array($uid)) : '';
    return $nombre ?: ('uid:' . ($uid ?: 'desconocido'));
}

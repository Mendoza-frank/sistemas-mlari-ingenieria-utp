<?php
/* Rol MLARI actual del usuario, a partir de los realms registrados en setup.php. */

function mlari_rol_actual(): string {
    if (api_plugin_user_realm_auth('mlari_administrador')) return 'Administrador';
    if (api_plugin_user_realm_auth('mlari_tecnico')) return 'Tecnico';
    if (api_plugin_user_realm_auth('mlari_operador')) return 'Operador';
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
    return $_SESSION['sess_user_id_name'] ?? ('uid:' . ($_SESSION['sess_user_id'] ?? 'desconocido'));
}

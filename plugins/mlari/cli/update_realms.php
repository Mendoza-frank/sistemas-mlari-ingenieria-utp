<?php
/** Sincroniza los realms del plugin con Cacti desde la consola. */
if (PHP_SAPI !== 'cli') {
    http_response_code(403);
    exit;
}
require_once dirname(__DIR__, 3) . '/include/global.php';
require_once dirname(__DIR__) . '/setup.php';
mlari_setup_realms();
echo "Realms MLARI sincronizados\n";
$realms = db_fetch_assoc("SELECT id, plugin, file, display FROM plugin_realms WHERE plugin = 'mlari' ORDER BY id");
foreach ($realms as $realm) {
    $asignados = db_fetch_cell_prepared('SELECT COUNT(*) FROM user_auth_realm WHERE realm_id = ?', array($realm['id'] + 100));
    echo $realm['id'] . ' ' . $realm['display'] . ' asignados=' . $asignados . ' archivos=' . $realm['file'] . "\n";
}

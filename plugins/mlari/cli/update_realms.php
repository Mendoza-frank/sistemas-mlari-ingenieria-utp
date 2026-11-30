<?php
/** Sincroniza los realms del plugin con Cacti desde la consola. */
if (PHP_SAPI !== 'cli') {
    http_response_code(403);
    exit;
}
require_once dirname(__DIR__, 3) . '/include/global.php';
require_once dirname(__DIR__) . '/setup.php';
echo 'Menú tras iniciar Cacti: ' . count($menu['MLARI'] ?? array()) . "\n";
function mlari_setup_menu_hooks(): void {
    api_plugin_register_hook('mlari', 'config_arrays', 'mlari_config_arrays', 'setup.php', true);
    api_plugin_register_hook('mlari', 'draw_navigation_text', 'mlari_navigation', 'setup.php', true);
}
mlari_setup_menu_hooks();
mlari_setup_realms();
echo "Realms MLARI sincronizados\n";
$menu_hook = db_fetch_cell_prepared("SELECT status FROM plugin_hooks WHERE name = 'mlari' AND hook = 'config_arrays'");
echo 'Menú MLARI registrado: ' . ($menu_hook == 1 ? 'sí' : 'no') . "\n";
$plugin_status = db_fetch_cell_prepared("SELECT status FROM plugin_config WHERE directory = 'mlari'");
echo 'Estado del plugin en Cacti: ' . ($plugin_status === false ? 'sin registro' : $plugin_status) . "\n";
$menu = array();
api_plugin_hook('config_arrays');
echo 'Entradas del menú obtenidas por hook: ' . count($menu['MLARI'] ?? array()) . "\n";
$realms = db_fetch_assoc("SELECT id, plugin, file, display FROM plugin_realms WHERE plugin = 'mlari' ORDER BY id");
foreach ($realms as $realm) {
    $asignados = db_fetch_cell_prepared('SELECT COUNT(*) FROM user_auth_realm WHERE realm_id = ?', array($realm['id'] + 100));
    echo $realm['id'] . ' ' . $realm['display'] . ' asignados=' . $asignados . ' archivos=' . $realm['file'] . "\n";
}

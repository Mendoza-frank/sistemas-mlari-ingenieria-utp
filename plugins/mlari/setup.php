<?php
function plugin_mlari_install() {
    api_plugin_register_hook('mlari', 'config_arrays', 'mlari_config_arrays', 'setup.php');
    api_plugin_register_hook('mlari', 'draw_navigation_text', 'mlari_navigation', 'setup.php');
    api_plugin_register_hook('mlari', 'page_head', 'mlari_assistant_head', 'setup.php');
    api_plugin_register_hook('mlari', 'page_bottom', 'mlari_assistant_bottom', 'setup.php');
    mlari_setup_realms();
}
function plugin_mlari_uninstall() { return true; }
function plugin_mlari_version() { return array('name'=>'mlari','version'=>'0.3.0','longname'=>'MLARI Centro de Control de Red','author'=>'MLARI','homepage'=>'https://localhost/cacti/','compat'=>'1.2.29'); }
function plugin_mlari_check_config() { return true; }
function plugin_mlari_upgrade() {
    api_plugin_register_hook('mlari', 'page_head', 'mlari_assistant_head', 'setup.php');
    api_plugin_register_hook('mlari', 'page_bottom', 'mlari_assistant_bottom', 'setup.php');
    mlari_setup_realms();
    return true;
}

/* Cuatro realms = cuatro roles MLARI. lib/auth.php lee cuáles tiene el usuario. */
function mlari_setup_realms() {
    $paginas = 'index.php,panel_red.php,api.php,assistant.php,elementos.php,monitoreo.php,calidad.php,modelo.php,'
        . 'predicciones.php,alertas.php,episodios.php,episodio.php,acciones.php,intervenciones.php,'
        . 'atencion.php,incidentes.php,auditoria.php,exportacion.php,laboratorio.php,configuracion.php,asistente.php';
    api_plugin_register_realm('mlari', $paginas, 'MLARI — Acceso general (Investigador)', 1);
    api_plugin_register_realm('mlari', 'mlari_operador.php', 'MLARI — Operador', 0);
    api_plugin_register_realm('mlari', 'mlari_tecnico.php', 'MLARI — Técnico', 0);
    api_plugin_register_realm('mlari', 'mlari_administrador.php', 'MLARI — Administrador', 1);
}

function mlari_assistant_head() {
    global $config;
    if (str_contains($_SERVER['SCRIPT_NAME'] ?? '', '/plugins/mlari/')) return;
    if (!api_plugin_user_realm_auth('assistant.php')) return;
    echo '<link rel="stylesheet" href="' . html_escape($config['url_path']) . 'plugins/mlari/assets/assistant.css?v=4">';
    echo '<link rel="stylesheet" href="' . html_escape($config['url_path']) . 'plugins/mlari/assets/mlari.css?v=3">';
}
function mlari_assistant_bottom() {
    global $config;
    if (str_contains($_SERVER['SCRIPT_NAME'] ?? '', '/plugins/mlari/')) return;
    if (!api_plugin_user_realm_auth('assistant.php')) return;
    $base = html_escape($config['url_path']) . 'plugins/mlari/';
    echo '<div id="mlari-assistant" data-api="' . $base . 'assistant.php" data-csrf="' . html_escape(csrf_get_tokens()) . '"></div>';
    echo '<script defer src="' . $base . 'assets/assistant.js?v=4"></script>';
}
function mlari_config_arrays() {
    global $menu, $menu_glyphs;
    $menu['MLARI'] = array(
        'plugins/mlari/index.php' => 'Resumen MLARI',
        'plugins/mlari/elementos.php' => 'Elementos',
        'plugins/mlari/monitoreo.php' => 'Monitoreo',
        'plugins/mlari/calidad.php' => 'Calidad',
        'plugins/mlari/modelo.php' => 'Modelo',
        'plugins/mlari/predicciones.php' => 'Predicciones',
        'plugins/mlari/alertas.php' => 'Alertas',
        'plugins/mlari/episodios.php' => 'Episodios',
        'plugins/mlari/acciones.php' => 'Acciones',
        'plugins/mlari/intervenciones.php' => 'Intervenciones',
        'plugins/mlari/atencion.php' => 'Atención',
        'plugins/mlari/incidentes.php' => 'Incidentes',
        'plugins/mlari/auditoria.php' => 'Auditoría',
        'plugins/mlari/exportacion.php' => 'Exportación',
        'plugins/mlari/laboratorio.php' => 'Laboratorio',
        'plugins/mlari/configuracion.php' => 'Configuración',
        'plugins/mlari/asistente.php' => 'Chat Gemini',
        'plugins/mlari/index.php?vista=topologia' => 'Topología de red',
        'plugins/mlari/index.php?vista=dispositivos' => 'Dispositivos de red',
        'plugins/mlari/index.php?vista=interfaces' => 'Interfaces',
        'plugins/mlari/index.php?vista=rendimiento' => 'Rendimiento',
        'plugins/mlari/index.php?vista=alertas' => 'Incidencias',
        'plugins/mlari/index.php?vista=diagnostico' => 'Diagnóstico',
        'plugins/mlari/index.php?vista=reportes' => 'Reportes de red',
        'plugins/mlari/index.php?vista=configuracion' => 'Configuración de red',
        'plugins/mlari/index.php?vista=ia' => 'IA MLARI',
    );
    $menu_glyphs['MLARI'] = 'fa fa-network-wired';
}
function mlari_navigation($nav) {
    $nav['index.php:'] = array('title'=>'MLARI — Centro de Control','mapping'=>'','url'=>'index.php','level'=>'0');
    return $nav;
}

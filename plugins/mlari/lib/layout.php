<?php
require_once __DIR__ . '/auth.php';
require_once __DIR__ . '/client.php';

function mlari_encabezado(string $titulo, string $vista_activa): void {
    global $config;
    top_header();
    echo '<link rel="stylesheet" href="assets/mlari.css?v=7">';
    $rol = html_escape(mlari_rol_actual());
    $secciones = array(
        'index.php'=>'Resumen','elementos.php'=>'Elementos','monitoreo.php'=>'Monitoreo','calidad.php'=>'Calidad',
        'modelo.php'=>'Modelo','predicciones.php'=>'Predicciones','alertas.php'=>'Alertas','episodios.php'=>'Episodios',
        'acciones.php'=>'Acciones','intervenciones.php'=>'Intervenciones','atencion.php'=>'Atención',
        'incidentes.php'=>'Incidentes','auditoria.php'=>'Auditoría','exportacion.php'=>'Exportación',
        'laboratorio.php'=>'Laboratorio','configuracion.php'=>'Configuración','asistente.php'=>'IA MLARI',
    );
    echo '<div class="mlari mlari-shell"><header class="mlari-top"><div><span class="eyebrow">MLARI · CABLE MILENIO S.A.C.</span><h1>' . html_escape($titulo) . '</h1></div><div class="mlari-rol">Rol: <strong>' . $rol . '</strong></div></header>';
    echo '<nav class="mlari-nav2" aria-label="Funciones nuevas de MLARI"><span class="mlari-nav-label">Funciones nuevas</span>';
    foreach ($secciones as $archivo => $nombre) {
        $activa = $archivo === $vista_activa ? ' class="activa"' : '';
        echo "<a href=\"$archivo\"$activa>" . html_escape($nombre) . '</a>';
    }
    echo '</nav>';
    $panel = array(
        'resumen'=>'Resumen de red','topologia'=>'Topología','dispositivos'=>'Dispositivos','interfaces'=>'Interfaces',
        'rendimiento'=>'Rendimiento','alertas'=>'Incidencias','diagnostico'=>'Diagnóstico','reportes'=>'Reportes',
        'configuracion'=>'Configuración de red','ia'=>'IA MLARI',
    );
    echo '<nav class="mlari-nav2 mlari-nav-previous" aria-label="Secciones anteriores del panel"><span class="mlari-nav-label">Panel anterior</span>';
    foreach ($panel as $vista => $nombre) {
        echo '<a href="index.php#' . html_escape($vista) . '">' . html_escape($nombre) . '</a>';
    }
    echo '<a href="asistente.php">Chat Gemini</a></nav><main class="mlari-main">';
}

function mlari_pie(): void {
    global $config;
    $base = html_escape($config['url_path']) . 'plugins/mlari/';
    echo '<link rel="stylesheet" href="' . $base . 'assets/assistant.css?v=11">';
    echo '<div id="mlari-assistant" data-api="' . $base . 'assistant.php" data-csrf="' . html_escape(csrf_get_tokens()) . '"><button class="mlari-ai-toggle" type="button" aria-expanded="false" onclick="var p=this.nextElementSibling;p.hidden=!p.hidden;this.setAttribute(\'aria-expanded\',String(!p.hidden))"><span>Asistente MLARI</span><small>Ayuda experta</small></button><section class="mlari-ai-panel" hidden><header><div><strong>Asistente MLARI</strong><small>Diagnóstico, recomendaciones y guía de solución</small></div><button class="mlari-ai-close" type="button" aria-label="Cerrar" onclick="this.closest(\'.mlari-ai-panel\').hidden=true">×</button></header><div class="mlari-ai-history" role="log" aria-live="polite"><div class="mlari-ai-welcome"><b>¿En qué puedo ayudarte?</b><p>Consulta alertas y mediciones, pide orientación para resolver incidencias o encuentra la pantalla adecuada. Recibirás recomendaciones basadas en los datos disponibles.</p></div></div><div class="mlari-ai-form"><label for="mlari-ai-input">Escribe tu consulta</label><div><input id="mlari-ai-input" maxlength="1000" autocomplete="off" placeholder="Por ejemplo: ayúdame a revisar las alertas de red"><button type="button">Enviar</button></div><small>Puedo guiarte y enlazar a las funciones de MLARI. Los cambios de red requieren autorización.</small></div></section></div>';
    echo '<script defer src="' . $base . 'assets/assistant.js?v=11"></script>';
    echo '</main></div>';
    bottom_footer();
}

function mlari_csrf_field(): void {
    echo '<input type="hidden" name="__csrf_magic" value="' . html_escape(csrf_get_tokens()) . '">';
}

function mlari_origen_pill($fila): string {
    $origen = is_array($fila) ? ($fila['origen'] ?? null) : null;
    $etiquetas = array('REAL'=>'Real','LABORATORIO'=>'Laboratorio','SINTETICO'=>'Datos sintéticos');
    if (!$origen) return '';
    return '<span class="origen-pill origen-' . html_escape(strtolower($origen)) . '">' . html_escape($etiquetas[$origen] ?? $origen) . '</span>';
}

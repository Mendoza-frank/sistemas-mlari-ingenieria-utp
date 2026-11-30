<?php
include_once '../../include/auth.php';
require_once __DIR__ . '/lib/layout.php';
if (!api_plugin_user_realm_auth('panel_red.php')) { http_response_code(403); exit('Acceso denegado'); }

mlari_encabezado('Centro de red y Gemini', 'panel_red.php');
?>
<div id="mlari" class="mlari-panel-red">
  <div class="mlari-header">
    <div><span class="eyebrow">MLARI · CABLE MILENIO S.A.C.</span><h2>Panel de red</h2></div>
    <div class="header-status"><span id="refresh-status">Cargando datos…</span> <button id="refresh-button" type="button">Actualizar</button></div>
  </div>
  <nav class="mlari-nav" aria-label="Opciones del panel de red">
    <button type="button" data-view="resumen">Resumen</button>
    <button type="button" data-view="topologia">Topología</button>
    <button type="button" data-view="dispositivos">Dispositivos</button>
    <button type="button" data-view="interfaces">Interfaces</button>
    <button type="button" data-view="rendimiento">Rendimiento</button>
    <button type="button" data-view="alertas">Incidencias</button>
    <button type="button" data-view="diagnostico">Diagnóstico</button>
    <button type="button" data-view="reportes">Reportes</button>
    <button type="button" data-view="configuracion">Configuración</button>
    <button type="button" data-view="ia">IA MLARI</button>
    <button type="button" onclick="document.querySelector('.mlari-ai-toggle')?.click()">Abrir chat Gemini</button>
  </nav>
  <div id="mlari-error" class="error" hidden></div>
  <div id="mlari-content"></div>
  <aside id="mlari-drawer" class="drawer" hidden><button id="drawer-close" type="button" aria-label="Cerrar detalle">×</button><div id="drawer-content"></div></aside>
</div>
<script defer src="assets/mlari.js?v=5"></script>
<?php mlari_pie(); ?>

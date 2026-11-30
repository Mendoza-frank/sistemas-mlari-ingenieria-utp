<?php
include_once '../../include/auth.php';
require_once __DIR__ . '/lib/layout.php';
if (!api_plugin_user_realm_auth('exportacion.php')) { http_response_code(403); exit('Acceso denegado'); }

mlari_encabezado('Exportación (CU-18)', 'exportacion.php');
?>
<div class="panel">
  <h2>Exportar</h2>
  <form method="get" action="<?php echo html_escape(mlari_api_base()); ?>/exportar" target="_blank">
    <p>Nota: la descarga llama directamente a MLARI Core; esta pantalla no envía el token (solo lo usa el navegador del servidor al listar).</p>
  </form>
  <form method="post" onsubmit="return false;">
    <label>Tipo
      <select id="exp-tipo"><option value="mediciones">Mediciones</option><option value="predicciones">Predicciones</option><option value="alertas">Alertas</option><option value="episodios">Episodios</option><option value="incidentes">Incidentes</option><option value="intervenciones">Intervenciones</option></select>
    </label>
    <label>Formato <select id="exp-formato"><option value="csv">CSV</option><option value="xlsx">Excel</option></select></label>
    <label>Desde <input type="date" id="exp-desde"></label>
    <label>Hasta <input type="date" id="exp-hasta"></label>
    <button type="button" onclick="mlariExportar()">Descargar</button>
  </form>
</div>
<script>
function mlariExportar(){
  var tipo=document.getElementById('exp-tipo').value, formato=document.getElementById('exp-formato').value;
  var desde=document.getElementById('exp-desde').value, hasta=document.getElementById('exp-hasta').value;
  var api='api.php?action=exportar_proxy&tipo='+encodeURIComponent(tipo)+'&formato='+encodeURIComponent(formato)+'&desde='+encodeURIComponent(desde)+'&hasta='+encodeURIComponent(hasta);
  window.location = api;
}
</script>
<?php mlari_pie(); ?>

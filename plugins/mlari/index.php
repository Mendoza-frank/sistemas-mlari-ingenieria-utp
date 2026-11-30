<?php
include_once '../../include/auth.php';
require_once __DIR__ . '/lib/layout.php';
require_once __DIR__ . '/lib/panel_red.php';
if (!api_plugin_user_realm_auth('index.php')) { http_response_code(403); exit('Acceso denegado'); }

mlari_encabezado('Resumen', 'index.php');

$elementos = mlari_api_get('/elementos');
$episodios = mlari_api_get('/episodios');
$alertas = mlari_api_get('/alertas');
$modelo = mlari_api_get('/modelo/activo/metricas');

$lista_elementos = $elementos['ok'] ? $elementos['datos'] : [];
$lista_episodios = $episodios['ok'] ? $episodios['datos'] : [];
$lista_alertas = $alertas['ok'] ? $alertas['datos'] : [];

$arriba = count(array_filter($lista_elementos, fn($e) => $e['activo']));
$abiertos = count(array_filter($lista_episodios, fn($e) => !in_array($e['estado'], ['cerrado'])));
?>
<?php mlari_panel_red(); ?>
<h2>Resumen predictivo</h2>
<div class="cards">
  <div class="card"><small>Elementos activos</small><strong><?php echo count($lista_elementos); ?></strong></div>
  <div class="card"><small>Episodios abiertos</small><strong><?php echo $abiertos; ?></strong></div>
  <div class="card"><small>Alertas registradas</small><strong><?php echo count($lista_alertas); ?></strong></div>
  <div class="card"><small>Modelo activo</small><strong><?php echo html_escape($modelo['ok'] && $modelo['datos'] ? $modelo['datos']['version'] : 'Sin entrenar'); ?></strong></div>
</div>
<div class="panel">
  <h2>Salud del colector y de la API</h2>
  <?php $salud = mlari_api_get('/health'); ?>
  <p>MLARI Core (FastAPI): <strong><?php echo $salud['ok'] ? 'operativo' : 'sin respuesta'; ?></strong></p>
</div>
<div class="panel">
  <h2>Episodios por estado</h2>
  <table><thead><tr><th>Estado</th><th>Cantidad</th></tr></thead><tbody>
  <?php
  $conteo = [];
  foreach ($lista_episodios as $ep) { $conteo[$ep['estado']] = ($conteo[$ep['estado']] ?? 0) + 1; }
  foreach ($conteo as $estado => $n) {
      echo '<tr><td>' . html_escape($estado) . '</td><td>' . (int)$n . '</td></tr>';
  }
  if (!$conteo) echo '<tr><td colspan="2">Sin episodios registrados.</td></tr>';
  ?>
  </tbody></table>
</div>
<?php mlari_pie(); ?>

<?php
include_once '../../include/auth.php';
require_once __DIR__ . '/lib/layout.php';
if (!api_plugin_user_realm_auth('calidad.php')) { http_response_code(403); exit('Acceso denegado'); }

mlari_encabezado('Calidad de adquisición', 'calidad.php');
$fallos = mlari_api_get('/calidad/fallos');
$ventanas = mlari_api_get('/calidad/ventanas?solo_rechazadas=true');
?>
<div class="panel">
  <h2>Fallos de adquisición (24 h)</h2>
  <table><thead><tr><th>TS</th><th>Elemento</th><th>Fuente</th><th>Error</th></tr></thead><tbody>
  <?php foreach (($fallos['ok'] ? $fallos['datos'] : []) as $f): ?>
    <tr><td><?php echo html_escape($f['ts']); ?></td><td><?php echo (int)$f['elemento_id']; ?></td><td><?php echo html_escape($f['fuente']); ?></td><td><?php echo html_escape($f['error']); ?></td></tr>
  <?php endforeach; ?>
  <?php if (!($fallos['ok'] && $fallos['datos'])): ?><tr><td colspan="4">Sin fallos recientes.</td></tr><?php endif; ?>
  </tbody></table>
</div>
<div class="panel">
  <h2>Ventanas rechazadas</h2>
  <table><thead><tr><th>Elemento</th><th>Inicio</th><th>Fin</th><th>Completitud %</th><th>Motivo</th></tr></thead><tbody>
  <?php foreach (($ventanas['ok'] ? $ventanas['datos'] : []) as $v): ?>
    <tr><td><?php echo (int)$v['elemento_id']; ?></td><td><?php echo html_escape($v['inicio']); ?></td><td><?php echo html_escape($v['fin']); ?></td><td><?php echo html_escape($v['completitud_pct']); ?></td><td><?php echo html_escape($v['motivo_rechazo']); ?></td></tr>
  <?php endforeach; ?>
  <?php if (!($ventanas['ok'] && $ventanas['datos'])): ?><tr><td colspan="5">Sin ventanas rechazadas.</td></tr><?php endif; ?>
  </tbody></table>
</div>
<?php mlari_pie(); ?>

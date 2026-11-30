<?php
include_once '../../include/auth.php';
require_once __DIR__ . '/lib/layout.php';
if (!api_plugin_user_realm_auth('monitoreo.php')) { http_response_code(403); exit('Acceso denegado'); }

mlari_encabezado('Monitoreo en vivo', 'monitoreo.php');
$elementos = mlari_api_get('/elementos');
$id = (int)($_GET['elemento_id'] ?? ($elementos['ok'] && $elementos['datos'] ? $elementos['datos'][0]['id'] : 0));
$mediciones = $id ? mlari_api_get('/mediciones?elemento_id=' . $id . '&limite=60') : array('ok'=>false);
?>
<div class="panel">
  <h2>Selecciona un elemento</h2>
  <div class="toolbar">
    <?php foreach (($elementos['ok'] ? $elementos['datos'] : []) as $e): ?>
      <a href="monitoreo.php?elemento_id=<?php echo (int)$e['id']; ?>"><button type="button" <?php echo $e['id']==$id?'class="activa"':''; ?>><?php echo html_escape($e['codigo']); ?></button></a>
    <?php endforeach; ?>
  </div>
</div>
<div class="panel">
  <h2>Últimas muestras (1 h recientes)</h2>
  <table>
    <thead><tr><th>TS</th><th>Latencia ms</th><th>Pérdida %</th><th>Jitter ms</th><th>CPU %</th><th>Disponibilidad %</th><th>Fuente</th><th>Origen</th></tr></thead>
    <tbody>
    <?php foreach (($mediciones['ok'] ? $mediciones['datos'] : []) as $m): ?>
      <tr>
        <td><?php echo html_escape($m['ts']); ?></td>
        <td><?php echo html_escape($m['latencia_ms'] ?? '—'); ?></td>
        <td><?php echo html_escape($m['perdida_pct'] ?? '—'); ?></td>
        <td><?php echo html_escape($m['jitter_ms'] ?? '—'); ?></td>
        <td><?php echo html_escape($m['cpu_pct'] ?? '—'); ?></td>
        <td><?php echo html_escape($m['disponibilidad'] ?? '—'); ?></td>
        <td><?php echo html_escape($m['fuente']); ?></td>
        <td><?php echo mlari_origen_pill($m); ?></td>
      </tr>
    <?php endforeach; ?>
    <?php if (!($mediciones['ok'] && $mediciones['datos'])): ?><tr><td colspan="8">Sin mediciones recientes.</td></tr><?php endif; ?>
    </tbody>
  </table>
</div>
<?php mlari_pie(); ?>

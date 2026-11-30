<?php
include_once '../../include/auth.php';
require_once __DIR__ . '/lib/layout.php';
if (!api_plugin_user_realm_auth('incidentes.php')) { http_response_code(403); exit('Acceso denegado'); }

mlari_encabezado('Incidentes', 'incidentes.php');
$incidentes = mlari_api_get('/incidentes');
?>
<div class="panel">
  <h2>Incidentes (con y sin alerta previa)</h2>
  <table><thead><tr><th>ID</th><th>Elemento</th><th>Inicio</th><th>Fin</th><th>Tipo</th><th>Con alerta</th><th>Fuente</th></tr></thead><tbody>
  <?php foreach (($incidentes['ok'] ? $incidentes['datos'] : []) as $i): ?>
    <tr><td><?php echo (int)$i['id']; ?></td><td><?php echo (int)$i['elemento_id']; ?></td><td><?php echo html_escape($i['inicio']); ?></td><td><?php echo html_escape($i['fin'] ?? '—'); ?></td><td><?php echo html_escape($i['tipo']); ?></td><td><?php echo $i['con_alerta'] ? 'Sí' : 'No'; ?></td><td><?php echo html_escape($i['fuente']); ?></td></tr>
  <?php endforeach; ?>
  <?php if (!($incidentes['ok'] && $incidentes['datos'])): ?><tr><td colspan="7">Sin incidentes registrados.</td></tr><?php endif; ?>
  </tbody></table>
</div>
<?php mlari_pie(); ?>

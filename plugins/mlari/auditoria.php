<?php
include_once '../../include/auth.php';
require_once __DIR__ . '/lib/layout.php';
if (!api_plugin_user_realm_auth('auditoria.php')) { http_response_code(403); exit('Acceso denegado'); }

mlari_encabezado('Auditoría', 'auditoria.php');
$auditoria = mlari_api_get('/auditoria');
?>
<div class="panel">
  <h2>Registro filtrable</h2>
  <table><thead><tr><th>TS</th><th>Usuario</th><th>Rol</th><th>Acción</th><th>Entidad</th><th>ID</th><th>Detalle</th></tr></thead><tbody>
  <?php foreach (($auditoria['ok'] ? $auditoria['datos'] : []) as $a): ?>
    <tr><td><?php echo html_escape($a['ts']); ?></td><td><?php echo html_escape($a['usuario']); ?></td><td><?php echo html_escape($a['rol']); ?></td><td><?php echo html_escape($a['accion']); ?></td><td><?php echo html_escape($a['entidad']); ?></td><td><?php echo html_escape($a['entidad_id'] ?? '—'); ?></td><td><?php echo html_escape(json_encode($a['detalle'] ?? [], JSON_UNESCAPED_UNICODE)); ?></td></tr>
  <?php endforeach; ?>
  <?php if (!($auditoria['ok'] && $auditoria['datos'])): ?><tr><td colspan="7">Sin registros de auditoría.</td></tr><?php endif; ?>
  </tbody></table>
</div>
<?php mlari_pie(); ?>

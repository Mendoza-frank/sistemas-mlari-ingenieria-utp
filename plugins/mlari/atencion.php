<?php
include_once '../../include/auth.php';
require_once __DIR__ . '/lib/layout.php';
if (!api_plugin_user_realm_auth('atencion.php')) { http_response_code(403); exit('Acceso denegado'); }
mlari_requiere_rol('Tecnico');

mlari_encabezado('Bandeja del técnico', 'atencion.php');
$escalados = mlari_api_get('/episodios?estado=escalado');
$en_atencion = mlari_api_get('/episodios?estado=en_atencion');
?>
<div class="panel">
  <h2>Episodios escalados</h2>
  <table><thead><tr><th>ID</th><th>Elemento</th><th>Severidad</th><th>Resumen</th><th></th></tr></thead><tbody>
  <?php foreach (($escalados['ok'] ? $escalados['datos'] : []) as $e): ?>
    <tr><td><?php echo (int)$e['id']; ?></td><td><?php echo (int)$e['elemento_id']; ?></td><td><?php echo html_escape($e['severidad']); ?></td><td><?php echo html_escape($e['resumen'] ?? ''); ?></td><td><a href="episodio.php?id=<?php echo (int)$e['id']; ?>">Atender</a></td></tr>
  <?php endforeach; ?>
  <?php if (!($escalados['ok'] && $escalados['datos'])): ?><tr><td colspan="5">Sin episodios escalados.</td></tr><?php endif; ?>
  </tbody></table>
</div>
<div class="panel">
  <h2>En atención</h2>
  <table><thead><tr><th>ID</th><th>Elemento</th><th>Resumen</th><th></th></tr></thead><tbody>
  <?php foreach (($en_atencion['ok'] ? $en_atencion['datos'] : []) as $e): ?>
    <tr><td><?php echo (int)$e['id']; ?></td><td><?php echo (int)$e['elemento_id']; ?></td><td><?php echo html_escape($e['resumen'] ?? ''); ?></td><td><a href="episodio.php?id=<?php echo (int)$e['id']; ?>">Cerrar</a></td></tr>
  <?php endforeach; ?>
  <?php if (!($en_atencion['ok'] && $en_atencion['datos'])): ?><tr><td colspan="4">Sin episodios en atención.</td></tr><?php endif; ?>
  </tbody></table>
</div>
<?php mlari_pie(); ?>

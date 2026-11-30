<?php
include_once '../../include/auth.php';
require_once __DIR__ . '/lib/layout.php';
if (!api_plugin_user_realm_auth('acciones.php')) { http_response_code(403); exit('Acceso denegado'); }

if ($_SERVER['REQUEST_METHOD'] === 'POST' && csrf_check_tokens($_POST['__csrf_magic'] ?? '')) {
    mlari_requiere_rol('Administrador');
    $id = (int) get_filter_request_var('accion_id');
    mlari_api_put('/acciones/' . $id, array('autorizada' => (bool)($_POST['autorizada'] ?? false)));
}

mlari_encabezado('Catálogo de acciones', 'acciones.php');
$acciones = mlari_api_get('/acciones');
$rol = mlari_rol_actual();
?>
<div class="panel">
  <h2>Catálogo</h2>
  <table><thead><tr><th>Código</th><th>Nombre</th><th>Tipo equipo</th><th>Riesgo</th><th>Autorizada</th><th>Máx. reintentos</th><?php if ($rol==='Administrador') echo '<th></th>'; ?></tr></thead><tbody>
  <?php foreach (($acciones['ok'] ? $acciones['datos'] : []) as $a): ?>
    <tr>
      <td><?php echo html_escape($a['codigo']); ?></td>
      <td><?php echo html_escape($a['nombre']); ?></td>
      <td><?php echo html_escape($a['tipo_equipo']); ?></td>
      <td><?php echo html_escape($a['riesgo']); ?></td>
      <td><?php echo $a['autorizada'] ? 'Sí' : 'No (bloqueada)'; ?></td>
      <td><?php echo (int)$a['max_reintentos']; ?></td>
      <?php if ($rol==='Administrador'): ?>
      <td><form method="post"><?php print_csrf('form_acc'); ?><input type="hidden" name="accion_id" value="<?php echo (int)$a['id']; ?>"><input type="hidden" name="autorizada" value="<?php echo $a['autorizada']?0:1; ?>"><button type="submit"><?php echo $a['autorizada']?'Revocar':'Autorizar'; ?></button></form></td>
      <?php endif; ?>
    </tr>
  <?php endforeach; ?>
  </tbody></table>
</div>
<?php mlari_pie(); ?>

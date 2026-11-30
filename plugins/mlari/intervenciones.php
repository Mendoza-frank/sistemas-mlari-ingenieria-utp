<?php
include_once '../../include/auth.php';
require_once __DIR__ . '/lib/layout.php';
if (!api_plugin_user_realm_auth('intervenciones.php')) { http_response_code(403); exit('Acceso denegado'); }
mlari_requiere_rol('Tecnico');

if ($_SERVER['REQUEST_METHOD'] === 'POST' && csrf_check_tokens($_POST['__csrf_magic'] ?? '')) {
    mlari_api_post('/intervenciones/' . (int)get_filter_request_var('intervencion_id') . '/revertir');
}

mlari_encabezado('Intervenciones', 'intervenciones.php');
$intervenciones = mlari_api_get('/intervenciones');
?>
<div class="panel">
  <table><thead><tr><th>ID</th><th>Episodio</th><th>Acción</th><th>Estado</th><th>Intento</th><th>Inicio</th><th>Fin</th><th></th></tr></thead><tbody>
  <?php foreach (($intervenciones['ok'] ? $intervenciones['datos'] : []) as $i): ?>
    <tr>
      <td><?php echo (int)$i['id']; ?></td>
      <td><a href="episodio.php?id=<?php echo (int)$i['episodio_id']; ?>"><?php echo (int)$i['episodio_id']; ?></a></td>
      <td><?php echo (int)$i['accion_id']; ?></td>
      <td><?php echo html_escape($i['estado']); ?></td>
      <td><?php echo (int)$i['intento']; ?></td>
      <td><?php echo html_escape($i['ts_inicio'] ?? '—'); ?></td>
      <td><?php echo html_escape($i['ts_fin'] ?? '—'); ?></td>
      <td><?php if (in_array($i['estado'], ['exitosa'])): ?><form method="post"><?php print_csrf('form_int'); ?><input type="hidden" name="intervencion_id" value="<?php echo (int)$i['id']; ?>"><button type="submit">Revertir</button></form><?php endif; ?></td>
    </tr>
  <?php endforeach; ?>
  <?php if (!($intervenciones['ok'] && $intervenciones['datos'])): ?><tr><td colspan="8">Sin intervenciones.</td></tr><?php endif; ?>
  </tbody></table>
</div>
<?php mlari_pie(); ?>

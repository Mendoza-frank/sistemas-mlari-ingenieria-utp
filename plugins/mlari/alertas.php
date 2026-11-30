<?php
include_once '../../include/auth.php';
require_once __DIR__ . '/lib/layout.php';
if (!api_plugin_user_realm_auth('alertas.php')) { http_response_code(403); exit('Acceso denegado'); }

if ($_SERVER['REQUEST_METHOD'] === 'POST' && csrf_check_tokens($_POST['__csrf_magic'] ?? '')) {
    $id = (int) get_filter_request_var('alerta_id');
    mlari_api_post('/alertas/' . $id . '/reconocer', array('usuario'=>mlari_usuario_actual()));
}

mlari_encabezado('Alertas', 'alertas.php');
$alertas = mlari_api_get('/alertas');
?>
<div class="panel">
  <h2>Alertas</h2>
  <table><thead><tr><th>Emisión</th><th>Episodio</th><th>Detector</th><th>Horizonte</th><th>Anticipación</th><th>Estado</th><th></th></tr></thead><tbody>
  <?php foreach (($alertas['ok'] ? $alertas['datos'] : []) as $a): ?>
    <tr>
      <td><?php echo html_escape($a['ts_emision']); ?></td>
      <td><a href="episodio.php?id=<?php echo (int)$a['episodio_id']; ?>"><?php echo (int)$a['episodio_id']; ?></a></td>
      <td><?php echo html_escape($a['detector']); ?></td>
      <td><?php echo html_escape($a['horizonte_min'] ?? '—'); ?></td>
      <td><?php echo html_escape($a['anticipacion_min'] ?? '—'); ?></td>
      <td><?php echo html_escape($a['estado']); ?></td>
      <td>
        <?php if ($a['estado'] !== 'reconocida'): ?>
        <form method="post" style="display:inline"><?php print_csrf('form_alerta'); ?><input type="hidden" name="alerta_id" value="<?php echo (int)$a['id']; ?>"><button type="submit">Reconocer</button></form>
        <?php endif; ?>
      </td>
    </tr>
  <?php endforeach; ?>
  <?php if (!($alertas['ok'] && $alertas['datos'])): ?><tr><td colspan="7">Sin alertas registradas.</td></tr><?php endif; ?>
  </tbody></table>
</div>
<?php mlari_pie(); ?>

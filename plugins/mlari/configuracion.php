<?php
include_once '../../include/auth.php';
require_once __DIR__ . '/lib/layout.php';
if (!api_plugin_user_realm_auth('configuracion.php')) { http_response_code(403); exit('Acceso denegado'); }

if ($_SERVER['REQUEST_METHOD'] === 'POST' && csrf_check_tokens($_POST['__csrf_magic'] ?? '')) {
    mlari_requiere_rol('Administrador');
    mlari_api_put('/configuracion', array('clave'=>get_nfilter_request_var('clave'), 'valor'=>get_nfilter_request_var('valor')));
}

mlari_encabezado('Configuración', 'configuracion.php');
$config_items = mlari_api_get('/configuracion');
$rol = mlari_rol_actual();
?>
<div class="panel">
  <h2>Parámetros efectivos</h2>
  <table><thead><tr><th>Clave</th><th>Valor</th><?php if ($rol==='Administrador') echo '<th></th>'; ?></tr></thead><tbody>
  <?php foreach (($config_items['ok'] ? $config_items['datos'] : []) as $c): ?>
    <tr>
      <td><?php echo html_escape($c['clave']); ?></td>
      <td><?php echo html_escape($c['valor']); ?></td>
      <?php if ($rol==='Administrador'): ?>
      <td><form method="post"><?php print_csrf('form_cfg'); ?><input type="hidden" name="clave" value="<?php echo html_escape($c['clave']); ?>"><input name="valor" value="<?php echo html_escape($c['valor']); ?>"><button type="submit">Guardar</button></form></td>
      <?php endif; ?>
    </tr>
  <?php endforeach; ?>
  </tbody></table>
  <p><em>El proveedor LLM (<?php echo html_escape($config_items['ok'] ? '' : ''); ?>) solo se lee de .env; no se cambia desde esta pantalla.</em></p>
</div>
<?php mlari_pie(); ?>

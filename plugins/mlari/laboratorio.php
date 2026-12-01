<?php
include_once '../../include/auth.php';
require_once __DIR__ . '/lib/layout.php';
require_once __DIR__ . '/lib/auth.php';
if (!api_plugin_user_realm_auth('laboratorio.php')) { http_response_code(403); exit('Acceso denegado'); }
mlari_requiere_rol('Administrador');
set_time_limit(80);

if ($_SERVER['REQUEST_METHOD'] === 'POST' && csrf_check_tokens($_POST['__csrf_magic'] ?? '')) {
    $codigo = get_nfilter_request_var('codigo');
    if (($_POST['accion'] ?? '') === 'inyectar') {
        mlari_api_post('/lab/inyectar?codigo=' . rawurlencode($codigo) . '&duracion_min=10&degradacion_min=3');
    } elseif (($_POST['accion'] ?? '') === 'restaurar') {
        mlari_api_post('/lab/restaurar?codigo=' . rawurlencode($codigo));
    }
}

mlari_encabezado('Laboratorio', 'laboratorio.php');
$lab = mlari_api_get('/lab/verificar');
$estado = [];
if ($lab['ok'] && isset($lab['datos']['salida_cruda'])) {
    $d = json_decode($lab['datos']['salida_cruda'], true);
    if (is_array($d)) $estado = $d;
}
?>
<div class="panel">
  <h2>Estado ICMP / SNMP / SSH de los 10 elementos</h2>
  <table><thead><tr><th>Código</th><th>Nombre</th><th>ICMP</th><th>SNMP</th><th>SSH</th><th>Modo efectivo</th><th>Acciones</th></tr></thead><tbody>
  <?php foreach ($estado as $f): ?>
    <tr>
      <td><?php echo html_escape($f['codigo']); ?></td>
      <td><?php echo html_escape($f['nombre']); ?></td>
      <td><?php echo html_escape($f['icmp']); ?></td>
      <td><?php echo html_escape($f['snmp']); ?></td>
      <td><?php echo html_escape($f['ssh']); ?></td>
      <td><?php echo html_escape($f['modo_efectivo']); ?></td>
      <td>
        <form method="post" style="display:inline">
          <?php mlari_csrf_field(); ?>
          <input type="hidden" name="codigo" value="<?php echo html_escape($f['codigo']); ?>">
          <input type="hidden" name="accion" value="inyectar">
          <button type="submit">Inyectar falla</button>
        </form>
        <form method="post" style="display:inline">
          <?php mlari_csrf_field(); ?>
          <input type="hidden" name="codigo" value="<?php echo html_escape($f['codigo']); ?>">
          <input type="hidden" name="accion" value="restaurar">
          <button type="submit">Restaurar</button>
        </form>
      </td>
    </tr>
  <?php endforeach; ?>
  <?php if (!$estado): ?><tr><td colspan="7">No se pudo verificar el laboratorio (¿está lab/verificar.py accesible?).</td></tr><?php endif; ?>
  </tbody></table>
</div>
<?php mlari_pie(); ?>

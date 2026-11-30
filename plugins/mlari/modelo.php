<?php
include_once '../../include/auth.php';
require_once __DIR__ . '/lib/layout.php';
if (!api_plugin_user_realm_auth('modelo.php')) { http_response_code(403); exit('Acceso denegado'); }

if ($_SERVER['REQUEST_METHOD'] === 'POST' && csrf_check_tokens($_POST['__csrf_magic'] ?? '')) {
    mlari_requiere_rol('Administrador');
    mlari_api_post('/modelo/entrenar', array('datos_origen'=>get_nfilter_request_var('datos_origen') ?: 'SINTETICO'));
}

mlari_encabezado('Modelo ML', 'modelo.php');
$versiones = mlari_api_get('/modelo/versiones');
$activo = mlari_api_get('/modelo/activo/metricas');
?>
<div class="panel">
  <h2>Entrenar</h2>
  <form method="post">
    <?php print_csrf('form_modelo'); ?>
    <select name="datos_origen"><option value="SINTETICO">Sintético</option><option value="REAL">Real</option><option value="LABORATORIO">Laboratorio</option></select>
    <button type="submit">Entrenar modelo</button>
  </form>
</div>
<div class="panel">
  <h2>Modelo activo</h2>
  <?php if ($activo['ok'] && $activo['datos']): $m = $activo['datos']; ?>
    <table><tbody>
      <tr><th>Versión</th><td><?php echo html_escape($m['version']); ?></td></tr>
      <tr><th>Horizonte</th><td><?php echo (int)$m['horizonte_min']; ?> min</td></tr>
      <tr><th>Umbral</th><td><?php echo html_escape($m['umbral']); ?></td></tr>
      <tr><th>Variables</th><td><?php echo html_escape(implode(', ', $m['variables'])); ?></td></tr>
      <tr><th>Métricas validación</th><td><?php echo html_escape(json_encode($m['metricas_validacion'])); ?></td></tr>
      <tr><th>Métricas reservado</th><td><?php echo html_escape(json_encode($m['metricas_reservado'])); ?></td></tr>
      <tr><th>Origen de datos</th><td><?php echo mlari_origen_pill(array('origen'=>$m['datos_origen'])); ?></td></tr>
    </tbody></table>
  <?php else: ?><p>No hay modelo entrenado todavía.</p><?php endif; ?>
</div>
<div class="panel">
  <h2>Versiones</h2>
  <table><thead><tr><th>Versión</th><th>Entrenado</th><th>Activo</th></tr></thead><tbody>
  <?php foreach (($versiones['ok'] ? $versiones['datos'] : []) as $v): ?>
    <tr><td><?php echo html_escape($v['version']); ?></td><td><?php echo html_escape($v['fecha_entrenamiento']); ?></td><td><?php echo $v['activo'] ? 'Sí' : 'No'; ?></td></tr>
  <?php endforeach; ?>
  </tbody></table>
</div>
<?php mlari_pie(); ?>

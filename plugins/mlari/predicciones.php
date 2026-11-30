<?php
include_once '../../include/auth.php';
require_once __DIR__ . '/lib/layout.php';
if (!api_plugin_user_realm_auth('predicciones.php')) { http_response_code(403); exit('Acceso denegado'); }

mlari_encabezado('Predicciones y detector por umbrales', 'predicciones.php');
$predicciones = mlari_api_get('/predicciones');
$umbral = mlari_api_get('/umbral/resultados');
?>
<div class="panel">
  <h2>Predicciones del modelo ML</h2>
  <table><thead><tr><th>TS</th><th>Elemento</th><th>Probabilidad</th><th>Umbral</th><th>Positiva</th><th>Válida</th></tr></thead><tbody>
  <?php foreach (($predicciones['ok'] ? $predicciones['datos'] : []) as $p): ?>
    <tr><td><?php echo html_escape($p['ts']); ?></td><td><?php echo (int)$p['elemento_id']; ?></td><td><?php echo html_escape($p['probabilidad'] ?? '—'); ?></td><td><?php echo html_escape($p['umbral']); ?></td><td><?php echo $p['positiva'] ? 'Sí' : 'No'; ?></td><td><?php echo $p['valida'] ? 'Sí' : 'Abstención'; ?></td></tr>
  <?php endforeach; ?>
  <?php if (!($predicciones['ok'] && $predicciones['datos'])): ?><tr><td colspan="6">Sin predicciones aún (requiere modelo entrenado y datos recientes).</td></tr><?php endif; ?>
  </tbody></table>
</div>
<div class="panel">
  <h2>Detector por umbrales (columna separada del ML)</h2>
  <table><thead><tr><th>TS</th><th>Elemento</th><th>Regla</th><th>Valor</th><th>Positiva</th></tr></thead><tbody>
  <?php foreach (($umbral['ok'] ? $umbral['datos'] : []) as $u): ?>
    <tr><td><?php echo html_escape($u['ts']); ?></td><td><?php echo (int)$u['elemento_id']; ?></td><td><?php echo html_escape($u['regla']); ?></td><td><?php echo html_escape($u['valor'] ?? '—'); ?></td><td><?php echo $u['positiva'] ? 'Sí' : 'No'; ?></td></tr>
  <?php endforeach; ?>
  <?php if (!($umbral['ok'] && $umbral['datos'])): ?><tr><td colspan="5">Sin resultados del detector por umbrales.</td></tr><?php endif; ?>
  </tbody></table>
</div>
<?php mlari_pie(); ?>

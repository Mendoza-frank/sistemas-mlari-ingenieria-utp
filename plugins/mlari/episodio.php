<?php
include_once '../../include/auth.php';
require_once __DIR__ . '/lib/layout.php';
if (!api_plugin_user_realm_auth('episodio.php')) { http_response_code(403); exit('Acceso denegado'); }

$id = (int) get_filter_request_var('id');

if ($_SERVER['REQUEST_METHOD'] === 'POST' && csrf_check_tokens($_POST['__csrf_magic'] ?? '')) {
    $accion = $_POST['accion'] ?? '';
    if ($accion === 'diagnosticar') { mlari_requiere_rol('Operador'); mlari_api_post("/episodios/$id/diagnosticar"); }
    elseif ($accion === 'decidir') { mlari_requiere_rol('Tecnico'); mlari_api_post("/episodios/$id/decidir", array('interfaz'=>get_nfilter_request_var('interfaz') ?: null)); }
    elseif ($accion === 'escalar') { mlari_requiere_rol('Operador'); mlari_api_post("/episodios/$id/escalar", array('motivo'=>get_nfilter_request_var('motivo'), 'usuario'=>mlari_usuario_actual())); }
    elseif ($accion === 'atencion') { mlari_requiere_rol('Tecnico'); mlari_api_post("/episodios/$id/atencion", array('tecnico'=>mlari_usuario_actual(), 'nota'=>get_nfilter_request_var('nota'), 'acciones_manuales'=>get_nfilter_request_var('acciones_manuales') ?: null)); }
    elseif ($accion === 'cerrar') { mlari_requiere_rol('Tecnico'); mlari_api_post("/episodios/$id/cerrar", array('usuario'=>mlari_usuario_actual(), 'causa'=>get_nfilter_request_var('causa'), 'resolucion'=>get_nfilter_request_var('resolucion'), 'evidencias'=>array_filter(array_map('trim', explode("\n", get_nfilter_request_var('evidencias') ?: ''))))); }
}

mlari_encabezado('Episodio #' . $id, 'episodios.php');
$detalle = mlari_api_get("/episodios/$id");
$rol = mlari_rol_actual();
?>
<?php if ($detalle['ok']): $e = $detalle['datos']; ?>
<div class="panel">
  <h2>Resumen</h2>
  <p>Elemento <?php echo (int)$e['elemento_id']; ?> · Estado <strong><?php echo html_escape($e['estado']); ?></strong> · Severidad <?php echo html_escape($e['severidad']); ?></p>
  <p><?php echo html_escape($e['resumen'] ?? ''); ?></p>
</div>
<div class="panel">
  <h2>Línea de tiempo</h2>
  <table><thead><tr><th>TS</th><th>Tipo</th><th>Detalle</th></tr></thead><tbody>
  <?php foreach ($e['linea_tiempo'] as $item): ?>
    <tr><td><?php echo html_escape($item['ts']); ?></td><td><?php echo html_escape($item['tipo']); ?></td><td><?php echo html_escape(json_encode($item['detalle'], JSON_UNESCAPED_UNICODE)); ?></td></tr>
  <?php endforeach; ?>
  </tbody></table>
</div>
<div class="panel">
  <h2>Acciones (según tu rol: <?php echo html_escape($rol); ?>)</h2>
  <form method="post"><?php print_csrf('form_ep'); ?><button type="submit" name="accion" value="diagnosticar">Diagnóstico asistido (LLM)</button></form>
  <?php if (in_array($rol, ['Tecnico','Administrador'])): ?>
  <form method="post"><?php print_csrf('form_ep'); ?>Interfaz: <input name="interfaz" placeholder="GigabitEthernet0/1"><button type="submit" name="accion" value="decidir">Ejecutar decisión (SSH + verificación)</button></form>
  <?php endif; ?>
  <form method="post"><?php print_csrf('form_ep'); ?>Motivo: <input name="motivo" required><button type="submit" name="accion" value="escalar">Escalar</button></form>
  <?php if (in_array($rol, ['Tecnico','Administrador'])): ?>
  <form method="post"><?php print_csrf('form_ep'); ?>Nota: <input name="nota" required> Acciones manuales: <input name="acciones_manuales"><button type="submit" name="accion" value="atencion">Registrar atención</button></form>
  <form method="post"><?php print_csrf('form_ep'); ?>Causa: <input name="causa" required> Resolución: <input name="resolucion" required><br>Evidencias (una por línea): <textarea name="evidencias" required></textarea><button type="submit" name="accion" value="cerrar">Cerrar episodio</button></form>
  <?php endif; ?>
</div>
<?php else: ?><p>Episodio no encontrado.</p><?php endif; ?>
<?php mlari_pie(); ?>

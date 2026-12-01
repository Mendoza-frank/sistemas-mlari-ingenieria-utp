<?php
include_once '../../include/auth.php';
require_once __DIR__ . '/lib/layout.php';
if (!api_plugin_user_realm_auth('episodio.php')) { http_response_code(403); exit('Acceso denegado'); }

$id = (int) get_filter_request_var('id');
$mensaje = null;

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    if (!csrf_check_tokens($_POST['__csrf_magic'] ?? '')) {
        $mensaje = 'Tu sesión expiró o la página estaba abierta hace mucho tiempo (token de seguridad inválido). Recarga la página e inténtalo de nuevo.';
    } else {
        try {
            $accion = $_POST['accion'] ?? '';
            if ($accion === 'diagnosticar') { mlari_requiere_rol('Operador'); $r = mlari_api_post("/episodios/$id/diagnosticar"); if (!$r['ok']) $mensaje = (is_array($r['datos']) ? ($r['datos']['detail'] ?? json_encode($r['datos'])) : null) ?: 'No se pudo diagnosticar.'; }
            elseif ($accion === 'decidir') { mlari_requiere_rol('Tecnico'); $r = mlari_api_post("/episodios/$id/decidir", array('interfaz'=>get_nfilter_request_var('interfaz') ?: null)); $mensaje = $r['ok'] ? ($r['datos']['motivo'] ?? 'Decisión ejecutada.') : 'No se pudo ejecutar la decisión.'; }
            elseif ($accion === 'escalar') { mlari_requiere_rol('Operador'); mlari_api_post("/episodios/$id/escalar", array('motivo'=>get_nfilter_request_var('motivo'), 'usuario'=>mlari_usuario_actual())); }
            elseif ($accion === 'atencion') { mlari_requiere_rol('Tecnico'); mlari_api_post("/episodios/$id/atencion", array('tecnico'=>mlari_usuario_actual(), 'nota'=>get_nfilter_request_var('nota'), 'acciones_manuales'=>get_nfilter_request_var('acciones_manuales') ?: null)); }
            elseif ($accion === 'cerrar') { mlari_requiere_rol('Tecnico'); mlari_api_post("/episodios/$id/cerrar", array('usuario'=>mlari_usuario_actual(), 'causa'=>get_nfilter_request_var('causa'), 'resolucion'=>get_nfilter_request_var('resolucion'), 'evidencias'=>array_filter(array_map('trim', explode("\n", get_nfilter_request_var('evidencias') ?: ''))))); }
        } catch (Throwable $e) {
            $mensaje = 'Error al procesar la acción: ' . $e->getMessage();
        }
    }
}

mlari_encabezado('Episodio #' . $id, 'episodios.php');
$detalle = mlari_api_get("/episodios/$id");
$diagnosticos = mlari_api_get("/episodios/$id/diagnosticos");
$rol = mlari_rol_actual();

$iconos = ['prediccion'=>'▲','alerta'=>'◆','diagnostico'=>'✚','intervencion'=>'⚙','atencion'=>'●','cierre'=>'✓'];

function mlari_confianza_clase(float $c): string {
    if ($c >= 0.75) return 'alta';
    if ($c >= 0.4) return 'media';
    return 'baja';
}
?>
<?php if ($mensaje): ?><div class="panel" style="border-color:#e5b573"><strong>Resultado:</strong> <?php echo html_escape($mensaje); ?></div><?php endif; ?>
<?php if ($detalle['ok']): $e = $detalle['datos']; ?>
<div class="panel">
  <h2>Resumen</h2>
  <p>Elemento <strong><?php echo (int)$e['elemento_id']; ?></strong> ·
     <span class="estado-pill estado-<?php echo html_escape($e['estado']); ?>"><?php echo html_escape(str_replace('_',' ',$e['estado'])); ?></span>
     <span class="severidad-pill severidad-<?php echo html_escape($e['severidad']); ?>"><?php echo html_escape($e['severidad']); ?></span></p>
  <p><?php echo html_escape($e['resumen'] ?? ''); ?></p>
</div>

<?php if ($diagnosticos['ok'] && $diagnosticos['datos']): foreach ($diagnosticos['datos'] as $d): ?>
<div class="panel diag-card">
  <h2>Diagnóstico asistido (<?php echo html_escape($d['proveedor']); ?> · <?php echo html_escape($d['modelo_llm']); ?>)</h2>
  <p class="muted" style="font-size:12px"><?php echo html_escape($d['ts']); ?> · confianza
    <span class="diag-conf diag-conf-<?php echo mlari_confianza_clase((float)$d['confianza']); ?>"><?php echo round($d['confianza']*100); ?>%</span>
  </p>
  <?php if (!empty($d['hechos'])): ?><h4>Hechos observados</h4><ul><?php foreach ($d['hechos'] as $h) echo '<li>' . html_escape($h) . '</li>'; ?></ul><?php endif; ?>
  <?php if (!empty($d['hipotesis'])): ?><h4>Hipótesis</h4><ul><?php foreach ($d['hipotesis'] as $h) echo '<li>' . html_escape($h) . '</li>'; ?></ul><?php endif; ?>
  <?php if (!empty($d['limitaciones'])): ?><h4>Limitaciones</h4><ul><?php foreach ($d['limitaciones'] as $h) echo '<li>' . html_escape($h) . '</li>'; ?></ul><?php endif; ?>
  <p><strong>Acción recomendada:</strong> <?php echo $d['accion_recomendada_id'] ? ('ver <a href="acciones.php">catálogo</a> (ID ' . (int)$d['accion_recomendada_id'] . ')') : 'escalar a un técnico'; ?></p>
</div>
<?php endforeach; endif; ?>

<div class="panel">
  <h2>Línea de tiempo</h2>
  <ul class="mlari-timeline">
  <?php foreach ($e['linea_tiempo'] as $item): ?>
    <li data-icon="<?php echo html_escape($iconos[$item['tipo']] ?? '•'); ?>">
      <span class="tl-ts"><?php echo html_escape($item['ts']); ?></span>
      <span class="tl-tipo"><?php echo html_escape($item['tipo']); ?></span>
      <div class="tl-detalle"><?php
        $partes = [];
        foreach ($item['detalle'] as $k => $v) { if ($v !== null && $v !== '') $partes[] = html_escape($k) . ': ' . html_escape(is_array($v) ? json_encode($v, JSON_UNESCAPED_UNICODE) : $v); }
        echo implode(' · ', $partes) ?: '—';
      ?></div>
    </li>
  <?php endforeach; ?>
  <?php if (!$e['linea_tiempo']): ?><li data-icon="•">Sin eventos todavía.</li><?php endif; ?>
  </ul>
</div>

<div class="panel">
  <h2>Acciones (tu rol: <strong><?php echo html_escape($rol); ?></strong>)</h2>
  <form method="post"><?php mlari_csrf_field(); ?><input type="hidden" name="accion" value="diagnosticar"><button type="submit">Pedir diagnóstico asistido (LLM)</button></form>
  <?php if (in_array($rol, ['Tecnico','Administrador'])): ?>
  <form method="post"><?php mlari_csrf_field(); ?><input type="hidden" name="accion" value="decidir">Interfaz: <input name="interfaz" placeholder="GigabitEthernet0/1"> <button type="submit">Ejecutar decisión (SSH + verificación)</button></form>
  <?php endif; ?>
  <form method="post"><?php mlari_csrf_field(); ?><input type="hidden" name="accion" value="escalar">Motivo: <input name="motivo" required> <button type="submit">Escalar</button></form>
  <?php if (in_array($rol, ['Tecnico','Administrador'])): ?>
  <form method="post"><?php mlari_csrf_field(); ?><input type="hidden" name="accion" value="atencion">Nota: <input name="nota" required> Acciones manuales: <input name="acciones_manuales"> <button type="submit">Registrar atención</button></form>
  <form method="post"><?php mlari_csrf_field(); ?><input type="hidden" name="accion" value="cerrar">Causa: <input name="causa" required> Resolución: <input name="resolucion" required><br>Evidencias (una por línea):<br><textarea name="evidencias" required></textarea><button type="submit">Cerrar episodio</button></form>
  <?php endif; ?>
</div>
<?php else: ?><div class="panel">Episodio no encontrado.</div><?php endif; ?>
<?php mlari_pie(); ?>

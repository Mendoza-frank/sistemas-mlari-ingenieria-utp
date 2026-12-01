<?php
include_once '../../include/auth.php';
require_once __DIR__ . '/lib/layout.php';
if (!api_plugin_user_realm_auth('monitoreo.php')) { http_response_code(403); exit('Acceso denegado'); }

mlari_encabezado('Monitoreo en vivo', 'monitoreo.php');
$elementos = mlari_api_get('/elementos');
$id = (int)($_GET['elemento_id'] ?? ($elementos['ok'] && $elementos['datos'] ? $elementos['datos'][0]['id'] : 0));
$mediciones = $id ? mlari_api_get('/mediciones?elemento_id=' . $id . '&limite=60') : array('ok'=>false);
?>
<script src="assets/charts.js" defer></script>
<div class="panel">
  <h2>Selecciona un elemento</h2>
  <div class="toolbar" id="mlari-mon-selector">
    <?php foreach (($elementos['ok'] ? $elementos['datos'] : []) as $e): ?>
      <button type="button" data-id="<?php echo (int)$e['id']; ?>" class="<?php echo $e['id']==$id?'activa':''; ?>"><?php echo html_escape($e['codigo']); ?></button>
    <?php endforeach; ?>
  </div>
</div>
<div class="panel">
  <h2>Latencia (ms) — últimas muestras <span id="mlari-mon-actualizado" class="muted" style="font-size:12px;font-weight:400"></span></h2>
  <svg id="mlari-mon-chart" style="width:100%;height:180px"></svg>
</div>
<div class="panel">
  <h2>Últimas muestras</h2>
  <table>
    <thead><tr><th>TS</th><th>Latencia ms</th><th>Pérdida %</th><th>Jitter ms</th><th>CPU %</th><th>Disponibilidad %</th><th>Fuente</th><th>Origen</th></tr></thead>
    <tbody id="mlari-mon-filas">
    <?php foreach (($mediciones['ok'] ? $mediciones['datos'] : []) as $m): ?>
      <tr>
        <td><?php echo html_escape($m['ts']); ?></td>
        <td><?php echo html_escape($m['latencia_ms'] ?? '—'); ?></td>
        <td><?php echo html_escape($m['perdida_pct'] ?? '—'); ?></td>
        <td><?php echo html_escape($m['jitter_ms'] ?? '—'); ?></td>
        <td><?php echo html_escape($m['cpu_pct'] ?? '—'); ?></td>
        <td><?php echo html_escape($m['disponibilidad'] ?? '—'); ?></td>
        <td><?php echo html_escape($m['fuente']); ?></td>
        <td><?php echo mlari_origen_pill($m); ?></td>
      </tr>
    <?php endforeach; ?>
    <?php if (!($mediciones['ok'] && $mediciones['datos'])): ?><tr><td colspan="8">Sin mediciones recientes.</td></tr><?php endif; ?>
    </tbody>
  </table>
</div>
<script>
(() => {
  'use strict';
  let elementoId = <?php echo (int)$id; ?>;
  const selector = document.getElementById('mlari-mon-selector');
  const filas = document.getElementById('mlari-mon-filas');
  const actualizado = document.getElementById('mlari-mon-actualizado');
  const chart = document.getElementById('mlari-mon-chart');
  const esc = v => String(v ?? '—').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const origenEtiqueta = {REAL:'Real', LABORATORIO:'Laboratorio', SINTETICO:'Datos sintéticos'};
  const pill = origen => origen ? `<span class="origen-pill origen-${origen.toLowerCase()}">${esc(origenEtiqueta[origen] || origen)}</span>` : '';

  async function cargar() {
    try {
      const resp = await fetch('api.php?action=mlari_get&ruta=' + encodeURIComponent('/mediciones?elemento_id=' + elementoId + '&limite=60'), {credentials:'same-origin'});
      const datos = await resp.json();
      if (!Array.isArray(datos)) return;
      filas.innerHTML = datos.length ? datos.map(m => `<tr><td>${esc(m.ts)}</td><td>${esc(m.latencia_ms)}</td><td>${esc(m.perdida_pct)}</td><td>${esc(m.jitter_ms)}</td><td>${esc(m.cpu_pct)}</td><td>${esc(m.disponibilidad)}</td><td>${esc(m.fuente)}</td><td>${pill(m.origen)}</td></tr>`).join('') : '<tr><td colspan="8">Sin mediciones recientes.</td></tr>';
      if (window.mlariLineChart) {
        const serie = datos.slice().reverse().map(m => m.latencia_ms === null || m.latencia_ms === undefined ? NaN : Number(m.latencia_ms));
        window.mlariLineChart(chart, serie, {color:'#09c8e8'});
      }
      actualizado.textContent = '· actualizado ' + new Date().toLocaleTimeString();
    } catch (e) { actualizado.textContent = '· no se pudo actualizar'; }
  }

  selector.addEventListener('click', e => {
    const boton = e.target.closest('button[data-id]');
    if (!boton) return;
    elementoId = Number(boton.dataset.id);
    selector.querySelectorAll('button').forEach(b => b.classList.toggle('activa', b === boton));
    history.replaceState(null, '', 'monitoreo.php?elemento_id=' + elementoId);
    cargar();
  });

  cargar();
  setInterval(cargar, 15000);
})();
</script>
<?php mlari_pie(); ?>

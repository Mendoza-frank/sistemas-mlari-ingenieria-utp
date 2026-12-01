<?php
include_once '../../include/auth.php';
require_once __DIR__ . '/lib/layout.php';
if (!api_plugin_user_realm_auth('episodios.php')) { http_response_code(403); exit('Acceso denegado'); }

mlari_encabezado('Episodios', 'episodios.php');
$estado = get_nfilter_request_var('estado');
$ruta = '/episodios' . ($estado ? '?estado=' . rawurlencode($estado) : '');
$episodios = mlari_api_get($ruta);
$estados = ['', 'abierto','diagnosticado','en_intervencion','verificado','escalado','en_atencion','cerrado','no_evaluable'];
?>
<div class="panel">
  <h2>Filtrar por estado</h2>
  <div class="toolbar" id="mlari-ep-filtro">
    <?php foreach ($estados as $op): ?>
      <button type="button" data-estado="<?php echo html_escape($op); ?>" class="<?php echo $op===$estado?'activa':''; ?>"><?php echo html_escape($op ?: 'Todos'); ?></button>
    <?php endforeach; ?>
  </div>
</div>
<div class="panel">
  <h2>Episodios <span id="mlari-ep-actualizado" class="muted" style="font-size:12px;font-weight:400"></span></h2>
  <table><thead><tr><th>ID</th><th>Elemento</th><th>Inicio</th><th>Estado</th><th>Severidad</th><th>Resumen</th></tr></thead><tbody id="mlari-ep-filas">
  <?php foreach (($episodios['ok'] ? $episodios['datos'] : []) as $e): ?>
    <tr>
      <td><a href="episodio.php?id=<?php echo (int)$e['id']; ?>">#<?php echo (int)$e['id']; ?></a></td>
      <td><?php echo (int)$e['elemento_id']; ?></td>
      <td><?php echo html_escape($e['inicio']); ?></td>
      <td><span class="estado-pill estado-<?php echo html_escape($e['estado']); ?>"><?php echo html_escape(str_replace('_',' ',$e['estado'])); ?></span></td>
      <td><span class="severidad-pill severidad-<?php echo html_escape($e['severidad']); ?>"><?php echo html_escape($e['severidad']); ?></span></td>
      <td><?php echo html_escape($e['resumen'] ?? ''); ?></td>
    </tr>
  <?php endforeach; ?>
  <?php if (!($episodios['ok'] && $episodios['datos'])): ?><tr><td colspan="6">Sin episodios.</td></tr><?php endif; ?>
  </tbody></table>
</div>
<script>
(() => {
  'use strict';
  let estado = <?php echo json_encode($estado); ?>;
  const filtro = document.getElementById('mlari-ep-filtro');
  const filas = document.getElementById('mlari-ep-filas');
  const actualizado = document.getElementById('mlari-ep-actualizado');
  const esc = v => String(v ?? '—').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));

  async function cargar() {
    try {
      const ruta = '/episodios' + (estado ? '?estado=' + encodeURIComponent(estado) : '');
      const resp = await fetch('api.php?action=mlari_get&ruta=' + encodeURIComponent(ruta), {credentials:'same-origin'});
      const datos = await resp.json();
      if (!Array.isArray(datos)) return;
      filas.innerHTML = datos.length ? datos.map(e => `<tr><td><a href="episodio.php?id=${e.id}">#${e.id}</a></td><td>${e.elemento_id}</td><td>${esc(e.inicio)}</td><td><span class="estado-pill estado-${esc(e.estado)}">${esc(String(e.estado).replace(/_/g,' '))}</span></td><td><span class="severidad-pill severidad-${esc(e.severidad)}">${esc(e.severidad)}</span></td><td>${esc(e.resumen)}</td></tr>`).join('') : '<tr><td colspan="6">Sin episodios.</td></tr>';
      actualizado.textContent = '· actualizado ' + new Date().toLocaleTimeString();
    } catch (e) { actualizado.textContent = '· no se pudo actualizar'; }
  }

  filtro.addEventListener('click', e => {
    const b = e.target.closest('button[data-estado]');
    if (!b) return;
    estado = b.dataset.estado;
    filtro.querySelectorAll('button').forEach(x => x.classList.toggle('activa', x === b));
    history.replaceState(null, '', 'episodios.php' + (estado ? '?estado=' + estado : ''));
    cargar();
  });

  setInterval(cargar, 20000);
  actualizado.textContent = '· actualizado ' + new Date().toLocaleTimeString();
})();
</script>
<?php mlari_pie(); ?>

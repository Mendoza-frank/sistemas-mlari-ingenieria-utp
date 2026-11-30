<?php
include_once '../../include/auth.php';
require_once __DIR__ . '/lib/layout.php';
if (!api_plugin_user_realm_auth('episodios.php')) { http_response_code(403); exit('Acceso denegado'); }

mlari_encabezado('Episodios', 'episodios.php');
$estado = get_nfilter_request_var('estado');
$ruta = '/episodios' . ($estado ? '?estado=' . rawurlencode($estado) : '');
$episodios = mlari_api_get($ruta);
?>
<div class="panel">
  <h2>Filtrar por estado</h2>
  <div class="toolbar">
    <?php foreach (['', 'abierto','diagnosticado','en_intervencion','verificado','escalado','en_atencion','cerrado','no_evaluable'] as $op): ?>
      <a href="episodios.php<?php echo $op ? '?estado=' . $op : ''; ?>"><button type="button"><?php echo html_escape($op ?: 'Todos'); ?></button></a>
    <?php endforeach; ?>
  </div>
</div>
<div class="panel">
  <table><thead><tr><th>ID</th><th>Elemento</th><th>Inicio</th><th>Estado</th><th>Severidad</th><th>Resumen</th></tr></thead><tbody>
  <?php foreach (($episodios['ok'] ? $episodios['datos'] : []) as $e): ?>
    <tr>
      <td><a href="episodio.php?id=<?php echo (int)$e['id']; ?>"><?php echo (int)$e['id']; ?></a></td>
      <td><?php echo (int)$e['elemento_id']; ?></td>
      <td><?php echo html_escape($e['inicio']); ?></td>
      <td><?php echo html_escape($e['estado']); ?></td>
      <td><?php echo html_escape($e['severidad']); ?></td>
      <td><?php echo html_escape($e['resumen'] ?? ''); ?></td>
    </tr>
  <?php endforeach; ?>
  <?php if (!($episodios['ok'] && $episodios['datos'])): ?><tr><td colspan="6">Sin episodios.</td></tr><?php endif; ?>
  </tbody></table>
</div>
<?php mlari_pie(); ?>

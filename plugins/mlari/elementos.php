<?php
include_once '../../include/auth.php';
require_once __DIR__ . '/lib/layout.php';
if (!api_plugin_user_realm_auth('elementos.php')) { http_response_code(403); exit('Acceso denegado'); }

mlari_encabezado('Elementos', 'elementos.php');
$resp = mlari_api_get('/elementos');
$lab = mlari_api_get('/lab/verificar');
$estado_lab = [];
if ($lab['ok'] && isset($lab['datos']['salida_cruda'])) {
    $decodificado = json_decode($lab['datos']['salida_cruda'], true);
    if (is_array($decodificado)) foreach ($decodificado as $fila) $estado_lab[$fila['codigo']] = $fila;
}
?>
<div class="panel">
  <h2>Inventario de los 10 elementos</h2>
  <table>
    <thead><tr><th>Código</th><th>Nombre</th><th>Tipo</th><th>IP</th><th>Modo</th><th>ICMP</th><th>SNMP</th><th>SSH</th><th>Origen</th></tr></thead>
    <tbody>
    <?php foreach (($resp['ok'] ? $resp['datos'] : []) as $e): $v = $estado_lab[$e['codigo']] ?? null; ?>
      <tr>
        <td><?php echo html_escape($e['codigo']); ?></td>
        <td><?php echo html_escape($e['nombre']); ?></td>
        <td><?php echo html_escape($e['tipo']); ?></td>
        <td><?php echo html_escape($e['ip'] ?? 'DHCP / no aplica'); ?></td>
        <td><?php echo html_escape($e['modo']); ?></td>
        <td><?php echo html_escape($v['icmp'] ?? '—'); ?></td>
        <td><?php echo html_escape($v['snmp'] ?? '—'); ?></td>
        <td><?php echo html_escape($v['ssh'] ?? '—'); ?></td>
        <td><?php echo mlari_origen_pill($e); ?></td>
      </tr>
    <?php endforeach; ?>
    </tbody>
  </table>
</div>
<?php mlari_pie(); ?>

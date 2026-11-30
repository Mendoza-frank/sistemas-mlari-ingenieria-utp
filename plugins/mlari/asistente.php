<?php
include_once '../../include/auth.php';
require_once __DIR__ . '/lib/layout.php';
if (!api_plugin_user_realm_auth('asistente.php')) { http_response_code(403); exit('Acceso denegado'); }

mlari_encabezado('IA MLARI', 'asistente.php');
?>
<div class="panel">
  <h2>Asistente (solo lectura)</h2>
  <p>Usa la barra de chat inferior (disponible en todas las pantallas) o la caja de abajo.</p>
  <div id="mlari-assistant" data-api="assistant.php" data-csrf="<?php echo html_escape(csrf_get_tokens()); ?>"></div>
</div>
<?php mlari_pie(); ?>

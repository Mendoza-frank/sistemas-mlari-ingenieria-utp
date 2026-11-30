<?php
/* El PHP ya no llama a Gemini directamente ni lee el registro de Windows:
 * solo reenvía la pregunta a mlari-core (FastAPI), que decide el proveedor
 * LLM activo según .env (LLM_PROVIDER). Ver mlari-core/app/routers/asistente.py. */
require_once __DIR__ . '/client.php';

function mlari_ai_generate(string $question, array $history): array {
    $respuesta = mlari_api_post('/asistente', array('pregunta'=>$question, 'historial'=>$history));
    if (!$respuesta['ok']) {
        return array('error'=>$respuesta['datos']['error'] ?? 'No se pudo consultar el asistente MLARI.');
    }
    $datos = $respuesta['datos'];
    if (isset($datos['error'])) return array('error'=>$datos['error']);
    return array('answer'=>$datos['respuesta'] ?? '', 'model'=>$datos['proveedor'] ?? 'desconocido');
}

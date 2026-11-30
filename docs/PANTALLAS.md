# Pantallas para capturar

Requiere sesión iniciada en `http://localhost/cacti/` y `start_mlari.bat` corriendo.

| # | Pantalla | URL | Qué hacer antes de capturar |
|---|---|---|---|
| 1 | Resumen | `plugins/mlari/index.php` | Nada, carga directo |
| 2 | Elementos | `plugins/mlari/elementos.php` | Nada |
| 3 | Monitoreo | `plugins/mlari/monitoreo.php?elemento_id=2` | Elegir R8 |
| 4 | Calidad | `plugins/mlari/calidad.php` | Nada |
| 5 | Modelo | `plugins/mlari/modelo.php` | Entrenar primero (`train_model.py` o botón) |
| 6 | Predicciones | `plugins/mlari/predicciones.php` | Esperar un ciclo de inferencia (5 min) o correr `scripts/demo.py` |
| 7 | Alertas | `plugins/mlari/alertas.php` | Igual que arriba |
| 8 | Episodios | `plugins/mlari/episodios.php` | Igual que arriba |
| 9 | Episodio (línea de tiempo) | `plugins/mlari/episodio.php?id=1` | Pedir diagnóstico en esa pantalla primero |
| 10 | Acciones | `plugins/mlari/acciones.php` | Nada |
| 11 | Intervenciones | `plugins/mlari/intervenciones.php` | Ejecutar una decisión desde un episodio primero |
| 12 | Atención | `plugins/mlari/atencion.php` | Tener un episodio escalado |
| 13 | Incidentes | `plugins/mlari/incidentes.php` | Nada |
| 14 | Auditoría | `plugins/mlari/auditoria.php` | Nada (se llena con cualquier acción previa) |
| 15 | Exportación | `plugins/mlari/exportacion.php` | Probar descarga CSV y Excel |
| 16 | Laboratorio | `plugins/mlari/laboratorio.php` | Inyectar una falla para ver el cambio de estado |
| 17 | Configuración | `plugins/mlari/configuracion.php` | Nada |
| 18 | IA MLARI | `plugins/mlari/asistente.php` | Hacer una pregunta de prueba |

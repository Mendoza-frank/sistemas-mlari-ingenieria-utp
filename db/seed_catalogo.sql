-- Semilla: catálogo de acciones autorizadas (ver mlari-core/app/recovery/catalog.py).
-- CLEAR_ROUTE_TABLE_ROUTER queda intencionalmente NO autorizada (alto riesgo)
-- para poder probar el bloqueo del motor de decisión (sección 15 del prompt).

INSERT INTO catalogo_acciones
    (codigo, nombre, tipo_equipo, plantilla_comandos, plantilla_reversion, precondiciones, verificacion, riesgo, autorizada, max_reintentos)
VALUES
('IFACE_NO_SHUT_ROUTER', 'Rehabilitar interfaz (no shutdown)', 'router',
 '["configure terminal", "interface {interfaz}", "no shutdown", "end"]',
 '["configure terminal", "interface {interfaz}", "shutdown", "end"]',
 '["interfaz_administrativamente_down", "sin_otra_intervencion_en_curso"]',
 '["icmp_responde", "interfaz_oper_up"]',
 'bajo', 1, 2),

('IFACE_NO_SHUT_SWITCH', 'Rehabilitar interfaz (no shutdown)', 'switch',
 '["configure terminal", "interface {interfaz}", "no shutdown", "end"]',
 '["configure terminal", "interface {interfaz}", "shutdown", "end"]',
 '["interfaz_administrativamente_down", "sin_otra_intervencion_en_curso"]',
 '["icmp_responde", "interfaz_oper_up"]',
 'bajo', 1, 2),

('IFACE_NO_SHUT_MIKROTIK', 'Rehabilitar interfaz (enable)', 'mikrotik',
 '["/interface enable {interfaz}"]',
 '["/interface disable {interfaz}"]',
 '["interfaz_administrativamente_down", "sin_otra_intervencion_en_curso"]',
 '["icmp_responde", "interfaz_oper_up"]',
 'bajo', 1, 2),

('IFACE_RESTART_ROUTER', 'Reiniciar interfaz (shutdown / no shutdown)', 'router',
 '["configure terminal", "interface {interfaz}", "shutdown", "no shutdown", "end"]',
 '["configure terminal", "interface {interfaz}", "shutdown", "end"]',
 '["interfaz_oper_down_o_degradada", "sin_otra_intervencion_en_curso"]',
 '["icmp_responde", "interfaz_oper_up", "latencia_bajo_umbral"]',
 'medio', 1, 2),

('IFACE_RESTART_SWITCH', 'Reiniciar interfaz (shutdown / no shutdown)', 'switch',
 '["configure terminal", "interface {interfaz}", "shutdown", "no shutdown", "end"]',
 '["configure terminal", "interface {interfaz}", "shutdown", "end"]',
 '["interfaz_oper_down_o_degradada", "sin_otra_intervencion_en_curso"]',
 '["icmp_responde", "interfaz_oper_up", "latencia_bajo_umbral"]',
 'medio', 1, 2),

('IFACE_RESTART_MIKROTIK', 'Reiniciar interfaz (disable / enable)', 'mikrotik',
 '["/interface disable {interfaz}", "/interface enable {interfaz}"]',
 '["/interface disable {interfaz}"]',
 '["interfaz_oper_down_o_degradada", "sin_otra_intervencion_en_curso"]',
 '["icmp_responde", "interfaz_oper_up", "latencia_bajo_umbral"]',
 'medio', 1, 2),

('CLEAR_COUNTERS_ROUTER', 'Limpiar contadores de interfaz', 'router',
 '["clear counters {interfaz}"]',
 '[]',
 '["sin_otra_intervencion_en_curso"]',
 '["icmp_responde"]',
 'bajo', 1, 1),

('CLEAR_COUNTERS_SWITCH', 'Limpiar contadores de interfaz', 'switch',
 '["clear counters {interfaz}"]',
 '[]',
 '["sin_otra_intervencion_en_curso"]',
 '["icmp_responde"]',
 'bajo', 1, 1),

('CLEAR_COUNTERS_MIKROTIK', 'Limpiar contadores de interfaz', 'mikrotik',
 '["/interface reset-counters {interfaz}"]',
 '[]',
 '["sin_otra_intervencion_en_curso"]',
 '["icmp_responde"]',
 'bajo', 1, 1),

('CLEAR_ROUTE_TABLE_ROUTER', 'Limpiar tabla de rutas (clear ip route *)', 'router',
 '["clear ip route *"]',
 '[]',
 '["sin_otra_intervencion_en_curso", "aprobacion_manual_registrada"]',
 '["icmp_responde", "rutas_reconvergidas"]',
 'alto', 0, 1),

('RESTORE_CONFIG', 'Restaurar configuración respaldada', 'generico',
 '["configure replace {respaldo_path} force"]',
 '[]',
 '["respaldo_valido_con_hash", "sin_otra_intervencion_en_curso"]',
 '["icmp_responde", "hash_configuracion_coincide"]',
 'alto', 1, 1)
ON DUPLICATE KEY UPDATE nombre = VALUES(nombre);

-- Semilla: los 10 elementos del laboratorio EVE-NG (ver lab/inventario.yaml).
-- Todos entran como 'simulado' por defecto; el colector cambia el campo
-- `modo` de forma informativa en tiempo de ejecución según responda o no el
-- equipo real (ver mlari-core/app/services/collector.py), pero el valor
-- "de catálogo" aquí refleja lo verificado en docs/AUDITORIA.md:
-- R8 responde ICMP real; el resto no respondió ICMP en las pruebas previas.

INSERT INTO elementos (codigo, nombre, tipo, ip, snmp_community_ref, ssh_ref, modo, activo, origen, cacti_host_id) VALUES
('R7',  'ISP_PRINCIPAL_R7',          'router',     '172.29.129.45',  'SNMP_COMMUNITY', 'SSH_USER', 'simulado',  1, 'LABORATORIO', 3),
('R8',  'ISP_RESPALDO_R8',           'router',     '172.29.129.118', 'SNMP_COMMUNITY', 'SSH_USER', 'real_lab',  1, 'LABORATORIO', 2),
('R13', 'SW_DISTRIBUCION_2_R13',     'switch',     '10.10.10.32',    'SNMP_COMMUNITY', 'SSH_USER', 'simulado',  1, 'LABORATORIO', 5),
('R14', 'SW_DISTRIBUCION_1_R14',     'switch',     '10.10.10.31',    'SNMP_COMMUNITY', 'SSH_USER', 'simulado',  1, 'LABORATORIO', 4),
('R1',  'SW_ACCESO_IZQUIERDO_R1',    'switch',     '10.10.10.33',    'SNMP_COMMUNITY', 'SSH_USER', 'simulado',  1, 'LABORATORIO', 6),
('R2',  'SW_ACCESO_DERECHO_R2',      'switch',     '10.10.10.34',    'SNMP_COMMUNITY', 'SSH_USER', 'simulado',  1, 'LABORATORIO', 7),
('MT1', 'MT_CLIENTE_IZQUIERDO',      'mikrotik',   '10.10.10.10',    'SNMP_COMMUNITY', 'SSH_USER', 'simulado',  1, 'LABORATORIO', 8),
('MT2', 'MT_CLIENTE_DERECHO',        'mikrotik',   '10.10.10.20',    'SNMP_COMMUNITY', 'SSH_USER', 'simulado',  1, 'LABORATORIO', 9),
('WAN1','ENLACE_WAN_R7_ISP_PRINCIPAL','enlace_wan', NULL,            NULL,              NULL,       'simulado',  1, 'LABORATORIO', NULL),
('WAN2','ENLACE_WAN_R8_ISP_RESPALDO', 'enlace_wan', NULL,            NULL,              NULL,       'simulado',  1, 'LABORATORIO', NULL)
ON DUPLICATE KEY UPDATE nombre = VALUES(nombre);

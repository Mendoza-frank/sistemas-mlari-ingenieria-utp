# Arquitectura de MLARI

## Capas

| Capa | Tecnología | Ubicación |
|---|---|---|
| Interfaz web | PHP 8 + JS (plugin de Cacti) | `plugins/mlari` |
| Autenticación y roles | Login/realms de Cacti + 4 realms MLARI | `plugins/mlari/setup.php`, `lib/auth.php` |
| Servicios | Python 3.11 + FastAPI | `mlari-core/app` (puerto 8000, `/docs`) |
| Datos operativos | MariaDB, base `mlari` separada de `cacti` | `db/schema.sql` |
| Series de monitoreo | Cacti + RRDtool (`rrdtool fetch`) | `mlari-core/app/services/cacti_reader.py` |
| Colector | ICMP real + SNMP (real o simulado) | `mlari-core/app/services/collector.py` |
| Preparación | pandas | `mlari-core/app/ml/features.py` |
| Predicción | scikit-learn + XGBoost | `mlari-core/app/ml` |
| Diagnóstico asistido | LLMProvider (Ollama / Gemini) | `mlari-core/app/llm` |
| Recuperación | Netmiko/Paramiko por SSH | `mlari-core/app/recovery` |
| Tareas periódicas | APScheduler | `mlari-core/app/scheduler.py` |
| Pruebas | pytest | `mlari-core/tests` |

## Por qué `tests/` de pytest vive en `mlari-core/tests/` y no en `tests/` de la raíz

`tests/` en la raíz del repo ya es la suite PHPUnit de Cacti (`tests/Unit/Core`, etc.).
En Windows el sistema de archivos no distingue mayúsculas, así que un `tests/unit/`
nuevo se mezcla con el `tests/Unit/` existente. Para no ensuciar la suite de Cacti,
las pruebas de MLARI quedan junto al proyecto Python que prueban: `mlari-core/tests/`.

## Comunicación PHP <-> FastAPI

El plugin PHP nunca habla con MariaDB/RRDtool/SSH directamente para las funciones
nuevas: llama a `mlari-core` vía `plugins/mlari/lib/client.php`, que añade las
cabeceras `X-MLARI-Token` (secreto interno en `.env`, nunca en el navegador) y
`X-MLARI-Role` (calculado en `lib/auth.php` a partir de los realms de Cacti que
tenga el usuario). FastAPI valida ambas en `app/security.py` antes de cada
endpoint.

## Separación real vs. simulado

Cada uno de los 10 elementos de `lab/inventario.yaml` tiene un equipo "real"
(EVE-NG) y un gemelo "simulado" (`lab/simuladores/`). El colector y el motor de
recuperación intentan primero el real; si no responde (confirmado en
`docs/AUDITORIA.md`: hoy solo R8 responde ICMP, y ningún SNMP/SSH real está
confirmado), usan el simulado en su puerto propio. El origen de cada fila de
datos queda marcado `REAL`, `LABORATORIO` o `SINTETICO` — nunca se mezclan sin
etiqueta.

## Motor de decisión (recuperación autorizada)

`app/recovery/decision_engine.py` sigue el flujo: diagnóstico → validar
(catálogo, autorizada, tipo de equipo, confianza ≥ umbral, sin intervención
concurrente) → respaldo con hash → SSH → verificación → reversión si falla →
reintentos hasta `max_reintentos` → auditoría. Una acción no autorizada en
`catalogo_acciones` (ver `CLEAR_ROUTE_TABLE_ROUTER` en `db/seed_catalogo.sql`)
queda bloqueada y el episodio se escala automáticamente.

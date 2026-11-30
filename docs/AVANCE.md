# Avance de construcción de MLARI

Este documento se actualiza al final de cada sprint, con commits reales y métricas reales (ninguna cifra en este archivo se inventa; toda métrica proviene de una ejecución registrada abajo).

## Nota sobre la fuente de requisitos

`docs/AVANCE_4_PROYECTO.pdf` (capítulos 7.2.3–7.2.7 de la tesis) **no existe en este repositorio** — se buscó explícitamente y no se encontró ningún PDF de la tesis (solo `plugins/weathermap/docs/howto.pdf`, de un plugin de terceros; ver `docs/AUDITORIA.md` sección 1). Por lo tanto:

- Los nombres de pantallas, tablas, roles, endpoints y bloques usados en esta construcción son los que especificó el prompt maestro de construcción (2026-11-30), no los literales de la tesis.
- **Correspondencia pendiente:** si en algún momento se dispone del PDF real y los nombres de CU-01 a CU-18, RF/RNF, Tabla 19 o el modelo de datos 7.2.5.2 difieren de lo implementado aquí, debe anotarse la equivalencia en la tabla de la sección "Correspondencia con la tesis" más abajo antes de dar por cerrado cualquier sprint que dependa de esos nombres.

## Decisiones tomadas sin esperar confirmación (regla 0 del prompt)

| Punto | Decisión tomada | Por qué |
|---|---|---|
| Credenciales SNMP/SSH reales de EVE-NG (R7, R13, R14, R1, R2, MikroTik-1, MikroTik-2) | No verificadas. Se crearon placeholders en `.env` (`SSH_USER`/`SSH_PASSWORD=pendiente-confirmar`, `SNMP_COMMUNITY=public`). Mientras no se confirmen, el colector y el motor de recuperación usan el gemelo simulado de cada elemento. | El SSH de solo lectura a EVE-NG ya fue rechazado por autenticación en una sesión previa (`CACTI_8_EQUIPOS_ESTADO.md`); el prompt autoriza explícitamente usar el gemelo simulado si el equipo real no responde (sección 6). |
| R8 (único con IP confirmada) | SNMP real falla (`sysUpTime`/`sysDescr` sin respuesta, ya documentado). Se trata igual que los demás: ICMP real, SNMP/SSH vía gemelo simulado hasta que se resuelva el bloqueo de red/ACL descrito en `CACTI_8_EQUIPOS_ESTADO.md`. | Mismo criterio de "equipo no responde → simulado", aplicado por protocolo (ICMP sí es real; SNMP/SSH no lo son todavía). |
| `MLARI_API_TOKEN` y credenciales de BD `mlari` | Generadas localmente con `openssl rand` y guardadas solo en `.env` (no versionado). Base de datos y usuario MariaDB `mlari_app`/`mlari` creados realmente en esta instalación, separados de `cactiuser`/`cacti`. | Son secretos internos de esta instalación, no credenciales externas; no requieren intervención del usuario. |
| Ollama | No está instalado en esta máquina. Se implementa `ollama_provider.py` igual, y las pruebas de proveedores LLM usan mocks (sección 13 del prompt lo exige explícitamente). La demo en vivo usa Gemini (`LLM_PROVIDER=gemini` en `.env`), tal como permite la sección 15 ("Ollama implementado, Gemini en demo"). | Evita bloquear el resto del sistema por una dependencia de infraestructura opcional. |
| Lectura de series de Cacti | Se decidió leer por `rrdtool fetch` sobre los `.rrd` existentes en `rra/`, sin conectar la app nueva a la base de datos `cacti` (que tiene sus propias credenciales ya existentes y sensibles). | Mantiene la separación de bases de datos pedida en la arquitectura (sección 2) y evita duplicar credenciales de Cacti en el nuevo `.env`. |

## Avance por sprint

Estado verificado en esta sesión de construcción (2026-11-30), antes del primer commit en `tesis`:

| Sprint/Bloque | Función | Verificado por ejecución real | Estado |
|---|---|---|---|
| 0 | Remoto `tesis`, `.gitignore`, `.env`/`.env.example` | `git remote -v`, archivos creados | Completo |
| 1 | BD `mlari` (19 tablas) + semillas (10 elementos, 11 acciones), `lab/inventario.yaml`, `lab/verificar.py` | `mysql` real: `SHOW TABLES`, `COUNT(*)` | Completo |
| 2 | FastAPI (41 rutas), colector, calidad, ventanas | App arrancada de verdad, `/health` `/elementos` `/acciones` `/episodios` respondieron 200 con datos reales de la BD; colector escribió mediciones reales (incluida una lectura real de R8 con 80 % de pérdida) | Completo |
| 3 | Simulador SNMP (`snmp_agent_sim.py`) | Probado en vivo con el mismo código del colector (`medir_snmp`); se encontraron y corrigieron 2 bugs reales (deadlock de `threading.Lock` reentrante, falta de `connection_made`) | Completo |
| 3 | Simulador SSH (`ssh_device_sim.py`), `fault_injector.py`, `start_lab.py` | Escritos y compilan (`py_compile`), **no se probó una conexión SSH real contra ellos en esta sesión** | Escrito, sin probar en runtime |
| Bloque 1 | 18 pantallas PHP + `lib/auth.php`/`client.php`/`layout.php`, 4 realms de rol | `php -l` sin errores en todos los archivos; **no se probó en un navegador con sesión real de Cacti** | Escrito y sin errores de sintaxis; sin prueba visual |
| Bloque 2 | `generate_synthetic.py`, `train.py`, `threshold_detector.py`, `evaluate.py`, `infer.py`, `episodes.py`, `alerts.py` | **Ejecutados de verdad**: 43 200 mediciones sintéticas insertadas; modelo `v20261130162159` entrenado con métricas reales (ver abajo); inferencia corrida una vez (ver abajo) | Completo y verificado |
| Bloque 3 | `llm/*`, `recovery/*` (motor de decisión, SSH, respaldo, verificación, reversión) | 5 pruebas pytest reales pasando (JSON válido/invalido del LLM, anonimizador, bloqueo de acción no autorizada); **la ruta completa de ejecución SSH + respaldo + verificación nunca se probó contra un dispositivo real ni contra `ssh_device_sim.py` en runtime** | Lógica probada por unidad; integración SSH real sin probar |
| Bloque 4 | `escalation.py`, `export.py`, `auditoria` | Pruebas pytest reales pasando (cierre exige causa/evidencia, exportación CSV coincide con la BD) | Completo y verificado a nivel de servicio |
| — | Pruebas pytest completas | **14/14 pasan**, contra la BD real `mlari` con rollback por test | Completo |
| — | `scripts/demo.py` | Escrito; **no se ejecutó de punta a punta** en esta sesión | Escrito, sin ejecutar |
| — | Documentación (`ARQUITECTURA.md`, `INSTALACION.md`, `MANUAL_USUARIO.md`, `PANTALLAS.md`, `README_MLARI.md`) | Completa | Completo |

## Métricas reales del modelo (única fuente: la ejecución de arriba)

Entrenamiento ejecutado el 2026-11-30 sobre el dataset sintético (`datos_origen=SINTETICO`, 43 200 registros, horizonte 30 min, partición cronológica 70/15/15 con margen para evitar fuga):

- **Validación** (n=6481, 81 positivos reales): recall 0.963, precisión 0.78, F1 0.8619
- **Reservado** (n=6480, 79 positivos reales, nunca usado para elegir variables/umbral): recall 0.9873, precisión 0.78, F1 0.8715

Versión guardada: `v20261130162159` (activa, en `mlari-core/models_store/` y en la tabla `modelos`).

**Inferencia en vivo ejecutada una vez tras entrenar:** las 10 predicciones salieron `valida=False` (abstención). Es el comportamiento correcto, no un error: la ventana de 15 minutos más reciente de cada elemento no tiene suficientes muestras reales consecutivas todavía (el colector recién empezó a escribir datos en vivo en esta sesión; el dataset sintético es histórico, no continúa hasta "ahora"). Para ver predicciones positivas en vivo hace falta dejar correr el colector real varios minutos o usar `lab/fault_injector.py` + esperar un ciclo de 60 s antes de inferir.

## Correspondencia con la tesis

*(pendiente — requiere `docs/AVANCE_4_PROYECTO.pdf` o el documento real de la tesis; no encontrado en este repositorio)*

## Problemas pendientes / siguiente sesión

### Restauración de la interfaz anterior, 2026-11-30

- Asistente flotante «Ayuda MLARI» activo desde el layout compartido de todas las pantallas, con prioridad visual alta; el cliente limpia asteriscos, encabezados y viñetas en las respuestas. La API del asistente solicita español formal, claro y coherente.
- El menú lateral nativo de Cacti «MLARI» no aparecía porque faltaba el hook `config_arrays` activo en la instalación. Se añadió su registro a `plugins/mlari/cli/update_realms.php` y se ejecutó: estado del plugin 4, hook activo, 26 entradas cargadas. Chrome mostró la categoría MLARI y sus 26 opciones: primero las funciones nuevas y luego los accesos al panel anterior, incluido Chat Gemini.
- Menú superior reorganizado: primera fila «Funciones nuevas» con las pantallas del prototipo; segunda fila «Panel anterior» con enlaces directos a Resumen de red, Topología, Dispositivos, Interfaces, Rendimiento, Incidencias, Diagnóstico, Reportes, Configuración de red, IA MLARI y Chat Gemini. El panel reconoce el enlace directo `index.php#topologia` al cargar.
- El reemplazo de `plugins/mlari/index.php` había ocultado la barra anterior con Resumen, Topología, Dispositivos, Interfaces, Rendimiento, Incidencias, Diagnóstico, Reportes, Configuración e IA MLARI. Se integró de nuevo en la portada, conservando el resumen predictivo y las páginas nuevas. El panel vuelve a cargar el snapshot de Cacti; verificado en Chrome con 9 dispositivos, 5 operativos y 4 caídos al momento de la revisión.
- El acceso al chat Gemini vuelve a aparecer en la barra y el componente de chat se carga en las páginas MLARI. La apertura y una respuesta real del chat siguen pendientes de comprobación en navegador; no se atribuye éxito a la integración LLM por este cambio visual.

### Reanudación Codex, 2026-11-30

- Revisión en Chrome con sesión real `admin`: el panel se mostraba como Investigador y ocultaba los datos de la API. Se corrigió la resolución del administrador; tras recargar, mostró 10 elementos, 3 episodios abiertos, 3 alertas y el modelo `v20261130162159`.
- Cacti denegaba pantallas como `predicciones.php`: `mlari_registrar_realms()` no cumplía la regla de nombre de función de Cacti y las cuatro inscripciones compartían los mismos archivos. Se separaron los realms de rol, se añadió `plugins/mlari/cli/update_realms.php` y se sincronizó la BD Cacti: realm general 5, Operador 8, Técnico 9, Administrador 10. Acceso a `predicciones.php` y `episodios.php` verificado en Chrome como Administrador. Asignaciones de usuarios no administradores aún sin probar.
- `episodio.php` fallaba al renderizar con `Call to undefined function print_csrf()`. Se reemplazó en los formularios MLARI por un campo CSRF propio que usa `csrf_get_tokens()`. El detalle del episodio 23 volvió a mostrar las cinco acciones sin error fatal. En `api.php` se incluyó la función de rol usada por el proxy de exportación.
- `lab/verificar.py --json` ejecutado: devolvió 10 elementos en 19.07 s; se paralelizó la verificación y se amplió solo el tiempo de espera de la pantalla Laboratorio. Su render después del ajuste aún debe comprobarse.
- La pantalla Laboratorio se recargó en Chrome tras el ajuste y mostró la tabla con los 10 elementos y botones de inyección/restauración, sin error fatal. Exportación (CU-18) renderizó su formulario; el proxy PHP ahora carga la función de rol. No se probaron todavía los clics de descarga ni los cinco POST del episodio.
- Revisión de `scripts/ss_*.php` preexistentes: 13 archivos modificados fuera del trabajo MLARI, con 118 líneas añadidas y 759 eliminadas. Una parte visible del diff elimina bloques de documentación; `ss_hstats.php` también cambia selección de columnas. No se modificaron ni incluyeron en commits MLARI, conforme a la regla de no tocar el núcleo de Cacti.
- PHP lint del plugin completo y pytest: **15/15** pasan después de las correcciones de interfaz.

- SSH simulado probado en vivo con Netmiko contra R7 (`127.0.0.1:12201`): `show running-config` devolvió la configuración simulada. Se corrigió el prompt Cisco y el procesamiento de líneas; una instancia antigua ocupaba el puerto y se detuvo antes de repetir la prueba.
- `mlari-core/scripts/verify_recovery.py` ejecutado contra R7 en modo simulado: episodio 12, intervención 3 **exitosa**, un respaldo y dos verificaciones registradas; interfaz operativa tras `no shutdown`.
- `mlari-core/scripts/demo.py` ejecutado: colector procesó 8 elementos, predicción ML de R7 válida pero negativa (probabilidad 0.00032), detector por umbrales creó episodio 23 y alerta 7. Esto verifica detección por umbral, **no** anticipación ML ni el flujo completo de diagnóstico/cierre.
- `pytest`: **15/15 pasan** después de corregir la prueba CSV para tolerar mediciones concurrentes y añadir comparación XLSX/CSV.
- Pendiente: ampliar `demo.py` hasta diagnóstico, decisión, reversión, escalamiento, cierre y exportación en un solo recorrido; verificar 18 pantallas con sesión real de Cacti, revisar diff de `scripts/ss_*.php` y capturar pantallas.

- PDF de la tesis no disponible en el repositorio (ver arriba) — conseguirlo para validar nombres de CU/RF/Tabla 19/Tabla 22/modelo de datos 7.2.5.2.
- Probar `ssh_device_sim.py` con una conexión SSH real (Netmiko) y ejecutar el flujo completo del motor de decisión (respaldo → SSH → verificación → reversión) contra él.
- Ejecutar `scripts/demo.py` de punta a punta dejando correr el colector real unos minutos.
- Abrir las 18 pantallas en un navegador con sesión de Cacti para la verificación visual y las capturas de `docs/PANTALLAS.md`.
- Credenciales SNMP/SSH reales de 7 de los 10 elementos del laboratorio no confirmadas; SNMP real de R8 sigue bloqueado (ver `CACTI_8_EQUIPOS_ESTADO.md`).
- Ollama no instalado en esta máquina (no bloqueante: su proveedor está implementado y probado con mocks; la demo usa Gemini).
- Corregir el `FutureWarning` de pandas en `app/ml/features.py` (`fillna(method=...)` está deprecado; cambiar a `.ffill()`).
- `tests/` de pytest terminó en `mlari-core/tests/`, no en `tests/` de la raíz, porque esa carpeta ya es la suite PHPUnit de Cacti y Windows no distingue mayúsculas (`tests/Unit` ya existía) — ver `docs/ARQUITECTURA.md`.

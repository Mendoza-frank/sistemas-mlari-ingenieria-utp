# Traspaso a Codex — contexto completo y punch list

Este documento existe porque Claude (el asistente que construyó todo lo de abajo)
ya no debe seguir programando en este proyecto por límite de créditos del usuario.
De aquí en adelante, el rol de Claude es **validar** (revisar código, correr
pruebas, señalar qué archivo corregir) y el de **Codex** es **programar** los
cambios. Este archivo es la memoria compartida para que Codex no tenga que
re-descubrir nada de lo que ya se decidió o se probó.

**Bug crítico de patrón, ya corregido donde se encontró — revísalo si tocas
cualquier formulario de plugins/mlari/\*.php:** el JS de CSRF de Cacti
reenvía los formularios con `form.submit()`, lo que descarta qué botón los
disparó (el "submitter" del formulario). Un botón
`<button type="submit" name="accion" value="X">` por lo tanto **nunca**
llega al servidor con `accion=X` — el campo simplemente no está en
`$_POST`, sin error visible. La regla: todo valor que una acción necesite
debe ir en un `<input type="hidden" name="..." value="...">` dentro del
formulario, nunca en el `name`/`value` del propio botón. Ya corregido en
`episodio.php` y `laboratorio.php`; el resto de páginas (`acciones.php`,
`alertas.php`, `configuracion.php`, `intervenciones.php`, `modelo.php`) ya
usaban ese patrón correcto desde que se escribieron. Verificado con
Chrome real (no solo curl): sin el fix, clic real en el botón → nada pasa,
sin mensaje de error; con el fix, llega a FastAPI y persiste en BD.

No reinventes decisiones ya tomadas abajo sin una razón nueva. Si encuentras
algo que contradice este documento, actualízalo.

---

## 1. Qué es este proyecto

Prototipo de tesis de Ingeniería de Sistemas (UTP, alumno Eomar Frank /
`Mendoza-frank`): **"Sistema inteligente de monitoreo con Machine Learning
para la predicción temprana de fallas en el servicio de Internet de Cable
Milenio S.A.C., Lima"**. Nombre de marca: **MLARI**.

Base técnica: una instalación real de **Cacti 1.2.32** (PHP, MariaDB, RRDtool,
SNMP/ICMP) con rebranding visual a "MLARI", más una capa propia construida
encima:

- `plugins/mlari/` — 18 pantallas PHP (panel de control del alumno/operador).
- `mlari-core/` — backend Python 3.11 + FastAPI (colector, ML con XGBoost,
  detector por umbrales, diagnóstico asistido por LLM, motor de recuperación
  por SSH).
- `lab/` — laboratorio EVE-NG + gemelos simulados (SNMP/SSH) de 8 de los 10
  elementos de red.
- `db/` — esquema y semillas de la base `mlari` (separada de `cacti`).

**El PDF real de la tesis (`docs/AVANCE_4_PROYECTO.pdf`) nunca existió en este
repositorio.** Todo lo construido usa los nombres de tablas/roles/pantallas que
dio el usuario en un "prompt maestro" de construcción (no literal de la tesis).
Si en algún momento aparece el PDF real, hay que revisar nombres de CU-01 a
CU-18, RF/RNF, Tabla 19 y el modelo de datos 7.2.5.2 contra lo que ya existe
aquí, y anotar la correspondencia — no reescribir todo de cero.

## 2. Cómo levantar todo (para probar antes de tocar código)

```cmd
cd mlari-core
.venv\Scripts\pip install -r requirements.txt   REM si el venv no existe: python -m venv .venv primero
cd ..
```

`.env` ya existe en la raíz (no versionado) con credenciales reales generadas
para esta instalación (token interno, usuario/clave de la BD `mlari`). **No lo
borres ni lo regeneres sin necesidad** — si lo haces, hay que recrear la BD y
el usuario MariaDB (`mlari_app`/`mlari`), ver sección 4.

```cmd
start_mlari.bat
```

Esto debería levantar:
- FastAPI en `http://127.0.0.1:8000` (doc interactiva en `/docs`)
- El laboratorio simulado (`lab/start_lab.py`): agente SNMP simulado (puertos
  16101–16108) y servidor SSH simulado (puertos 12201–12208)

Panel PHP: `http://localhost/cacti/plugins/mlari/index.php` (requiere Apache +
MariaDB de XAMPP corriendo, y sesión iniciada en Cacti).

**Problema conocido de esta sesión:** en Windows + Git Bash, lanzar procesos en
segundo plano varias veces dejó **procesos duplicados** del mismo servidor
corriendo a la vez (mismo puerto, dos binds), lo que causó errores confusos
("no se pudo completar la consulta" apareció por eso más de una vez, junto con
un bug real distinto — ver sección 5). Antes de depurar un síntoma raro,
**verifica cuántos procesos `python.exe` hay corriendo** (en PowerShell:
`Get-CimInstance Win32_Process -Filter "Name='python.exe'" | Select ProcessId,CommandLine`)
y mata los duplicados antes de asumir que el código está mal.

## 3. Estado real verificado en esta sesión (no inventar sobre esto)

Verificado con ejecuciones reales, no solo "se escribió el código":

- Base de datos `mlari` creada de verdad en MariaDB (10.4.32), separada de
  `cacti`, con sus 19 tablas y semillas (10 elementos, 11 acciones de catálogo).
- FastAPI arranca, 41 rutas, todas responden con datos reales de la BD.
- El colector (`app/services/collector.py`) escribió mediciones reales
  (incluida una lectura real de R8 vía ICMP con 80% de pérdida).
- El simulador SNMP (`lab/simuladores/snmp_agent_sim.py`) fue probado en vivo:
  se encontraron y corrigieron **2 bugs reales** (deadlock de
  `threading.Lock` reentrante en `estado.py`, y falta de `connection_made` en
  la clase `AgenteSNMP`). Ya corregidos y confirmados funcionando.
- Dataset sintético generado de verdad: **43,200 mediciones** insertadas
  (`scripts/generate_synthetic.py`).
- Modelo XGBoost entrenado de verdad (`scripts/train_model.py`), versión
  `v20261130162159`, con métricas reales (no inventadas):
  - Validación: recall 0.963, precisión 0.78, F1 0.8619 (n=6481)
  - Reservado: recall 0.9873, precisión 0.78, F1 0.8715 (n=6480)
- 14 pruebas pytest reales pasando contra la BD real (con rollback por test).
- El detector por umbrales quedó conectado al colector en esta última vuelta
  (`app/scheduler.py`) y **sí generó un episodio real** para R8 (episodio #6,
  visible vía `/episodios?elemento_id=2`).
- El chat (`/asistente`) fue probado en vivo con Gemini real y narró
  correctamente el episodio #6 (estado, alerta, sin intervención, sin cierre)
  usando el contexto real, sin inventar nada.
- `php -l` sin errores en todos los archivos PHP nuevos/modificados.
- `py_compile` sin errores en todos los scripts Python nuevos.

## 4. Decisiones ya tomadas — no las repitas ni las deshagas sin motivo

| Decisión | Detalle |
|---|---|
| `tests/` de pytest está en `mlari-core/tests/`, NO en `tests/` de la raíz | `tests/` de la raíz ya es la suite PHPUnit de Cacti (`tests/Unit/Core`, etc.); Windows no distingue mayúsculas, así que un `tests/unit/` nuevo se mezclaría con `tests/Unit/`. No lo muevas de vuelta. |
| Credenciales SNMP/SSH reales de 9 de los 10 elementos (todos salvo el ICMP de R8) | No confirmadas. `.env` tiene `SSH_USER`/`SSH_PASSWORD=pendiente-confirmar`. El colector y el motor de recuperación usan el **gemelo simulado** de cada elemento mientras tanto (ver `app/services/collector.py::_destino`, `app/recovery/ssh_client.py::_conexion`). |
| R8 (`elementos.modo='real_lab'` en la BD) | Es el único con IP real confirmada (ICMP real responde). Su SNMP real **no funciona** (bloqueo documentado en `CACTI_8_EQUIPOS_ESTADO.md`). Si el motor de decisión intenta SSH contra R8, **intentará la IP real** (172.29.129.118) y fallará (no hay credenciales reales) — eso es esperado, no un bug, hasta que se confirmen credenciales reales o se cambie `modo` a `simulado` a propósito para pruebas. |
| `MLARI_API_TOKEN` y credenciales de BD `mlari` | Generadas localmente, ya existen en `.env`. Son secretos internos de esta instalación, no hace falta pedírselos al usuario. |
| Ollama no está instalado en esta máquina | El proveedor (`app/llm/ollama_provider.py`) está implementado pero nunca se probó contra un Ollama real. Las pruebas pytest de LLM usan mocks (`tests/unit/test_llm_base.py`), no necesitan Ollama corriendo. La demo usa Gemini (`.env`: `LLM_PROVIDER=gemini`). |
| Lectura de series de Cacti | Por diseño, usa `rrdtool fetch` (`app/services/cacti_reader.py`), **nunca** conecta a la base de datos `cacti` directamente (para no duplicar sus credenciales en el `.env` nuevo). Esta función nunca se probó contra un `.rrd` real todavía. |
| GEMINI_API_KEY | Vive en la variable de entorno de usuario de Windows, **no** en `.env`. El código (`app/llm/gemini_provider.py`) la lee con `os.getenv`. Nunca la escribas en ningún archivo del repo. |

## 5. Bug ya corregido (para que no lo "redescubras" y pierdas tiempo)

`plugins/mlari/assistant.php` llamaba a `mlari_rol_actual()` (definida en
`lib/auth.php`) sin incluir ese archivo — solo incluía `lib/client.php`. Esto
causaba un error fatal no registrado (atrapado por el `catch(Throwable)`
genérico), y el usuario solo veía "No se pudo completar la consulta." **Ya
está corregido** (commit `a3d71c4`): se agregó `require_once __DIR__.'/lib/auth.php';`
antes de `require_once __DIR__.'/lib/assistant.php';`.

También se corrigió un bug de caché: `assets/assistant.js` mostraba
`data.devices_consulted`/`data.context_time`, campos que ya no existen en la
respuesta nueva (quedaba "undefined · undefined"). Se cambió a mostrar
`data.model` (el proveedor LLM), y se subió la versión en las URLs
(`?v=4`) en `setup.php` para forzar que el navegador baje el archivo nuevo.

## 6. Punch list — qué falta, por archivo, en orden de prioridad

### Prioridad ALTA (bloquea la demo de punta a punta)

1. **Probar `lab/simuladores/ssh_device_sim.py` con una conexión SSH real.**
   Nunca se conectó nadie a él en runtime. Es un servidor SSH con `paramiko`
   hecho a mano (no es una librería probada de SSH-server); es la pieza con
   más riesgo de tener un bug no descubierto, igual que pasó con
   `snmp_agent_sim.py` (que tenía 2 bugs reales). Prueba mínima:
   ```python
   from netmiko import ConnectHandler
   conn = ConnectHandler(device_type="cisco_ios", host="127.0.0.1", port=12201,
                          username="mlari", password="<SIM_SSH_PASSWORD de .env>")
   print(conn.send_command("show running-config"))
   ```
   Si falla, el bug está en `ssh_device_sim.py` (clase `Servidor`, función
   `_atender_cliente`) — revisa el manejo de PTY/shell request y el parseo de
   línea por línea, que nunca se ejecutó de verdad.

2. **Correr `app/recovery/decision_engine.py::decidir()` de punta a punta
   contra un elemento en modo `simulado`** (por ejemplo R7, no R8) una vez el
   punto 1 esté confirmado. Hoy solo está probado por unidad con mocks
   (`tests/unit/test_decision_engine.py`, que solo cubre el camino de
   "acción no autorizada" — nunca se probó el camino de éxito real con
   respaldo + SSH + verificación).

3. **Ejecutar `mlari-core/scripts/demo.py` de punta a punta.** Escrito, nunca
   ejecutado. Requiere que el punto 1 y 2 funcionen primero.

4. **Corregir el `FutureWarning` de pandas** en `app/ml/features.py` línea 15:
   `fillna(method="ffill")` está deprecado. Cambiar a `.ffill()`. Es cosmético
   pero fácil, hazlo de paso.

### Prioridad MEDIA

5. **Verificar las 18 pantallas PHP en un navegador real** con sesión de
   Cacti. Solo se verificó sintaxis (`php -l`), nunca el render real ni que
   los formularios (CSRF, roles) funcionen en la práctica. Pon especial
   atención a:
   - `plugins/mlari/laboratorio.php` y `exportacion.php` (usan JS/formularios
     con `get_nfilter_request_var` — confirma que los nombres de campo
     coinciden con lo que el HTML realmente envía).
   - `plugins/mlari/episodio.php` (tiene 5 formularios POST distintos en una
     página; confirma que cada botón solo dispara su propia acción).

6. **Revisar el diff grande en `scripts/ss_*.php`** (de la raíz, NO de
   `mlari-core`) — esto es anterior a esta sesión de construcción, señalado en
   `docs/AUDITORIA.md` sección 2, nunca resuelto. No lo tocó esta sesión.

7. **Capturas de pantalla** según `docs/PANTALLAS.md`, una vez el punto 5 esté
   confirmado.

### Prioridad BAJA

8. Exportación a Excel (`app/services/export.py::exportar_xlsx`) está escrita
   pero solo probada indirectamente (el test de export solo cubre CSV, ver
   `tests/unit/test_export.py`). Agregar un test para `.xlsx`.
9. `plugins/mikrotik/` tiene su propio `.git` anidado (clon superficial de
   terceros) — puede causar advertencias raras en `git status`/`git add`
   sobre esa carpeta. No es un bug de esta construcción, es preexistente.

## 7. Reglas que ya estaban vigentes y siguen vigentes

- No modificar `lib/`, `include/`, `install/`, `cli/`, `scripts/` (núcleo de
  Cacti) — todo lo nuevo va en `plugins/mlari`, `mlari-core`, `lab`, `db`,
  `docs`, `mlari-core/tests` y los `.bat` de la raíz.
- No inventar métricas ni resultados. Si no se ejecutó, dilo explícitamente
  (como se hizo en este documento y en `docs/AVANCE.md`).
- No subir `.env`, `include/config.php`, logs, backups `*.sql`, `*.zip`,
  `mlari-core/models_store/*` (ya están en `.gitignore`).
- Commits en formato `tipo(mlari): descripción corta`, cuerpo de 1-3 líneas
  explicando el por qué, sin listas de viñetas largas.

## 8. Dónde está todo lo demás

- `docs/AUDITORIA.md` — auditoría inicial del proyecto (antes de construir nada).
- `docs/AVANCE.md` — bitácora sprint por sprint con las decisiones y métricas
  reales de esta sesión (más detallado que este archivo en algunos puntos).
- `docs/ARQUITECTURA.md`, `INSTALACION.md`, `MANUAL_USUARIO.md`,
  `PANTALLAS.md` — documentación de producto, ya completa.
- Historial real de bugs encontrados y corregidos: commits `54ef181`,
  `a3d71c4`, `d3af4e3` en la rama `1.2.x`.

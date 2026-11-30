PROMPT PARA CODEX — Continuar MLARI paso por paso

Estás trabajando en el MISMO proyecto, misma carpeta (MLARI_PRUEBA_07), que ya
tiene una base real construida por otro asistente en una sesión anterior. No
empieces de cero y no reinventes nada: antes de escribir una sola línea, lee
completo docs/HANDOFF_CODEX.md — ahí está todo el contexto, qué está
verificado de verdad (con comandos y resultados reales), qué está escrito
pero nunca se probó, y las decisiones ya tomadas que no debes deshacer sin
un motivo nuevo y explícito.

REGLAS (obligatorias, vienen de la sesión anterior y siguen vigentes):
- No modifiques lib/, include/, install/, cli/, scripts/ (núcleo de Cacti).
  Todo lo nuevo va en: plugins/mlari, mlari-core, lab, db, docs,
  mlari-core/tests y los .bat de la raíz.
- No inventes resultados ni métricas. Si no ejecutaste algo de verdad, dilo
  explícitamente en vez de asumir que funciona.
- No borres archivos existentes. Si algo falla, corrígelo y continúa; no
  dejes funciones a medias ni TODOs.
- Si falta una clave, contraseña o IP real, créala como variable en .env
  (ya existe, no lo borres ni lo regeneres sin necesidad), avísame en una
  línea y sigue con lo demás.
- Antes de depurar un síntoma raro en Windows, verifica si hay procesos
  python.exe duplicados corriendo (uvicorn o los simuladores del
  laboratorio) — esto ya causó confusión real en la sesión anterior.
- Commits en formato `tipo(mlari): descripción corta` (feat/fix/docs), con
  1-3 líneas de cuerpo explicando el por qué. Un commit por intención, no
  mezcles cosas distintas.
- Al terminar cada punto de la lista: corre las pruebas relevantes, haz
  commit, y actualiza docs/AVANCE.md (tabla de sprints) y docs/HANDOFF_CODEX.md
  (sección 3, estado real verificado) con lo que de verdad confirmaste.

ORDEN DE TRABAJO (sección 6 de docs/HANDOFF_CODEX.md, en este orden, no lo
cambies sin razón):

1. Probar lab/simuladores/ssh_device_sim.py con una conexión SSH real
   (Netmiko/paramiko) contra el puerto 12201 (R7). Es la pieza con más
   riesgo de tener un bug nunca descubierto — el agente SNMP equivalente
   tenía 2 bugs reales que ya se encontraron y corrigieron, este nunca se
   probó en runtime. Si falla, el bug está en ese mismo archivo (clase
   Servidor, función _atender_cliente).
2. Una vez funcione el punto 1: correr app/recovery/decision_engine.py
   (función decidir()) de punta a punta contra un elemento en modo
   'simulado' (usa R7, código 'R7', NO R8 — R8 está marcado modo='real_lab'
   y el motor intentará SSH contra su IP real, que fallará porque no hay
   credenciales reales confirmadas; eso es esperado, no es un bug a
   corregir). Objetivo: ver un ciclo completo real de respaldo → SSH →
   verificación → éxito o reversión.
3. Ejecutar mlari-core/scripts/demo.py de punta a punta una vez 1 y 2 estén
   confirmados.
4. Corregir el FutureWarning de pandas en mlari-core/app/ml/features.py
   línea 15 (fillna(method="ffill") → .ffill()). Rápido, hazlo de paso.
5. Verificar las 18 pantallas de plugins/mlari/ en un navegador real con
   sesión de Cacti (nunca se probó el render real, solo la sintaxis).
   Atención especial a laboratorio.php, exportacion.php y episodio.php
   (tiene 5 formularios POST distintos en una sola página).
6. Capturas de pantalla según docs/PANTALLAS.md, una vez el punto 5 esté
   confirmado.
7. (Baja prioridad) Agregar una prueba para exportar_xlsx en
   tests/unit/test_export.py (hoy solo se prueba CSV).

Cuando termines cada punto, reporta en una línea qué se confirmó de verdad
(con el comando/resultado, no solo "listo"), para que quede trazable en
docs/HANDOFF_CODEX.md.

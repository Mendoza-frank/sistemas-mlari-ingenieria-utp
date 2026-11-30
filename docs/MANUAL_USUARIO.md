# Manual de usuario — MLARI

## Roles

| Rol | Puede |
|---|---|
| Investigador | Solo lectura de registros y exportación (CU-18) |
| Operador | Monitoreo, predicciones, alertas, episodios, ver diagnóstico, escalar |
| Técnico | Todo lo del Operador + atención, decisión/ejecución y cierre |
| Administrador | Todo, incluido catálogo, configuración y laboratorio |

Tu rol se calcula según los realms MLARI que Cacti te asignó
(`mlari`, `mlari_operador`, `mlari_tecnico`, `mlari_administrador`); pídele a
un administrador que te agregue al grupo correspondiente en
`Utilities → User Management`.

## Flujo típico de un episodio

1. **Resumen** (`index.php`): ves cuántos episodios están abiertos y el estado del colector.
2. **Monitoreo** (`monitoreo.php`): eliges un elemento y ves sus últimas muestras.
3. Si el modelo o el detector por umbrales marcan una falla probable, se crea
   un **episodio** y una **alerta** automáticamente (no hace falta crearlos a mano).
4. Entra a **Episodios → episodio.php**: ahí puedes pedir el **diagnóstico
   asistido (LLM)** (botón "Diagnóstico asistido"). El sistema nunca ejecuta
   nada por sí solo; solo te muestra hechos, hipótesis, limitaciones, la
   acción recomendada (si el catálogo la tiene autorizada) y su confianza.
5. Si tienes rol Técnico o Administrador, puedes pedir **"Ejecutar decisión"**:
   el motor valida la acción, hace un respaldo, ejecuta por SSH y verifica. Si
   falla, revierte solo. Si la acción no está autorizada o la confianza es
   baja, el episodio se **escala** en vez de ejecutar nada.
6. Un episodio escalado aparece en **Atención** (`atencion.php`) para que un
   técnico registre lo que hizo manualmente y luego lo **cierre** con causa y
   evidencia (el sistema no permite cerrar sin ambas).
7. **Exportación** (`exportacion.php`): descarga cualquier tabla en CSV o Excel.
8. **IA MLARI** (`asistente.php` o la barra inferior): preguntas en lenguaje
   natural, de solo lectura, sobre el estado observado.

## Laboratorio (solo Administrador)

En `laboratorio.php` ves el estado ICMP/SNMP/SSH real de los 10 elementos y
puedes **inyectar una falla** (con una fase de degradación previa, no un corte
instantáneo) sobre el gemelo simulado del elemento que elijas, y **restaurarlo**
después. Útil para la demo de punta a punta sin depender de EVE-NG.

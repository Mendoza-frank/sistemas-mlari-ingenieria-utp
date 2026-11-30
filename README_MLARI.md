# MLARI — Sistema inteligente de monitoreo con Machine Learning

Prototipo de tesis de Ingeniería de Sistemas (UTP): predicción temprana de
fallas en el servicio de Internet de Cable Milenio S.A.C., Lima.

Este README es el de la construcción Python/FastAPI/ML añadida sobre el
Cacti/MLARI ya existente. Para la parte de solo monitoreo (Cacti + branding
MLARI) ver el `README.md` de la raíz.

## Qué hay aquí

- `plugins/mlari/`: 18 pantallas PHP (panel de control) que hablan con...
- `mlari-core/`: API FastAPI con colector, ML (XGBoost), detector por
  umbrales, diagnóstico asistido por LLM (Ollama/Gemini) y motor de
  recuperación autorizada por SSH.
- `lab/`: inventario de los 10 elementos del laboratorio EVE-NG y sus
  gemelos simulados (SNMP + SSH), con inyector de fallas.
- `db/`: esquema de la base `mlari` (separada de `cacti`) y semillas.
- `docs/`: `AUDITORIA.md`, `AVANCE.md`, `ARQUITECTURA.md`, `INSTALACION.md`,
  `MANUAL_USUARIO.md`, `PANTALLAS.md`.
- `tests/` → en realidad `mlari-core/tests/` (ver nota en `ARQUITECTURA.md`).

## Instalación rápida (Windows)

Ver `docs/INSTALACION.md` para el detalle completo. Resumen:

```cmd
cd mlari-core
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
cd ..
copy .env.example .env   REM y completa los valores
mlari-core\.venv\Scripts\python mlari-core\scripts\init_db.py
start_mlari.bat
```

Luego abre `http://localhost/cacti/plugins/mlari/index.php` (sesión de Cacti)
y `http://127.0.0.1:8000/docs` (API).

## Estado real de avance

Ver `docs/AVANCE.md` para el detalle sprint por sprint, las métricas reales
del modelo entrenado y lo que falta. **No se reporta ningún porcentaje ni
métrica que no venga de una ejecución real registrada en ese archivo.**

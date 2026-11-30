# Instalación (Windows + XAMPP)

## 1. Requisitos ya cubiertos en esta copia

- XAMPP (Apache + MariaDB) con Cacti/MLARI ya instalado en `http://localhost/cacti/`.
- Python 3.11+ (`python --version`).
- RRDtool y Net-SNMP ya configurados en `Console → Settings → Paths` (ver `MLARI_ESTADO_INSTALACION.md`).

## 2. Entorno Python de `mlari-core`

```cmd
cd mlari-core
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
```

## 3. Variables de entorno

Copia `.env.example` a `.env` en la raíz del proyecto y completa:
- `MLARI_API_TOKEN`: cualquier cadena aleatoria larga (secreto interno PHP↔API).
- `DB_MLARI_*`: credenciales de la base `mlari` (créala con `mlari-core/scripts/init_db.py`).
- `SNMP_COMMUNITY`, `SSH_USER`, `SSH_PASSWORD`: solo si tienes credenciales reales
  de los equipos EVE-NG; si no, deja los valores de ejemplo y todo funcionará
  contra los gemelos simulados.
- `LLM_PROVIDER=ollama` (por defecto) o `gemini` (requiere `GEMINI_API_KEY`
  como variable de entorno de Windows, nunca en `.env`).

## 4. Base de datos

```cmd
mlari-core\.venv\Scripts\python mlari-core\scripts\init_db.py
```

Esto crea las 19 tablas y carga los 10 elementos y el catálogo de 11 acciones.

## 5. Dataset y modelo (opcional, para ver predicciones)

```cmd
mlari-core\.venv\Scripts\python mlari-core\scripts\generate_synthetic.py
mlari-core\.venv\Scripts\python mlari-core\scripts\train_model.py
```

## 6. Levantar todo

```cmd
start_mlari.bat
```

Esto abre `mlari-core` (FastAPI, puerto 8000) y el laboratorio simulado
(SNMP + SSH). Apache/MariaDB de XAMPP se inician por separado, como siempre.

- API y documentación: `http://127.0.0.1:8000/docs`
- Panel MLARI: `http://localhost/cacti/plugins/mlari/index.php`

Para detener: `stop_mlari.bat` (no toca XAMPP).

## 7. Ollama (opcional)

Si quieres probar el proveedor Ollama real (no solo con mocks en pytest),
instala [Ollama](https://ollama.com), ejecuta `ollama pull llama3.2:3b` y deja
`LLM_PROVIDER=ollama` en `.env`. No es necesario para la demo (que usa Gemini).

## 8. EVE-NG (opcional)

Solo se necesita si quieres reproducir el laboratorio virtual real. Mientras
tanto, `lab/start_lab.py` levanta gemelos simulados de los 8 equipos (2
enlaces WAN no tienen agente propio) para que todo el pipeline funcione sin
depender de la conectividad real del laboratorio.

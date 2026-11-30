-- MLARI — esquema de la base de datos "mlari" (separada de "cacti").
-- Convención: toda tabla tiene id, creado_en; las tablas de datos de campo
-- también tienen origen ENUM('REAL','LABORATORIO','SINTETICO').
-- No se borran registros operativos: los cierres/rectificaciones referencian
-- al registro original (ver columnas *_id de referencia).

SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

-- ---------------------------------------------------------------------------
-- 1. Inventario
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS elementos (
    id                  INT UNSIGNED NOT NULL AUTO_INCREMENT,
    codigo              VARCHAR(32)  NOT NULL,
    nombre              VARCHAR(128) NOT NULL,
    tipo                ENUM('router','switch','mikrotik','enlace_wan') NOT NULL,
    ip                  VARCHAR(45)  DEFAULT NULL,
    snmp_community_ref  VARCHAR(64)  DEFAULT NULL COMMENT 'nombre de variable de entorno, nunca el secreto',
    ssh_ref             VARCHAR(64)  DEFAULT NULL COMMENT 'nombre de variable de entorno, nunca el secreto',
    modo                ENUM('real_lab','simulado') NOT NULL DEFAULT 'simulado',
    activo              TINYINT(1)   NOT NULL DEFAULT 1,
    origen              ENUM('REAL','LABORATORIO','SINTETICO') NOT NULL DEFAULT 'LABORATORIO',
    cacti_host_id       INT UNSIGNED DEFAULT NULL COMMENT 'host.id en la BD cacti, si existe correspondencia',
    creado_en           DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    UNIQUE KEY uq_elementos_codigo (codigo)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ---------------------------------------------------------------------------
-- 2. Series de monitoreo y calidad de adquisición
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS mediciones (
    id               BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    elemento_id      INT UNSIGNED NOT NULL,
    ts               DATETIME(3) NOT NULL,
    latencia_ms      DECIMAL(10,3) DEFAULT NULL,
    perdida_pct      DECIMAL(5,2)  DEFAULT NULL,
    jitter_ms        DECIMAL(10,3) DEFAULT NULL,
    trafico_in_bps   BIGINT UNSIGNED DEFAULT NULL,
    trafico_out_bps  BIGINT UNSIGNED DEFAULT NULL,
    cpu_pct          DECIMAL(5,2)  DEFAULT NULL,
    disponibilidad   DECIMAL(5,2)  DEFAULT NULL,
    fuente           ENUM('snmp','icmp','cacti','csv') NOT NULL,
    origen           ENUM('REAL','LABORATORIO','SINTETICO') NOT NULL,
    creado_en        DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    KEY ix_mediciones_elemento_ts (elemento_id, ts),
    CONSTRAINT fk_mediciones_elemento FOREIGN KEY (elemento_id) REFERENCES elementos(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS fallos_adquisicion (
    id           BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    elemento_id  INT UNSIGNED NOT NULL,
    ts           DATETIME(3) NOT NULL,
    fuente       ENUM('snmp','icmp','cacti','csv') NOT NULL,
    error        VARCHAR(255) NOT NULL,
    creado_en    DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    KEY ix_fallos_elemento_ts (elemento_id, ts),
    CONSTRAINT fk_fallos_elemento FOREIGN KEY (elemento_id) REFERENCES elementos(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS ventanas (
    id               BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    elemento_id      INT UNSIGNED NOT NULL,
    inicio           DATETIME(3) NOT NULL,
    fin              DATETIME(3) NOT NULL,
    completitud_pct  DECIMAL(5,2) NOT NULL,
    apta             TINYINT(1) NOT NULL,
    motivo_rechazo   VARCHAR(255) DEFAULT NULL,
    creado_en        DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    KEY ix_ventanas_elemento_inicio (elemento_id, inicio),
    CONSTRAINT fk_ventanas_elemento FOREIGN KEY (elemento_id) REFERENCES elementos(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ---------------------------------------------------------------------------
-- 3. Modelos, predicciones y detector por umbrales
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS modelos (
    id                    INT UNSIGNED NOT NULL AUTO_INCREMENT,
    version               VARCHAR(32)  NOT NULL,
    algoritmo             VARCHAR(32)  NOT NULL DEFAULT 'xgboost',
    variables             JSON NOT NULL,
    horizonte_min         INT UNSIGNED NOT NULL,
    umbral                DECIMAL(5,4) NOT NULL,
    parametros            JSON NOT NULL,
    metricas_validacion   JSON NOT NULL,
    metricas_reservado    JSON NOT NULL,
    fecha_entrenamiento   DATETIME NOT NULL,
    datos_origen          ENUM('REAL','LABORATORIO','SINTETICO') NOT NULL,
    activo                TINYINT(1) NOT NULL DEFAULT 0,
    creado_en             DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    UNIQUE KEY uq_modelos_version (version)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS predicciones (
    id             BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    elemento_id    INT UNSIGNED NOT NULL,
    ventana_id     BIGINT UNSIGNED DEFAULT NULL,
    modelo_id      INT UNSIGNED NOT NULL,
    ts             DATETIME(3) NOT NULL,
    probabilidad   DECIMAL(6,5) DEFAULT NULL,
    umbral         DECIMAL(5,4) NOT NULL,
    horizonte_min  INT UNSIGNED NOT NULL,
    positiva       TINYINT(1) DEFAULT NULL,
    valida         TINYINT(1) NOT NULL DEFAULT 1 COMMENT '0 = abstención por datos no aptos',
    creado_en      DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    KEY ix_predicciones_elemento_ts (elemento_id, ts),
    CONSTRAINT fk_predicciones_elemento FOREIGN KEY (elemento_id) REFERENCES elementos(id),
    CONSTRAINT fk_predicciones_ventana FOREIGN KEY (ventana_id) REFERENCES ventanas(id),
    CONSTRAINT fk_predicciones_modelo FOREIGN KEY (modelo_id) REFERENCES modelos(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS detector_umbral (
    id           BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    elemento_id  INT UNSIGNED NOT NULL,
    ts           DATETIME(3) NOT NULL,
    regla        VARCHAR(64) NOT NULL,
    valor        DECIMAL(12,4) DEFAULT NULL,
    positiva     TINYINT(1) NOT NULL,
    creado_en    DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    KEY ix_umbral_elemento_ts (elemento_id, ts),
    CONSTRAINT fk_umbral_elemento FOREIGN KEY (elemento_id) REFERENCES elementos(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ---------------------------------------------------------------------------
-- 4. Episodios, alertas e incidentes
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS episodios (
    id                      BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    elemento_id             INT UNSIGNED NOT NULL,
    inicio                  DATETIME(3) NOT NULL,
    fin                     DATETIME(3) DEFAULT NULL,
    estado                  ENUM('abierto','diagnosticado','en_intervencion','verificado',
                                  'escalado','en_atencion','cerrado','no_evaluable') NOT NULL DEFAULT 'abierto',
    severidad               ENUM('baja','media','alta','critica') NOT NULL DEFAULT 'media',
    prediccion_inicial_id   BIGINT UNSIGNED DEFAULT NULL,
    resumen                 VARCHAR(500) DEFAULT NULL,
    creado_en               DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    KEY ix_episodios_elemento_estado (elemento_id, estado),
    CONSTRAINT fk_episodios_elemento FOREIGN KEY (elemento_id) REFERENCES elementos(id),
    CONSTRAINT fk_episodios_prediccion FOREIGN KEY (prediccion_inicial_id) REFERENCES predicciones(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS alertas (
    id               BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    episodio_id      BIGINT UNSIGNED NOT NULL,
    ts_emision       DATETIME(3) NOT NULL,
    detector         ENUM('ml','umbral') NOT NULL,
    horizonte_min    INT UNSIGNED DEFAULT NULL,
    anticipacion_min INT DEFAULT NULL COMMENT 'minutos entre la alerta y el inicio real del incidente, si se conoce',
    estado           ENUM('emitida','entregada','reconocida','descartada') NOT NULL DEFAULT 'emitida',
    creado_en        DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    KEY ix_alertas_episodio (episodio_id),
    CONSTRAINT fk_alertas_episodio FOREIGN KEY (episodio_id) REFERENCES episodios(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS incidentes (
    id           BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    elemento_id  INT UNSIGNED NOT NULL,
    inicio       DATETIME(3) NOT NULL,
    fin          DATETIME(3) DEFAULT NULL,
    tipo         VARCHAR(64) NOT NULL,
    con_alerta   TINYINT(1) NOT NULL DEFAULT 0,
    alerta_id    BIGINT UNSIGNED DEFAULT NULL,
    fuente       VARCHAR(64) NOT NULL DEFAULT 'colector',
    creado_en    DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    KEY ix_incidentes_elemento (elemento_id),
    CONSTRAINT fk_incidentes_elemento FOREIGN KEY (elemento_id) REFERENCES elementos(id),
    CONSTRAINT fk_incidentes_alerta FOREIGN KEY (alerta_id) REFERENCES alertas(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ---------------------------------------------------------------------------
-- 5. Diagnóstico asistido (LLM)
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS diagnosticos (
    id                      BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    episodio_id             BIGINT UNSIGNED NOT NULL,
    proveedor               VARCHAR(32) NOT NULL COMMENT 'ollama | gemini',
    modelo_llm              VARCHAR(64) NOT NULL,
    hechos                  JSON NOT NULL,
    hipotesis               JSON NOT NULL,
    limitaciones            JSON NOT NULL,
    accion_recomendada_id   INT UNSIGNED DEFAULT NULL,
    confianza               DECIMAL(5,4) NOT NULL,
    respuesta_cruda         TEXT NOT NULL,
    ts                      DATETIME(3) NOT NULL,
    creado_en               DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    KEY ix_diagnosticos_episodio (episodio_id),
    CONSTRAINT fk_diagnosticos_episodio FOREIGN KEY (episodio_id) REFERENCES episodios(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ---------------------------------------------------------------------------
-- 6. Catálogo de acciones, intervenciones, respaldo, verificación
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS catalogo_acciones (
    id                    INT UNSIGNED NOT NULL AUTO_INCREMENT,
    codigo                VARCHAR(48) NOT NULL,
    nombre                VARCHAR(128) NOT NULL,
    tipo_equipo           ENUM('router','switch','mikrotik','enlace_wan','generico') NOT NULL,
    plantilla_comandos    JSON NOT NULL,
    plantilla_reversion   JSON NOT NULL,
    precondiciones        JSON NOT NULL,
    verificacion          JSON NOT NULL,
    riesgo                ENUM('bajo','medio','alto') NOT NULL DEFAULT 'medio',
    autorizada            TINYINT(1) NOT NULL DEFAULT 0,
    max_reintentos        TINYINT UNSIGNED NOT NULL DEFAULT 2,
    creado_en             DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    UNIQUE KEY uq_catalogo_codigo (codigo)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

ALTER TABLE diagnosticos
    ADD CONSTRAINT fk_diagnosticos_accion FOREIGN KEY (accion_recomendada_id) REFERENCES catalogo_acciones(id);

CREATE TABLE IF NOT EXISTS intervenciones (
    id               BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    episodio_id      BIGINT UNSIGNED NOT NULL,
    accion_id        INT UNSIGNED NOT NULL,
    estado           ENUM('pendiente','bloqueada','ejecutando','exitosa','fallida','revertida','indeterminada')
                         NOT NULL DEFAULT 'pendiente',
    intento          TINYINT UNSIGNED NOT NULL DEFAULT 1,
    idempotency_key  VARCHAR(64) NOT NULL,
    iniciado_por     ENUM('motor','tecnico') NOT NULL DEFAULT 'motor',
    ts_inicio        DATETIME(3) DEFAULT NULL,
    ts_fin           DATETIME(3) DEFAULT NULL,
    salida           TEXT DEFAULT NULL,
    creado_en        DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    UNIQUE KEY uq_intervenciones_idempotency (idempotency_key),
    KEY ix_intervenciones_episodio (episodio_id),
    CONSTRAINT fk_intervenciones_episodio FOREIGN KEY (episodio_id) REFERENCES episodios(id),
    CONSTRAINT fk_intervenciones_accion FOREIGN KEY (accion_id) REFERENCES catalogo_acciones(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS respaldos (
    id              BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    intervencion_id BIGINT UNSIGNED NOT NULL,
    elemento_id     INT UNSIGNED NOT NULL,
    contenido       MEDIUMTEXT NOT NULL,
    hash            CHAR(64) NOT NULL COMMENT 'sha256 del contenido',
    ts              DATETIME(3) NOT NULL,
    creado_en       DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    KEY ix_respaldos_intervencion (intervencion_id),
    CONSTRAINT fk_respaldos_intervencion FOREIGN KEY (intervencion_id) REFERENCES intervenciones(id),
    CONSTRAINT fk_respaldos_elemento FOREIGN KEY (elemento_id) REFERENCES elementos(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS verificaciones (
    id              BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    intervencion_id BIGINT UNSIGNED NOT NULL,
    criterio        VARCHAR(64) NOT NULL,
    resultado       TINYINT(1) NOT NULL,
    valor           VARCHAR(255) DEFAULT NULL,
    ts              DATETIME(3) NOT NULL,
    creado_en       DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    KEY ix_verificaciones_intervencion (intervencion_id),
    CONSTRAINT fk_verificaciones_intervencion FOREIGN KEY (intervencion_id) REFERENCES intervenciones(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ---------------------------------------------------------------------------
-- 7. Atención, cierre
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS atenciones (
    id                 BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    episodio_id        BIGINT UNSIGNED NOT NULL,
    tecnico             VARCHAR(64) NOT NULL,
    nota               TEXT NOT NULL,
    acciones_manuales  TEXT DEFAULT NULL,
    ts                 DATETIME(3) NOT NULL,
    creado_en          DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    KEY ix_atenciones_episodio (episodio_id),
    CONSTRAINT fk_atenciones_episodio FOREIGN KEY (episodio_id) REFERENCES episodios(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS cierres (
    id          BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    episodio_id BIGINT UNSIGNED NOT NULL,
    usuario     VARCHAR(64) NOT NULL,
    causa       VARCHAR(255) NOT NULL,
    resolucion  TEXT NOT NULL,
    evidencias  JSON NOT NULL,
    ts          DATETIME(3) NOT NULL,
    creado_en   DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    UNIQUE KEY uq_cierres_episodio (episodio_id) COMMENT 'un episodio se cierra una sola vez',
    CONSTRAINT fk_cierres_episodio FOREIGN KEY (episodio_id) REFERENCES episodios(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ---------------------------------------------------------------------------
-- 8. Configuración y auditoría
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS configuracion (
    id         INT UNSIGNED NOT NULL AUTO_INCREMENT,
    clave      VARCHAR(64) NOT NULL,
    valor      VARCHAR(255) NOT NULL,
    creado_en  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    UNIQUE KEY uq_configuracion_clave (clave)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS auditoria (
    id         BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    ts         DATETIME(3) NOT NULL,
    usuario    VARCHAR(64) NOT NULL,
    rol        VARCHAR(32) NOT NULL,
    accion     VARCHAR(64) NOT NULL,
    entidad    VARCHAR(64) NOT NULL,
    entidad_id BIGINT UNSIGNED DEFAULT NULL,
    detalle    JSON DEFAULT NULL,
    creado_en  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    KEY ix_auditoria_entidad (entidad, entidad_id),
    KEY ix_auditoria_ts (ts)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

SET FOREIGN_KEY_CHECKS = 1;

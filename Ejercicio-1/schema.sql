-- ============================================================
--  MODELO DIMENSIONAL: ESQUEMA ESTRELLA
--  Base de datos: PostgreSQL
-- ============================================================

-- ------------------------------------------------------------
-- DIMENSIONES
-- ------------------------------------------------------------

CREATE TABLE dim_producto (
    producto_id     SERIAL          PRIMARY KEY,
    sku             VARCHAR(50)     NOT NULL UNIQUE,
    nombre          VARCHAR(255)    NOT NULL,
    categoria       VARCHAR(100),
    talla           VARCHAR(20)
);

-- ------------------------------------------------------------

CREATE TABLE dim_cliente (
    cliente_id      SERIAL          PRIMARY KEY,
    nombre          VARCHAR(255),
    email           VARCHAR(255),
    destinatario    VARCHAR(255)    -- nombre del receptor si difiere del comprador
);

-- ------------------------------------------------------------

CREATE TABLE dim_envio (
    envio_id            SERIAL          PRIMARY KEY,
    ship_service_level  VARCHAR(100),   -- e.g. 'Standard', 'Expedited'
    ship_state          VARCHAR(100),
    ciudad              VARCHAR(100),
    pais                VARCHAR(100)
);

-- ------------------------------------------------------------

CREATE TABLE dim_tiempo (
    tiempo_id       SERIAL      PRIMARY KEY,
    fecha           DATE        NOT NULL UNIQUE,
    dia             SMALLINT    NOT NULL CHECK (dia BETWEEN 1 AND 31),
    mes             SMALLINT    NOT NULL CHECK (mes BETWEEN 1 AND 12),
    trimestre       SMALLINT    NOT NULL CHECK (trimestre BETWEEN 1 AND 4),
    anio            SMALLINT    NOT NULL,
    semana_anio     SMALLINT    NOT NULL CHECK (semana_anio BETWEEN 1 AND 53)
);

-- ------------------------------------------------------------
-- TABLA DE HECHOS
-- ------------------------------------------------------------

CREATE TABLE fact_ventas (
    venta_id        SERIAL          PRIMARY KEY,

    -- Llaves foráneas
    producto_id     INT             NOT NULL REFERENCES dim_producto  (producto_id),
    cliente_id      INT             NOT NULL REFERENCES dim_cliente   (cliente_id),
    envio_id        INT             NOT NULL REFERENCES dim_envio     (envio_id),
    tiempo_id       INT             NOT NULL REFERENCES dim_tiempo    (tiempo_id),

    -- Métricas
    amount          DECIMAL(12,2)   NOT NULL DEFAULT 0,
    qty             INT             NOT NULL DEFAULT 1,
    ticket_promedio DECIMAL(12,2)   GENERATED ALWAYS AS (
                        CASE WHEN qty > 0 THEN amount / qty ELSE 0 END
                    ) STORED
);

-- ------------------------------------------------------------
-- ÍNDICES
-- ------------------------------------------------------------

-- Índice principal por fecha (via tiempo_id) para filtros temporales
--CREATE INDEX idx_fact_ventas_tiempo
--    ON fact_ventas (tiempo_id);

-- Índices adicionales recomendados para consultas frecuentes
-- CREATE INDEX idx_fact_ventas_producto
--    ON fact_ventas (producto_id);

--CREATE INDEX idx_fact_ventas_cliente
--    ON fact_ventas (cliente_id);

--CREATE INDEX idx_fact_ventas_envio
--    ON fact_ventas (envio_id);

-- Índice compuesto para dashboards de ventas por tiempo y producto
--CREATE INDEX idx_fact_ventas_tiempo_producto
--    ON fact_ventas (tiempo_id, producto_id);

-- Order ID en fact_ventas (clave natural para deduplicación en el pipeline)
ALTER TABLE fact_ventas
    ADD COLUMN order_id VARCHAR(50) UNIQUE;

-- Status de la orden en fact_ventas
ALTER TABLE fact_ventas
    ADD COLUMN status VARCHAR(50);

-- Flag B2B en fact_ventas
ALTER TABLE fact_ventas
    ADD COLUMN b2b BOOLEAN DEFAULT FALSE;

-- Canal de venta y fulfilment en dim_envio
ALTER TABLE dim_envio
    ADD COLUMN sales_channel VARCHAR(100),
    ADD COLUMN fulfilment     VARCHAR(100);
CREATE TABLE datos_pagina_mantis (
    id_registro SERIAL PRIMARY KEY,
    id_csv INT,
    contenido TEXT NOT NULL,
    fecha_extraccion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

select * from datos_pagina_mantis;

CREATE TABLE referencia_imagenes_nasa (
    id_referencia SERIAL PRIMARY KEY,
    ref_id_csv INT,
    nasa_id VARCHAR(100) NOT NULL,
    titulo_imagen_nasa VARCHAR(255),
    url_referencia_externa TEXT NOT NULL,
    ruta_imagen_descargada TEXT,
    fecha_extraccion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)

CREATE TABLE reporte_consolidado_nasa (
    id_consolidado SERIAL PRIMARY KEY,
    fecha_reporte DATE NOT NULL DEFAULT CURRENT_DATE,
    nasa_id VARCHAR(100) NOT NULL,
    titulo_mantis VARCHAR(255),
    fecha_creacion_nasa VARCHAR(50),
    centro_nasa VARCHAR(50),
    titulo_imagen_nasa VARCHAR(255),
    url_referencia_externa TEXT,
    ruta_imagen_descargada TEXT,
    estado_validacion VARCHAR(50) DEFAULT 'VALIDADO_OK',
    creado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
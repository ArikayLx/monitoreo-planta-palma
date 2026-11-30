import os
import sqlite3

SCHEMA_SQL = """
DROP TABLE IF EXISTS registro_auditoria;
DROP TABLE IF EXISTS zona_operativa;
DROP TABLE IF EXISTS personal;

CREATE TABLE personal (
    id_usuario TEXT PRIMARY KEY,
    nombre_completo TEXT NOT NULL,
    rol TEXT NOT NULL CHECK (rol IN ('OPERARIO', 'INSPECTOR_HSEQ'))
);

CREATE TABLE zona_operativa (
    zona_id INTEGER PRIMARY KEY,
    nombre_zona TEXT NOT NULL,
    umbral_principal TEXT NOT NULL
);

CREATE TABLE registro_auditoria (
    id_evento INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp TEXT NOT NULL,
    zona_id INTEGER NOT NULL,
    operario_id TEXT NOT NULL,
    inspector_id TEXT NOT NULL,
    estado_epp TEXT NOT NULL,
    estado_operativo TEXT NOT NULL,
    diagnostico TEXT NOT NULL,
    FOREIGN KEY (zona_id) REFERENCES zona_operativa(zona_id),
    FOREIGN KEY (operario_id) REFERENCES personal(id_usuario),
    FOREIGN KEY (inspector_id) REFERENCES personal(id_usuario)
);

INSERT INTO personal (id_usuario, nombre_completo, rol) VALUES
    ('op_carlos', 'Carlos Mendoza (Operario)', 'OPERARIO'),
    ('op_laura', 'Laura Quiñones (Operaria)', 'OPERARIO'),
    ('op_diego', 'Diego Castillo (Operario)', 'OPERARIO'),
    ('insp_nery', 'Nery Angulo (Inspector HSEQ)', 'INSPECTOR_HSEQ'),
    ('sup_andrea', 'Andrea Torres (Supervisora HSEQ)', 'INSPECTOR_HSEQ');

INSERT INTO zona_operativa (zona_id, nombre_zona, umbral_principal) VALUES
    (1, 'Zona 1 - Banda Transportadora (Recepción)', 'Proximidad >= 40 cm; Ruido <= 85 dB'),
    (2, 'Zona 2 - Extracción y Prensado', 'Presión <= 180 bar; Guarda = Cerrada'),
    (3, 'Zona 3 - Cocina y Esterilización', 'Temp <= 105 °C; CH4 < 1000 ppm; Vapor <= 3.5 bar'),
    (4, 'Zona 4 - Almacenamiento de Aceite Crudo', 'Nivel <= 90%; Temp 45-55 °C; Piso = Seco');

INSERT INTO registro_auditoria (timestamp, zona_id, operario_id, inspector_id, estado_epp, estado_operativo, diagnostico) VALUES
    ('2026-11-25 12:36:05', 1, 'op_carlos', 'insp_nery', 'VERDE', 'CRÍTICO', 'RIESGO DE ATRAPAMIENTO: Operario a 25.0 cm (< 40.0 cm). Paro de emergencia activado.'),
    ('2026-11-25 12:39:55', 2, 'op_laura', 'sup_andrea', 'VERDE', 'NORMAL', 'Operación hidráulica estable dentro de parámetros HSEQ.'),
    ('2026-11-25 12:39:55', 3, 'op_diego', 'insp_nery', 'VERDE', 'NORMAL', 'Temperatura, gas metano y presión de vapor en rango seguro.'),
    ('2026-11-25 12:39:55', 4, 'op_carlos', 'sup_andrea', 'VERDE', 'NORMAL', 'Nivel de llenado y temperatura de aceite estables; piso seco.');
"""

os.makedirs("datos", exist_ok=True)
with open("datos/schema.sql", "w", encoding="utf-8") as f:
    f.write(SCHEMA_SQL.strip() + "\n")

conn = sqlite3.connect("datos/hseq_planta.db")
conn.executescript(SCHEMA_SQL)
conn.commit()
conn.close()
print("Base de datos SQLite y schema.sql creados correctamente en datos/")

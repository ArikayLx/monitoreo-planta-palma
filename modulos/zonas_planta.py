"""
Módulo 2: Supervisión HSEQ y Control de Variables por Zona
Define entradas, umbrales de seguridad laboral y salidas de control para:
- Zona 1: Banda Transportadora
- Zona 2: Extracción / Prensado
- Zona 3: Cocina / Esterilización (incluye Gas Metano CH4)
- Zona 4: Almacenamiento de Aceite Crudo
"""

# Umbrales de Seguridad Laboral (HSEQ)
UMBRALES = {
    "Z1_PROX_MIN_CM": 40.0,
    "Z1_RUIDO_MAX_DB": 85.0,
    "Z2_PRESION_MAX_BAR": 180.0,
    "Z3_TEMP_MAX_C": 105.0,
    "Z3_METANO_MAX_PPM": 1000.0,
    "Z3_PRESION_MAX_BAR": 3.5,
    "Z4_NIVEL_MAX_PCT": 90.0,
    "Z4_TEMP_MIN_C": 45.0,
    "Z4_TEMP_MAX_C": 55.0,
}


def evaluar_zona_1_banda(proximidad_cm, ruido_db):
    """
    Zona 1: Banda Transportadora.
    Entradas: proximidad_cm (float), ruido_db (float)
    Salidas: estado, salidas_control (dict), alerta (str)
    """
    salidas = {
        "Motor_Banda": "ON",
        "Paro_Emergencia": "OFF",
        "Alerta_Auditiva": "OFF",
    }
    alertas = []

    if proximidad_cm < UMBRALES["Z1_PROX_MIN_CM"]:
        salidas["Motor_Banda"] = "OFF"
        salidas["Paro_Emergencia"] = "ON"
        alertas.append(f"RIESGO DE ATRAPAMIENTO: Operario a {proximidad_cm} cm (< {UMBRALES['Z1_PROX_MIN_CM']} cm).")

    if ruido_db > UMBRALES["Z1_RUIDO_MAX_DB"]:
        salidas["Alerta_Auditiva"] = "ON"
        alertas.append(f"RIESGO AUDITIVO: Ruido en {ruido_db} dB (> {UMBRALES['Z1_RUIDO_MAX_DB']} dB). Exigir doble protección.")

    estado = "CRÍTICO" if salidas["Paro_Emergencia"] == "ON" else ("PRECAUCIÓN" if alertas else "NORMAL")
    mensaje = " | ".join(alertas) if alertas else "Parámetros seguros en Banda Transportadora."
    return {"zona": "Zona 1 - Banda Transportadora", "estado": estado, "salidas": salidas, "mensaje": mensaje}


def evaluar_zona_2_extraccion(presion_prensa_bar, guarda_cerrada):
    """
    Zona 2: Extracción / Prensado de fruto.
    Entradas: presion_prensa_bar (float), guarda_cerrada (bool)
    Salidas: estado, salidas_control (dict), alerta (str)
    """
    salidas = {
        "Prensa_Hidraulica": "ON",
        "Valvula_Alivio": "OFF",
        "Bloqueo_Mecanico": "OFF",
    }
    alertas = []

    if not guarda_cerrada:
        salidas["Prensa_Hidraulica"] = "OFF"
        salidas["Bloqueo_Mecanico"] = "ON"
        alertas.append("RIESGO MECÁNICO: Guarda de seguridad abierta. Prensa bloqueada.")

    if presion_prensa_bar > UMBRALES["Z2_PRESION_MAX_BAR"]:
        salidas["Prensa_Hidraulica"] = "OFF"
        salidas["Valvula_Alivio"] = "ON"
        alertas.append(f"SOBREPRESIÓN HIDRÁULICA: {presion_prensa_bar} bar (> {UMBRALES['Z2_PRESION_MAX_BAR']} bar).")

    estado = "CRÍTICO" if alertas else "NORMAL"
    mensaje = " | ".join(alertas) if alertas else "Prensado operando dentro de límites seguros."
    return {"zona": "Zona 2 - Extracción y Prensado", "estado": estado, "salidas": salidas, "mensaje": mensaje}


def evaluar_zona_3_cocina(temp_c, gas_metano_ppm, presion_vapor_bar):
    """
    Zona 3: Cocina / Esterilización (Tablero de temperatura, vapor y gas metano).
    Entradas: temp_c (float), gas_metano_ppm (float), presion_vapor_bar (float)
    Salidas: estado, salidas_control (dict), alerta (str)
    """
    salidas = {
        "Suministro_Termico": "ON",
        "Extractores_Gases": "OFF",
        "Purga_Vapor": "OFF",
        "Alarma_Evacuacion": "OFF",
    }
    alertas = []

    if gas_metano_ppm >= UMBRALES["Z3_METANO_MAX_PPM"]:
        salidas["Suministro_Termico"] = "OFF"
        salidas["Extractores_Gases"] = "ON"
        salidas["Alarma_Evacuacion"] = "ON"
        alertas.append(f"PELIGRO DE EXPLOSIÓN/INTOXICACIÓN: Gas Metano (CH4) en {gas_metano_ppm} ppm (>= {UMBRALES['Z3_METANO_MAX_PPM']} ppm).")

    if temp_c > UMBRALES["Z3_TEMP_MAX_C"]:
        salidas["Suministro_Termico"] = "OFF"
        salidas["Extractores_Gases"] = "ON"
        alertas.append(f"RIESGO TÉRMICO EN TABLERO: Temperatura en {temp_c} °C (> {UMBRALES['Z3_TEMP_MAX_C']} °C).")

    if presion_vapor_bar > UMBRALES["Z3_PRESION_MAX_BAR"]:
        salidas["Purga_Vapor"] = "ON"
        alertas.append(f"SOBREPRESIÓN DE VAPOR: {presion_vapor_bar} bar (> {UMBRALES['Z3_PRESION_MAX_BAR']} bar).")

    estado = "CRÍTICO" if alertas else "NORMAL"
    mensaje = " | ".join(alertas) if alertas else "Tablero de cocina, vapor y atmósfera de metano seguros."
    return {"zona": "Zona 3 - Cocina y Esterilización", "estado": estado, "salidas": salidas, "mensaje": mensaje}


def evaluar_zona_4_almacenamiento(nivel_tanque_pct, temp_aceite_c, piso_seco):
    """
    Zona 4: Almacenamiento de Aceite Crudo.
    Entradas: nivel_tanque_pct (float), temp_aceite_c (float), piso_seco (bool)
    Salidas: estado, salidas_control (dict), alerta (str)
    """
    salidas = {
        "Valvula_Entrada_Aceite": "ABIERTA",
        "Serpentin_Termico": "MANTENIMIENTO",
        "Alerta_Derrame_Caida": "OFF",
    }
    alertas = []

    if nivel_tanque_pct > UMBRALES["Z4_NIVEL_MAX_PCT"]:
        salidas["Valvula_Entrada_Aceite"] = "CERRADA"
        alertas.append(f"RIESGO DE REBOSE: Nivel del tanque al {nivel_tanque_pct}% (> {UMBRALES['Z4_NIVEL_MAX_PCT']}%).")

    if temp_aceite_c > UMBRALES["Z4_TEMP_MAX_C"]:
        salidas["Serpentin_Termico"] = "ENFRIAMIENTO_ON"
        alertas.append(f"TEMPERATURA ALTA EN TANQUE: {temp_aceite_c} °C (> {UMBRALES['Z4_TEMP_MAX_C']} °C).")
    elif temp_aceite_c < UMBRALES["Z4_TEMP_MIN_C"]:
        salidas["Serpentin_Termico"] = "CALENTAMIENTO_ON"
        alertas.append(f"TEMPERATURA BAJA (VISCOSIDAD): {temp_aceite_c} °C (< {UMBRALES['Z4_TEMP_MIN_C']} °C).")

    if not piso_seco:
        salidas["Alerta_Derrame_Caida"] = "ON"
        alertas.append("RIESGO DE CAÍDA AL MISMO NIVEL: Piso húmedo/derrame detectado en área de tanques.")

    estado = "CRÍTICO" if salidas["Valvula_Entrada_Aceite"] == "CERRADA" or not piso_seco else ("PRECAUCIÓN" if alertas else "NORMAL")
    mensaje = " | ".join(alertas) if alertas else "Tanques de almacenamiento en nivel y temperatura óptimos."
    return {"zona": "Zona 4 - Almacenamiento de Aceite", "estado": estado, "salidas": salidas, "mensaje": mensaje}
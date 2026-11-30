"""
Módulo 1: Control de Acceso y Seguridad HSEQ
- Generación aleatoria (random) de contraseñas únicas por zona con vigencia de 24 horas.
- Validación de doble presencia obligatoria: Operario + Inspector/Supervisor HSEQ.
- Escáner / Semáforo de Vestimenta y Equipo de Protección Personal (EPP).
"""

import random
import string
from datetime import datetime, timedelta

# Base de datos simulada de personal autorizado en planta
PERSONAL_AUTORIZADO = {
    "operarios": {
        "op_carlos": "Carlos Mendoza (Operario)",
        "op_laura": "Laura Quiñones (Operaria)",
        "op_diego": "Diego Castillo (Operario)",
    },
    "inspectores": {
        "insp_nery": "Nery Angulo (Inspector HSEQ)",
        "sup_andrea": "Andrea Torres (Supervisora HSEQ)",
    },
}

NOMBRES_ZONAS = {
    1: "Zona 1 - Banda Transportadora (Recepción)",
    2: "Zona 2 - Extracción y Prensado",
    3: "Zona 3 - Cocina y Esterilización",
    4: "Zona 4 - Almacenamiento de Aceite Crudo",
}


def generar_claves_24h():
    """Genera una contraseña aleatoria de 6 caracteres por cada zona válida por 24 horas."""
    ahora = datetime.now()
    expiracion = ahora + timedelta(hours=24)
    caracteres = string.ascii_uppercase + string.digits
    claves = {}

    for zona_id in NOMBRES_ZONAS:
        clave = "".join(random.choices(caracteres, k=6))
        claves[zona_id] = {
            "clave": clave,
            "generada": ahora.strftime("%Y-%m-%d %H:%M:%S"),
            "expira": expiracion.strftime("%Y-%m-%d %H:%M:%S"),
            "expira_dt": expiracion,
        }
    return claves


def verificar_vigencia_clave(registro_clave):
    """Verifica que no hayan pasado las 24 horas de vigencia."""
    return datetime.now() < registro_clave["expira_dt"]


def evaluar_semaforo_epp(casco, guantes, botas, gafas):
    """
    Evalúa el escáner/checklist de vestimenta HSEQ (Semáforo de EPP).
    Retorna: (color_semaforo, acceso_permitido, detalle)
    """
    elementos = {
        "Casco dieléctrico": casco,
        "Guantes de seguridad": guantes,
        "Botas antideslizantes": botas,
        "Gafas de protección": gafas,
    }
    faltantes = [nombre for nombre, tiene in elementos.items() if not tiene]

    if len(faltantes) == 0:
        return "VERDE", True, "EPP completo. Personal apto para ingresar."
    elif len(faltantes) == 1 and "Gafas de protección" in faltantes:
        return (
            "AMARILLO",
            False,
            f"Advertencia: Falta elemento menor ({faltantes[0]}). Colóqueselo antes de ingresar.",
        )
    else:
        return (
            "ROJO",
            False,
            f"BLOQUEO HSEQ: Faltan EPP críticos ({', '.join(faltantes)}). Prohibido el ingreso.",
        )


def validar_acceso_zona(zona_id, claves_turno, user_op, user_insp, clave_ingresada, epp_tuple):
    """
    Valida todas las reglas de acceso HSEQ de una zona:
    1. Vigencia de 24 horas.
    2. Contraseña aleatoria correspondiente a la zona.
    3. Presencia simultánea de Operario e Inspector/Supervisor.
    4. Semáforo de vestimenta en VERDE.
    """
    registro_clave = claves_turno[zona_id]

    if not verificar_vigencia_clave(registro_clave):
        return False, "ACCESO DENEGADO: La contraseña de 24 horas expiró. Regenere las claves."

    if clave_ingresada.strip().upper() != registro_clave["clave"]:
        return False, f"ACCESO DENEGADO: Contraseña incorrecta para {NOMBRES_ZONAS[zona_id]}."

    if user_op not in PERSONAL_AUTORIZADO["operarios"]:
        return False, f"ACCESO DENEGADO: Usuario operario '{user_op}' no registrado."

    if user_insp not in PERSONAL_AUTORIZADO["inspectores"]:
        return False, f"ACCESO DENEGADO: Se requiere Inspector o Supervisor HSEQ autorizado ('{user_insp}' inválido)."

    casco, guantes, botas, gafas = epp_tuple
    color, epp_ok, mensaje_epp = evaluar_semaforo_epp(casco, guantes, botas, gafas)

    if not epp_ok:
        return False, f"SEMÁFORO [{color}] -> {mensaje_epp}"

    nombre_op = PERSONAL_AUTORIZADO["operarios"][user_op]
    nombre_insp = PERSONAL_AUTORIZADO["inspectores"][user_insp]
    return (
        True,
        f"ACCESO CONCEDIDO [{NOMBRES_ZONAS[zona_id]}] | Semáforo EPP: {color} | Operario: {nombre_op} | Supervisión: {nombre_insp}",
    )
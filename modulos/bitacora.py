"""
Módulo 3: Bitácora y Auditoría HSEQ
Registra todos los eventos de control de acceso, semáforo de vestimenta y respuestas de las 4 zonas.
"""

import os
from datetime import datetime

RUTA_BITACORA = os.path.join("resultados", "auditoria_hseq.txt")


def inicializar_bitacora():
    """Crea la carpeta resultados/ si no existe y abre una sesión de auditoría."""
    os.makedirs("resultados", exist_ok=True)
    marca = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(RUTA_BITACORA, "a", encoding="utf-8") as archivo:
        archivo.write(f"\n{'='*75}\n")
        archivo.write(f"NUEVA SESIÓN DE AUDITORÍA HSEQ - INICIO: {marca}\n")
        archivo.write(f"{'='*75}\n")


def registrar_evento_acceso(mensaje_acceso):
    """Guarda en disco cada intento exitoso o denegado de ingreso a una zona."""
    marca = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(RUTA_BITACORA, "a", encoding="utf-8") as archivo:
        archivo.write(f"[{marca}] [CONTROL DE ACCESO] {mensaje_acceso}\n")


def registrar_evaluacion_zona(resultado_zona):
    """Guarda las variables de salida y estado HSEQ de una zona evaluada."""
    marca = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    salidas_txt = ", ".join([f"{k}={v}" for k, v in resultado_zona["salidas"].items()])
    with open(RUTA_BITACORA, "a", encoding="utf-8") as archivo:
        archivo.write(
            f"[{marca}] [{resultado_zona['zona']}] ESTADO: {resultado_zona['estado']} | "
            f"DIAGNÓSTICO: {resultado_zona['mensaje']} | SALIDAS: [{salidas_txt}]\n"
        )
        
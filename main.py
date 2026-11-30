"""
SISTEMA INTEGRADO DE SEGURIDAD Y SALUD EN EL TRABAJO (HSEQ)
Planta Extractora de Aceite Crudo de Palma Africana
Autor: Nery Fabian Angulo Estacio
"""

import os
from modulos.control_acceso import (
    NOMBRES_ZONAS,
    PERSONAL_AUTORIZADO,
    generar_claves_24h,
    validar_acceso_zona,
)
from modulos.zonas_planta import (
    evaluar_zona_1_banda,
    evaluar_zona_2_extraccion,
    evaluar_zona_3_cocina,
    evaluar_zona_4_almacenamiento,
)
from modulos.bitacora import (
    inicializar_bitacora,
    registrar_evento_acceso,
    registrar_evaluacion_zona,
)


def mostrar_claves_turno(claves_turno):
    print("\n--- CONTRASEÑAS ALEATORIAS ASIGNADAS POR ZONA (VIGENCIA: 24 HORAS) ---")
    for zona_id, datos in claves_turno.items():
        print(
            f"  [{zona_id}] {NOMBRES_ZONAS[zona_id]} -> Clave: {datos['clave']} "
            f"(Expira: {datos['expira']})"
        )
    print("-" * 72)


def flujo_acceso_interactivo(claves_turno):
    print("\n=== CONTROL DE ACCESO Y SEMÁFORO DE VESTIMENTA (EPP) ===")
    for z_id, nombre in NOMBRES_ZONAS.items():
        print(f"  {z_id}. {nombre}")

    try:
        zona_id = int(input("\nSeleccione el número de zona (1-4): "))
        if zona_id not in NOMBRES_ZONAS:
            print("Zona no válida.")
            return
    except ValueError:
        print("Entrada inválida.")
        return

    print("\nUsuarios Operarios disponibles:", list(PERSONAL_AUTORIZADO["operarios"].keys()))
    user_op = input("Ingrese usuario del Operario: ").strip()

    print("Usuarios Inspectores/Supervisores disponibles:", list(PERSONAL_AUTORIZADO["inspectores"].keys()))
    user_insp = input("Ingrese usuario del Inspector/Supervisor HSEQ: ").strip()

    clave = input(f"Ingrese la contraseña de 24h para la Zona {zona_id}: ").strip()

    print("\n--- ESCÁNER / SEMÁFORO DE VESTIMENTA (s = Sí / n = No) ---")
    casco = input("¿Porta casco dieléctrico? (s/n): ").strip().lower() == "s"
    guantes = input("¿Porta guantes de seguridad? (s/n): ").strip().lower() == "s"
    botas = input("¿Porta botas antideslizantes? (s/n): ").strip().lower() == "s"
    gafas = input("¿Porta gafas de protección? (s/n): ").strip().lower() == "s"

    permitido, mensaje = validar_acceso_zona(
        zona_id, claves_turno, user_op, user_insp, clave, (casco, guantes, botas, gafas)
    )
    print(f"\n>>> {mensaje}")
    registrar_evento_acceso(mensaje)

    if permitido:
        evaluar_zona_manual(zona_id)


def evaluar_zona_manual(zona_id):
    print(f"\n--- MONITOREO EN VIVO: {NOMBRES_ZONAS[zona_id]} ---")
    try:
        if zona_id == 1:
            prox = float(input("Distancia sensor de proximidad (cm) [Umbral >= 40]: "))
            ruido = float(input("Nivel de ruido ambiental (dB) [Umbral <= 85]: "))
            res = evaluar_zona_1_banda(prox, ruido)
        elif zona_id == 2:
            presion = float(input("Presión hidráulica de prensa (bar) [Umbral <= 180]: "))
            guarda = input("¿Guarda física de seguridad cerrada? (s/n): ").strip().lower() == "s"
            res = evaluar_zona_2_extraccion(presion, guarda)
        elif zona_id == 3:
            temp = float(input("Temperatura tablero de cocina (°C) [Umbral <= 105]: "))
            metano = float(input("Concentración Gas Metano CH4 (ppm) [Umbral < 1000]: "))
            vapor = float(input("Presión de vapor (bar) [Umbral <= 3.5]: "))
            res = evaluar_zona_3_cocina(temp, metano, vapor)
        elif zona_id == 4:
            nivel = float(input("Nivel de llenado del tanque (%) [Umbral <= 90]: "))
            temp = float(input("Temperatura de aceite almacenado (°C) [Rango 45-55]: "))
            piso = input("¿Piso seco y libre de derrames? (s/n): ").strip().lower() == "s"
            res = evaluar_zona_4_almacenamiento(nivel, temp, piso)

        print(f"\n[ESTADO]: {res['estado']}")
        print(f"[DIAGNÓSTICO]: {res['mensaje']}")
        print(f"[VARIABLES DE SALIDA / ACTUADORES]: {res['salidas']}")
        registrar_evaluacion_zona(res)
    except ValueError:
        print("Error: Debe ingresar valores numéricos válidos.")


def ejecutar_simulacion_archivo(claves_turno):
    ruta_datos = os.path.join("datos", "sensores_zonas.txt")
    if not os.path.exists(ruta_datos):
        print(f"No se encontró el archivo {ruta_datos}")
        return

    print("\n=== EJECUTANDO SIMULACIÓN AUTOMÁTICA DE LAS 4 ZONAS ===")
    with open(ruta_datos, "r", encoding="utf-8") as f:
        for linea in f:
            linea = linea.strip()
            if not linea or linea.startswith("#"):
                continue
            partes = [float(x) for x in linea.split(",")]
            zona_id = int(partes[0])

            # Autenticación automática de turno para la simulación
            clave_valida = claves_turno[zona_id]["clave"]
            ok, msg_acceso = validar_acceso_zona(
                zona_id, claves_turno, "op_carlos", "insp_nery", clave_valida, (True, True, True, True)
            )
            registrar_evento_acceso(msg_acceso)

            if ok:
                if zona_id == 1:
                    res = evaluar_zona_1_banda(partes[1], partes[2])
                elif zona_id == 2:
                    res = evaluar_zona_2_extraccion(partes[1], bool(int(partes[2])))
                elif zona_id == 3:
                    res = evaluar_zona_3_cocina(partes[1], partes[2], partes[3])
                elif zona_id == 4:
                    res = evaluar_zona_4_almacenamiento(partes[1], partes[2], bool(int(partes[3])))

                print(f"[{res['zona']}] -> {res['estado']}: {res['mensaje']}")
                print(f"   Salidas: {res['salidas']}")
                registrar_evaluacion_zona(res)

    print("\nAuditoría guardada en: resultados/auditoria_hseq.txt")


def main():
    inicializar_bitacora()
    claves_turno = generar_claves_24h()

    while True:
        print("\n" + "=" * 72)
        print("  SISTEMA HSEQ - SEGURIDAD Y SALUD EN EL TRABAJO (PLANTA DE PALMA)")
        print("=" * 72)
        print("1. Ver contraseñas aleatorias vigentes por zona (ciclo 24h)")
        print("2. Regenerar contraseñas aleatorias (simular nuevo ciclo de 24h)")
        print("3. Ingresar a una Zona (Control Acceso + Semáforo EPP + Variables)")
        print("4. Ejecutar simulación completa desde archivo (datos/sensores_zonas.txt)")
        print("5. Salir")

        opcion = input("\nSeleccione una opción (1-5): ").strip()

        if opcion == "1":
            mostrar_claves_turno(claves_turno)
        elif opcion == "2":
            claves_turno = generar_claves_24h()
            print("\n>>> Nuevas contraseñas aleatorias generadas para las próximas 24 horas.")
            mostrar_claves_turno(claves_turno)
        elif opcion == "3":
            flujo_acceso_interactivo(claves_turno)
        elif opcion == "4":
            ejecutar_simulacion_archivo(claves_turno)
        elif opcion == "5":
            print("Cerrando sistema HSEQ. Auditoría guardada en resultados/auditoria_hseq.txt.")
            break
        else:
            print("Opción no válida. Intente de nuevo.")


if __name__ == "__main__":
    main()
    
# Sistema Integrado de Seguridad y Salud en el Trabajo (HSEQ)
**Planta Extractora de Aceite Crudo de Palma Africana (*Elaeis guineensis*)**

Sistema modular en Python orientado a la prevención de riesgos laborales, control de acceso biométrico/dinámico y supervisión automatizada de variables críticas en cuatro zonas operativas de extracción de aceite de palma.

## Arquitectura Modular del Proyecto

```text
monitoreo-planta-palma/
├── modulos/
│   ├── __init__.py          # Inicialización del paquete modular HSEQ
│   ├── control_acceso.py    # Claves aleatorias (24h), validación Operario + Inspector y Semáforo EPP
│   ├── zonas_planta.py      # Lógica de control (entradas -> umbrales HSEQ -> salidas) por zona
│   └── bitacora.py          # Registro cronológico de auditoría en disco
├── datos/
│   └── sensores_zonas.txt   # Dataset de pruebas de las 4 zonas operativas
├── resultados/
│   └── auditoria_hseq.txt   # Bitácora generada automáticamente por el sistema
├── documentacion/           # SRS, Manual Técnico, Manual de Usuario y Acta (Normas APA 7)
├── main.py                  # Controlador principal e interfaz interactiva de consola
├── requirements.txt         # Dependencias del entorno (100% librería estándar de Python)
└── README.md                # Documentación general del repositorio

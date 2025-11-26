"""
Script para generar un PDF con la documentación completa del proyecto
"""

from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle, Preformatted
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from datetime import datetime
import os


def create_project_pdf():
    """Crea un PDF con toda la documentación del proyecto."""
    
    # Crear el documento
    filename = "Documentacion_Proyecto_Simulador_Procesos.pdf"
    doc = SimpleDocTemplate(filename, pagesize=A4,
                          rightMargin=72, leftMargin=72,
                          topMargin=72, bottomMargin=18)
    
    # Contenedor para el contenido
    story = []
    
    # Estilos
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#1a237e'),
        spaceAfter=30,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    )
    
    heading1_style = ParagraphStyle(
        'CustomHeading1',
        parent=styles['Heading1'],
        fontSize=16,
        textColor=colors.HexColor('#283593'),
        spaceAfter=12,
        spaceBefore=12,
        fontName='Helvetica-Bold'
    )
    
    heading2_style = ParagraphStyle(
        'CustomHeading2',
        parent=styles['Heading2'],
        fontSize=14,
        textColor=colors.HexColor('#3949ab'),
        spaceAfter=8,
        spaceBefore=8,
        fontName='Helvetica-Bold'
    )
    
    normal_style = ParagraphStyle(
        'CustomNormal',
        parent=styles['Normal'],
        fontSize=11,
        alignment=TA_JUSTIFY,
        spaceAfter=6
    )
    
    code_style = ParagraphStyle(
        'CodeStyle',
        parent=styles['Code'],
        fontSize=9,
        fontName='Courier',
        leftIndent=20,
        rightIndent=20,
        spaceAfter=10
    )
    
    # PORTADA
    story.append(Spacer(1, 2*inch))
    story.append(Paragraph("SIMULADOR GRÁFICO DEL CICLO DE VIDA DE PROCESOS", title_style))
    story.append(Spacer(1, 0.5*inch))
    story.append(Paragraph("Sistema Operativo - Simulación de Planificación de Procesos", 
                          ParagraphStyle('Subtitle', parent=styles['Normal'], fontSize=14, 
                                        alignment=TA_CENTER, textColor=colors.grey)))
    story.append(Spacer(1, 1*inch))
    story.append(Paragraph(f"Fecha: {datetime.now().strftime('%d/%m/%Y')}", 
                          ParagraphStyle('Date', parent=styles['Normal'], 
                                        alignment=TA_CENTER, fontSize=12)))
    story.append(PageBreak())
    
    # 1. DESCRIPCIÓN DEL PROYECTO
    story.append(Paragraph("1. DESCRIPCIÓN DEL PROYECTO", heading1_style))
    story.append(Paragraph(
        "Este proyecto implementa un simulador gráfico completo del ciclo de vida de procesos "
        "en un sistema operativo. El simulador permite visualizar en tiempo real cómo los procesos "
        "se ejecutan, bloquean, desbloquean y terminan en un sistema multiprocesador con dos CPUs.",
        normal_style))
    story.append(Spacer(1, 0.2*inch))
    story.append(Paragraph("<b>Características principales:</b>", heading2_style))
    story.append(Paragraph("• Simulación de procesos con ciclo de vida completo (Nuevo → Listo → Ejecución → Bloqueado → Terminado)", normal_style))
    story.append(Paragraph("• Sistema multiprocesador con 2 CPUs independientes", normal_style))
    story.append(Paragraph("• Múltiples algoritmos de planificación (Prioridad Preemptiva y Round Robin)", normal_style))
    story.append(Paragraph("• Interfaz gráfica intuitiva con visualización en tiempo real", normal_style))
    story.append(Paragraph("• Simulación de bloqueos por I/O", normal_style))
    story.append(Paragraph("• Log detallado de eventos del sistema", normal_style))
    story.append(Paragraph("• Control de velocidad de simulación", normal_style))
    story.append(PageBreak())
    
    # 2. ARQUITECTURA DEL SISTEMA
    story.append(Paragraph("2. ARQUITECTURA DEL SISTEMA", heading1_style))
    story.append(Paragraph(
        "El sistema está diseñado con una arquitectura modular que separa claramente las "
        "responsabilidades de cada componente:",
        normal_style))
    story.append(Spacer(1, 0.2*inch))
    
    # Tabla de componentes
    components_data = [
        ['Componente', 'Descripción', 'Archivo'],
        ['Process', 'Representa un proceso con su ciclo de vida completo', 'process.py'],
        ['CPU', 'Núcleo de procesador que ejecuta procesos', 'cpu.py'],
        ['Scheduler', 'Planificador que asigna procesos a CPUs', 'scheduler.py'],
        ['ProcessSimulator', 'Ventana principal y coordinador del sistema', 'main.py'],
        ['UI Components', 'Componentes reutilizables de la interfaz gráfica', 'ui_components.py'],
    ]
    
    components_table = Table(components_data, colWidths=[1.5*inch, 3.5*inch, 1.5*inch])
    components_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3949ab')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('FONTSIZE', (0, 1), (-1, -1), 9),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
    ]))
    story.append(components_table)
    story.append(PageBreak())
    
    # 3. CICLO DE VIDA DE PROCESOS
    story.append(Paragraph("3. CICLO DE VIDA DE PROCESOS", heading1_style))
    story.append(Paragraph(
        "Los procesos en el sistema pueden encontrarse en uno de los siguientes estados:",
        normal_style))
    story.append(Spacer(1, 0.2*inch))
    
    states_data = [
        ['Estado', 'Descripción'],
        ['Nuevo (NEW)', 'Proceso recién creado, aún no admitido al sistema'],
        ['Listo (READY)', 'Proceso listo para ejecutarse, esperando asignación de CPU'],
        ['En Ejecución (RUNNING)', 'Proceso actualmente ejecutándose en un CPU'],
        ['Bloqueado (BLOCKED)', 'Proceso esperando por una operación de I/O'],
        ['Terminado (TERMINATED)', 'Proceso que ha completado su ejecución'],
    ]
    
    states_table = Table(states_data, colWidths=[2*inch, 4.5*inch])
    states_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3949ab')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 11),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('FONTSIZE', (0, 1), (-1, -1), 10),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
    ]))
    story.append(states_table)
    story.append(Spacer(1, 0.3*inch))
    
    story.append(Paragraph("<b>Transiciones de Estado:</b>", heading2_style))
    story.append(Paragraph("• NEW → READY: Cuando el proceso es admitido al sistema", normal_style))
    story.append(Paragraph("• READY → RUNNING: Cuando el scheduler asigna el proceso a un CPU", normal_style))
    story.append(Paragraph("• RUNNING → READY: Cuando el proceso es preemptado", normal_style))
    story.append(Paragraph("• RUNNING → BLOCKED: Cuando el proceso requiere I/O", normal_style))
    story.append(Paragraph("• BLOCKED → READY: Cuando se completa la operación de I/O", normal_style))
    story.append(Paragraph("• RUNNING → TERMINATED: Cuando el proceso completa su ejecución", normal_style))
    story.append(PageBreak())
    
    # 4. ALGORITMOS DE PLANIFICACIÓN
    story.append(Paragraph("4. ALGORITMOS DE PLANIFICACIÓN", heading1_style))
    story.append(Paragraph(
        "El sistema soporta dos algoritmos de planificación diferentes:",
        normal_style))
    story.append(Spacer(1, 0.2*inch))
    
    story.append(Paragraph("<b>4.1 Prioridad Preemptiva</b>", heading2_style))
    story.append(Paragraph(
        "Los procesos se ordenan por prioridad (menor número = mayor prioridad). "
        "Si un proceso de mayor prioridad llega a la cola de listos mientras otro proceso "
        "de menor prioridad está ejecutándose, el proceso actual es preemptado y el nuevo "
        "proceso toma su lugar.",
        normal_style))
    story.append(Spacer(1, 0.2*inch))
    
    story.append(Paragraph("<b>4.2 Round Robin</b>", heading2_style))
    story.append(Paragraph(
        "Los procesos se ejecutan en orden FIFO (First In, First Out) con un quantum de tiempo. "
        "Cada proceso recibe un tiempo máximo de ejecución (quantum). Si el proceso no termina "
        "en ese tiempo, es preemptado y vuelve a la cola de listos, y el siguiente proceso toma su lugar.",
        normal_style))
    story.append(PageBreak())
    
    # 5. ESTRUCTURA DE ARCHIVOS
    story.append(Paragraph("5. ESTRUCTURA DE ARCHIVOS DEL PROYECTO", heading1_style))
    
    files_data = [
        ['Archivo', 'Líneas', 'Descripción'],
        ['main.py', '348', 'Ventana principal y coordinador del simulador'],
        ['process.py', '211', 'Clase Process y estados de procesos'],
        ['cpu.py', '107', 'Clase CPU para ejecución de procesos'],
        ['scheduler.py', '248', 'Planificador con algoritmos de planificación'],
        ['ui_components.py', '261', 'Componentes reutilizables de la interfaz gráfica'],
        ['requirements.txt', '1', 'Dependencias del proyecto (PyQt5)'],
    ]
    
    files_table = Table(files_data, colWidths=[2*inch, 1*inch, 3.5*inch])
    files_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3949ab')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('FONTSIZE', (0, 1), (-1, -1), 9),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
    ]))
    story.append(files_table)
    story.append(Spacer(1, 0.3*inch))
    
    story.append(Paragraph("<b>Total de líneas de código:</b> ~1,175 líneas", normal_style))
    story.append(PageBreak())
    
    # 6. COMPONENTES PRINCIPALES
    story.append(Paragraph("6. COMPONENTES PRINCIPALES", heading1_style))
    
    story.append(Paragraph("<b>6.1 Clase Process (process.py)</b>", heading2_style))
    story.append(Paragraph(
        "Representa un proceso en el sistema operativo. Utiliza dataclasses para una definición "
        "limpia y mantiene un historial completo de todas las transiciones de estado.",
        normal_style))
    story.append(Spacer(1, 0.1*inch))
    story.append(Paragraph("<b>Atributos principales:</b>", normal_style))
    story.append(Paragraph("• pid: Identificador único del proceso", normal_style))
    story.append(Paragraph("• priority: Prioridad (menor = mayor prioridad)", normal_style))
    story.append(Paragraph("• total_time: Tiempo total de ejecución requerido", normal_style))
    story.append(Paragraph("• remaining_time: Tiempo restante de ejecución", normal_style))
    story.append(Paragraph("• state: Estado actual del proceso", normal_style))
    story.append(Paragraph("• history: Historial de transiciones de estado", normal_style))
    story.append(Paragraph("• blocked_cycles: Ciclos restantes en estado bloqueado", normal_style))
    story.append(Paragraph("• cpu_id: ID del CPU que ejecuta el proceso", normal_style))
    story.append(Spacer(1, 0.2*inch))
    
    story.append(Paragraph("<b>6.2 Clase CPU (cpu.py)</b>", heading2_style))
    story.append(Paragraph(
        "Representa un núcleo de procesador. Cada CPU puede ejecutar un proceso a la vez. "
        "El sistema simula dos CPUs independientes (CPU0 y CPU1).",
        normal_style))
    story.append(Spacer(1, 0.1*inch))
    story.append(Paragraph("<b>Métodos principales:</b>", normal_style))
    story.append(Paragraph("• assign_process(process): Asigna un proceso al CPU", normal_style))
    story.append(Paragraph("• execute_tick(tick): Ejecuta un ciclo del proceso actual", normal_style))
    story.append(Paragraph("• release_process(): Libera el proceso del CPU", normal_style))
    story.append(Paragraph("• is_idle(): Verifica si el CPU está ocioso", normal_style))
    story.append(Spacer(1, 0.2*inch))
    
    story.append(Paragraph("<b>6.3 Clase Scheduler (scheduler.py)</b>", heading2_style))
    story.append(Paragraph(
        "Gestiona la planificación de procesos y mantiene las colas de procesos listos, "
        "bloqueados y terminados. Implementa los algoritmos de planificación.",
        normal_style))
    story.append(Spacer(1, 0.1*inch))
    story.append(Paragraph("<b>Colas gestionadas:</b>", normal_style))
    story.append(Paragraph("• ready_queue: Procesos listos para ejecutar", normal_style))
    story.append(Paragraph("• blocked_queue: Procesos bloqueados por I/O", normal_style))
    story.append(Paragraph("• finished_processes: Procesos que han terminado", normal_style))
    story.append(Spacer(1, 0.2*inch))
    
    story.append(Paragraph("<b>6.4 Clase ProcessSimulator (main.py)</b>", heading2_style))
    story.append(Paragraph(
        "Ventana principal de la aplicación que coordina todos los componentes y maneja "
        "la interfaz gráfica. Refactorizada para ser más modular y mantenible.",
        normal_style))
    story.append(Spacer(1, 0.1*inch))
    story.append(Paragraph("<b>Funcionalidades principales:</b>", normal_style))
    story.append(Paragraph("• Iniciar/Pausar/Reiniciar simulación", normal_style))
    story.append(Paragraph("• Ejecutar ticks manuales o automáticos", normal_style))
    story.append(Paragraph("• Cambiar algoritmo de planificación en tiempo real", normal_style))
    story.append(Paragraph("• Ajustar velocidad de simulación", normal_style))
    story.append(Paragraph("• Visualizar estado de procesos, CPUs y colas", normal_style))
    story.append(PageBreak())
    
    # 7. INTERFAZ GRÁFICA
    story.append(Paragraph("7. INTERFAZ GRÁFICA", heading1_style))
    story.append(Paragraph(
        "La interfaz gráfica está dividida en varios paneles para una visualización clara:",
        normal_style))
    story.append(Spacer(1, 0.2*inch))
    
    story.append(Paragraph("<b>7.1 Panel de Control</b>", heading2_style))
    story.append(Paragraph("Contiene los controles principales de la simulación:", normal_style))
    story.append(Paragraph("• Botón Iniciar: Inicia la simulación automática", normal_style))
    story.append(Paragraph("• Botón Pausar: Pausa la simulación en curso", normal_style))
    story.append(Paragraph("• Botón Tick Manual: Ejecuta un ciclo manualmente", normal_style))
    story.append(Paragraph("• Botón Reiniciar: Reinicia toda la simulación", normal_style))
    story.append(Paragraph("• Selector de Algoritmo: Cambia entre Prioridad Preemptiva y Round Robin", normal_style))
    story.append(Paragraph("• Control de Quantum: Ajusta el quantum para Round Robin (1-10)", normal_style))
    story.append(Paragraph("• Control de Velocidad: Ajusta la velocidad de simulación (100-5000 ms)", normal_style))
    story.append(Spacer(1, 0.2*inch))
    
    story.append(Paragraph("<b>7.2 Tabla de Procesos</b>", heading2_style))
    story.append(Paragraph(
        "Muestra información detallada de todos los procesos: PID, Prioridad, Estado, "
        "Tiempo Total, Tiempo Restante, Tiempo Ejecutado y CPU asignado. Los estados se "
        "muestran con colores diferentes para fácil identificación.",
        normal_style))
    story.append(Spacer(1, 0.2*inch))
    
    story.append(Paragraph("<b>7.3 Paneles de CPU</b>", heading2_style))
    story.append(Paragraph(
        "Muestra el estado de cada CPU (CPU0 y CPU1) con información del proceso que está "
        "ejecutando, incluyendo PID, tiempo restante y prioridad.",
        normal_style))
    story.append(Spacer(1, 0.2*inch))
    
    story.append(Paragraph("<b>7.4 Colas de Procesos</b>", heading2_style))
    story.append(Paragraph("• Cola de Listos: Muestra procesos listos para ejecutar", normal_style))
    story.append(Paragraph("• Cola de Bloqueados: Muestra procesos bloqueados por I/O", normal_style))
    story.append(Spacer(1, 0.2*inch))
    
    story.append(Paragraph("<b>7.5 Log de Eventos</b>", heading2_style))
    story.append(Paragraph(
        "Registro detallado de todos los eventos del sistema: asignaciones de procesos, "
        "bloqueos, desbloqueos, terminaciones, preempciones, etc.",
        normal_style))
    story.append(Spacer(1, 0.2*inch))
    
    story.append(Paragraph("<b>7.6 Panel de Estado</b>", heading2_style))
    story.append(Paragraph(
        "Muestra información general: ciclo actual, algoritmo en uso y estadísticas "
        "(procesos listos, bloqueados y terminados).",
        normal_style))
    story.append(PageBreak())
    
    # 8. FUNCIONALIDADES DEL SISTEMA
    story.append(Paragraph("8. FUNCIONALIDADES DEL SISTEMA", heading1_style))
    
    story.append(Paragraph("<b>8.1 Simulación de Bloqueos por I/O</b>", heading2_style))
    story.append(Paragraph(
        "Los procesos se bloquean automáticamente cada 3 ciclos de ejecución para simular "
        "operaciones de I/O. El bloqueo dura 3 ciclos, después de los cuales el proceso "
        "vuelve a la cola de listos.",
        normal_style))
    story.append(Spacer(1, 0.2*inch))
    
    story.append(Paragraph("<b>8.2 Preempción</b>", heading2_style))
    story.append(Paragraph(
        "El sistema soporta preempción en ambos algoritmos:",
        normal_style))
    story.append(Paragraph("• Prioridad Preemptiva: Preempción cuando llega un proceso de mayor prioridad", normal_style))
    story.append(Paragraph("• Round Robin: Preempción cuando se agota el quantum", normal_style))
    story.append(Spacer(1, 0.2*inch))
    
    story.append(Paragraph("<b>8.3 Ejecución de Ticks</b>", heading2_style))
    story.append(Paragraph(
        "Cada tick (ciclo) del sistema ejecuta las siguientes operaciones en orden:",
        normal_style))
    story.append(Paragraph("1. Procesar desbloqueos de procesos en la cola de bloqueados", normal_style))
    story.append(Paragraph("2. Ejecutar un ciclo en cada CPU activo", normal_style))
    story.append(Paragraph("3. Verificar y corregir estados de procesos en CPUs", normal_style))
    story.append(Paragraph("4. Planificar procesos para CPUs disponibles", normal_style))
    story.append(Paragraph("5. Actualizar la interfaz gráfica", normal_style))
    story.append(Paragraph("6. Verificar si todos los procesos han terminado", normal_style))
    story.append(PageBreak())
    
    # 9. INSTALACIÓN Y USO
    story.append(Paragraph("9. INSTALACIÓN Y USO", heading1_style))
    
    story.append(Paragraph("<b>9.1 Requisitos</b>", heading2_style))
    story.append(Paragraph("• Python 3.7 o superior", normal_style))
    story.append(Paragraph("• PyQt5 5.15.10", normal_style))
    story.append(Spacer(1, 0.2*inch))
    
    story.append(Paragraph("<b>9.2 Instalación</b>", heading2_style))
    story.append(Preformatted(
        "pip install -r requirements.txt",
        code_style
    ))
    story.append(Spacer(1, 0.2*inch))
    
    story.append(Paragraph("<b>9.3 Ejecución</b>", heading2_style))
    story.append(Preformatted(
        "python main.py",
        code_style
    ))
    story.append(Spacer(1, 0.2*inch))
    
    story.append(Paragraph("<b>9.4 Uso de la Aplicación</b>", heading2_style))
    story.append(Paragraph("1. Al iniciar, se crean automáticamente 5 procesos con diferentes prioridades", normal_style))
    story.append(Paragraph("2. Usa 'Iniciar' para comenzar la simulación automática", normal_style))
    story.append(Paragraph("3. Usa 'Tick Manual' para avanzar ciclo por ciclo", normal_style))
    story.append(Paragraph("4. Cambia el algoritmo de planificación en cualquier momento", normal_style))
    story.append(Paragraph("5. Ajusta la velocidad de simulación según necesites", normal_style))
    story.append(Paragraph("6. Observa el log de eventos para entender el comportamiento del sistema", normal_style))
    story.append(PageBreak())
    
    # 10. MEJORAS Y REFACTORIZACIÓN
    story.append(Paragraph("10. MEJORAS Y REFACTORIZACIÓN", heading1_style))
    story.append(Paragraph(
        "El proyecto ha sido refactorizado para mejorar la mantenibilidad y reducir la complejidad:",
        normal_style))
    story.append(Spacer(1, 0.2*inch))
    
    story.append(Paragraph("<b>10.1 Separación de Componentes UI</b>", heading2_style))
    story.append(Paragraph(
        "Se creó el módulo ui_components.py que contiene componentes reutilizables de la interfaz:",
        normal_style))
    story.append(Paragraph("• ControlPanel: Panel de controles", normal_style))
    story.append(Paragraph("• ProcessesTable: Tabla de procesos", normal_style))
    story.append(Paragraph("• CPUPanel: Panel de información de CPU", normal_style))
    story.append(Paragraph("• QueueDisplay: Visualización de colas", normal_style))
    story.append(Paragraph("• StatusPanel: Panel de estado", normal_style))
    story.append(Paragraph("• LogDisplay: Log de eventos", normal_style))
    story.append(Spacer(1, 0.2*inch))
    
    story.append(Paragraph("<b>10.2 Simplificación de Código</b>", heading2_style))
    story.append(Paragraph(
        "El archivo main.py se redujo de 600 a 348 líneas (42% de reducción) mediante:",
        normal_style))
    story.append(Paragraph("• Eliminación de código duplicado para CPU0 y CPU1", normal_style))
    story.append(Paragraph("• Extracción de métodos auxiliares (_process_cpu, _process_unblocks, etc.)", normal_style))
    story.append(Paragraph("• Separación de responsabilidades", normal_style))
    story.append(Paragraph("• Mejor organización del código", normal_style))
    story.append(Spacer(1, 0.2*inch))
    
    story.append(Paragraph("<b>10.3 Beneficios</b>", heading2_style))
    story.append(Paragraph("• Código más legible y mantenible", normal_style))
    story.append(Paragraph("• Facilidad para agregar nuevos componentes UI", normal_style))
    story.append(Paragraph("• Mismo rendimiento, mejor organización", normal_style))
    story.append(Paragraph("• Facilidad para realizar pruebas y debugging", normal_style))
    story.append(PageBreak())
    
    # 11. CONCLUSIÓN
    story.append(Paragraph("11. CONCLUSIÓN", heading1_style))
    story.append(Paragraph(
        "Este simulador de procesos proporciona una herramienta educativa completa para entender "
        "cómo funcionan los sistemas operativos en la gestión de procesos. La implementación "
        "modular y la interfaz gráfica intuitiva facilitan la comprensión de conceptos complejos "
        "como la planificación de procesos, preempción, bloqueos por I/O y el ciclo de vida de procesos.",
        normal_style))
    story.append(Spacer(1, 0.3*inch))
    story.append(Paragraph(
        "El proyecto demuestra buenas prácticas de programación con código limpio, separación "
        "de responsabilidades y una arquitectura bien estructurada que facilita el mantenimiento "
        "y la extensión futura.",
        normal_style))
    
    # Construir el PDF
    doc.build(story)
    print(f"PDF generado exitosamente: {filename}")
    return filename


if __name__ == "__main__":
    try:
        create_project_pdf()
    except Exception as e:
        print(f"Error al generar el PDF: {e}")
        import traceback
        traceback.print_exc()


#!/usr/bin/env python3
"""
Script de verificación del proyecto
Verifica que todos los componentes estén correctamente implementados
"""

import sys
import os

def verificar_archivos():
    """Verifica que todos los archivos necesarios existan"""
    archivos_requeridos = [
        'main.py',
        'process.py',
        'cpu.py',
        'scheduler.py',
        'requirements.txt',
        'README.md'
    ]
    
    faltantes = []
    for archivo in archivos_requeridos:
        if not os.path.exists(archivo):
            faltantes.append(archivo)
    
    if faltantes:
        print(f" Faltan los siguientes archivos: {', '.join(faltantes)}")
        return False
    else:
        print("Todos los archivos requeridos están presentes")
        return True

def verificar_importaciones():
    """Verifica que las importaciones funcionen correctamente"""
    try:
        from process import Process, ProcessState
        print(" Módulo process.py importado correctamente")
        
        from cpu import CPU
        print(" Módulo cpu.py importado correctamente")
        
        from scheduler import Scheduler, SchedulingAlgorithm
        print("Módulo scheduler.py importado correctamente")
        
        return True
    except ImportError as e:
        print(f" Error al importar módulos: {e}")
        return False

def verificar_clases():
    """Verifica que las clases se puedan instanciar"""
    try:
        from process import Process, ProcessState
        from cpu import CPU
        from scheduler import Scheduler, SchedulingAlgorithm
        
        # Probar creación de proceso
        p = Process(pid=1, priority=1, total_time=5)
        assert p.pid == 1
        assert p.priority == 1
        assert p.total_time == 5
        print(" Clase Process funciona correctamente")
        
        # Probar creación de CPU
        cpu = CPU(0)
        assert cpu.cpu_id == 0
        assert cpu.is_idle()
        print(" Clase CPU funciona correctamente")
        
        # Probar creación de Scheduler
        scheduler = Scheduler(SchedulingAlgorithm.PRIORITY_PREEMPTIVE, quantum=3)
        assert scheduler.algorithm == SchedulingAlgorithm.PRIORITY_PREEMPTIVE
        assert scheduler.quantum == 3
        print(" Clase Scheduler funciona correctamente")
        
        return True
    except Exception as e:
        print(f" Error al verificar clases: {e}")
        import traceback
        traceback.print_exc()
        return False

def verificar_dependencias():
    """Verifica que las dependencias estén instaladas"""
    try:
        import PyQt5
        print(" PyQt5 está instalado")
        return True
    except ImportError:
        print(" PyQt5 no está instalado. Ejecuta: pip install -r requirements.txt")
        return False

def main():
    """Función principal de verificación"""
    print("=" * 50)
    print("Verificación del Proyecto - Simulador de Procesos")
    print("=" * 50)
    print()
    
    resultados = []
    
    print("1. Verificando archivos...")
    resultados.append(verificar_archivos())
    print()
    
    print("2. Verificando importaciones...")
    resultados.append(verificar_importaciones())
    print()
    
    print("3. Verificando clases...")
    resultados.append(verificar_clases())
    print()
    
    print("4. Verificando dependencias...")
    resultados.append(verificar_dependencias())
    print()
    
    print("=" * 50)
    if all(resultados):
        print(" Todas las verificaciones pasaron correctamente")
        print("El proyecto está listo para ejecutarse con: python main.py")
        return 0
    else:
        print(" Algunas verificaciones fallaron")
        print("Por favor, corrige los errores antes de ejecutar el proyecto")
        return 1

if __name__ == "__main__":
    sys.exit(main())



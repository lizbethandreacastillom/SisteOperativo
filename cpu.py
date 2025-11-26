"""
Clase CPU: Representa un núcleo de procesador
Maneja la ejecución de un proceso en cada ciclo
"""

from typing import Optional
from process import Process, ProcessState


class CPU:
    """
    Representa un núcleo de CPU que ejecuta procesos.
    
    Atributos:
        cpu_id: Identificador único del CPU (0 o 1)
        current_process: Proceso actualmente en ejecución
        idle: Indica si el CPU está ocioso
    """
    
    def __init__(self, cpu_id: int):
        """
        Inicializa un CPU.
        
        Args:
            cpu_id: Identificador único del CPU
        """
        self.cpu_id = cpu_id
        self.current_process: Optional[Process] = None
        self.idle = True
    
    def assign_process(self, process: Process, tick: int = None):
        """
        Asigna un proceso al CPU.
        
        Args:
            process: Proceso a asignar
            tick: Número de ciclo actual (opcional, para rastrear ciclo de ejecución)
        """
        if self.current_process is not None:
            # Si hay un proceso corriendo, lo preempta
            self.current_process.release_cpu()
        
        self.current_process = process
        if process is not None:
            process.assign_to_cpu(self.cpu_id, tick)
            self.idle = False
        else:
            self.idle = True
    
    def execute_tick(self, tick: int) -> dict:
        """
        Ejecuta un ciclo (tick) en el CPU.
        
        Args:
            tick: Número de ciclo actual
            
        Returns:
            Dict con información sobre la ejecución
        """
        if self.idle or self.current_process is None:
            return {
                "executed": False,
                "completed": False,
                "blocked": False,
                "message": f"CPU{self.cpu_id} ocioso"
            }
        
        # Guardar referencia al proceso antes de ejecutar
        process_ref = self.current_process
        
        # Ejecutar un tick del proceso
        result = process_ref.execute_tick(tick, self.cpu_id)
        result["executed"] = True
        
        # Si el proceso terminó o se bloqueó, no liberar aquí
        # Se liberará en el main después de procesar el resultado
        # Solo marcamos el resultado para que el main lo maneje
        
        return result
    
    def release_process(self):
        """Libera el proceso actual del CPU."""
        if self.current_process is not None:
            self.current_process.release_cpu()
            self.current_process = None
        self.idle = True
    
    def is_idle(self) -> bool:
        """Retorna True si el CPU está ocioso."""
        return self.idle or self.current_process is None
    
    def get_current_process(self) -> Optional[Process]:
        """Retorna el proceso actualmente en ejecución."""
        return self.current_process
    
    def __str__(self) -> str:
        """Representación en string del CPU."""
        if self.idle:
            return f"CPU{self.cpu_id}: Ocioso"
        else:
            return f"CPU{self.cpu_id}: {self.current_process}"
    
    def __repr__(self) -> str:
        """Representación técnica del CPU."""
        pid = self.current_process.pid if self.current_process else None
        return f"CPU(id={self.cpu_id}, process_pid={pid}, idle={self.idle})"


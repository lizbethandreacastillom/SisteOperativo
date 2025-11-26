"""
Clase Process: Representa un proceso en el sistema operativo
Implementa el ciclo de vida: Nuevo -> Listo -> En ejecución -> Bloqueado -> Terminado
"""

from enum import Enum
from typing import List, Dict
from dataclasses import dataclass, field


class ProcessState(Enum):
    """Estados posibles de un proceso"""
    NEW = "Nuevo"
    READY = "Listo"
    RUNNING = "En ejecución"
    BLOCKED = "Bloqueado"
    TERMINATED = "Terminado"


@dataclass
class Process:
    """
    Representa un proceso en el sistema operativo.
    
    Atributos:
        pid: Identificador único del proceso
        priority: Prioridad del proceso (menor número = mayor prioridad)
        total_time: Tiempo total de ejecución requerido
        remaining_time: Tiempo restante de ejecución
        executed_time: Tiempo total ejecutado
        state: Estado actual del proceso
        history: Historial de transiciones de estado
        blocked_cycles: Ciclos restantes en estado bloqueado
        cpu_id: ID del CPU que está ejecutando el proceso (None si no está ejecutándose)
        arrival_time: Tick en el que el proceso llegó al sistema
    """
    
    pid: int
    priority: int
    total_time: int
    remaining_time: int = None
    executed_time: int = 0
    state: ProcessState = ProcessState.NEW
    history: List[Dict] = field(default_factory=list)
    blocked_cycles: int = 0
    cpu_id: int = None
    arrival_time: int = 0
    first_execution_cycle: int = None
    current_execution_cycle: int = None
    termination_cycle: int = None
    
    def __post_init__(self):
        """Inicializa valores por defecto"""
        if self.remaining_time is None:
            self.remaining_time = self.total_time
        # Registra el estado inicial
        self.add_history_entry(self.state, 0, "Proceso creado")
    
    def add_history_entry(self, state: ProcessState, tick: int, event: str):
        """
        Agrega una entrada al historial del proceso.
        
        Args:
            state: Estado del proceso
            tick: Número de ciclo en el que ocurrió el evento
            event: Descripción del evento
        """
        self.history.append({
            "tick": tick,
            "state": state.value,
            "event": event,
            "remaining_time": self.remaining_time,
            "executed_time": self.executed_time
        })
    
    def execute_tick(self, tick: int, cpu_id: int = None) -> Dict:
        """
        Ejecuta un ciclo (tick) del proceso.
        
        Args:
            tick: Número de ciclo actual
            cpu_id: ID del CPU que ejecuta el proceso
            
        Returns:
            Dict con información sobre el resultado de la ejecución
        """
        result = {
            "completed": False,
            "blocked": False,
            "message": ""
        }
        
        if self.state == ProcessState.RUNNING:
            # Actualizar ciclo de ejecución actual
            self.current_execution_cycle = tick
            self.executed_time += 1
            self.remaining_time -= 1
            
            # Verificar si el proceso debe bloquearse (simulación de I/O)
            # Un proceso se bloquea aleatoriamente después de ejecutar cierto tiempo
            if self.executed_time > 0 and self.executed_time % 3 == 0 and self.remaining_time > 0:
                self.block()
                self.add_history_entry(
                    ProcessState.BLOCKED, 
                    tick, 
                    f"Proceso bloqueado por I/O (restante: {self.remaining_time})"
                )
                result["blocked"] = True
                result["message"] = f"P{self.pid} bloqueado por I/O"
                return result
            
            # Verificar si el proceso terminó
            if self.remaining_time <= 0:
                self.remaining_time = 0
                self.terminate(tick)
                self.add_history_entry(
                    ProcessState.TERMINATED,
                    tick,
                    f"Proceso completado (tiempo ejecutado: {self.executed_time})"
                )
                result["completed"] = True
                result["message"] = f"P{self.pid} terminado"
                return result
        
        elif self.state == ProcessState.BLOCKED:
            # Procesar ciclos de bloqueo
            self.blocked_cycles -= 1
            if self.blocked_cycles <= 0:
                self.unblock()
                self.add_history_entry(
                    ProcessState.READY,
                    tick,
                    f"Proceso desbloqueado (restante: {self.remaining_time})"
                )
                result["message"] = f"P{self.pid} desbloqueado"
        
        return result
    
    def set_state(self, new_state: ProcessState, tick: int, event: str = ""):
        """
        Cambia el estado del proceso y registra el cambio.
        
        Args:
            new_state: Nuevo estado del proceso
            tick: Número de ciclo actual
            event: Descripción del evento que causó el cambio
        """
        old_state = self.state
        self.state = new_state
        
        if event:
            self.add_history_entry(new_state, tick, event)
        else:
            state_transitions = {
                (ProcessState.NEW, ProcessState.READY): "Proceso admitido al sistema",
                (ProcessState.READY, ProcessState.RUNNING): f"Proceso asignado a CPU{self.cpu_id}",
                (ProcessState.RUNNING, ProcessState.READY): "Proceso preemptado",
                (ProcessState.BLOCKED, ProcessState.READY): "Proceso desbloqueado",
                (ProcessState.RUNNING, ProcessState.TERMINATED): "Proceso terminado"
            }
            event = state_transitions.get((old_state, new_state), f"Estado cambiado a {new_state.value}")
            self.add_history_entry(new_state, tick, event)
    
    def block(self, cycles: int = 3):
        """
        Bloquea el proceso por un número determinado de ciclos.
        
        Args:
            cycles: Número de ciclos que el proceso estará bloqueado
        """
        self.state = ProcessState.BLOCKED
        self.blocked_cycles = cycles
        self.cpu_id = None
    
    def unblock(self):
        """Desbloquea el proceso y lo coloca en estado listo."""
        self.state = ProcessState.READY
        self.blocked_cycles = 0
    
    def terminate(self, tick: int = None):
        """
        Termina el proceso.
        
        Args:
            tick: Número de ciclo en el que termina el proceso
        """
        self.state = ProcessState.TERMINATED
        self.cpu_id = None
        if tick is not None:
            self.termination_cycle = tick
    
    def assign_to_cpu(self, cpu_id: int, tick: int = None):
        """
        Asigna el proceso a un CPU específico.
        
        Args:
            cpu_id: ID del CPU (0 o 1)
            tick: Número de ciclo actual (opcional, para rastrear ciclo de ejecución)
        """
        self.cpu_id = cpu_id
        if self.state == ProcessState.READY:
            self.state = ProcessState.RUNNING
            if tick is not None:
                # Registrar el ciclo de ejecución
                if self.first_execution_cycle is None:
                    self.first_execution_cycle = tick
                self.current_execution_cycle = tick
    
    def release_cpu(self):
        """Libera el CPU asignado al proceso."""
        self.cpu_id = None
        if self.state == ProcessState.RUNNING:
            self.state = ProcessState.READY
            # Mantener el último ciclo de ejecución para referencia
    
    def __str__(self) -> str:
        """Representación en string del proceso."""
        return f"P{self.pid} [{self.state.value}] Pr:{self.priority} R:{self.remaining_time}/{self.total_time}"
    
    def __lt__(self, other):
        """Permite ordenar procesos por prioridad."""
        if not isinstance(other, Process):
            return NotImplemented
        return self.priority < other.priority
    
    def __repr__(self) -> str:
        """Representación técnica del proceso."""
        return f"Process(pid={self.pid}, priority={self.priority}, state={self.state.value}, remaining={self.remaining_time})"


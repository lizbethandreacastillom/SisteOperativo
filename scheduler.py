"""
Clase Scheduler: Implementa algoritmos de planificación de procesos
Soporta planificación por prioridad preemptiva y Round Robin
"""

from typing import List, Optional
from enum import Enum
from process import Process, ProcessState
from cpu import CPU


class SchedulingAlgorithm(Enum):
    """Algoritmos de planificación disponibles"""
    PRIORITY_PREEMPTIVE = "Prioridad Preemptiva"
    ROUND_ROBIN = "Round Robin"


class Scheduler:
    """
    Planificador de procesos que gestiona la asignación de procesos a CPUs.
    
    Atributos:
        ready_queue: Cola de procesos listos para ejecutar
        blocked_queue: Cola de procesos bloqueados
        finished_processes: Lista de procesos terminados
        algorithm: Algoritmo de planificación actual
        quantum: Quantum para Round Robin
        time_slice_remaining: Tiempo restante del quantum actual
        cpu0_quantum_remaining: Quantum restante para CPU0
        cpu1_quantum_remaining: Quantum restante para CPU1
    """
    
    def __init__(self, algorithm: SchedulingAlgorithm = SchedulingAlgorithm.PRIORITY_PREEMPTIVE, 
                 quantum: int = 3):
        """
        Inicializa el planificador.
        
        Args:
            algorithm: Algoritmo de planificación a usar
            quantum: Quantum para Round Robin
        """
        self.ready_queue: List[Process] = []
        self.blocked_queue: List[Process] = []
        self.finished_processes: List[Process] = []
        self.algorithm = algorithm
        self.quantum = quantum
        self.time_slice_remaining = quantum
        self.cpu0_quantum_remaining = quantum
        self.cpu1_quantum_remaining = quantum
    
    def add_process(self, process: Process):
        """
        Agrega un proceso nuevo al sistema.
        
        Args:
            process: Proceso a agregar
        """
        process.set_state(ProcessState.READY, 0, "Proceso agregado al sistema")
        self.ready_queue.append(process)
        self._sort_ready_queue()
    
    def _sort_ready_queue(self):
        """Ordena la cola de listos según el algoritmo de planificación."""
        if self.algorithm == SchedulingAlgorithm.PRIORITY_PREEMPTIVE:
            # Ordenar por prioridad (menor número = mayor prioridad)
            self.ready_queue.sort(key=lambda p: p.priority)
        # Round Robin mantiene el orden FIFO
    
    def get_ready_process(self) -> Optional[Process]:
        """
        Obtiene el siguiente proceso listo para ejecutar.
        
        Returns:
            Proceso listo o None si no hay procesos disponibles
        """
        if len(self.ready_queue) > 0:
            return self.ready_queue.pop(0)
        return None
    
    def block_process(self, process: Process):
        """
        Mueve un proceso a la cola de bloqueados.
        
        Args:
            process: Proceso a bloquear
        """
        if process in self.ready_queue:
            self.ready_queue.remove(process)
        self.blocked_queue.append(process)
    
    def unblock_process(self, process: Process):
        """
        Mueve un proceso de bloqueado a listo.
        
        Args:
            process: Proceso a desbloquear
        """
        if process in self.blocked_queue:
            self.blocked_queue.remove(process)
        self.ready_queue.append(process)
        self._sort_ready_queue()
    
    def finish_process(self, process: Process):
        """
        Marca un proceso como terminado.
        
        Args:
            process: Proceso terminado
        """
        self.finished_processes.append(process)
    
    def schedule(self, cpu0: CPU, cpu1: CPU, tick: int) -> List[str]:
        """
        Planifica procesos para los CPUs disponibles.
        
        Args:
            cpu0: Primera CPU
            cpu1: Segunda CPU
            tick: Ciclo actual
            
        Returns:
            Lista de mensajes sobre las decisiones de planificación
        """
        messages = []
        
        # Planificar para CPU0
        if cpu0.is_idle():
            process = self.get_ready_process()
            if process:
                cpu0.assign_process(process, tick)
                if self.algorithm == SchedulingAlgorithm.ROUND_ROBIN:
                    self.cpu0_quantum_remaining = self.quantum
                messages.append(f"P{process.pid} asignado a CPU0")
            else:
                messages.append("CPU0 sigue ocioso")
        else:
            # Verificar preempción para CPU0
            current = cpu0.get_current_process()
            if current:
                if self.algorithm == SchedulingAlgorithm.ROUND_ROBIN:
                    self.cpu0_quantum_remaining -= 1
                    if self.cpu0_quantum_remaining <= 0 and len(self.ready_queue) > 0:
                        # Quantum agotado, preemptar si hay procesos esperando
                        preempted_process = cpu0.current_process
                        cpu0.current_process.release_cpu()
                        self.ready_queue.append(preempted_process)
                        next_process = self.get_ready_process()
                        cpu0.assign_process(next_process, tick)
                        self.cpu0_quantum_remaining = self.quantum
                        if next_process:
                            messages.append(f"P{preempted_process.pid} preemptado en CPU0 (quantum agotado), P{next_process.pid} asignado")
                
                elif self.algorithm == SchedulingAlgorithm.PRIORITY_PREEMPTIVE:
                    # Verificar si hay un proceso de mayor prioridad
                    if len(self.ready_queue) > 0:
                        next_process = self.ready_queue[0]
                        if next_process.priority < current.priority:
                            # Preempción por prioridad
                            preempted_process = cpu0.current_process
                            cpu0.current_process.release_cpu()
                            self.ready_queue.append(preempted_process)
                            self._sort_ready_queue()
                            next_process = self.get_ready_process()
                            cpu0.assign_process(next_process, tick)
                            if next_process:
                                messages.append(f"P{preempted_process.pid} preemptado en CPU0 por P{next_process.pid} (mayor prioridad)")
        
        # Planificar para CPU1
        if cpu1.is_idle():
            process = self.get_ready_process()
            if process:
                cpu1.assign_process(process, tick)
                if self.algorithm == SchedulingAlgorithm.ROUND_ROBIN:
                    self.cpu1_quantum_remaining = self.quantum
                messages.append(f"P{process.pid} asignado a CPU1")
            else:
                messages.append("CPU1 sigue ocioso")
        else:
            # Verificar preempción para CPU1
            current = cpu1.get_current_process()
            if current:
                if self.algorithm == SchedulingAlgorithm.ROUND_ROBIN:
                    self.cpu1_quantum_remaining -= 1
                    if self.cpu1_quantum_remaining <= 0 and len(self.ready_queue) > 0:
                        # Quantum agotado, preemptar si hay procesos esperando
                        preempted_process = cpu1.current_process
                        cpu1.current_process.release_cpu()
                        self.ready_queue.append(preempted_process)
                        next_process = self.get_ready_process()
                        cpu1.assign_process(next_process, tick)
                        self.cpu1_quantum_remaining = self.quantum
                        if next_process:
                            messages.append(f"P{preempted_process.pid} preemptado en CPU1 (quantum agotado), P{next_process.pid} asignado")
                
                elif self.algorithm == SchedulingAlgorithm.PRIORITY_PREEMPTIVE:
                    # Verificar si hay un proceso de mayor prioridad
                    if len(self.ready_queue) > 0:
                        next_process = self.ready_queue[0]
                        if next_process.priority < current.priority:
                            # Preempción por prioridad
                            preempted_process = cpu1.current_process
                            cpu1.current_process.release_cpu()
                            self.ready_queue.append(preempted_process)
                            self._sort_ready_queue()
                            next_process = self.get_ready_process()
                            cpu1.assign_process(next_process, tick)
                            if next_process:
                                messages.append(f"P{preempted_process.pid} preemptado en CPU1 por P{next_process.pid} (mayor prioridad)")
        
        return messages
    
    def set_algorithm(self, algorithm: SchedulingAlgorithm, quantum: int = 3):
        """
        Cambia el algoritmo de planificación.
        
        Args:
            algorithm: Nuevo algoritmo
            quantum: Quantum para Round Robin
        """
        self.algorithm = algorithm
        self.quantum = quantum
        self.cpu0_quantum_remaining = quantum
        self.cpu1_quantum_remaining = quantum
        self._sort_ready_queue()
    
    def reset(self):
        """Reinicia el planificador."""
        self.ready_queue.clear()
        self.blocked_queue.clear()
        self.finished_processes.clear()
        self.cpu0_quantum_remaining = self.quantum
        self.cpu1_quantum_remaining = self.quantum
    
    def get_statistics(self) -> dict:
        """
        Retorna estadísticas del planificador.
        
        Returns:
            Dict con estadísticas
        """
        return {
            "ready_count": len(self.ready_queue),
            "blocked_count": len(self.blocked_queue),
            "finished_count": len(self.finished_processes),
            "algorithm": self.algorithm.value
        }


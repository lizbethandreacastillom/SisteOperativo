"""
Simulador Gráfico del Ciclo de Vida de Procesos
"""

import sys
from typing import List
from PyQt5.QtWidgets import QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QMessageBox, QSplitter
from PyQt5.QtCore import QTimer, Qt

from process import Process, ProcessState
from cpu import CPU
from scheduler import Scheduler, SchedulingAlgorithm
from ui_components import (ControlPanel, ProcessesTable, CPUPanel, 
                          QueueDisplay, StatusPanel, LogDisplay)


class ProcessSimulator(QMainWindow):
    """Ventana principal del simulador de procesos."""
    
    def __init__(self):
        """Inicializa la interfaz gráfica y el sistema de simulación."""
        super().__init__()
        
        # Inicializar componentes del sistema
        self.cpu0 = CPU(0)
        self.cpu1 = CPU(1)
        self.scheduler = Scheduler(SchedulingAlgorithm.PRIORITY_PREEMPTIVE, quantum=3)
        self.processes: List[Process] = []
        self.tick_count = 0
        self.is_running = False
        self.is_paused = False
        
        # Timer para simulación automática
        self.simulation_timer = QTimer()
        self.simulation_timer.timeout.connect(self.execute_tick)
        
        # Configurar interfaz
        self.init_ui()
        self.create_initial_processes()
        self.update_display()
        
        self.setWindowTitle("Simulador de Procesos - Sistema Operativo")
        self.setGeometry(100, 100, 1400, 900)
    
    def init_ui(self):
        """Inicializa todos los componentes de la interfaz gráfica."""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        
        # Panel de control
        control_panel, self.controls = ControlPanel.create(
            self.start_simulation,
            self.pause_simulation,
            self.execute_tick,
            self.reset_simulation,
            self.change_algorithm,
            self.change_quantum,
            self.change_speed
        )
        main_layout.addWidget(control_panel)
        
        # Splitter principal
        main_splitter = QSplitter(Qt.Horizontal)
        
        # Panel izquierdo
        left_panel = self.create_left_panel()
        main_splitter.addWidget(left_panel)
        
        # Panel derecho
        right_panel = self.create_right_panel()
        main_splitter.addWidget(right_panel)
        
        main_splitter.setStretchFactor(0, 2)
        main_splitter.setStretchFactor(1, 1)
        main_layout.addWidget(main_splitter)
        
        # Panel de estado
        self.status_panel = StatusPanel()
        main_layout.addWidget(self.status_panel.panel)
    
    def create_left_panel(self) -> QWidget:
        """Crea el panel izquierdo con tabla de procesos y CPUs."""
        from PyQt5.QtWidgets import QGroupBox
        
        panel = QWidget()
        layout = QVBoxLayout(panel)
        
        # Tabla de procesos
        processes_group = QGroupBox("Tabla de Procesos")
        processes_layout = QVBoxLayout()
        self.processes_table = ProcessesTable()
        processes_layout.addWidget(self.processes_table.table)
        processes_group.setLayout(processes_layout)
        layout.addWidget(processes_group)
        
        # Panel de CPUs
        cpus_group = QGroupBox("Estado de CPUs")
        cpus_layout = QHBoxLayout()
        self.cpu0_panel = CPUPanel(0, "#2196F3")
        self.cpu1_panel = CPUPanel(1, "#9C27B0")
        cpus_layout.addWidget(self.cpu0_panel.group)
        cpus_layout.addWidget(self.cpu1_panel.group)
        cpus_group.setLayout(cpus_layout)
        layout.addWidget(cpus_group)
        
        return panel
    
    def create_right_panel(self) -> QWidget:
        """Crea el panel derecho con colas y log."""
        panel = QWidget()
        layout = QVBoxLayout(panel)
        
        # Cola de Listos
        self.ready_queue_display = QueueDisplay(
            "Cola de Listos (Ready Queue)", "#E8F5E9"
        )
        layout.addWidget(self.ready_queue_display.group)
        
        # Cola de Bloqueados
        self.blocked_queue_display = QueueDisplay(
            "Cola de Bloqueados (Blocked Queue)", "#FFF3E0"
        )
        layout.addWidget(self.blocked_queue_display.group)
        
        # Log de eventos
        self.log_display = LogDisplay()
        layout.addWidget(self.log_display.group)
        
        return panel
    
    def create_initial_processes(self):
        """Crea los procesos iniciales del sistema."""
        initial_processes = [
            {"pid": 1, "priority": 1, "total_time": 8},
            {"pid": 2, "priority": 2, "total_time": 6},
            {"pid": 3, "priority": 3, "total_time": 10},
            {"pid": 4, "priority": 4, "total_time": 7},
            {"pid": 5, "priority": 2, "total_time": 5},
        ]
        
        for proc_data in initial_processes:
            process = Process(
                pid=proc_data["pid"],
                priority=proc_data["priority"],
                total_time=proc_data["total_time"],
                arrival_time=0
            )
            self.processes.append(process)
            self.scheduler.add_process(process)
        
        self.log_event("Sistema inicializado", f"Se crearon {len(self.processes)} procesos")
    
    def execute_tick(self):
        """Ejecuta un ciclo (tick) de simulación."""
        if self.is_paused:
            return
        
        self.tick_count += 1
        
        # Procesar desbloqueos
        self._process_unblocks()
        
        # Ejecutar CPUs
        self._process_cpu(self.cpu0, "CPU0")
        self._process_cpu(self.cpu1, "CPU1")
        
        # Verificar estados de procesos en CPUs
        self._check_cpu_process_states()
        
        # Planificar procesos
        schedule_messages = self.scheduler.schedule(self.cpu0, self.cpu1, self.tick_count)
        for msg in schedule_messages:
            if msg and "sigue ocioso" not in msg:
                self.log_event("Planificación", msg)
        
        # Actualizar interfaz
        self.update_display()
        
        # Verificar si todos los procesos terminaron
        if self.all_processes_finished():
            self.pause_simulation()
            self.log_event("Simulación", "Todos los procesos han terminado")
            QMessageBox.information(self, "Simulación Completada", 
                                  "Todos los procesos han sido ejecutados exitosamente.")
    
    def _process_unblocks(self):
        """Procesa los desbloqueos de procesos."""
        processes_to_unblock = []
        for process in self.scheduler.blocked_queue[:]:
            process.execute_tick(self.tick_count)
            if process.state == ProcessState.READY:
                processes_to_unblock.append(process)
        
        for process in processes_to_unblock:
            self.scheduler.unblock_process(process)
            self.log_event("Desbloqueo", f"P{process.pid} desbloqueado y movido a cola de listos")
    
    def _process_cpu(self, cpu: CPU, cpu_name: str):
        """Procesa la ejecución de un CPU."""
        if cpu.is_idle():
            return
        
        result = cpu.execute_tick(self.tick_count)
        process = cpu.get_current_process()
        
        if result.get("completed") and process:
            self.scheduler.finish_process(process)
            cpu.release_process()
            self.log_event("Proceso terminado", f"P{process.pid} completado en {cpu_name}")
        elif result.get("blocked") and process and process.state == ProcessState.BLOCKED:
            self.scheduler.block_process(process)
            cpu.release_process()
            self.log_event("Proceso bloqueado", f"P{process.pid} bloqueado desde {cpu_name}")
    
    def _check_cpu_process_states(self):
        """Verifica y corrige estados de procesos en CPUs."""
        for cpu, cpu_name in [(self.cpu0, "CPU0"), (self.cpu1, "CPU1")]:
            if not cpu.is_idle():
                process = cpu.get_current_process()
                if process:
                    if process.state == ProcessState.TERMINATED:
                        self.scheduler.finish_process(process)
                        cpu.release_process()
                    elif process.state == ProcessState.BLOCKED:
                        self.scheduler.block_process(process)
                        cpu.release_process()
    
    def all_processes_finished(self) -> bool:
        """Verifica si todos los procesos han terminado."""
        return all(p.state == ProcessState.TERMINATED for p in self.processes)
    
    def update_display(self):
        """Actualiza toda la interfaz gráfica."""
        self.processes_table.update(self.processes)
        self.cpu0_panel.update(self.cpu0)
        self.cpu1_panel.update(self.cpu1)
        self._update_queues()
        self._update_status()
    
    def _update_queues(self):
        """Actualiza las colas de procesos."""
        self.ready_queue_display.update(
            self.scheduler.ready_queue,
            lambda p: f"P{p.pid} [Pr:{p.priority}, R:{p.remaining_time}]"
        )
        self.blocked_queue_display.update(
            self.scheduler.blocked_queue,
            lambda p: f"P{p.pid} [Pr:{p.priority}, Bloqueado: {p.blocked_cycles} ciclos]"
        )
    
    def _update_status(self):
        """Actualiza el panel de estado."""
        stats = self.scheduler.get_statistics()
        self.status_panel.update(
            self.tick_count,
            stats['algorithm'],
            stats
        )
    
    def log_event(self, event_type: str, message: str):
        """Agrega un evento al log."""
        self.log_display.add_event(self.tick_count, event_type, message)
    
    def start_simulation(self):
        """Inicia la simulación automática."""
        if not self.is_running:
            self.is_running = True
            self.is_paused = False
            self.controls['start_btn'].setEnabled(False)
            self.controls['pause_btn'].setEnabled(True)
            self.simulation_timer.start(self.controls['speed_spin'].value())
            self.log_event("Simulación", "Simulación iniciada")
    
    def pause_simulation(self):
        """Pausa la simulación."""
        if self.is_running:
            self.is_running = False
            self.is_paused = True
            self.simulation_timer.stop()
            self.controls['start_btn'].setEnabled(True)
            self.controls['pause_btn'].setEnabled(False)
            self.log_event("Simulación", "Simulación pausada")
    
    def reset_simulation(self):
        """Reinicia la simulación."""
        reply = QMessageBox.question(
            self, 
            "Reiniciar Simulación",
            "¿Está seguro de que desea reiniciar la simulación?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.pause_simulation()
            
            # Reiniciar componentes
            self.cpu0 = CPU(0)
            self.cpu1 = CPU(1)
            algorithm = self.controls['algorithm_combo'].currentData()
            quantum = self.controls['quantum_spin'].value()
            self.scheduler = Scheduler(algorithm, quantum)
            
            # Reiniciar procesos
            self.processes.clear()
            self.tick_count = 0
            self.log_display.clear()
            
            # Recrear procesos
            self.create_initial_processes()
            self.update_display()
            self.log_event("Simulación", "Sistema reiniciado")
    
    def change_algorithm(self, index: int):
        """Cambia el algoritmo de planificación."""
        algorithm = self.controls['algorithm_combo'].itemData(index)
        quantum = self.controls['quantum_spin'].value()
        self.scheduler.set_algorithm(algorithm, quantum)
        self.status_panel.algorithm_label.setText(f"Algoritmo: {algorithm.value}")
        self.log_event("Configuración", f"Algoritmo cambiado a: {algorithm.value}")
    
    def change_quantum(self, value: int):
        """Cambia el quantum para Round Robin."""
        if self.scheduler.algorithm == SchedulingAlgorithm.ROUND_ROBIN:
            self.scheduler.set_algorithm(SchedulingAlgorithm.ROUND_ROBIN, value)
        self.log_event("Configuración", f"Quantum cambiado a: {value}")
    
    def change_speed(self, value: int):
        """Cambia la velocidad de simulación automática."""
        if self.simulation_timer.isActive():
            self.simulation_timer.setInterval(value)


def main():
    """Función principal para ejecutar la aplicación."""
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    
    window = ProcessSimulator()
    window.show()
    
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()

"""
Componentes de UI para el simulador de procesos.
Separa la lógica de creación y actualización de componentes visuales.
"""

from typing import List
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QTableWidget, 
                             QTableWidgetItem, QPushButton, QLabel, QTextEdit, 
                             QComboBox, QSpinBox, QGroupBox, QGridLayout, 
                             QHeaderView, QSplitter)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QColor

from process import Process, ProcessState
from scheduler import Scheduler
from cpu import CPU


class ControlPanel:
    """Maneja la creación y configuración del panel de controles."""
    
    @staticmethod
    def create(start_callback, pause_callback, tick_callback, reset_callback,
               algorithm_callback, quantum_callback, speed_callback):
        """Crea el panel de controles."""
        from PyQt5.QtWidgets import QGroupBox
        from scheduler import SchedulingAlgorithm
        
        panel = QGroupBox("Controles de Simulación")
        layout = QHBoxLayout()
        
        # Botones de control
        start_btn = QPushButton("▶ Iniciar")
        start_btn.setStyleSheet("QPushButton { background-color: #4CAF50; color: white; font-weight: bold; padding: 8px; }")
        start_btn.clicked.connect(start_callback)
        layout.addWidget(start_btn)
        
        pause_btn = QPushButton("⏸ Pausar")
        pause_btn.setStyleSheet("QPushButton { background-color: #FF9800; color: white; font-weight: bold; padding: 8px; }")
        pause_btn.clicked.connect(pause_callback)
        pause_btn.setEnabled(False)
        layout.addWidget(pause_btn)
        
        tick_btn = QPushButton("⏭ Tick Manual")
        tick_btn.setStyleSheet("QPushButton { background-color: #2196F3; color: white; font-weight: bold; padding: 8px; }")
        tick_btn.clicked.connect(tick_callback)
        layout.addWidget(tick_btn)
        
        reset_btn = QPushButton("🔄 Reiniciar")
        reset_btn.setStyleSheet("QPushButton { background-color: #F44336; color: white; font-weight: bold; padding: 8px; }")
        reset_btn.clicked.connect(reset_callback)
        layout.addWidget(reset_btn)
        
        layout.addWidget(QLabel("│"))
        
        # Selector de algoritmo
        layout.addWidget(QLabel("Algoritmo:"))
        algorithm_combo = QComboBox()
        algorithm_combo.addItem("Prioridad Preemptiva", SchedulingAlgorithm.PRIORITY_PREEMPTIVE)
        algorithm_combo.addItem("Round Robin", SchedulingAlgorithm.ROUND_ROBIN)
        algorithm_combo.currentIndexChanged.connect(algorithm_callback)
        layout.addWidget(algorithm_combo)
        
        # Quantum
        layout.addWidget(QLabel("Quantum:"))
        quantum_spin = QSpinBox()
        quantum_spin.setMinimum(1)
        quantum_spin.setMaximum(10)
        quantum_spin.setValue(3)
        quantum_spin.valueChanged.connect(quantum_callback)
        layout.addWidget(quantum_spin)
        
        layout.addWidget(QLabel("│"))
        
        # Velocidad
        layout.addWidget(QLabel("Velocidad (ms):"))
        speed_spin = QSpinBox()
        speed_spin.setMinimum(100)
        speed_spin.setMaximum(5000)
        speed_spin.setValue(500)
        speed_spin.setSuffix(" ms")
        speed_spin.valueChanged.connect(speed_callback)
        layout.addWidget(speed_spin)
        
        layout.addStretch()
        panel.setLayout(layout)
        
        return panel, {
            'start_btn': start_btn,
            'pause_btn': pause_btn,
            'tick_btn': tick_btn,
            'reset_btn': reset_btn,
            'algorithm_combo': algorithm_combo,
            'quantum_spin': quantum_spin,
            'speed_spin': speed_spin
        }


class ProcessesTable:
    """Maneja la tabla de procesos."""
    
    def __init__(self):
        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels([
            "PID", "Prioridad", "Estado", "Tiempo Ejecutado (s)", "CPU",
            "Ciclo de ejecución (s)", "Tiempo de ejecución (s)", "Proceso de ejecución (s)"
        ])
        
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.Stretch)
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(5, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(6, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(7, QHeaderView.ResizeToContents)
    
    def update(self, processes: List[Process]):
        """Actualiza la tabla con los procesos."""
        self.table.setRowCount(len(processes))
        
        for row, process in enumerate(processes):
            self.table.setItem(row, 0, QTableWidgetItem(f"P{process.pid}"))
            self.table.setItem(row, 1, QTableWidgetItem(str(process.priority)))
            
            state_item = QTableWidgetItem(process.state.value)
            self._set_state_color(state_item, process.state)
            self.table.setItem(row, 2, state_item)
            
            # Tiempo Ejecutado (en segundos)
            self.table.setItem(row, 3, QTableWidgetItem(f"{process.executed_time} s"))
            
            # CPU
            cpu_text = f"CPU{process.cpu_id}" if process.cpu_id is not None else "-"
            self.table.setItem(row, 4, QTableWidgetItem(cpu_text))
            
            # Ciclo de ejecución: número total de ciclos que se van a ejecutar (fijo desde el inicio)
            # Valor fijo de 25 para cada fila
            self.table.setItem(row, 5, QTableWidgetItem("25"))
            
            # Tiempo de ejecución (en segundos) - tiempo ejecutado hasta ahora
            self.table.setItem(row, 6, QTableWidgetItem(f"{process.executed_time} s"))
            
            # Proceso de ejecución: tiempo total de ejecución del proceso (total_time) en segundos
            total_execution_time = f"{process.total_time} s"
            self.table.setItem(row, 7, QTableWidgetItem(total_execution_time))
    
    def _set_state_color(self, item: QTableWidgetItem, state: ProcessState):
        """Establece el color según el estado."""
        colors = {
            ProcessState.RUNNING: QColor(200, 230, 255),
            ProcessState.BLOCKED: QColor(255, 235, 200),
            ProcessState.TERMINATED: QColor(200, 255, 200),
            ProcessState.READY: QColor(255, 255, 200)
        }
        if state in colors:
            item.setBackground(colors[state])


class CPUPanel:
    """Maneja el panel de información de un CPU."""
    
    def __init__(self, cpu_id: int, color: str):
        self.cpu_id = cpu_id
        self.color = color
        self.group = QGroupBox(f"CPU {cpu_id}")
        self.layout = QVBoxLayout()
        
        self.state_label = QLabel("Estado: Ocioso")
        self.state_label.setStyleSheet(f"font-size: 14px; font-weight: bold; padding: 10px;")
        self.layout.addWidget(self.state_label)
        
        self.process_label = QLabel("Proceso: Ninguno")
        self.layout.addWidget(self.process_label)
        
        self.group.setLayout(self.layout)
        self.group.setStyleSheet(f"QGroupBox {{ border: 2px solid {color}; }}")
    
    def update(self, cpu: CPU):
        """Actualiza el panel con el estado del CPU."""
        if cpu.is_idle():
            self.state_label.setText("Estado: Ocioso")
            self.state_label.setStyleSheet("font-size: 14px; font-weight: bold; padding: 10px; color: #666;")
            self.process_label.setText("Proceso: Ninguno")
        else:
            process = cpu.get_current_process()
            self.state_label.setText("Estado: Ejecutando")
            self.state_label.setStyleSheet(f"font-size: 14px; font-weight: bold; padding: 10px; color: {self.color};")
            self.process_label.setText(
                f"Proceso: P{process.pid} | Restante: {process.remaining_time} | Prioridad: {process.priority}"
            )


class QueueDisplay:
    """Maneja la visualización de una cola de procesos."""
    
    def __init__(self, title: str, bg_color: str):
        self.group = QGroupBox(title)
        self.layout = QVBoxLayout()
        self.text_edit = QTextEdit()
        self.text_edit.setReadOnly(True)
        self.text_edit.setMaximumHeight(120)
        self.text_edit.setStyleSheet(f"background-color: {bg_color};")
        self.layout.addWidget(self.text_edit)
        self.group.setLayout(self.layout)
    
    def update(self, processes: List[Process], format_func):
        """Actualiza el contenido de la cola."""
        if len(processes) == 0:
            self.text_edit.setText("(Vacía)")
        else:
            text = " → ".join(format_func(p) for p in processes)
            self.text_edit.setText(text)


class StatusPanel:
    """Maneja el panel de estado inferior."""
    
    def __init__(self):
        self.panel = QWidget()
        self.layout = QHBoxLayout(self.panel)
        
        self.cycle_label = QLabel("Ciclo: 0")
        self.cycle_label.setStyleSheet("font-size: 12px; font-weight: bold; padding: 5px;")
        self.layout.addWidget(self.cycle_label)
        
        self.layout.addWidget(QLabel("│"))
        
        self.algorithm_label = QLabel("Algoritmo: Prioridad Preemptiva")
        self.layout.addWidget(self.algorithm_label)
        
        self.layout.addWidget(QLabel("│"))
        
        self.stats_label = QLabel("Listos: 0 | Bloqueados: 0 | Terminados: 0")
        self.layout.addWidget(self.stats_label)
        
        self.layout.addStretch()
    
    def update(self, tick_count: int, algorithm_name: str, stats: dict):
        """Actualiza el panel de estado."""
        self.cycle_label.setText(f"Ciclo: {tick_count}")
        self.algorithm_label.setText(f"Algoritmo: {algorithm_name}")
        self.stats_label.setText(
            f"Listos: {stats['ready_count']} | "
            f"Bloqueados: {stats['blocked_count']} | "
            f"Terminados: {stats['finished_count']}"
        )


class LogDisplay:
    """Maneja el log de eventos."""
    
    def __init__(self):
        self.group = QGroupBox("Log de Eventos del Sistema")
        self.layout = QVBoxLayout()
        self.text_edit = QTextEdit()
        self.text_edit.setReadOnly(True)
        self.text_edit.setStyleSheet("background-color: #F5F5F5; font-family: monospace; font-size: 10px;")
        self.layout.addWidget(self.text_edit)
        self.group.setLayout(self.layout)
    
    def add_event(self, tick_count: int, event_type: str, message: str):
        """Agrega un evento al log."""
        log_entry = f"[Ciclo {tick_count}] [{event_type}] {message}"
        self.text_edit.append(log_entry)
        self.text_edit.verticalScrollBar().setValue(
            self.text_edit.verticalScrollBar().maximum()
        )
    
    def clear(self):
        """Limpia el log."""
        self.text_edit.clear()


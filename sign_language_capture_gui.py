# -*- coding: utf-8 -*-
"""
CAPTURADOR CON INTERFAZ GRÁFICA
Sistema de captura de gestos de lengua de señas con GUI mejorada
"""

import cv2
import mediapipe as mp
import numpy as np
import os
import json
from datetime import datetime
import tkinter as tk
from tkinter import simpledialog, messagebox, ttk
import threading
from camera_config import read_default_camera, write_default_camera
import sys

class SignLanguageDatasetCaptureGUI:
    def __init__(self):
        # Inicializar MediaPipe
        self.mp_hands = mp.solutions.hands
        self.mp_drawing = mp.solutions.drawing_utils
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=2,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.5
        )
        
        # Directorio para guardar datos
        self.dataset_dir = "sign_language_dataset"
        os.makedirs(self.dataset_dir, exist_ok=True)
        
        # Variables de estado
        self.current_label = ""
        self.is_recording = False
        self.samples = []
        self.frame_buffer = []
        self.buffer_size = 30
        self.running = True
        self.cap = None
        self.camera_index = 0  # índice de cámara por defecto
        self.latest_results = None  # Guardar últimos resultados de MediaPipe
        self.latest_frame = None    # Guardar último frame
        
        # Crear interfaz gráfica directamente sin pedir palabra
        self.root = tk.Tk()
        self.root.title("Capturador de Lengua de Señas")
        self.root.geometry("1400x800")
        self.root.minsize(1000, 600)
        
        self.create_gui()
        
    def create_gui(self):
        """Crea la interfaz gráfica con panel lateral"""
        
        # Frame principal
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Panel lateral (izquierda)
        left_panel = ttk.Frame(main_frame, width=250)
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, padx=(0, 10))
        
        # Panel de video (derecha)
        right_panel = ttk.Frame(main_frame)
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # ===== PANEL LATERAL =====

        # Título
        title_label = tk.Label(left_panel, text="CONTROLES", font=("Arial", 14, "bold"))
        title_label.pack(pady=(0, 20))

        # Estado actual
        state_frame = ttk.LabelFrame(left_panel, text="Estado Actual", padding=10)
        state_frame.pack(fill=tk.X, pady=(0, 10))

        # Selector de cámara
        tk.Label(state_frame, text="Cámara (dispositivo):", font=("Arial", 9, "bold")).pack(anchor=tk.W, pady=(8,0))
        self.camera_combo = ttk.Combobox(state_frame, values=["0"], state="readonly", width=10)
        self.camera_combo.set(str(self.camera_index))
        self.camera_combo.pack(anchor=tk.W)
        # Al cambiar selección, aplicar nueva cámara
        self.camera_combo.bind('<<ComboboxSelected>>', lambda e: self.on_camera_change())
        scan_btn = tk.Button(state_frame, text="Detectar cámaras", command=lambda: threading.Thread(target=self.scan_cameras, daemon=True).start())
        scan_btn.pack(anchor=tk.W, pady=(5, 4))

        # Botón para guardar la selección actual como cámara predeterminada
        self.btn_set_default = tk.Button(state_frame, text="Usar como predeterminada", command=self.set_default_camera)
        self.btn_set_default.pack(anchor=tk.W, pady=(0, 8))

        tk.Label(state_frame, text="Palabra:", font=("Arial", 9, "bold")).pack(anchor=tk.W)
        self.label_display = tk.Label(state_frame, text="Ninguna", font=("Arial", 10, "italic"), 
                                       fg="blue", wraplength=200)
        self.label_display.pack(anchor=tk.W, pady=(0, 10))
        
        tk.Label(state_frame, text="Muestras:", font=("Arial", 9, "bold")).pack(anchor=tk.W)
        self.samples_display = tk.Label(state_frame, text="0", font=("Arial", 10), fg="darkgreen")
        self.samples_display.pack(anchor=tk.W)
        
        # Botones principales
        buttons_frame = ttk.LabelFrame(left_panel, text="Acciones Principales", padding=10)
        buttons_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.btn_new_word = tk.Button(buttons_frame, text="Nueva Palabra (N)", 
                                       command=self.new_word, bg="#4CAF50", 
                                       fg="white", font=("Arial", 10, "bold"), 
                                       width=20, height=2)
        self.btn_new_word.pack(pady=(0, 8))
        
        self.btn_load_word = tk.Button(buttons_frame, text="Agregar a Palabra Existente (L)", 
                                        command=self.load_existing_word, bg="#00BCD4", 
                                        fg="white", font=("Arial", 10, "bold"), 
                                        width=20, height=2)
        self.btn_load_word.pack(pady=(0, 8))
        
        self.btn_capture_static = tk.Button(buttons_frame, text="Capturar Estática (ESPACIO)", 
                                             command=self.capture_static, bg="#2196F3", 
                                             fg="white", font=("Arial", 10, "bold"), 
                                             width=20, height=2)
        self.btn_capture_static.pack(pady=(0, 8))
        
        self.btn_record_dynamic = tk.Button(buttons_frame, text="Grabar Dinámica (R)", 
                                             command=self.toggle_recording, bg="#FF9800", 
                                             fg="white", font=("Arial", 10, "bold"), 
                                             width=20, height=2)
        self.btn_record_dynamic.pack(pady=(0, 8))
        
        # Botones secundarios
        secondary_frame = ttk.LabelFrame(left_panel, text="Acciones Secundarias", padding=10)
        secondary_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.btn_delete = tk.Button(secondary_frame, text="Eliminar Última (D)", 
                                     command=self.delete_last, bg="#FF5722", 
                                     fg="white", font=("Arial", 9, "bold"), 
                                     width=20, height=1)
        self.btn_delete.pack(pady=(0, 5))
        
        self.btn_stats = tk.Button(secondary_frame, text="Estadísticas (S)", 
                                    command=self.show_stats, bg="#9C27B0", 
                                    fg="white", font=("Arial", 9, "bold"), 
                                    width=20, height=1)
        self.btn_stats.pack(pady=(0, 5))
        
        self.btn_delete_word = tk.Button(secondary_frame, text="Eliminar Palabra (E)", 
                                          command=self.delete_word, bg="#FF5722", 
                                          fg="white", font=("Arial", 9, "bold"), 
                                          width=20, height=1)
        self.btn_delete_word.pack()
        
        # Botón salir
        exit_frame = ttk.Frame(left_panel)
        exit_frame.pack(fill=tk.X, pady=(10, 0))
        
        self.btn_exit = tk.Button(exit_frame, text="SALIR (Q)", 
                                   command=self.close_app, bg="#E91E63", 
                                   fg="white", font=("Arial", 11, "bold"), 
                                   width=20, height=2)
        self.btn_exit.pack()
        
        # ===== PANEL DERECHO (VIDEO) =====
        
        # Label para video
        self.video_label = tk.Label(right_panel, bg="black", width=640, height=480)
        self.video_label.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Info en tiempo real
        info_frame = ttk.Frame(right_panel)
        info_frame.pack(fill=tk.X, padx=5, pady=(0, 5))
        
        self.info_label = tk.Label(info_frame, text="", font=("Arial", 10), fg="green")
        self.info_label.pack(anchor=tk.W)
        
        # Instrucciones
        instructions = tk.Label(info_frame, 
            text="INSTRUCCIONES: Usa los botones o presiona las teclas indicadas. Click en SALIR para terminar.",
            font=("Arial", 8), fg="gray", wraplength=400)
        instructions.pack(anchor=tk.W, pady=(5, 0))
        
        # Binding de teclado
        self.root.bind('<space>', lambda e: self.capture_static_key())
        self.root.bind('n', lambda e: self.new_word())
        self.root.bind('l', lambda e: self.load_existing_word())
        self.root.bind('r', lambda e: self.toggle_recording())
        self.root.bind('d', lambda e: self.delete_last())
        self.root.bind('s', lambda e: self.show_stats())
        self.root.bind('e', lambda e: self.delete_word())
        self.root.bind('q', lambda e: self.close_app())
        self.root.focus()

        # Iniciar escaneo inicial de cámaras (en background rápido)
        threading.Thread(target=self.scan_cameras, daemon=True).start()

    def scan_cameras(self, max_devices=6):
        """Escanea índices de cámara y actualiza el combobox"""
        found = []
        for i in range(max_devices):
            try:
                cap = cv2.VideoCapture(i)
                if cap is None:
                    continue
                ok = cap.isOpened()
                cap.release()
                if ok:
                    found.append(str(i))
            except Exception:
                continue

        if not found:
            found = [str(self.camera_index)]

        # Intentar aplicar cámara por defecto desde configuración
        default = read_default_camera()
        # Actualizar combobox en el hilo de la UI
        try:
            self.camera_combo['values'] = found
            # Si existe default y está en encontrados, usarlo
            if default is not None and str(default) in found:
                self.camera_combo.set(str(default))
                self.camera_index = int(default)
            else:
                # Mantener selección si sigue disponible, sino seleccionar la primera
                current = str(self.camera_index)
                if current in found:
                    self.camera_combo.set(current)
                else:
                    self.camera_combo.set(found[0])
                    self.camera_index = int(found[0])
        except Exception:
            pass

    def on_camera_change(self):
        """Handler cuando el usuario cambia la cámara seleccionada"""
        try:
            idx = int(self.camera_combo.get())
        except Exception:
            return

        # Cambiar la cámara en caliente si está abierta
        self.camera_index = idx
        try:
            if self.cap is not None:
                try:
                    self.cap.release()
                except Exception:
                    pass
                # Reabrir con nuevo índice
                self.cap = cv2.VideoCapture(self.camera_index)
                self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
                self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
        except Exception:
            pass

    def set_default_camera(self):
        """Guarda la cámara seleccionada como predeterminada en la configuración del proyecto"""
        try:
            idx = int(self.camera_combo.get())
        except Exception:
            messagebox.showerror("Error", "Índice de cámara inválido")
            return

        ok = write_default_camera(idx)
        if ok:
            messagebox.showinfo("Guardado", f"Cámara {idx} guardada como predeterminada")
        else:
            messagebox.showerror("Error", "No se pudo guardar la configuración")
        
    def extract_landmarks(self, hand_landmarks):
        """Extrae las coordenadas de los 21 puntos clave de la mano"""
        landmarks = []
        for landmark in hand_landmarks.landmark:
            landmarks.extend([landmark.x, landmark.y, landmark.z])
        return landmarks
    
    def calculate_angles(self, landmarks):
        """Calcula ángulos entre dedos para mejorar precisión"""
        angles = []
        fingers = [
            [0, 1, 2, 3, 4],
            [0, 5, 6, 7, 8],
            [0, 9, 10, 11, 12],
            [0, 13, 14, 15, 16],
            [0, 17, 18, 19, 20]
        ]
        
        for finger in fingers:
            p1 = np.array(landmarks[finger[0]*3:finger[0]*3+3])
            p2 = np.array(landmarks[finger[2]*3:finger[2]*3+3])
            p3 = np.array(landmarks[finger[4]*3:finger[4]*3+3])
            
            v1 = p1 - p2
            v2 = p3 - p2
            
            cos_angle = np.dot(v1, v2) / (np.linalg.norm(v1) * np.linalg.norm(v2) + 1e-6)
            angle = np.arccos(np.clip(cos_angle, -1.0, 1.0))
            angles.append(angle)
        
        return angles
    
    def save_sample(self, features, label, sample_type="static"):
        """Guarda una muestra en el dataset"""
        sample = {
            "features": features,
            "label": label,
            "type": sample_type,
            "timestamp": datetime.now().isoformat()
        }
        
        filename = f"{self.dataset_dir}/{label}_{len(self.samples)}_{sample_type}.json"
        with open(filename, 'w') as f:
            json.dump(sample, f)
        
        self.samples.append(sample)
        self.samples_display.config(text=str(len(self.samples)))
        print(f"Muestra guardada: {label} (Total: {len(self.samples)})")
    
    def get_custom_label(self):
        """Solicita palabra/seña usando GUI"""
        root = tk.Tk()
        root.withdraw()
        root.attributes('-topmost', True)
        
        while True:
            word = simpledialog.askstring(
                "Ingresa Palabra/Seña",
                "Escribe la palabra o seña que deseas capturar:\n(solo letras y espacios)",
                parent=root
            )
            
            if word is None:
                root.destroy()
                return None
            
            word = word.strip().lower()
            
            if not word:
                messagebox.showerror("Error", "Por favor ingresa una palabra válida.", parent=root)
                continue
            
            if not all(c.isalpha() or c.isspace() for c in word):
                messagebox.showerror("Error", "Solo se permiten letras y espacios.", parent=root)
                continue
            
            confirm = messagebox.askyesno(
                "Confirmar",
                f"Deseas capturar muestras para:\n\n'{word}'?",
                parent=root
            )
            
            if confirm:
                messagebox.showinfo("Exito", f"Palabra seleccionada: '{word}'", parent=root)
                root.destroy()
                return word
    
    def new_word(self):
        """Crea una NUEVA palabra (desde cero)"""
        new_label = self.get_custom_label()
        if new_label:
            self.current_label = new_label
            self.label_display.config(text=self.current_label)
            self.samples = []
            self.samples_display.config(text="0")
            self.info_label.config(text=f"Nueva palabra: {self.current_label}", fg="blue")
    
    def get_existing_words(self):
        """Obtiene lista de palabras ya capturadas"""
        if not os.path.exists(self.dataset_dir):
            return []
        
        words = set()
        for filename in os.listdir(self.dataset_dir):
            if filename.endswith(".json"):
                # El formato es: palabra_numero_tipo.json
                parts = filename.replace(".json", "").split("_")
                if len(parts) >= 2:
                    # Todo excepto los dos últimos elementos es la palabra
                    word = "_".join(parts[:-2])
                    if word:
                        words.add(word)
        
        return sorted(list(words))
    
    def count_samples_for_word(self, word):
        """Cuenta cuántas muestras existen para una palabra"""
        if not os.path.exists(self.dataset_dir):
            return 0
        
        count = 0
        for filename in os.listdir(self.dataset_dir):
            if filename.startswith(word + "_") and filename.endswith(".json"):
                count += 1
        
        return count
    
    def load_existing_word(self):
        """Carga una palabra EXISTENTE para agregar más muestras"""
        existing_words = self.get_existing_words()
        
        if not existing_words:
            messagebox.showwarning("Sin palabras", 
                "No hay palabras capturadas aún. Crea una nueva con el botón 'Nueva Palabra'")
            return
        
        # Crear ventana de selección
        root = tk.Tk()
        root.withdraw()
        root.attributes('-topmost', True)
        root.title("Seleccionar Palabra")
        
        # Crear ventana visual con lista
        select_window = tk.Toplevel(root)
        select_window.title("Selecciona una palabra para agregar más muestras")
        select_window.geometry("400x400")
        select_window.attributes('-topmost', True)
        
        # Frame con título
        title_frame = ttk.Frame(select_window)
        title_frame.pack(fill=tk.X, padx=10, pady=10)
        tk.Label(title_frame, text="Palabras disponibles:", font=("Arial", 11, "bold")).pack()
        
        # Frame con scrollbar y listbox
        list_frame = ttk.Frame(select_window)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        listbox = tk.Listbox(list_frame, yscrollcommand=scrollbar.set, font=("Arial", 10))
        scrollbar.config(command=listbox.yview)
        listbox.pack(fill=tk.BOTH, expand=True)
        
        # Agregar palabras con conteo
        for word in existing_words:
            count = self.count_samples_for_word(word)
            listbox.insert(tk.END, f"{word}  ({count} muestras)")
        
        # Variable para guardar selección
        selected_word = [None]
        
        def select_word():
            selection = listbox.curselection()
            if selection:
                idx = selection[0]
                selected_word[0] = existing_words[idx]
                select_window.destroy()
                root.destroy()
        
        # Frame con botones
        button_frame = ttk.Frame(select_window)
        button_frame.pack(fill=tk.X, padx=10, pady=10)
        
        tk.Button(button_frame, text="Seleccionar", command=select_word, 
                 bg="#4CAF50", fg="white", font=("Arial", 10, "bold"), width=15).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Cancelar", command=lambda: (select_window.destroy(), root.destroy()), 
                 bg="#f44336", fg="white", font=("Arial", 10, "bold"), width=15).pack(side=tk.LEFT, padx=5)
        
        # Double-click para seleccionar
        def on_double_click(event):
            select_word()
        
        listbox.bind('<Double-Button-1>', on_double_click)
        
        # Focus en listbox
        listbox.focus()
        
        # Esperar a que termine
        select_window.wait_window()
        
        if selected_word[0]:
            self.current_label = selected_word[0]
            self.label_display.config(text=self.current_label)
            
            # Cargar muestras existentes
            self.samples = []
            if os.path.exists(self.dataset_dir):
                for filename in os.listdir(self.dataset_dir):
                    if filename.startswith(self.current_label + "_") and filename.endswith(".json"):
                        try:
                            with open(os.path.join(self.dataset_dir, filename), 'r') as f:
                                sample = json.load(f)
                                self.samples.append(sample)
                        except:
                            pass
            
            self.samples_display.config(text=str(len(self.samples)))
            self.info_label.config(
                text=f"Palabra cargada: {self.current_label} ({len(self.samples)} muestras existentes). " + 
                     "Puedes agregar más.",
                fg="green")
    
    def change_word(self):
        """Cambia la palabra actual (mantener para compatibilidad)"""
        new_label = self.get_custom_label()
        if new_label:
            self.current_label = new_label
            self.label_display.config(text=self.current_label)
            self.info_label.config(text=f"Palabra cambiada a: {self.current_label}")
    
    def capture_static(self):
        """Captura muestra estática"""
        # Si no hay palabra, pedir una
        if not self.current_label:
            self.new_word()
            if not self.current_label:
                # Usuario canceló
                return
        
        if self.latest_results is None or not self.latest_results.multi_hand_landmarks:
            messagebox.showwarning("Advertencia", "No se detecta mano. Coloca tu mano frente a la cámara")
            return
        
        # Capturar landmarks de la primera mano detectada
        landmarks = self.extract_landmarks(self.latest_results.multi_hand_landmarks[0])
        angles = self.calculate_angles(landmarks)
        features = landmarks + angles
        self.save_sample(features, self.current_label, "static")
        
        self.info_label.config(text=f"Muestra capturada: {self.current_label} (Total: {len(self.samples)})", fg="green")
    
    def capture_static_key(self):
        """Captura estática cuando presiona ESPACIO (wrapper para event binding)"""
        self.capture_static()
    
    def toggle_recording(self):
        """Activa/desactiva grabación de seña dinámica"""
        # Si no hay palabra, pedir una
        if not self.current_label:
            self.new_word()
            if not self.current_label:
                # Usuario canceló
                return
        
        self.is_recording = not self.is_recording
        if self.is_recording:
            self.frame_buffer = []
            self.btn_record_dynamic.config(bg="#FF0000")
            self.info_label.config(text="GRABANDO seña dinámica...", fg="red")
        else:
            self.btn_record_dynamic.config(bg="#FF9800")
            self.info_label.config(text="Grabación detenida", fg="green")
    
    def delete_last(self):
        """Elimina la última muestra"""
        if self.samples:
            removed = self.samples.pop()
            self.samples_display.config(text=str(len(self.samples)))
            messagebox.showinfo("Eliminada", f"Se eliminó la última muestra de '{removed['label']}'")
            self.info_label.config(text="Última muestra eliminada")
        else:
            messagebox.showwarning("Vacío", "No hay muestras para eliminar")
    
    def delete_word(self):
        """Elimina una palabra completa con todas sus muestras y archivos"""
        if not self.samples:
            messagebox.showwarning("Vacío", "No hay palabras para eliminar")
            return
        
        # Obtener lista única de palabras
        words = list(set([sample['label'] for sample in self.samples]))
        
        if not words:
            messagebox.showwarning("Vacío", "No hay palabras disponibles")
            return
        
        # Crear diálogo para seleccionar palabra
        root_dialog = tk.Tk()
        root_dialog.withdraw()
        root_dialog.attributes('-topmost', True)
        
        # Mostrar lista de palabras con numeración
        word_list = "\n".join([f"{i+1}. {word}" for i, word in enumerate(sorted(words))])
        
        word = simpledialog.askstring(
            "Eliminar Palabra Completa",
            f"Palabras disponibles:\n\n{word_list}\n\n"
            f"Ingresa la palabra que deseas eliminar\n(junto con TODAS sus muestras):",
            parent=root_dialog
        )
        
        root_dialog.destroy()
        
        if word is None or not word.strip():
            return
        
        word = word.strip().lower()
        
        if word not in words:
            messagebox.showerror("No encontrada", f"La palabra '{word}' no existe en el dataset")
            return
        
        # Confirmar eliminación
        count = sum(1 for s in self.samples if s['label'] == word)
        confirm = messagebox.askyesno(
            "Confirmar Eliminación",
            f"¿Estás seguro de que deseas eliminar la palabra:\n\n'{word}'\n\n"
            f"Se eliminarán {count} muestras de forma permanente.\n\n"
            f"Esta acción NO se puede deshacer."
        )
        
        if not confirm:
            return
        
        # Eliminar muestras del dataset en memoria
        removed_count = 0
        self.samples = [s for s in self.samples if s['label'] != word]
        
        # Eliminar archivos del dataset en disco
        try:
            for filename in os.listdir(self.dataset_dir):
                if filename.startswith(f"{word}_"):
                    file_path = os.path.join(self.dataset_dir, filename)
                    os.remove(file_path)
                    removed_count += 1
        except Exception as e:
            messagebox.showerror("Error", f"Error al eliminar archivos: {str(e)}")
            return
        
        # Actualizar UI
        self.samples_display.config(text=str(len(self.samples)))
        self.info_label.config(text=f"Palabra '{word}' eliminada ({removed_count} archivos)", fg="orange")
        
        messagebox.showinfo(
            "Eliminada",
            f"Palabra '{word}' eliminada correctamente.\n\n"
            f"Archivos eliminados: {removed_count}\n"
            f"Muestras restantes: {len(self.samples)}"
        )
    
    def show_stats(self):
        """Muestra estadísticas del dataset"""
        if not self.samples:
            messagebox.showinfo("Estadísticas", "No hay muestras capturadas aún")
            return
        
        label_counts = {}
        static_counts = {}
        dynamic_counts = {}
        
        for sample in self.samples:
            label = sample['label']
            sample_type = sample['type']
            
            label_counts[label] = label_counts.get(label, 0) + 1
            
            if sample_type == "static":
                static_counts[label] = static_counts.get(label, 0) + 1
            else:
                dynamic_counts[label] = dynamic_counts.get(label, 0) + 1
        
        stats_text = f"Total de muestras: {len(self.samples)}\n\nPor palabra:\n"
        for label in sorted(label_counts.keys()):
            static = static_counts.get(label, 0)
            dynamic = dynamic_counts.get(label, 0)
            stats_text += f"{label}: {label_counts[label]} (E:{static} D:{dynamic})\n"
        
        messagebox.showinfo("Estadísticas del Dataset", stats_text)
    
    def capture_video(self):
        """Thread para capturar video"""
        # Usar el índice seleccionado por el usuario
        try:
            self.camera_index = int(self.camera_combo.get())
        except Exception:
            self.camera_index = 0

        self.cap = cv2.VideoCapture(self.camera_index)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
        
        while self.running:
            ret, frame = self.cap.read()
            if not ret:
                break
            
            frame = cv2.flip(frame, 1)
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            # Procesar con MediaPipe
            results = self.hands.process(rgb_frame)
            
            # Guardar últimos resultados para captura
            self.latest_results = results
            self.latest_frame = frame.copy()
            
            # Dibujar información
            info_y = 30
            cv2.putText(frame, f"Palabra: {self.current_label if self.current_label else 'Ninguna'}", 
                       (10, info_y), cv2.FONT_HERSHEY_DUPLEX, 0.8, (0, 255, 0), 2)
            info_y += 30
            cv2.putText(frame, f"Muestras: {len(self.samples)}", 
                       (10, info_y), cv2.FONT_HERSHEY_DUPLEX, 0.8, (0, 255, 0), 2)
            
            if self.is_recording:
                cv2.putText(frame, "GRABANDO...", (10, 90), 
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
                cv2.circle(frame, (frame.shape[1] - 30, 30), 10, (0, 0, 255), -1)
            
            # Detectar manos
            if results.multi_hand_landmarks:
                for hand_landmarks in results.multi_hand_landmarks:
                    self.mp_drawing.draw_landmarks(frame, hand_landmarks, 
                                                   self.mp_hands.HAND_CONNECTIONS)
                    
                    landmarks = self.extract_landmarks(hand_landmarks)
                    angles = self.calculate_angles(landmarks)
                    features = landmarks + angles
                    
                    if self.is_recording and self.current_label:
                        self.frame_buffer.append(features)
                        if len(self.frame_buffer) >= self.buffer_size:
                            self.save_sample(self.frame_buffer.copy(), 
                                           self.current_label, "dynamic")
                            self.frame_buffer = []
                            self.is_recording = False
                            self.btn_record_dynamic.config(bg="#FF9800")
            
            # Mostrar video en tkinter - AJUSTAR A TAMAÑO DISPONIBLE
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # Calcular tamaño dinámico basado en el ancho del label
            label_width = self.video_label.winfo_width()
            label_height = self.video_label.winfo_height()
            
            # Si el label aún no tiene tamaño, usar valores por defecto
            if label_width <= 1 or label_height <= 1:
                label_width = 1000
                label_height = 600
            
            # Redimensionar manteniendo aspecto
            frame_resized = cv2.resize(frame_rgb, (label_width, label_height))
            
            import PIL.Image, PIL.ImageTk
            img = PIL.Image.fromarray(frame_resized)
            photo = PIL.ImageTk.PhotoImage(image=img)
            self.video_label.config(image=photo)
            self.video_label.image = photo
            
            # Sin manejo de teclas de cv2 - se usa Tkinter en su lugar
            # Las teclas se manejan mediante root.bind() en create_gui()
            cv2.waitKey(1)  # Solo para timing, sin procesar teclas
        
        self.cap.release()
        cv2.destroyAllWindows()
    
    def close_app(self):
        """Cierra la aplicación"""
        self.running = False
        if self.cap:
            self.cap.release()
        cv2.destroyAllWindows()
        self.hands.close()
        
        print(f"\nDataset guardado en: {self.dataset_dir}/")
        print(f"Total de muestras: {len(self.samples)}")
        
        self.root.quit()
    
    def run(self):
        """Inicia la aplicación"""
        # Actualizar display inicial
        self.label_display.config(text=self.current_label if self.current_label else "Ninguna")
        
        # Iniciar captura de video en thread separado
        video_thread = threading.Thread(target=self.capture_video, daemon=True)
        video_thread.start()
        
        # Iniciar interfaz
        self.root.mainloop()


if __name__ == "__main__":
    app = SignLanguageDatasetCaptureGUI()
    app.run()

#!/usr/bin/env python3
"""
DETECTOR CON INTERFAZ GRÁFICA
Sistema de detección en tiempo real con GUI mejorada
"""

import cv2
import mediapipe as mp
import numpy as np
import joblib
from collections import deque
import time
import tkinter as tk
from tkinter import messagebox, ttk
import threading
from PIL import Image, ImageTk
import os
import sys
from queue import Queue
from camera_config import read_default_camera, write_default_camera

# Configurar logging a archivo
LOG_FILE = "detector_debug.log"
def debug_log(msg):
    """Log a archivo y a consola (con manejo de encoding)"""
    timestamp = time.strftime("%H:%M:%S")
    log_msg = f"[{timestamp}] {msg}"
    # Imprimir a consola con encoding seguro
    try:
        print(log_msg)
    except UnicodeEncodeError:
        print(log_msg.encode('utf-8', 'replace').decode('utf-8'))
    # Guardar a archivo
    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(log_msg + "\n")
    except:
        pass

class SignLanguageDetectorGUI:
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
        
        # Cargar modelo
        if not os.path.exists('sign_language_model.pkl'):
            messagebox.showerror("Error", "No existe modelo entrenado.\nDebes entrenar primero.")
            return
        
        print("Cargando modelo...")
        model_data = joblib.load('sign_language_model.pkl')
        self.model = model_data['model']
        self.label_encoder = model_data['label_encoder']
        debug_log(f"[OK] Modelo cargado. Clases: {list(self.label_encoder.classes_)}")
        
        # Variables de estado
        self.running = True
        self.cap = None
        
        # Queue para frames (thread-safe)
        self.frame_queue = Queue(maxsize=1)
        self.ui_update_flag = False
        
        # Intentar cargar cámara guardada, sino usar 0 (cámara interna del dispositivo)
        default_cam = read_default_camera()
        self.camera_index = default_cam if default_cam is not None else 0  # 0 = cámara interna por defecto
        
        self.latest_frame = None
        self.latest_results = None
        self.prediction_buffer = deque(maxlen=10)
        self.confidence_threshold = 0.6
        self.fps_buffer = deque(maxlen=30)
        self.last_prediction = ""
        self.last_confidence = 0.0
        self.current_prediction = None
        self.current_confidence = 0.0
        self.current_imgtk = None  # Guardar referencia a la imagen actual
        self.photo_label_initialized = False  # Flag para inicialización
        
        # Crear interfaz gráfica
        self.root = tk.Tk()
        self.root.title("Detector de Lengua de Señas - Tiempo Real")
        self.root.geometry("1400x800")
        self.root.minsize(1000, 600)
        
        # Asegurar que la ventana se vea
        self.root.deiconify()
        self.root.lift()
        self.root.focus()
        
        self.create_gui()
        
    def create_gui(self):
        """Crea la interfaz gráfica con panel lateral"""
        
        # Frame principal
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Panel lateral (izquierda)
        left_panel = ttk.Frame(main_frame, width=280)
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, padx=(0, 10))
        left_panel.pack_propagate(False)
        
        # Panel de video (derecha)
        right_panel = ttk.Frame(main_frame)
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # ===== PANEL LATERAL =====
        
        # Título
        title_label = tk.Label(left_panel, text="🔍 DETECTOR", font=("Arial", 14, "bold"))
        title_label.pack(pady=(0, 20))
        
        # Marco de información actual
        info_frame = ttk.LabelFrame(left_panel, text="📊 Información Actual", padding=10)
        info_frame.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(info_frame, text="Seña Detectada:", font=("Arial", 9, "bold")).pack(anchor=tk.W)
        self.prediction_display = tk.Label(info_frame, text="Esperando...", 
                                          font=("Arial", 11, "bold"), fg="blue", wraplength=200)
        self.prediction_display.pack(anchor=tk.W, pady=(0, 10))
        
        tk.Label(info_frame, text="Confianza:", font=("Arial", 9, "bold")).pack(anchor=tk.W)
        self.confidence_display = tk.Label(info_frame, text="0%", 
                                          font=("Arial", 10), fg="gray")
        self.confidence_display.pack(anchor=tk.W, pady=(0, 10))
        
        tk.Label(info_frame, text="FPS:", font=("Arial", 9, "bold")).pack(anchor=tk.W)
        self.fps_display = tk.Label(info_frame, text="0", 
                                   font=("Arial", 10), fg="darkgreen")
        self.fps_display.pack(anchor=tk.W, pady=(0, 10))
        
        # Marco de última detección
        last_frame = ttk.LabelFrame(left_panel, text="🔔 Última Detección", padding=10)
        last_frame.pack(fill=tk.X, pady=(0, 15))
        
        tk.Label(last_frame, text="Seña:", font=("Arial", 9, "bold")).pack(anchor=tk.W)
        self.last_pred_display = tk.Label(last_frame, text="---", 
                                         font=("Arial", 10), fg="purple", wraplength=200)
        self.last_pred_display.pack(anchor=tk.W, pady=(0, 5))
        
        tk.Label(last_frame, text="Confianza:", font=("Arial", 9, "bold")).pack(anchor=tk.W)
        self.last_conf_display = tk.Label(last_frame, text="0%", 
                                         font=("Arial", 9), fg="gray")
        self.last_conf_display.pack(anchor=tk.W)
        
        # Separador
        ttk.Separator(left_panel, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=15)
        
        # Marco de información del modelo
        model_frame = ttk.LabelFrame(left_panel, text="🧠 Modelo", padding=10)
        model_frame.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(model_frame, text="Clases:", font=("Arial", 9, "bold")).pack(anchor=tk.W)
        classes_text = ", ".join(self.label_encoder.classes_)
        self.classes_display = tk.Label(model_frame, text=classes_text, 
                                       font=("Arial", 8), fg="darkblue", wraplength=200, 
                                       justify=tk.LEFT)
        self.classes_display.pack(anchor=tk.W, pady=(0, 10))
        
        tk.Label(model_frame, text=f"Total: {len(self.label_encoder.classes_)} clases", 
                font=("Arial", 9)).pack(anchor=tk.W)
        
        # Separador
        ttk.Separator(left_panel, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=15)
        
        # Selector de cámara
        cam_frame = ttk.LabelFrame(left_panel, text="📷 Cámara", padding=8)
        cam_frame.pack(fill=tk.X, pady=(0, 10))

        tk.Label(cam_frame, text="Dispositivo:", font=("Arial", 9)).pack(anchor=tk.W)
        self.camera_combo = ttk.Combobox(cam_frame, values=[str(self.camera_index)], state='readonly', width=10)
        self.camera_combo.set(str(self.camera_index))
        self.camera_combo.pack(anchor=tk.W, pady=(2, 4))
        self.camera_combo.bind('<<ComboboxSelected>>', lambda e: self.on_camera_change())
        scan_btn = ttk.Button(cam_frame, text="Detectar cámaras", command=lambda: threading.Thread(target=self.scan_cameras, daemon=True).start())
        scan_btn.pack(fill=tk.X)

        # Botón para guardar la selección actual como cámara predeterminada
        btn_set_default = ttk.Button(cam_frame, text="Usar como predeterminada", command=lambda: self._set_default_camera())
        btn_set_default.pack(fill=tk.X, pady=(6, 0))
        
        # Separador
        ttk.Separator(left_panel, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=15)
        
        # Botón Salir
        btn_frame = ttk.Frame(left_panel)
        btn_frame.pack(fill=tk.X, pady=(0, 10))
        ttk.Button(btn_frame, text="❌ Salir", command=self.stop).pack(fill=tk.X)
        
        # ===== PANEL DE VIDEO =====
        
        video_frame = ttk.LabelFrame(right_panel, text="📹 Video en Tiempo Real", padding=5)
        video_frame.pack(fill=tk.BOTH, expand=True)
        
        video_frame.grid_rowconfigure(0, weight=1)
        video_frame.grid_columnconfigure(0, weight=1)
        
        self.video_label = tk.Label(video_frame, bg="black")
        self.video_label.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Vincular teclas
        self.root.bind('q', lambda e: self.stop())
        self.root.bind('Q', lambda e: self.stop())
        self.root.bind('c', lambda e: self.clear_history())
        self.root.bind('C', lambda e: self.clear_history())
        self.root.bind('p', lambda e: self.take_screenshot())
        self.root.bind('P', lambda e: self.take_screenshot())
        
        # La cámara ya fue establecida en __init__ a partir de camera_config.json
        # No necesitamos obtenerla del combo aquí
        debug_log(f"Usando cámara: {self.camera_index}")

        self.cap = cv2.VideoCapture(self.camera_index)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
        
        # Verificar que la cámara se abrió correctamente
        if not self.cap.isOpened():
            debug_log(f"ERROR: No se pudo abrir cámara {self.camera_index}")
            messagebox.showerror("Error de Cámara", f"No se pudo abrir la cámara {self.camera_index}")
        else:
            debug_log(f"[OK] Cámara {self.camera_index} abierta correctamente")
        
        # Iniciar thread de video
        self.capture_thread = threading.Thread(target=self.capture_video, daemon=True)
        self.capture_thread.start()
        
        # Iniciar thread de actualización de UI
        self.update_ui_thread = threading.Thread(target=self.update_ui_loop, daemon=True)
        self.update_ui_thread.start()

        # Escaneo inicial de cámaras en background
        threading.Thread(target=self.scan_cameras, daemon=True).start()

    def scan_cameras(self, max_devices=6):
        """Escanea índices de cámara y actualiza el combobox"""
        debug_log(f"Escaneando cámaras (0-{max_devices-1})...")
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
                    debug_log(f"  [OK] Cámara {i} disponible")
            except Exception as e:
                debug_log(f"  [ERROR] Cámara {i} error: {e}")
                continue

        if not found:
            found = [str(self.camera_index)]
            debug_log(f"No se encontraron cámaras, usando índice por defecto: {self.camera_index}")

        debug_log(f"Cámaras encontradas: {found}")
        
        try:
            self.camera_combo['values'] = found
            current = str(self.camera_index)
            if current in found:
                self.camera_combo.set(current)
                debug_log(f"Cámara actual configurada a: {current}")
            else:
                self.camera_combo.set(found[0])
                self.camera_index = int(found[0])
                debug_log(f"Cámara cambiada a: {found[0]}")
        except Exception as e:
            debug_log(f"Error actualizando combobox: {e}")

    def _set_default_camera(self):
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

    def on_camera_change(self):
        """Handler para cambiar la cámara en caliente"""
        try:
            idx = int(self.camera_combo.get())
        except Exception as e:
            debug_log(f"Error al obtener índice de cámara: {e}")
            return

        self.camera_index = idx
        debug_log(f"Cambiando a cámara {idx}...")
        
        try:
            # Liberar cámara anterior
            if self.cap is not None:
                try:
                    self.cap.release()
                    debug_log(f"Cámara anterior liberada")
                except Exception as e:
                    debug_log(f"Error liberando cámara: {e}")
            
            # Abrir nueva cámara
            self.cap = cv2.VideoCapture(self.camera_index)
            
            # Verificar que se abrió correctamente
            if self.cap.isOpened():
                self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
                self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
                debug_log(f"[OK] Cámara {idx} abierta correctamente")
            else:
                debug_log(f"[ERROR] Error: No se pudo abrir cámara {idx}")
                messagebox.showerror("Error", f"No se pudo abrir la cámara {idx}")
                
        except Exception as e:
            debug_log(f"Error al cambiar cámara: {e}")
            messagebox.showerror("Error", f"Error al cambiar cámara: {e}")
    
    def extract_landmarks(self, hand_landmarks):
        """Extrae las coordenadas de los 21 puntos clave"""
        landmarks = []
        for landmark in hand_landmarks.landmark:
            landmarks.extend([landmark.x, landmark.y, landmark.z])
        return landmarks
    
    def calculate_angles(self, landmarks):
        """Calcula ángulos entre dedos"""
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
    
    def predict(self, features):
        """Realiza predicción y retorna etiqueta con confianza"""
        probas = self.model.predict_proba([features])[0]
        max_proba_idx = np.argmax(probas)
        confidence = probas[max_proba_idx]
        
        if confidence < self.confidence_threshold:
            return None, 0.0
        
        prediction = self.label_encoder.inverse_transform([max_proba_idx])[0]
        return prediction, confidence
    
    def smooth_prediction(self, prediction):
        """Suaviza predicciones usando buffer"""
        if prediction is None:
            return None, 0.0
        
        self.prediction_buffer.append(prediction)
        
        if len(self.prediction_buffer) < 5:
            return None, 0.0
        
        predictions = list(self.prediction_buffer)
        most_common = max(set(predictions), key=predictions.count)
        confidence = predictions.count(most_common) / len(predictions)
        
        return most_common, confidence
    
    def capture_video(self):
        """Captura video y procesa detecciones"""
        frame_count = 0
        debug_log("[OK] Iniciando captura de video...")
        debug_log(f"[DEBUG] capture_video() thread ejecutándose")
        
        try:
            # Configurar cámara para mejor rendimiento y menor latencia
            if self.cap is None:
                debug_log("[ERROR] self.cap es None!")
                return
            
            self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)   # Buffer mínimo (CRÍTICO)
            self.cap.set(cv2.CAP_PROP_AUTOFOCUS, 1)    # Autofocus habilitado
            
            # CAP_PROP_FOCUS_MODE no está disponible en Windows, se ignora
            if hasattr(cv2, 'CAP_PROP_FOCUS_MODE'):
                self.cap.set(cv2.CAP_PROP_FOCUS_MODE, 0)   # Modo de enfoque automático
            
            self.cap.set(cv2.CAP_PROP_FPS, 30)         # Limitar FPS de captura
            
            debug_log(f"[DEBUG] Cámara configurada, entrando al loop principal")
            
        except Exception as e:
            debug_log(f"[ERROR] Error configurando cámara: {e}")
            import traceback
            debug_log(f"[ERROR] Traceback: {traceback.format_exc()}")
            return
        
        while self.running:
            try:
                start_time = time.time()
                ret, frame = self.cap.read()
                
                frame_count += 1
                if frame_count == 1:
                    debug_log(f"DEBUG: Primera captura - ret={ret}, frame shape={frame.shape if ret else 'N/A'}")
                
                if not ret:
                    if frame_count == 1:
                        debug_log(f"ERROR: No se pudo capturar frame! ret={ret}")
                    continue
                
                # Voltear para efecto espejo (operación ultra-rápida)
                frame = cv2.flip(frame, 1)
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                
                # Procesar con MediaPipe
                results = self.hands.process(rgb_frame)
                
                self.current_prediction = None
                self.current_confidence = 0.0
                
                # Detectar manos y predecir
                if results.multi_hand_landmarks and results.multi_handedness:
                    for hand_landmarks, handedness in zip(results.multi_hand_landmarks,
                                                         results.multi_handedness):
                        # Dibujar landmarks
                        self.mp_drawing.draw_landmarks(
                            frame, hand_landmarks, self.mp_hands.HAND_CONNECTIONS,
                            self.mp_drawing.DrawingSpec(color=(0, 255, 0), thickness=2, circle_radius=2),
                            self.mp_drawing.DrawingSpec(color=(255, 0, 0), thickness=2)
                        )
                        
                        # Extraer características y predecir
                        landmarks = self.extract_landmarks(hand_landmarks)
                        angles = self.calculate_angles(landmarks)
                        features = landmarks + angles
                        
                        prediction, confidence = self.predict(features)
                        
                        # Suavizar predicción
                        if prediction:
                            smoothed_pred, smoothed_conf = self.smooth_prediction(prediction)
                            if smoothed_pred:
                                self.current_prediction = smoothed_pred
                                self.current_confidence = smoothed_conf
                                
                                # Actualizar historial si confianza alta
                                if smoothed_conf > 0.7:
                                    self.last_prediction = smoothed_pred
                                    self.last_confidence = smoothed_conf
                
                # Calcular FPS
                fps = 1.0 / (time.time() - start_time)
                self.fps_buffer.append(fps)
                avg_fps = np.mean(self.fps_buffer)
                
                # Dibujar información
                self.draw_info(frame, self.current_prediction, self.current_confidence, avg_fps)
                
                # Guardar frame para mostrar en UI (sin copias innecesarias)
                self.latest_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                self.latest_results = results
                
            except Exception as e:
                debug_log(f"Error en captura: {e}")
    
    def draw_info(self, frame, prediction, confidence, fps):
        """Dibuja información en pantalla"""
        h, w = frame.shape[:2]
        
        # Fondo semi-transparente
        overlay = frame.copy()
        cv2.rectangle(overlay, (10, 10), (w - 10, 180), (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.5, frame, 0.5, 0, frame)
        
        # Título
        cv2.putText(frame, "DETECTOR - LENGUA DE SEÑAS", 
                   (20, 40), cv2.FONT_HERSHEY_DUPLEX, 1, (255, 255, 255), 2)
        
        # FPS
        cv2.putText(frame, f"FPS: {fps:.1f}", 
                   (w - 150, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
        # Predicción actual
        if prediction:
            if confidence > 0.8:
                color = (0, 255, 0)  # Verde
            elif confidence > 0.6:
                color = (0, 255, 255)  # Amarillo
            else:
                color = (0, 165, 255)  # Naranja
            
            cv2.putText(frame, f"Seña: {prediction.upper()}", 
                       (20, 100), cv2.FONT_HERSHEY_DUPLEX, 1.5, color, 2)
            cv2.putText(frame, f"Confianza: {confidence:.0%}", 
                       (20, 140), cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)
        else:
            cv2.putText(frame, "Esperando seña...", 
                       (20, 100), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (128, 128, 128), 2)
        
        # Historial (esquina inferior)
        if self.last_prediction:
            history_y = h - 40
            overlay = frame.copy()
            cv2.rectangle(overlay, (10, history_y - 50), (w - 10, h - 10), (0, 0, 0), -1)
            cv2.addWeighted(overlay, 0.5, frame, 0.5, 0, frame)
            
            cv2.putText(frame, f"Última: {self.last_prediction.upper()} ({self.last_confidence:.0%})", 
                       (20, history_y - 15), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (200, 200, 200), 2)
    
    def update_ui_loop(self):
        """Actualiza la interfaz gráfica en tiempo real (en thread separado)"""
        debug_log("[OK] update_ui_loop iniciado")
        
        last_frame_id = None
        
        while self.running:
            try:
                if self.latest_frame is not None:
                    # Solo actualizar si hay un nuevo frame
                    current_frame_id = id(self.latest_frame)
                    if current_frame_id != last_frame_id:
                        # Hacer una copia para evitar race conditions
                        frame_copy = self.latest_frame.copy()
                        last_frame_id = current_frame_id
                        
                        # Usar after() para actualizar desde el thread principal de Tkinter
                        try:
                            self.root.after(0, lambda: self._update_image_direct(frame_copy))
                        except:
                            pass
                        
                        # Actualizar labels también
                        try:
                            self.root.after(0, lambda: self._update_labels_direct())
                        except:
                            pass
                
                # Sleep muy corto para máxima responsividad
                time.sleep(0.016)  # ~60 fps
                
            except Exception as e:
                debug_log(f"Error en update_ui_loop: {e}")
    
    def _update_labels_direct(self):
        """Actualiza labels directamente desde el thread"""
        try:
            if self.current_prediction:
                self.prediction_display.config(text=self.current_prediction.upper(), fg="green")
                self.confidence_display.config(text=f"{self.current_confidence:.0%}", fg="green")
            else:
                self.prediction_display.config(text="Esperando...", fg="blue")
                self.confidence_display.config(text="0%", fg="gray")
            
            if self.last_prediction:
                self.last_pred_display.config(text=self.last_prediction.upper(), fg="purple")
                self.last_conf_display.config(text=f"{self.last_confidence:.0%}")
            
            avg_fps = np.mean(self.fps_buffer) if self.fps_buffer else 0
            self.fps_display.config(text=f"{avg_fps:.1f}")
        except Exception:
            pass
    
    def _update_image_direct(self, frame):
        """Actualiza imagen con máxima eficiencia para evitar parpadeos"""
        try:
            # Validar frame primero
            if frame is None or len(frame.shape) != 3 or frame.shape[2] != 3:
                return
            
            # Obtener dimensiones del label
            label_width = self.video_label.winfo_width()
            label_height = self.video_label.winfo_height()
            
            # Si el label aún no tiene dimensiones, usar dimensiones del frame
            if label_width < 10 or label_height < 10:
                # Usar dimensiones del frame original
                label_height, label_width = frame.shape[:2]
            
            # Validar que tenemos dimensiones válidas
            if label_width < 10 or label_height < 10:
                return
            
            # Redimensionar con interpolación rápida
            try:
                frame_resized = cv2.resize(frame, (label_width, label_height), interpolation=cv2.INTER_LINEAR)
            except Exception as e:
                debug_log(f"Error redimensionando: {e}")
                return
            
            # Convertir a PIL directamente
            try:
                img = Image.fromarray(frame_resized)
            except Exception as e:
                debug_log(f"Error convirtiendo a PIL: {e}")
                return
            
            # Crear PhotoImage
            try:
                self.current_imgtk = ImageTk.PhotoImage(image=img)
            except Exception as e:
                debug_log(f"Error creando PhotoImage: {e}")
                return
            
            # Actualizar label de forma segura
            try:
                self.video_label.configure(image=self.current_imgtk)
            except Exception as e:
                debug_log(f"Error configurando label: {e}")
                return
            
            if not self.photo_label_initialized:
                self.photo_label_initialized = True
                debug_log("[OK] Video comenzo a mostrarse")
                
        except Exception as e:
            debug_log(f"Error general en _update_image_direct: {e}")
    
    def take_screenshot(self):
        """Captura pantalla"""
        if self.latest_frame is not None:
            filename = f"screenshot_{int(time.time())}.png"
            cv2.imwrite(filename, cv2.cvtColor(self.latest_frame, cv2.COLOR_RGB2BGR))
            debug_log(f"[OK] Captura guardada: {filename}")
    
    def clear_history(self):
        """Limpia el historial"""
        self.last_prediction = ""
        self.last_confidence = 0.0
        self.prediction_buffer.clear()
        self.last_pred_display.config(text="---")
        self.last_conf_display.config(text="0%")
    
    def stop(self):
        """Detiene la aplicación"""
        self.running = False
        if self.cap:
            self.cap.release()
        self.hands.close()
        self.root.quit()


def main():
    app = SignLanguageDetectorGUI()
    if app.root is not None:
        app.root.mainloop()


if __name__ == "__main__":
    main()

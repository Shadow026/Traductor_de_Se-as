#!/usr/bin/env python3
"""
ENTRENADOR CON INTERFAZ GRÁFICA
Muestra logs en tiempo real del entrenamiento del modelo
"""

import json
import numpy as np
import os
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import classification_report, confusion_matrix
import joblib
import threading
import tkinter as tk
from tkinter import ttk
import sys
from io import StringIO

class SignLanguageTrainerGUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Entrenador de Modelo - Lengua de Señas")
        self.root.geometry("1000x700")
        self.root.minsize(800, 500)
        
        # Grid responsivo
        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_columnconfigure(0, weight=1)
        
        # Variables
        self.model = None
        self.label_encoder = LabelEncoder()
        self.X_train = None
        self.X_test = None
        self.y_train = None
        self.y_test = None
        self.dataset_dir = "sign_language_dataset"
        self.training_done = False
        
        self.create_gui()
        self.log("✓ Sistema iniciado")
        self.log("Click en 'COMENZAR ENTRENAMIENTO' para iniciar")
        
    def create_gui(self):
        """Crea la interfaz gráfica"""
        
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        main_frame.grid_rowconfigure(1, weight=1)
        main_frame.grid_columnconfigure(0, weight=1)
        
        # Título
        title = ttk.Label(main_frame, text="🧠 Entrenador de Modelo", 
                         font=("Arial", 18, "bold"))
        title.grid(row=0, column=0, columnspan=2, pady=(0, 20), sticky=(tk.W, tk.E))
        
        # Frame principal con dos columnas
        content_frame = ttk.Frame(main_frame)
        content_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        content_frame.grid_rowconfigure(0, weight=1)
        content_frame.grid_columnconfigure(0, weight=1)
        content_frame.grid_columnconfigure(1, weight=0)
        
        # PANEL IZQUIERDO - LOGS
        log_frame = ttk.LabelFrame(content_frame, text="📝 Logs del Entrenamiento", padding="10")
        log_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 10))
        
        log_frame.grid_rowconfigure(0, weight=1)
        log_frame.grid_columnconfigure(0, weight=1)
        
        # Text widget con scroll
        self.log_text = tk.Text(log_frame, height=30, width=70, wrap=tk.WORD, 
                               font=("Courier", 9), bg="#1e1e1e", fg="#00ff00")
        self.log_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        scrollbar = ttk.Scrollbar(log_frame, orient=tk.VERTICAL, command=self.log_text.yview)
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        self.log_text['yscrollcommand'] = scrollbar.set
        
        # PANEL DERECHO - CONTROLES
        control_frame = ttk.LabelFrame(content_frame, text="⚙️  Controles", padding="10", width=200)
        control_frame.grid(row=0, column=1, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(10, 0))
        control_frame.grid_rowconfigure(5, weight=1)
        
        # Botón Comenzar
        self.btn_start = ttk.Button(control_frame, text="▶️  COMENZAR\nENTRENAMIENTO", 
                                    command=self.start_training, width=18)
        self.btn_start.grid(row=0, column=0, padx=5, pady=(0, 10), sticky=(tk.W, tk.E))
        
        # Separador
        ttk.Separator(control_frame, orient=tk.HORIZONTAL).grid(row=1, column=0, 
                                                                  sticky=(tk.W, tk.E), pady=10)
        
        # Información
        info_frame = ttk.LabelFrame(control_frame, text="ℹ️  Información", padding="8")
        info_frame.grid(row=2, column=0, sticky=(tk.W, tk.E), padx=5)
        
        tk.Label(info_frame, text="Estado:", font=("Arial", 9, "bold")).pack(anchor=tk.W)
        self.status_label = tk.Label(info_frame, text="Listo", font=("Arial", 9), 
                                     fg="green", wraplength=150)
        self.status_label.pack(anchor=tk.W, pady=(0, 10))
        
        tk.Label(info_frame, text="Progreso:", font=("Arial", 9, "bold")).pack(anchor=tk.W)
        self.progress_label = tk.Label(info_frame, text="0%", font=("Arial", 9), fg="blue")
        self.progress_label.pack(anchor=tk.W, pady=(0, 10))
        
        self.progress = ttk.Progressbar(info_frame, mode='determinate', length=180)
        self.progress.pack(anchor=tk.W, pady=(0, 10))
        
        tk.Label(info_frame, text="Muestras cargadas:", font=("Arial", 9, "bold")).pack(anchor=tk.W)
        self.samples_label = tk.Label(info_frame, text="0", font=("Arial", 9), fg="darkblue")
        self.samples_label.pack(anchor=tk.W)
        
        # Botón Limpiar Log
        ttk.Button(control_frame, text="🗑️  Limpiar Log", 
                  command=self.clear_log).grid(row=3, column=0, padx=5, pady=(10, 0), 
                                              sticky=(tk.W, tk.E))
        
        # Espacio
        ttk.Frame(control_frame).grid(row=4, column=0)
        
        # Botón Salir
        ttk.Button(control_frame, text="❌ Salir", 
                  command=self.root.quit).grid(row=5, column=0, padx=5, pady=(10, 0), 
                                              sticky=(tk.W, tk.E, tk.S))
        
        # Frame inferior - Estado general
        status_frame = ttk.Frame(main_frame)
        status_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(10, 0))
        
        self.final_status = ttk.Label(status_frame, text="", font=("Arial", 9, "italic"))
        self.final_status.pack(anchor=tk.W)
    
    def log(self, message):
        """Agrega mensaje al log con timestamp"""
        from datetime import datetime
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        self.log_text.insert(tk.END, f"[{timestamp}] {message}\n")
        self.log_text.see(tk.END)
        self.root.update()
    
    def clear_log(self):
        """Limpia el log"""
        self.log_text.delete(1.0, tk.END)
        self.log("Log limpiado")
    
    def load_dataset(self):
        """Carga el dataset desde archivos JSON"""
        self.log("Cargando dataset...")
        
        X_static = []
        y_static = []
        
        if not os.path.exists(self.dataset_dir):
            self.log("❌ Error: Directorio dataset no encontrado")
            return None, None
        
        # Leer todos los archivos JSON
        for filename in os.listdir(self.dataset_dir):
            if filename.endswith('.json'):
                filepath = os.path.join(self.dataset_dir, filename)
                try:
                    with open(filepath, 'r') as f:
                        sample = json.load(f)
                        
                        features = sample['features']
                        label = sample['label']
                        
                        # Validar que features es una lista/array válido
                        if isinstance(features, (list, tuple)) and len(features) > 0:
                            X_static.append(features)
                            y_static.append(label)
                except Exception as e:
                    self.log(f"⚠️  Saltando archivo corrupto: {filename} ({str(e)})")
                    continue
        
        if not X_static:
            self.log("❌ Error: No hay muestras válidas en el dataset")
            return None, None
        
        # Verificar que todos los features tengan la misma longitud
        feature_lengths = [len(f) for f in X_static]
        unique_lengths = set(feature_lengths)
        
        if len(unique_lengths) > 1:
            self.log(f"⚠️  Detected variable feature lengths: {unique_lengths}")
            self.log(f"  Filtrando muestras a la longitud más común...")
            
            # Obtener la longitud más común
            from collections import Counter
            most_common_length = Counter(feature_lengths).most_common(1)[0][0]
            
            # Filtrar solo las muestras con la longitud correcta
            X_static_filtered = []
            y_static_filtered = []
            for features, label in zip(X_static, y_static):
                if len(features) == most_common_length:
                    X_static_filtered.append(features)
                    y_static_filtered.append(label)
            
            self.log(f"  Muestras válidas: {len(X_static_filtered)}/{len(X_static)}")
            X_static = X_static_filtered
            y_static = y_static_filtered
        
        if not X_static:
            self.log("❌ Error: No hay muestras válidas después del filtrado")
            return None, None
        
        self.log(f"✓ Cargadas {len(X_static)} muestras")
        self.log(f"  Características por muestra: {len(X_static[0])}")
        self.samples_label.config(text=str(len(X_static)))
        
        X = np.array(X_static, dtype=np.float32)
        y = np.array(y_static)
        
        return X, y
    
    def prepare_data(self, X, y, test_size=0.2):
        """Prepara los datos para entrenamiento"""
        self.log("Preparando datos...")
        self.update_progress(20)
        
        # Codificar etiquetas
        y_encoded = self.label_encoder.fit_transform(y)
        
        # Dividir en train/test
        self.X_train, self.X_test, self.y_train, self.y_test = train_test_split(
            X, y_encoded, test_size=test_size, random_state=42, stratify=y_encoded
        )
        
        self.log(f"✓ Dataset preparado:")
        self.log(f"  Entrenamiento: {len(self.X_train)} muestras")
        self.log(f"  Prueba: {len(self.X_test)} muestras")
        self.log(f"  Clases: {list(self.label_encoder.classes_)}")
        
        self.update_progress(30)
    
    def train_random_forest(self, n_estimators=100):
        """Entrena un modelo Random Forest"""
        self.log("Entrenando modelo Random Forest...")
        self.log(f"  Parámetros: {n_estimators} árboles")
        self.update_progress(40)
        
        self.model = RandomForestClassifier(
            n_estimators=n_estimators,
            max_depth=10,
            random_state=42,
            n_jobs=-1,
            verbose=0
        )
        
        self.model.fit(self.X_train, self.y_train)
        
        self.log("✓ Modelo entrenado")
        self.update_progress(70)
        
        # Evaluación básica
        train_score = self.model.score(self.X_train, self.y_train)
        test_score = self.model.score(self.X_test, self.y_test)
        
        self.log(f"✓ Precisión en entrenamiento: {train_score:.2%}")
        self.log(f"✓ Precisión en prueba: {test_score:.2%}")
        
        return self.model, test_score
    
    def cross_validate(self, cv=5):
        """Validación cruzada para evaluar generalización"""
        self.log(f"Realizando validación cruzada ({cv} folds)...")
        self.update_progress(75)
        
        X = np.vstack([self.X_train, self.X_test])
        y = np.hstack([self.y_train, self.y_test])
        
        scores = cross_val_score(self.model, X, y, cv=cv)
        
        self.log(f"✓ Scores por fold: {[f'{s:.2%}' for s in scores]}")
        self.log(f"✓ Precisión promedio: {scores.mean():.2%} (+/- {scores.std():.2%})")
        
        return scores
    
    def save_model(self, filename='sign_language_model.pkl'):
        """Guarda el modelo entrenado"""
        self.log(f"Guardando modelo...")
        
        model_data = {
            'model': self.model,
            'label_encoder': self.label_encoder
        }
        joblib.dump(model_data, filename)
        
        file_size = os.path.getsize(filename) / 1024
        self.log(f"✓ Modelo guardado en: {filename}")
        self.log(f"  Tamaño: {file_size:.2f} KB")
        
        self.update_progress(100)
    
    def update_progress(self, value):
        """Actualiza la barra de progreso"""
        self.progress['value'] = value
        self.progress_label.config(text=f"{value}%")
        self.root.update()
    
    def start_training(self):
        """Inicia el entrenamiento en thread separado"""
        self.btn_start.config(state=tk.DISABLED)
        self.status_label.config(text="Entrenando...")
        self.status_label.config(fg="orange")
        self.progress['value'] = 0
        self.final_status.config(text="")
        
        thread = threading.Thread(target=self.run_full_training)
        thread.daemon = True
        thread.start()
    
    def run_full_training(self):
        """Pipeline completo de entrenamiento"""
        try:
            self.log("\n" + "="*50)
            self.log("ENTRENAMIENTO DE MODELO - LENGUA DE SEÑAS")
            self.log("="*50 + "\n")
            
            self.update_progress(10)
            
            # 1. Cargar datos
            X, y = self.load_dataset()
            if X is None:
                self.status_label.config(text="Error cargando datos")
                self.status_label.config(fg="red")
                self.btn_start.config(state=tk.NORMAL)
                return
            
            # 2. Preparar datos
            self.prepare_data(X, y)
            
            # 3. Entrenar modelo
            test_score, final_score = self.train_random_forest(n_estimators=100)
            
            # 4. Validación cruzada
            scores = self.cross_validate()
            
            # 5. Guardar modelo
            self.save_model()
            
            # Resumen final
            self.log("\n" + "="*50)
            self.log("✅ ¡ENTRENAMIENTO COMPLETADO!")
            self.log("="*50)
            self.log("\nResumen:")
            self.log(f"  • Total de clases: {len(self.label_encoder.classes_)}")
            self.log(f"  • Precisión en prueba: {final_score:.2%}")
            self.log(f"  • Precisión en CV: {scores.mean():.2%}")
            
            self.status_label.config(text="Completado ✓")
            self.status_label.config(fg="green")
            self.final_status.config(text="✅ Modelo entrenado exitosamente - Puedes cerrar esta ventana")
            self.training_done = True
            
        except Exception as e:
            self.log(f"\n❌ Error: {str(e)}")
            self.status_label.config(text="Error")
            self.status_label.config(fg="red")
            self.final_status.config(text=f"❌ Error: {str(e)}")
        
        finally:
            self.btn_start.config(state=tk.NORMAL)


def main():
    app = SignLanguageTrainerGUI()
    if app.root is not None:
        app.log("✓ Sistema iniciado")
        app.log("Click en 'COMENZAR ENTRENAMIENTO' para iniciar")
        app.root.mainloop()


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
INTERFAZ GRÁFICA - SISTEMA DE LENGUA DE SEÑAS
Tkinter GUI para capturar, entrenar y detectar gestos de lengua de señas
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog, simpledialog
import os
import subprocess
import sys
import threading
import json
import traceback
from datetime import datetime
import shutil

class SignLanguageGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Sistema de Lengua de Señas")
        self.root.geometry("1200x800")
        self.root.minsize(800, 600)
        self.root.resizable(True, True)
        
        # Configurar tema
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configurar grid para que sea responsivo
        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_columnconfigure(0, weight=1)
        
        # Variables
        self.current_process = None
        self.process_running = False
        
        # Crear interfaz
        self.create_widgets()
        self.load_statistics()
        
    def create_widgets(self):
        """Crea los widgets de la interfaz (responsiva con Canvas/Scrollbar)"""
        
        # Canvas principal con scrollbar para responsividad
        canvas_frame = ttk.Frame(self.root)
        canvas_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        canvas_frame.grid_rowconfigure(0, weight=1)
        canvas_frame.grid_columnconfigure(0, weight=1)

        # Canvas para scroll vertical
        self.canvas = tk.Canvas(canvas_frame, bg="white", highlightthickness=0)
        self.canvas.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Scrollbar vertical
        scrollbar = ttk.Scrollbar(canvas_frame, orient=tk.VERTICAL, command=self.canvas.yview)
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        self.canvas.config(yscrollcommand=scrollbar.set)

        # Frame interno dentro del canvas
        main_frame = ttk.Frame(self.canvas, padding="10")
        self.canvas_window = self.canvas.create_window((0, 0), window=main_frame, anchor="nw")
        
        # Vincular eventos de resize y mouse wheel
        self.canvas.bind("<Configure>", lambda e: self._on_canvas_configure())
        self.canvas.bind("<MouseWheel>", self._on_mousewheel)
        self.canvas.bind("<Button-4>", self._on_mousewheel)  # Linux scroll up
        self.canvas.bind("<Button-5>", self._on_mousewheel)  # Linux scroll down
        
        # Configurar grid para que sea responsivo
        main_frame.grid_rowconfigure(3, weight=1)  # Fila 3 (estadísticas) toma espacio flexible
        main_frame.grid_rowconfigure(4, weight=0)  # Fila 4 (log) altura fija
        main_frame.grid_columnconfigure(0, weight=1)
        
        # Título
        title = ttk.Label(main_frame, text="🎯 Sistema de Lengua de Señas", 
                         font=("Arial", 20, "bold"))
        title.grid(row=0, column=0, columnspan=3, pady=20, sticky=(tk.W, tk.E))
        
        # Frame de opciones principales
        options_frame = ttk.LabelFrame(main_frame, text="📋 Opciones Principales", padding="15")
        options_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10, padx=5)
        options_frame.grid_columnconfigure(0, weight=1)
        options_frame.grid_columnconfigure(1, weight=1)
        options_frame.grid_columnconfigure(2, weight=1)
        
        # Botón Capturar
        self.btn_capture = ttk.Button(options_frame, text="📸 CAPTURAR MUESTRAS",
                                     command=self.start_capture)
        self.btn_capture.grid(row=0, column=0, padx=5, pady=10, sticky=(tk.W, tk.E))
        
        # Botón Entrenar
        self.btn_train = ttk.Button(options_frame, text="🧠 ENTRENAR MODELO",
                                   command=self.start_training)
        self.btn_train.grid(row=0, column=1, padx=5, pady=10, sticky=(tk.W, tk.E))
        
        # Botón Detectar
        self.btn_detect = ttk.Button(options_frame, text="🔍 DETECTAR EN TIEMPO REAL",
                                    command=self.start_detection)
        self.btn_detect.grid(row=0, column=2, padx=5, pady=10, sticky=(tk.W, tk.E))
        
        # Frame de botones secundarios (FILA 2 - no debe superponer)
        secondary_buttons_frame = ttk.LabelFrame(main_frame, text="🔧 Acciones Secundarias", padding="10")
        secondary_buttons_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10, padx=5)
        secondary_buttons_frame.grid_columnconfigure(0, weight=1)
        secondary_buttons_frame.grid_columnconfigure(1, weight=1)
        secondary_buttons_frame.grid_columnconfigure(2, weight=1)
        
        btn_refresh = ttk.Button(secondary_buttons_frame, text="🔄 Actualizar", 
                                command=self.load_statistics)
        btn_refresh.grid(row=0, column=0, padx=5, pady=5, sticky=(tk.W, tk.E))
        
        btn_delete_word = ttk.Button(secondary_buttons_frame, text="🗑️ Eliminar Palabra", 
                                     command=self.delete_word)
        btn_delete_word.grid(row=0, column=1, padx=5, pady=5, sticky=(tk.W, tk.E))
        
        btn_clear = ttk.Button(secondary_buttons_frame, text="🗑️ Limpiar Dataset", 
                              command=self.clear_dataset)
        btn_clear.grid(row=0, column=2, padx=5, pady=5, sticky=(tk.W, tk.E))
        
        # Frame de estadísticas (FILA 3)
        stats_frame = ttk.LabelFrame(main_frame, text="📊 Estadísticas del Dataset", padding="10")
        stats_frame.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), 
                        pady=10, padx=5)
        stats_frame.grid_rowconfigure(0, weight=1)
        stats_frame.grid_columnconfigure(0, weight=1)
        
        # Tabla de estadísticas
        columns = ("Palabra", "Muestras", "Tipo")
        self.tree = ttk.Treeview(stats_frame, columns=columns, height=5, show="headings")
        
        self.tree.column("Palabra", width=300, minwidth=150)
        self.tree.column("Muestras", width=150, minwidth=100)
        self.tree.column("Tipo", width=300, minwidth=150)
        
        self.tree.heading("Palabra", text="Palabra")
        self.tree.heading("Muestras", text="Muestras")
        self.tree.heading("Tipo", text="Tipo (Estática/Dinámica)")
        
        self.tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Scrollbar vertical para tabla
        scrollbar_v = ttk.Scrollbar(stats_frame, orient=tk.VERTICAL, command=self.tree.yview)
        scrollbar_v.grid(row=0, column=1, sticky=(tk.N, tk.S))
        self.tree['yscrollcommand'] = scrollbar_v.set
        
        # Scrollbar horizontal para tabla
        scrollbar_h = ttk.Scrollbar(stats_frame, orient=tk.HORIZONTAL, command=self.tree.xview)
        scrollbar_h.grid(row=1, column=0, sticky=(tk.W, tk.E))
        self.tree['xscrollcommand'] = scrollbar_h.set
        
        # Frame de estado (log) - FILA 4
        status_frame = ttk.LabelFrame(main_frame, text="📝 Información", padding="10")
        status_frame.grid(row=4, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), 
                         pady=10, padx=5)
        status_frame.grid_rowconfigure(0, weight=1)
        status_frame.grid_columnconfigure(0, weight=1)
        
        self.status_text = tk.Text(status_frame, height=6, width=80, wrap=tk.WORD)
        self.status_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Scrollbar para texto
        scrollbar_text = ttk.Scrollbar(status_frame, orient=tk.VERTICAL, 
                                      command=self.status_text.yview)
        scrollbar_text.grid(row=0, column=1, sticky=(tk.N, tk.S))
        self.status_text['yscrollcommand'] = scrollbar_text.set
        
        self.log_message("✓ Sistema iniciado correctamente")
        self.log_message("Selecciona una opción para comenzar")
        
        # Frame de progreso - FILA 5
        progress_frame = ttk.LabelFrame(main_frame, text="⏳ Progreso", padding="10")
        progress_frame.grid(row=5, column=0, columnspan=3, sticky=(tk.W, tk.E), 
                           pady=10, padx=5)
        progress_frame.grid_columnconfigure(0, weight=1)
        
        self.progress = ttk.Progressbar(progress_frame, mode='indeterminate')
        self.progress.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=5)
        
        self.status_label = ttk.Label(progress_frame, text="Listo", foreground="green")
        self.status_label.grid(row=1, column=0, pady=5)
        
        # Frame de botones inferiores - FILA 6
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=6, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10, padx=5)
        button_frame.grid_columnconfigure(0, weight=1)
        
        btn_help = ttk.Button(button_frame, text="❓ Ayuda", command=self.show_help)
        btn_help.pack(side=tk.LEFT, padx=5)

        btn_close = ttk.Button(button_frame, text="❌ Salir", command=self.root.quit)
        btn_close.pack(side=tk.RIGHT, padx=5)
        
    def _on_canvas_configure(self):
        """Ajusta el tamaño del frame interno cuando el canvas cambia de tamaño"""
        try:
            # Obtener ancho del canvas
            canvas_width = self.canvas.winfo_width()
            if canvas_width > 1:  # Evitar valores inválidos iniciales
                self.canvas.itemconfig(self.canvas_window, width=canvas_width)
            
            # Actualizar scroll region
            self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        except Exception:
            pass
    
    def _on_mousewheel(self, event):
        """Maneja el scroll del mouse en el canvas"""
        try:
            if event.num == 5 or event.delta < 0:
                self.canvas.yview_scroll(1, "units")
            elif event.num == 4 or event.delta > 0:
                self.canvas.yview_scroll(-1, "units")
        except Exception:
            pass
        
    def log_message(self, message):
        """Agrega mensaje al log"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.status_text.insert(tk.END, f"[{timestamp}] {message}\n")
        self.status_text.see(tk.END)
        self.root.update()
        
    def load_statistics(self):
        """Carga estadísticas del dataset"""
        # Limpiar tabla
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        dataset_dir = "sign_language_dataset"
        if not os.path.exists(dataset_dir):
            self.tree.insert("", "end", values=("No hay datos", "-", "-"))
            return
        
        # Contar muestras por etiqueta
        labels_count = {}
        static_count = {}
        dynamic_count = {}
        
        for filename in os.listdir(dataset_dir):
            if filename.endswith('.json'):
                parts = filename.split('_')
                label = parts[0]
                sample_type = parts[-1].replace('.json', '')
                
                labels_count[label] = labels_count.get(label, 0) + 1
                
                if sample_type == "static":
                    static_count[label] = static_count.get(label, 0) + 1
                else:
                    dynamic_count[label] = dynamic_count.get(label, 0) + 1
        
        if not labels_count:
            self.tree.insert("", "end", values=("No hay datos", "-", "-"))
            return
        
        # Insertar en tabla
        total = 0
        for label in sorted(labels_count.keys()):
            count = labels_count[label]
            static = static_count.get(label, 0)
            dynamic = dynamic_count.get(label, 0)
            tipo = f"E: {static}, D: {dynamic}"
            
            self.tree.insert("", "end", values=(label, count, tipo))
            total += count
        
        # Agregar total
        self.tree.insert("", "end", values=("TOTAL", total, ""))
        
        self.log_message(f"Dataset actualizado: {total} muestras")
        
    def start_capture(self):
        """Inicia captura de muestras"""
        if self.process_running:
            messagebox.showwarning("Advertencia", "Ya hay un proceso en ejecución")
            return
        
        result = messagebox.showinfo("Captura de Muestras", 
            "Se abrirá la ventana de captura.\n\n"
            "CONTROLES:\n"
            "- Escribe la palabra/seña que deseas capturar\n"
            "- ESPACIO: Captura estática\n"
            "- R: Grabar dinámica\n"
            "- C: Cambiar palabra\n"
            "- D: Eliminar última\n"
            "- S: Ver estadísticas\n"
            "- Q: Salir\n\n"
            "¡Claro!")
        
        self.log_message("Iniciando capturador...")
        self.execute_script_thread('sign_language_capture_gui.py')
        
    def start_training(self):
        """Inicia entrenamiento del modelo"""
        if self.process_running:
            messagebox.showwarning("Advertencia", "Ya hay un proceso en ejecución")
            return
        
        dataset_dir = "sign_language_dataset"
        if not os.path.exists(dataset_dir) or len(os.listdir(dataset_dir)) == 0:
            messagebox.showerror("Error", "No hay muestras capturadas.\nCaptura primero algunas muestras.")
            return
        
        self.log_message("Iniciando entrenamiento con interfaz gráfica...")
        self.execute_script_thread('sign_language_trainer_gui.py')
    
    def start_detection(self):
        """Inicia detección en tiempo real"""
        if self.process_running:
            messagebox.showwarning("Advertencia", "Ya hay un proceso en ejecución")
            return
        
        if not os.path.exists('sign_language_model.pkl'):
            messagebox.showerror("Error", 
                "No existe modelo entrenado.\n"
                "Debes entrenar primero: opción 'ENTRENAR MODELO'")
            return
        
        self.log_message("Iniciando detector en tiempo real...")
        self.execute_script_thread('sign_language_detector_gui.py')
    
    def execute_script_thread(self, script_name):
        """Ejecuta script en thread separado"""
        thread = threading.Thread(target=self.execute_script, args=(script_name,))
        thread.daemon = True
        thread.start()
    
    def execute_script(self, script_name):
        """Ejecuta script en background sin bloquear"""
        try:
            self.progress.start()
            self.status_label.config(text="Ejecutando...", foreground="blue")
            self.root.update()
            
            # Obtener ruta absoluta del script
            script_dir = os.path.dirname(os.path.abspath(__file__))
            script_path = os.path.join(script_dir, script_name)
            
            # Verificar que el archivo existe
            if not os.path.exists(script_path):
                raise FileNotFoundError(f"Script no encontrado: {script_path}")
            
            self.log_message(f"Ruta del script: {script_path}")
            
            # Usar el intérprete actual (el que ejecuta esta GUI) si está disponible.
            python_exe = sys.executable if sys.executable else 'python'

            # Si por alguna razón el ejecutable no existe, intentar variable de entorno
            if not os.path.exists(python_exe):
                python_exe = os.environ.get('PYTHON_EXE', 'python')
            
            self.log_message(f"Usando Python: {python_exe}")
            
            # Ejecutar script de forma asincrónica SIN redirigir output
            # Esto permite que la ventana se abra y se vea cualquier error
            startupinfo = None
            if sys.platform == 'win32':
                startupinfo = subprocess.STARTUPINFO()
                startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
                startupinfo.wShowWindow = 1  # SW_SHOWNORMAL
            
            self.log_message(f"Iniciando: {python_exe} {script_path}")
            
            process = subprocess.Popen(
                [python_exe, script_path],
                cwd=script_dir,
                startupinfo=startupinfo
                # NO redirigimos stdout/stderr - dejamos que se vea todo
            )
            
            self.log_message(f"✓ Proceso iniciado (PID: {process.pid})")
            self.log_message(f"✓ {script_name} abierto")
            self.status_label.config(text="En ejecución (ventana externa)", foreground="green")
            
        except Exception as e:
            self.log_message(f"❌ Error: {str(e)}")
            self.status_label.config(text="Error", foreground="red")
            messagebox.showerror("Error", f"Error: {str(e)}")
            self.log_message(traceback.format_exc())
        finally:
            self.process_running = False
            self.progress.stop()
            self.load_statistics()
            self.root.update()
    
    def clear_dataset(self):
        """Limpia el dataset"""
        if messagebox.askyesno("Limpiar Dataset",
            "¿Deseas eliminar todas las muestras capturadas?\n\n"
            "⚠️  Esta acción NO se puede deshacer."):
            
            dataset_dir = "sign_language_dataset"
            if os.path.exists(dataset_dir):
                shutil.rmtree(dataset_dir)
                self.log_message("Dataset eliminado")
                self.load_statistics()
                messagebox.showinfo("Éxito", "Dataset limpiado correctamente")
    
    def delete_word(self):
        """Elimina una palabra específica y todas sus muestras"""
        dataset_dir = "sign_language_dataset"
        
        # Verificar que existe el dataset
        if not os.path.exists(dataset_dir):
            messagebox.showerror("Error", "No hay dataset disponible")
            return
        
        # Obtener palabras únicas
        words = set()
        for filename in os.listdir(dataset_dir):
            if filename.endswith('.json'):
                parts = filename.split('_')
                if parts:
                    words.add(parts[0])
        
        if not words:
            messagebox.showerror("Error", "No hay palabras en el dataset")
            return
        
        # Dialog para seleccionar palabra
        words_list = "\n".join(sorted(words))
        word = simpledialog.askstring(
            "Eliminar Palabra",
            f"Palabras disponibles:\n{words_list}\n\n"
            "¿Qué palabra deseas eliminar?",
            parent=self.root
        )
        
        if not word:  # Usuario canceló
            return
        
        # Verificar que la palabra existe
        if word not in words:
            messagebox.showerror("Error", f"La palabra '{word}' no existe en el dataset")
            return
        
        # Contar muestras
        count = 0
        for filename in os.listdir(dataset_dir):
            if filename.startswith(f"{word}_") and filename.endswith('.json'):
                count += 1
        
        # Confirmación con detalles
        confirm = messagebox.askyesno(
            "Confirmar Eliminación",
            f"¿Deseas eliminar la palabra '{word}'?\n\n"
            f"Se eliminarán {count} muestras\n\n"
            "⚠️  NO se puede deshacer esta acción"
        )
        
        if not confirm:
            return
        
        # Eliminar archivos
        try:
            deleted_count = 0
            for filename in os.listdir(dataset_dir):
                if filename.startswith(f"{word}_") and filename.endswith('.json'):
                    filepath = os.path.join(dataset_dir, filename)
                    os.remove(filepath)
                    deleted_count += 1
            
            self.log_message(f"Palabra '{word}' eliminada: {deleted_count} archivos borrados")
            self.load_statistics()
            
            messagebox.showinfo(
                "Éxito",
                f"Palabra '{word}' eliminada\n\n"
                f"Archivos eliminados: {deleted_count}\n\n"
                "⚠️  Si el modelo anterior reconoce esta palabra,\n"
                "debes ENTRENAR de nuevo para actualizarlo"
            )
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al eliminar: {str(e)}")
            self.log_message(f"Error eliminando palabra: {str(e)}")
    
    
    def show_help(self):
        """Muestra ventana de ayuda"""
        help_window = tk.Toplevel(self.root)
        help_window.title("Ayuda")
        help_window.geometry("700x600")
        help_window.minsize(500, 400)
        
        # Configurar grid responsivo
        help_window.grid_rowconfigure(0, weight=1)
        help_window.grid_columnconfigure(0, weight=1)
        
        help_text = """FLUJO COMPLETO (3 PASOS):

1️⃣  CAPTURAR MUESTRAS
   - Haz clic en "📸 CAPTURAR MUESTRAS"
   - Se abrirá ventana con tu cámara
   - Escribe la palabra/seña que quieres capturar
   - Presiona ESPACIO para capturar (mínimo 20 por palabra)
   - Presiona C para cambiar de palabra
   - Presiona Q para salir

2️⃣  ENTRENAR MODELO ⭐ OBLIGATORIO
   - Haz clic en "🧠 ENTRENAR MODELO"
   - El sistema leerá tus muestras
   - Entrenará un modelo Random Forest
   - Mostrará precisión (>80% es bueno)
   - Guardará modelo actualizado

3️⃣  DETECTAR EN TIEMPO REAL
   - Haz clic en "🔍 DETECTAR"
   - Se abrirá ventana con tu cámara
   - Muestra los gestos detectados
   - Presiona Q para salir

TIPS:
✓ Captura con buena iluminación
✓ Mínimo 20-30 muestras por palabra
✓ Varía posición y ángulo
✓ Sé consistente con el gesto
✓ Entrena después de capturar

PROBLEMAS COMUNES:
❌ "No detecta mis palabras"
   → Debes ENTRENAR después de capturar

❌ "Precisión baja (<70%)"
   → Captura más muestras (50+ por palabra)

❌ "Cámara no abre"
   → Verifica permisos de cámara en tu SO
   → Cierra otras apps que usen cámara
"""
        
        # Frame con scroll
        text_frame = ttk.Frame(help_window)
        text_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=10, pady=10)
        text_frame.grid_rowconfigure(0, weight=1)
        text_frame.grid_columnconfigure(0, weight=1)
        
        text_widget = tk.Text(text_frame, wrap=tk.WORD, padx=10, pady=10)
        text_widget.insert(1.0, help_text)
        text_widget.config(state=tk.DISABLED, font=("Courier", 10))
        text_widget.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        scrollbar = ttk.Scrollbar(text_frame, orient=tk.VERTICAL, command=text_widget.yview)
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        text_widget['yscrollcommand'] = scrollbar.set


def main():
    root = tk.Tk()
    app = SignLanguageGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()

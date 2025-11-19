import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import threading
import speech_recognition as sr
import time
import subprocess
import os
from datetime import datetime
import webbrowser

# Configuración inicial
recognizer = sr.Recognizer()
numero_hospital = "+573206066946"
saludo = "Hola muchachos, ¿como van?\n soy jesus."
proceso = None

class VoiceAssistantApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Asistente Médico - Generador de Reportes")
        self.root.geometry("900x700")
        self.root.configure(bg='#f0f0f0')
        
        # Variables de control
        self.escuchando = False
        self.modo = "paramedico"
        self.ultimo_reporte = ""
        
        self.setup_ui()
        
    def setup_ui(self):
        # Frame principal
        main_frame = tk.Frame(self.root, bg='#f0f0f0')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Título
        title_label = tk.Label(main_frame, text="🏥 Asistente Médico Inteligente", 
                              font=("Arial", 22, "bold"), bg='#f0f0f0', fg='#2c3e50')
        title_label.pack(pady=10)
        
        # Selector de modo
        mode_frame = tk.Frame(main_frame, bg='#f0f0f0')
        mode_frame.pack(pady=10)
        
        tk.Label(mode_frame, text="Modo de operación:", font=("Arial", 12, "bold"), 
                bg='#f0f0f0', fg='#2c3e50').pack(side=tk.LEFT, padx=5)
        
        self.mode_var = tk.StringVar(value="paramedico")
        paramedico_radio = tk.Radiobutton(mode_frame, text="🩺 Modo Paramedico", 
                                         variable=self.mode_var, value="paramedico",
                                         command=self.cambiar_modo, bg='#f0f0f0',
                                         font=("Arial", 10))
        paramedico_radio.pack(side=tk.LEFT, padx=5)
        
        plataforma_radio = tk.Radiobutton(mode_frame, text="💻 Modo Plataforma", 
                                         variable=self.mode_var, value="plataforma",
                                         command=self.cambiar_modo, bg='#f0f0f0',
                                         font=("Arial", 10))
        plataforma_radio.pack(side=tk.LEFT, padx=5)
        
        # Panel de información
        info_frame = tk.Frame(main_frame, bg='#ecf0f1', relief=tk.RAISED, bd=2)
        info_frame.pack(fill=tk.X, pady=10)
        
        self.info_label = tk.Label(info_frame, 
                                  text="🩺 Modo Paramedico activado. Describe la condición del paciente para generar un reporte médico.",
                                  font=("Arial", 11), bg='#ecf0f1', fg='#2c3e50', 
                                  wraplength=800, justify=tk.LEFT)
        self.info_label.pack(padx=15, pady=12)
        
        # Indicador de estado
        status_frame = tk.Frame(main_frame, bg='#f0f0f0')
        status_frame.pack(pady=15)
        
        self.status_canvas = tk.Canvas(status_frame, width=50, height=50, bg='#f0f0f0', highlightthickness=0)
        self.status_canvas.pack()
        self.status_indicator = self.status_canvas.create_oval(10, 10, 40, 40, fill='#e74c3c')
        self.status_text = tk.Label(status_frame, text="Sistema Inactivo", font=("Arial", 12, "bold"), 
                                   bg='#f0f0f0', fg='#2c3e50')
        self.status_text.pack()
        
        # Botones de control
        button_frame = tk.Frame(main_frame, bg='#f0f0f0')
        button_frame.pack(pady=20)
        
        self.start_button = tk.Button(button_frame, text="🎤 Iniciar Escucha", 
                                     font=("Arial", 12, "bold"), 
                                     bg='#2ecc71', fg='white',
                                     width=15, height=2,
                                     command=self.toggle_escucha)
        self.start_button.pack(side=tk.LEFT, padx=10)
        
        stop_button = tk.Button(button_frame, text="⏹️ Detener", 
                               font=("Arial", 12), 
                               bg='#e74c3c', fg='white',
                               width=15, height=2,
                               command=self.detener_escucha)
        stop_button.pack(side=tk.LEFT, padx=10)
        
        # Botones adicionales para documentos
        doc_button_frame = tk.Frame(main_frame, bg='#f0f0f0')
        doc_button_frame.pack(pady=10)
        
        save_btn = tk.Button(doc_button_frame, text="💾 Guardar Reporte", 
                            font=("Arial", 10), 
                            bg='#3498db', fg='white',
                            width=15, height=1,
                            command=self.guardar_reporte)
        save_btn.pack(side=tk.LEFT, padx=5)
        
        print_btn = tk.Button(doc_button_frame, text="🖨️ Copiar para WhatsApp", 
                             font=("Arial", 10), 
                             bg='#9b59b6', fg='white',
                             width=18, height=1,
                             command=self.copiar_whatsapp)
        print_btn.pack(side=tk.LEFT, padx=5)
        
        clear_btn = tk.Button(doc_button_frame, text="🗑️ Limpiar", 
                             font=("Arial", 10), 
                             bg='#e67e22', fg='white',
                             width=12, height=1,
                             command=self.limpiar_reporte)
        clear_btn.pack(side=tk.LEFT, padx=5)
        
        # Área de texto para editar el reporte
        text_frame = tk.Frame(main_frame, bg='#f0f0f0')
        text_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        tk.Label(text_frame, text="📝 Reporte Médico (Puedes editar):", 
                font=("Arial", 11, "bold"), bg='#f0f0f0', fg='#2c3e50').pack(anchor=tk.W)
        
        # Crear un frame con scroll para el texto
        text_scroll_frame = tk.Frame(text_frame, bg='#f0f0f0')
        text_scroll_frame.pack(fill=tk.BOTH, expand=True)
        
        # Scrollbar vertical
        v_scrollbar = tk.Scrollbar(text_scroll_frame)
        v_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Scrollbar horizontal
        h_scrollbar = tk.Scrollbar(text_scroll_frame, orient=tk.HORIZONTAL)
        h_scrollbar.pack(side=tk.BOTTOM, fill=tk.X)
        
        # Text area para el reporte
        self.report_text = tk.Text(text_scroll_frame, 
                                  yscrollcommand=v_scrollbar.set,
                                  xscrollcommand=h_scrollbar.set,
                                  font=("Arial", 10),
                                  bg='white', fg='#2c3e50',
                                  wrap=tk.WORD,
                                  height=8)
        self.report_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        v_scrollbar.config(command=self.report_text.yview)
        h_scrollbar.config(command=self.report_text.xview)
        
        # Plantillas rápidas
        template_frame = tk.Frame(main_frame, bg='#f0f0f0')
        template_frame.pack(fill=tk.X, pady=5)
        
        tk.Label(template_frame, text="🚑 Plantillas rápidas:", 
                font=("Arial", 10, "bold"), bg='#f0f0f0', fg='#2c3e50').pack(anchor=tk.W)
        
        template_btn_frame = tk.Frame(template_frame, bg='#f0f0f0')
        template_btn_frame.pack(fill=tk.X, pady=5)
        
        templates = [
            ("Fractura", "Paciente con fractura en extremidad, estable, requiere radiografía"),
            ("Accidente", "Paciente accidente vehicular, consciente, múltiples traumatismos"),
            ("Cardíaco", "Paciente con dolor torácico, estable, monitoreo cardíaco necesario")
        ]
        
        for text, template in templates:
            btn = tk.Button(template_btn_frame, text=text, 
                           font=("Arial", 8), 
                           bg='#95a5a6', fg='white',
                           width=12, height=1,
                           command=lambda t=template: self.insertar_plantilla(t))
            btn.pack(side=tk.LEFT, padx=2)
        
        # Historial de comandos
        history_frame = tk.Frame(main_frame, bg='#f0f0f0')
        history_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        tk.Label(history_frame, text="📋 Historial de Comandos:", font=("Arial", 11, "bold"), 
                bg='#f0f0f0', fg='#2c3e50').pack(anchor=tk.W)
        
        # Crear un frame con scroll para el historial
        history_scroll_frame = tk.Frame(history_frame, bg='#f0f0f0')
        history_scroll_frame.pack(fill=tk.BOTH, expand=True)
        
        # Scrollbar
        scrollbar = tk.Scrollbar(history_scroll_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Listbox para el historial
        self.history_listbox = tk.Listbox(history_scroll_frame, 
                                         yscrollcommand=scrollbar.set,
                                         font=("Arial", 9),
                                         bg='white', fg='#2c3e50',
                                         selectbackground='#3498db')
        self.history_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        scrollbar.config(command=self.history_listbox.yview)
        
        # Inicializar con el modo paramedico
        self.cambiar_modo()
        
    def cambiar_modo(self):
        self.modo = self.mode_var.get()
        if self.modo == "paramedico":
            self.info_label.config(text="🩺 Modo Paramedico activado. Describe la condición del paciente para generar un reporte médico. Ejemplo: 'Paciente masculino de 35 años con fractura expuesta en brazo derecho, estable pero con dolor intenso'")
        else:
            self.info_label.config(text="💻 Modo Plataforma activado. Comandos disponibles: 'abrir notepad', 'saludar profesor', 'cerrar notepad'")
    
    def insertar_plantilla(self, plantilla):
        """Inserta una plantilla predefinida en el área de texto"""
        self.report_text.delete(1.0, tk.END)
        self.report_text.insert(1.0, plantilla)
        self.agregar_al_historial(f"Plantilla insertada: {plantilla}")
    
    def toggle_escucha(self):
        if not self.escuchando:
            self.iniciar_escucha()
        else:
            self.detener_escucha()
    
    def iniciar_escucha(self):
        self.escuchando = True
        self.actualizar_estado("Escuchando... 🎤", '#f39c12')
        self.start_button.config(text="⏹️ Detener Escucha", bg='#e74c3c')
        
        # Ejecutar la escucha en un hilo separado
        thread = threading.Thread(target=self.escuchar_comando)
        thread.daemon = True
        thread.start()
    
    def detener_escucha(self):
        self.escuchando = False
        self.actualizar_estado("Sistema Inactivo", '#e74c3c')
        self.start_button.config(text="🎤 Iniciar Escucha", bg='#2ecc71')
    
    def actualizar_estado(self, texto, color):
        self.status_canvas.itemconfig(self.status_indicator, fill=color)
        self.status_text.config(text=texto)
    
    def agregar_al_historial(self, texto):
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.history_listbox.insert(tk.END, f"[{timestamp}] {texto}")
        self.history_listbox.see(tk.END)
    
    def escuchar_comando(self):
        with sr.Microphone() as source:
            try:
                while self.escuchando:
                    self.actualizar_estado("Escuchando... 🎤", '#f39c12')
                    recognizer.adjust_for_ambient_noise(source)
                    audio = recognizer.listen(source, timeout=5, phrase_time_limit=15)
                    
                    try:
                        comando = recognizer.recognize_google(audio, language="es-ES")
                        self.agregar_al_historial(f"Comando reconocido: {comando}")
                        
                        if self.modo == "paramedico":
                            self.procesar_reporte_medico(comando)
                        else:
                            self.ejecutar_comando(comando)
                            
                    except sr.UnknownValueError:
                        self.agregar_al_historial("No se pudo entender el audio.")
                    except sr.RequestError as e:
                        self.agregar_al_historial(f"Error al conectar con el servicio de voz: {e}")
                        
            except Exception as e:
                self.agregar_al_historial(f"Error en la escucha: {e}")
                self.detener_escucha()
    
    def procesar_reporte_medico(self, descripcion):
        """Procesa la descripción y genera un reporte médico estructurado"""
        self.ultimo_reporte = descripcion
        
        # Crear reporte estructurado
        reporte_estructurado = f"""REPORTE MÉDICO DE EMERGENCIA

DESCRIPCIÓN DEL CASO:
{descripcion}

FECHA Y HORA: {datetime.now().strftime("%d/%m/%Y %H:%M:%S")}
PARAMÉDICO: Sistema de Voz Automatizado
UBICACIÓN: Por determinar

SIGNOS VITALES REPORTADOS:
- Estado de conciencia: Por evaluar
- Respiración: Por evaluar
- Pulso: Por evaluar
- Presión arterial: Por evaluar

OBSERVACIONES:
Paciente requiere evaluación médica inmediata. Reporte generado automáticamente por sistema de voz.

RECOMENDACIONES:
1. Evaluación médica completa
2. Estabilización del paciente
3. Traslado a centro médico apropiado"""
        
        # Actualizar el área de texto
        self.report_text.delete(1.0, tk.END)
        self.report_text.insert(1.0, reporte_estructurado)
        
        self.agregar_al_historial("Reporte médico generado. Puedes editarlo antes de guardar.")
    
    def guardar_reporte(self):
        """Guarda el reporte como archivo de texto"""
        contenido = self.report_text.get(1.0, tk.END).strip()
        if not contenido:
            messagebox.showwarning("Advertencia", "No hay contenido para guardar.")
            return
        
        # Crear nombre de archivo único
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"reporte_medico_{timestamp}.txt"
        
        try:
            with open(filename, 'w', encoding='utf-8') as file:
                file.write(contenido)
            
            self.agregar_al_historial(f"Reporte guardado como: {filename}")
            messagebox.showinfo("Éxito", f"Reporte guardado como:\n{filename}")
            
        except Exception as e:
            self.agregar_al_historial(f"Error al guardar: {e}")
            messagebox.showerror("Error", f"No se pudo guardar el archivo: {e}")
    
    def copiar_whatsapp(self):
        """Prepara el texto para enviar por WhatsApp"""
        contenido = self.report_text.get(1.0, tk.END).strip()
        if not contenido:
            messagebox.showwarning("Advertencia", "No hay contenido para copiar.")
            return
        
        # Guardar primero el archivo
        self.guardar_reporte()
        
        # Abrir WhatsApp Web
        try:
            webbrowser.open(f"https://web.whatsapp.com/send?phone={numero_hospital}")
            self.agregar_al_historial("WhatsApp Web abierto. Puedes pegar el reporte.")
            
            # Mostrar instrucciones
            messagebox.showinfo(
                "Instrucciones para WhatsApp", 
                "1. Espera a que cargue WhatsApp Web\n"
                "2. Pega el texto (Ctrl+V) en el chat\n"
                "3. Envía el mensaje\n"
                "4. Adjunta el archivo de texto guardado"
            )
            
        except Exception as e:
            self.agregar_al_historial(f"Error al abrir WhatsApp: {e}")
            messagebox.showerror("Error", f"No se pudo abrir WhatsApp: {e}")
    
    def limpiar_reporte(self):
        """Limpia el área de texto"""
        self.report_text.delete(1.0, tk.END)
        self.agregar_al_historial("Reporte limpiado")
    
    def ejecutar_comando(self, comando):
        global proceso
        
        if "abrir notepad" in comando.lower():
            self.agregar_al_historial("Abriendo el bloc de notas...")
            proceso = subprocess.Popen(["notepad.exe"])
            time.sleep(1)
            
        elif "saludar profesor" in comando.lower():
            self.agregar_al_historial("Escribiendo saludo completo...")
            # En esta versión simplificada, mostramos el saludo en pantalla
            saludo_display = "Saludo para el profesor:\n" + saludo
            self.report_text.delete(1.0, tk.END)
            self.report_text.insert(1.0, saludo_display)
            
        elif "cerrar notepad" in comando.lower():
            self.agregar_al_historial("Cerrando el bloc de notas...")
            if proceso and proceso.poll() is None:
                proceso.terminate()
                self.agregar_al_historial("Bloc de notas cerrado correctamente.")
            else:
                self.agregar_al_historial("No se encontró el bloc de notas abierto.")

# Crear y ejecutar la aplicación
if __name__ == "__main__":
    root = tk.Tk()
    app = VoiceAssistantApp(root)
    root.mainloop()
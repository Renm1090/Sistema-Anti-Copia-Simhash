import customtkinter as ctk
import tkinter.filedialog as fd
from app import procesar_tarea
import os

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("dark-blue")

# pues esto es la interfaz, por que se supone que es un programa de escritorio para indetificar plagio entre archivos word XP
class AppPrincipal(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.geometry("800x600")
        self.title("Hash_Tareas - Generador de Reportes")
        self.resizable(True, True)

        self.fondo_ventana = "#14131a"
        self.fondo_widget = "#1e1c26"
        self.borde = "#2a2634"
        self.btn_interactivo = "#8b5cf6"
        self.btn_horver = "#a78bfa"
        self.tex_general = "#f3f4f6"
        self.entry_fondo = "#262433"
        self.tex_pocicion = "#8b8ba1"

        self.ultimo_reporte = ""

        self.container = ctk.CTkFrame(self, fg_color=self.fondo_ventana, corner_radius=0)
        self.container.pack(side="top", fill="both", expand=True)
        self.container.grid_rowconfigure(0, weight=1)
        self.container.grid_columnconfigure(0, weight=1)

        self.frames = {}

        for F in (MainFrame, ReportFrame):
            name = F.__name__
            frame = F(self.container, self)
            self.frames[name] = frame
            frame.grid(row=0, column=0, sticky="nsew")

        self.show_frame("MainFrame")

    def show_frame(self, name):
        frame = self.frames[name]
        frame.tkraise()
        if name == "ReportFrame":
            self.geometry("950x650")
        else:
            self.geometry("650x450")


class MainFrame(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color=controller.fondo_ventana, corner_radius=0)
        self.controller = controller
        self.ruta_archivo = None

        titulo = ctk.CTkLabel(self, text="Generador Anti-Copia",
                              font=ctk.CTkFont(size=28, weight="bold"),
                              text_color=controller.tex_general)
        titulo.pack(pady=(35, 5))

        subt = ctk.CTkLabel(self, text="Analiza tareas y genera reportes",
                            font=ctk.CTkFont(size=15),
                            text_color=controller.tex_pocicion)
        subt.pack(pady=(0, 20))
        
        self.archivo_label = ctk.CTkLabel(self, text="Archivo no seleccionado", 
                                          text_color=controller.tex_pocicion)
        self.archivo_label.pack(pady=(0, 10))

        card = ctk.CTkFrame(self, fg_color=controller.fondo_widget, corner_radius=18)
        card.pack(fill='x', padx=40, pady=(20, 15))
        card.grid_columnconfigure(0, weight=2)
        card.grid_columnconfigure(1, weight=1)

        self.entry_alumno = ctk.CTkEntry(card,
                                         placeholder_text="Nombre del alumno",
                                         height=45,
                                         corner_radius=12,
                                         fg_color=controller.entry_fondo,
                                         text_color=controller.tex_general,
                                         placeholder_text_color=controller.tex_pocicion,
                                         font=ctk.CTkFont(size=15))
        self.entry_alumno.grid(row=0, column=0, padx=(20, 15), pady=25, sticky="ew")

        seleccionar = ctk.CTkButton(card,
                                    text="Seleccionar Archivo",
                                    height=45,
                                    corner_radius=12,
                                    fg_color=controller.btn_interactivo,
                                    hover_color=controller.btn_horver,
                                    font=ctk.CTkFont(size=15),
                                    command=self.seleccionar_archivo)
        seleccionar.grid(row=0, column=1, padx=(10, 20), pady=25)

        procesar = ctk.CTkButton(self,
                                        text="Procesar Tarea",
                                        width=260,
                                        height=55,
                                        corner_radius=15,
                                        font=ctk.CTkFont(size=20, weight="bold"),
                                        fg_color=controller.btn_interactivo,
                                        hover_color=controller.btn_horver,
                                        command=self.procesar)
        procesar.pack(pady=(30, 25))

        bottom = ctk.CTkFrame(self, fg_color="transparent")
        bottom.pack(fill="x", padx=40)
        bottom.grid_columnconfigure((0, 1), weight=1)

        mostrar = ctk.CTkButton(bottom,
                                text="Mostrar Reporte",
                                height=45,
                                corner_radius=12,
                                fg_color=controller.fondo_widget,
                                hover_color=controller.btn_horver,
                                font=ctk.CTkFont(size=15),
                                command=lambda: controller.show_frame("ReportFrame"))
        mostrar.grid(row=0, column=0, padx=(0, 20), sticky="e")

    def seleccionar_archivo(self):
        ruta = fd.askopenfilename(filetypes=[("Word files", "*.docx")])
        if ruta:
            self.ruta_archivo = ruta
            nombre_base = os.path.basename(ruta) 
            self.archivo_label.configure(text=f"Archivo Seleccionado: {nombre_base}",
                                         text_color=self.controller.tex_general)

    def procesar(self):
        alumno = self.entry_alumno.get().strip()
        
        if not alumno:
            self.archivo_label.configure(text="ERROR: Ingrese el nombre del alumno", 
                                         text_color="red")
            return
            
        if not self.ruta_archivo:
            self.archivo_label.configure(text="ERROR: Seleccione un archivo .docx", 
                                         text_color="red")
            return
            
        try:
            reporte_str = procesar_tarea(alumno, self.ruta_archivo)
            self.controller.ultimo_reporte = reporte_str
            self.controller.show_frame("ReportFrame")
            self.archivo_label.configure(text=f"Análisis completado para: {os.path.basename(self.ruta_archivo)}", 
                                         text_color="green")
        except Exception as e:
            self.archivo_label.configure(text=f"ERROR al procesar: {e}", 
                                         text_color="red")


class ReportFrame(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color=controller.fondo_ventana, corner_radius=0)
        self.controller = controller

        titulo = ctk.CTkLabel(self, text="Reporte Generado",
                              font=ctk.CTkFont(size=28, weight="bold"),
                              text_color=controller.tex_general)
        titulo.pack(pady=(20, 10))

        self.report_box = ctk.CTkTextbox(self,
                                         width=800,
                                         height=420,
                                         corner_radius=15,
                                         fg_color=controller.fondo_widget,
                                         text_color=controller.tex_general,
                                         font=ctk.CTkFont(size=15),
                                         wrap="word")
        self.report_box.pack(padx=40, pady=(10, 20), fill="both", expand=True)

        volver = ctk.CTkButton(self,
                               text="Volver al Inicio",
                               width=180,
                               height=45,
                               corner_radius=15,
                               fg_color=controller.btn_interactivo,
                               hover_color=controller.btn_horver,
                               font=ctk.CTkFont(size=16),
                               command=lambda: controller.show_frame("MainFrame"))
        volver.pack(pady=10)

    def tkraise(self):
        super().tkraise()
        reporte_a_mostrar = self.controller.ultimo_reporte if self.controller.ultimo_reporte else "No se ha generado ningún reporte aún."
        
        self.report_box.configure(state="normal")
        self.report_box.delete("0.0", "end")
        self.report_box.insert("0.0", reporte_a_mostrar)
        self.report_box.configure(state="disabled")


if __name__ == "__main__":
    app = AppPrincipal()
    app.mainloop()
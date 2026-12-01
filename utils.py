import os
from datetime import datetime
import sys

# se guarda los reportes.
# Aqui se genera un archivo reporte con la fecha, el nombre del archivo y pues con los resultados de los hash.
def guardar_reporte(alumno, nombre_archivo, resultados):
    # Usar la ruta absoluta del script principal para la carpeta 'reports'
    script_dir = os.path.abspath(os.path.dirname(sys.argv[0]))
    reports_dir = os.path.join(script_dir, "reports") 

    if not os.path.exists(reports_dir):
        os.makedirs(reports_dir)

    fecha = datetime.now().strftime("%Y-%m-%d_%H%M%S")
    
    nombre_base = os.path.basename(nombre_archivo) 
    
    nombre_reporte = os.path.join(reports_dir, f"reporte_{alumno}_{nombre_base}_{fecha}.txt")

    with open(nombre_reporte, "w", encoding="utf-8") as f:
        f.write("==================================================\n")
        f.write("            ⭐ REPORTE DE SIMILITUD ⭐\n")
        f.write("==================================================\n")
        f.write(f"Tarea Analizada: {nombre_base}\n")
        f.write(f"Alumno (Actual): {alumno}\n")
        f.write(f"Fecha de Análisis: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write("--------------------------------------------------\n")
        f.write(" Tareas Previamente Registradas (Similitud > 0):\n")
        f.write("--------------------------------------------------\n")
        
        f.write("{:<20} {:<35} {:>10}\n".format("ALUMNO PREVIO", "NOMBRE ARCHIVO", "SIMILITUD"))
        f.write("--------------------------------------------------\n")

        hay_copia = False
        
        for alumno_previo, nombre_tarea, simil in resultados:
            if simil > 0:
                linea_base = "{:<20} {:<35} {:>10.2f}%".format(alumno_previo[:18], nombre_tarea[:33], simil)
                
                if simil >= 80:
                    linea_base += "  << POSIBLE COPIA DETECTADA!"
                    hay_copia = True
                
                f.write(linea_base + "\n")
        
        f.write("==================================================\n")
        if hay_copia:
            f.write("  🚨 ¡ATENCIÓN! Se detectó una o más posibles copias (>= 80%).\n")
        else:
            f.write("  ✅ No se detectaron niveles altos de similitud (>= 80%).\n")
        f.write("==================================================\n")

# PD. Esto lo hice con IA por que me dio flojera :3
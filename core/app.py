from core.hashing import leer_docx, generar_hash, analizar_similitud
from data.db import create_bd, tarea_save
from core.utils import guardar_reporte
from datetime import datetime

# Este es el archivo principal porque conecta todo.
# Guarda la tarea en la DB, la compara con archivos anteriores y arma el reporte, 
# cierra y guarda el reporte y devuelve el texto al usuario.
# En resumen no se que hago estudiando una ingeniería si ni me gustan las matematicas :(
def procesar_tarea(alumno, ruta_archivo):
    con, cursor = create_bd()

    texto = leer_docx(ruta_archivo)
    hash_tarea = generar_hash(texto)

    fecha = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    id_tarea_nueva = tarea_save(cursor, alumno, ruta_archivo, hash_tarea, fecha) 
    con.commit()

    resultados = analizar_similitud(hash_tarea, cursor, id_tarea_nueva)
    
    reporte_str = "==================================================\n"
    reporte_str += "            -REPORTE DE SIMILITUD -\n"
    reporte_str += "==================================================\n"
    reporte_str += f"Tarea Analizada: {ruta_archivo}\n"
    reporte_str += f"Alumno (Actual): {alumno}\n"
    reporte_str += f"Fecha de Análisis: {fecha}\n"
    reporte_str += "--------------------------------------------------\n"
    reporte_str += " Tareas Previamente Registradas (Similitud > 0):\n"
    reporte_str += "--------------------------------------------------\n"
    
    reporte_str += "{:<20} {:<35} {:>10}\n".format("ALUMNO PREVIO", "NOMBRE ARCHIVO", "SIMILITUD")
    reporte_str += "--------------------------------------------------\n"
    
    hay_copia = False
    
    if resultados: 
        for alumno_previo, nombre, simil in resultados:
            if simil > 0:
                linea_base = "{:<20} {:<35} {:>10.2f}%".format(alumno_previo[:18], nombre[:33], simil)
                
                if simil >= 80:
                    linea_base += "  << POSIBLE COPIA DETECTADA!"
                    hay_copia = True
                
                reporte_str += linea_base + "\n"
    else:
        reporte_str += "\n   Este es el primer archivo analizado. No hay resultados para comparar.\n"
        
    reporte_str += "==================================================\n"
    if hay_copia:
        reporte_str += "   ¡ATENCIÓN! Se detectó una o más posibles copias (>= 80%).\n"
    else:
        reporte_str += "   No se detectaron niveles altos de similitud (>= 80%).\n"
    reporte_str += "==================================================\n"
        
    con.close()
    
    guardar_reporte(alumno, ruta_archivo, resultados)
    
    return reporte_str
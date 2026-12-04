from simhash import Simhash
from docx import Document

# Lee el texto de un documento word y lo devuelve en una sola cadena.
# Esta función recorre cada parrafo y la va sumando con el siguiente parrafo separado por un espacio.
def leer_docx(ruta_archivo):
    doc = Document(ruta_archivo)
    texto = ""
    for parrafo in doc.paragraphs:
        texto += parrafo.text + " "
    return texto

# Convierte toda cadena en minusculas y quita saltos de linea.
def limpiar_texto(texto):
    texto = texto.lower().replace("\n", " ").replace("\t", " ")
    return texto

# Primero llama a la función limpiar_texto() para normalizarlo y luego crea una huella hash
def generar_hash(texto):
    texto_limpio = limpiar_texto(texto)
    return Simhash(texto_limpio)

# Calcula la diferencia entre dos huellas hash, mediante la distancia de Hamming
# (Cuantos bits son distintos en la misma posición).
def distancia_hash(hash1, hash2):
    return hash1.distance(hash2)

# Calcula el la distancia de bits en porsentaje con la formula (total_bits - dist) / total_bits) * 100
def porsentaje_similitud(hash1, hash2):
    total_bits = 64
    dist = distancia_hash(hash1, hash2)
    return ((total_bits - dist) / total_bits) * 100

# Compara una huella nueva contra las tareas guardadas en la base de datos y devuelve un ranking de similitud.
def analizar_similitud(hash_nuevo, cursor, id_excluir):
    cursor.execute("SELECT alumno, nombre_archivo, hash FROM tareas WHERE id != ?", (id_excluir,))
    tareas_guardadas = cursor.fetchall()
    

    resultados = []

    for alumno, nombre_completo, hash_str in tareas_guardadas:
        hash_guardado = Simhash(int(hash_str))
        simil = porsentaje_similitud(hash_nuevo, hash_guardado)
        
        nombre_base = nombre_completo.split('/')[-1].split('\\')[-1]
        
        resultados.append((alumno, nombre_base, simil))

    resultados.sort(key=lambda x: x[2], reverse=True)
    return resultados

#  PD. Sufri con este proyecto, por que yo no sabia programar XD
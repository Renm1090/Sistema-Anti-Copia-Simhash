from simhash import Simhash
from docx import Document


def leer_docx(ruta_archivo):
    doc = Document(ruta_archivo)
    texto = ""
    for parrafo in doc.paragraphs:
        texto += parrafo.text + " "
    return texto

def limpiar_texto(texto):
    texto = texto.lower().replace("\n", " ").replace("\t", " ")
    return texto

def generar_hash(texto):
    texto_limpio = limpiar_texto(texto)
    return Simhash(texto_limpio)


def distancia_hash(hash1, hash2):
    return hash1.distance(hash2)

def porsentaje_similitud(hash1, hash2):
    total_bits = 64
    dist = distancia_hash(hash1, hash2)
    return ((total_bits - dist) / total_bits) * 100

# Se incluye 'alumno' en la selección de la DB
def analizar_similitud(hash_nuevo, cursor, id_excluir):
    cursor.execute("SELECT alumno, nombre_archivo, hash FROM tareas WHERE id != ?", (id_excluir,))
    tareas_guardadas = cursor.fetchall()
    
    # El resultado ahora contiene: (nombre_alumno, nombre_archivo, similitud)
    resultados = []

    for alumno, nombre_completo, hash_str in tareas_guardadas:
        hash_guardado = Simhash(int(hash_str))
        simil = porsentaje_similitud(hash_nuevo, hash_guardado)
        
        nombre_base = nombre_completo.split('/')[-1].split('\\')[-1]
        
        resultados.append((alumno, nombre_base, simil))

    resultados.sort(key=lambda x: x[2], reverse=True)
    return resultados
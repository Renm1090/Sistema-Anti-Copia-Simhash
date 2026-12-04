# Sistema-Anti-Copia-Simhash

Aplicación de escritorio en Python para detectar similitud de contenido entre tareas en formato Word (`.docx`). Usa el algoritmo **Simhash** con *shingling* (trigramas) para comparar cada tarea nueva contra las ya registradas y generar un reporte de similitud.

La interfaz está hecha con [Flet](https://flet.dev) y funciona en Windows y Linux.

---

## Características

- Lectura de documentos `.docx` y normalización del texto.
- Huella digital de 64 bits por documento (Simhash).
- Comparación contra todas las tareas guardadas, ordenadas de mayor a menor similitud.
- Alerta de **posible copia** cuando la similitud es de **80% o más**.
- Base de datos local (SQLite) con el historial de tareas analizadas.
- Interfaz moderna con resultados en tarjetas y barras de color.
- Reporte descargable en **HTML** (se puede imprimir como PDF desde el navegador).
- Respaldo automático del reporte en `.txt` en la carpeta `reports/`.

---

## ¿Cómo funciona?

1. Se lee el texto del `.docx` párrafo por párrafo.
2. El texto se pasa a minúsculas y se limpian saltos de línea y tabulaciones.
3. Se genera una huella **Simhash** de 64 bits.
4. La huella se guarda en SQLite junto con el alumno, el archivo y la fecha.
5. Se compara contra las huellas anteriores con la **distancia de Hamming**:

   ```
   similitud = ((64 - distancia) / 64) * 100
   ```

6. Se arma el reporte y se marca como posible copia todo resultado con 80% o más.

> La similitud es un **indicio**, no una prueba definitiva. Conviene revisar manualmente los casos marcados.

---

## Estructura del proyecto

```
Sistema-Anti-Copia-Simhash/
├── core/
│   ├── app.py          # Conecta todo: guarda, compara y arma el reporte
│   ├── hashing.py      # Lectura del .docx, Simhash y cálculo de similitud
│   └── utils.py        # Guardado del reporte en .txt
├── data/
│   └── db.py           # Base de datos SQLite
├── interfaz.py         # Interfaz gráfica (Flet) - punto de entrada
├── LICENSE
└── README.md
```

---

## Requisitos

- **Python 3.10 o superior**
- **Git**
- Dependencias de Python (se instalan a mano con `pip`, ver más abajo):
  - `flet`
  - `python-docx`
  - `simhash`

---

## Instalación en Windows

Abre **PowerShell** o **CMD**:

```powershell
# 1. Clonar el repositorio
git clone https://github.com/Renm1090/Sistema-Anti-Copia-Simhash.git
cd Sistema-Anti-Copia-Simhash

# 2. Crear y activar un entorno virtual
python -m venv venv
venv\Scripts\activate

# 3. Instalar dependencias
pip install flet python-docx simhash

# 4. Ejecutar la aplicación
python interfaz.py
```

> Si PowerShell bloquea la activación del entorno, ejecuta una vez
> `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` y vuelve a intentar.

---

## Instalación en Linux

Abre una terminal:

```bash
# 1. Clonar el repositorio
git clone https://github.com/Renm1090/Sistema-Anti-Copia-Simhash.git
cd Sistema-Anti-Copia-Simhash

# 2. Crear y activar un entorno virtual
python3 -m venv venv
source venv/bin/activate

# 3. Instalar dependencias
pip install flet python-docx simhash

# 4. Ejecutar la aplicación
python interfaz.py
```

**Notas para Linux**

- Si el selector de archivos no abre, instala `zenity` y `tkinter`:

  | Distribución | Comando |
  |---|---|
  | Debian / Ubuntu | `sudo apt install zenity python3-tk` |
  | Fedora | `sudo dnf install zenity python3-tkinter` |
  | Arch | `sudo pacman -S zenity tk` |

- Si `python3 -m venv` falla en Debian/Ubuntu: `sudo apt install python3-venv`.

---

## Instalación de las librerías

Las librerías se instalan con `pip` (incluido con Python), preferiblemente dentro de un entorno virtual para no mezclarlas con otros proyectos. Las dependencias del proyecto son `flet`, `python-docx` y `simhash`, y se instalan con un solo comando.

### Windows

Desde la carpeta del proyecto, en PowerShell o CMD:

```powershell
# Crear y activar el entorno virtual (solo la primera vez se crea)
python -m venv venv
venv\Scripts\activate

# Instalar las dependencias
pip install flet python-docx simhash

# Verificar que quedaron instaladas
pip list
```

Para instalarlas una por una:

```powershell
pip install flet
pip install python-docx
pip install simhash
```

Si `pip` no se reconoce, usa `python -m pip install flet python-docx simhash`.

### Linux

Desde la carpeta del proyecto, en la terminal:

```bash
# Crear y activar el entorno virtual (solo la primera vez se crea)
python3 -m venv venv
source venv/bin/activate

# Instalar las dependencias
pip install flet python-docx simhash

# Verificar que quedaron instaladas
pip list
```

Para instalarlas una por una:

```bash
pip install flet
pip install python-docx
pip install simhash
```

Si `pip` no se reconoce, usa `python3 -m pip install flet python-docx simhash`. En Debian/Ubuntu, si falla la creación del entorno, instala antes `sudo apt install python3-venv`.

### Notas importantes

- Al activar el entorno verás `(venv)` al inicio de la línea de la terminal.
- Las librerías se instalan **una sola vez**, pero el entorno hay que **activarlo cada vez** que abras una terminal nueva, antes de ejecutar `python interfaz.py`.
- En `pip list` deben aparecer `flet`, `python-docx` y `simhash`.

---

## Configuración de la base de datos

Por defecto, la base de datos se guarda en la ruta definida en `data/db.py`:

```python
carpeta = "D:/Tareas_hash/database"
```

Cámbiala por la ruta que quieras antes de ejecutar. Por ejemplo:

```python
# Windows
carpeta = "C:/Tareas_hash/database"

# Linux
carpeta = "/home/tu_usuario/Tareas_hash/database"
```

La carpeta se crea sola si no existe.

---

## Uso

1. Ejecuta `python interfaz.py`.
2. Escribe el **nombre del alumno**.
3. Haz clic en la zona de archivo y elige la tarea en `.docx`.
4. Pulsa **Analizar tarea**.
5. Revisa los resultados: tareas comparadas, similitud máxima y veredicto.
6. Pulsa **Descargar reporte** para guardar el reporte en HTML, o **Copiar reporte** para copiar el texto.

La primera tarea que analices no tendrá con qué compararse: es normal. La comparación empieza a partir de la segunda.

---

## Reportes

| Reporte | Cómo se genera | Formato |
|---|---|---|
| Automático | En cada análisis, en la carpeta `reports/` | `.txt` |
| Descargable | Con el botón **Descargar reporte** | `.html` |

---

## Tecnologías

- [Python](https://www.python.org/)
- [Flet](https://flet.dev) — interfaz gráfica
- [simhash](https://github.com/1e0ng/simhash) — huellas digitales de texto
- [python-docx](https://python-docx.readthedocs.io/) — lectura de archivos Word
- SQLite — almacenamiento local

---

## Licencia

Distribuido bajo la licencia **MIT**. Consulta el archivo [LICENSE](LICENSE) para más detalles.

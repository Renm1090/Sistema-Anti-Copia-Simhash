import os
import re
import sys
import html
import asyncio
from datetime import datetime
from string import Template
import flet as ft


RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
for ruta in (RAIZ, os.path.join(RAIZ, "core"), os.path.join(RAIZ, "data")):
    if ruta not in sys.path:
        sys.path.insert(0, ruta)


from ui.reports.app import procesar_tarea


# pues aqui puse todos los colores que use :3
CREMA = "#F5F2EB"        
BLANCO = "#FFFFFF"
TINTA = "#1F2933"        # texto principal
GRIS = "#6B7280"         # texto secundario
LINEA = "#E5E0D5"        # bordes suaves

TEAL = "#0F3D3E"         # panel lateral
TEAL_2 = "#17555A"       # campos sobre el panel
TEAL_3 = "#2B7A78"       # bordes sobre el panel
MENTA = "#7EE0C3"        # texto/acento sobre el panel
CORAL = "#FF6B4A"        # botón principal
CORAL_HOVER = "#FF8567"

ROJO = "#DC2626"
AMBAR = "#D97706"
VERDE = "#059669"

# Fila del reporte: "ALUMNO(20) NOMBRE(35)  SIMIL%"
# Aqui se genera un reporte html que se puede descargar
PATRON_FILA = re.compile(r"^(.{20}) (.{35}) +([\d.]+)%")


def color_por_similitud(s: float) -> str:
    if s >= 80:
        return ROJO
    if s >= 50:
        return AMBAR
    return VERDE


def parsear_reporte(texto: str):
    """Extrae (alumno, archivo, similitud) del texto que devuelve procesar_tarea."""
    filas = []
    for linea in texto.splitlines():
        m = PATRON_FILA.match(linea)
        if m:
            filas.append((m.group(1).strip(), m.group(2).strip(), float(m.group(3))))
    return filas


PLANTILLA_HTML = Template("""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<title>Reporte de similitud - $alumno</title>
<style>
  * { box-sizing: border-box; }
  body { margin: 0; background: $crema; color: $tinta;
         font-family: "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }
  .hoja { max-width: 860px; margin: 32px auto; background: #fff; border-radius: 16px;
          overflow: hidden; box-shadow: 0 10px 30px rgba(15,61,62,.12); }
  header { background: $teal; color: #fff; padding: 36px 44px; }
  header .marca { color: $menta; font-size: 13px; letter-spacing: 2px; text-transform: uppercase; }
  header h1 { margin: 8px 0 0; font-size: 30px; }
  .meta { display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px;
          padding: 28px 44px 8px; }
  .meta div { background: $crema; border-radius: 12px; padding: 14px 16px; }
  .meta small { display: block; color: $gris; font-size: 12px; margin-bottom: 4px; }
  .meta strong { font-size: 15px; word-break: break-word; }
  .veredicto { margin: 20px 44px 8px; padding: 18px 20px; border-radius: 12px;
               border-left: 6px solid $color; background: ${color}1A; }
  .veredicto b { color: $color; font-size: 18px; }
  .veredicto span { display: block; color: $gris; font-size: 13px; margin-top: 4px; }
  .cuerpo { padding: 12px 44px 36px; }
  h2 { font-size: 15px; color: $gris; text-transform: uppercase; letter-spacing: 1px; }
  table { width: 100%; border-collapse: collapse; }
  th { text-align: left; font-size: 12px; color: $gris; padding: 8px 10px;
       border-bottom: 2px solid $linea; }
  td { padding: 12px 10px; border-bottom: 1px solid $linea; font-size: 14px; }
  td.num { font-weight: 700; font-size: 16px; white-space: nowrap; }
  .barra { background: #EEEAE0; border-radius: 6px; height: 8px; width: 140px; overflow: hidden; }
  .barra div { height: 100%; }
  .tag { background: #DC262622; color: #DC2626; font-size: 11px; font-weight: 700;
         padding: 3px 8px; border-radius: 20px; white-space: nowrap; }
  .vacio { color: $gris; text-align: center; padding: 28px 10px; }
  footer { padding: 18px 44px 28px; color: $gris; font-size: 12px; border-top: 1px solid $linea; }
  @media print { body { background: #fff; } .hoja { box-shadow: none; margin: 0; border-radius: 0; } }
</style>
</head>
<body>
<div class="hoja">
  <header>
    <div class="marca">Hash_Tareas &middot; Detector de similitud</div>
    <h1>Reporte de similitud</h1>
  </header>
  <section class="meta">
    <div><small>Alumno</small><strong>$alumno</strong></div>
    <div><small>Archivo analizado</small><strong>$archivo</strong></div>
    <div><small>Fecha de an&aacute;lisis</small><strong>$fecha</strong></div>
  </section>
  <section class="veredicto">
    <b>$veredicto</b>
    <span>Tareas comparadas: $total &middot; Similitud m&aacute;xima: $maxima%</span>
  </section>
  <section class="cuerpo">
    <h2>Coincidencias encontradas</h2>
    <table>
      <thead><tr><th>Alumno previo</th><th>Archivo</th><th>Similitud</th><th></th><th></th></tr></thead>
      <tbody>$filas</tbody>
    </table>
  </section>
  <footer>Umbral de posible copia: 80%. La similitud se calcula con Simhash y distancia de Hamming; es un indicio, no una prueba definitiva.</footer>
</div>
</body>
</html>""")


def generar_html(reporte: str, alumno: str, archivo: str, fecha: str) -> str:
    """Arma el reporte descargable (HTML autocontenido) a partir del texto de procesar_tarea."""
    esc = html.escape
    filas = [f for f in parsear_reporte(reporte) if f[2] > 0]
    hay_copia = "POSIBLE COPIA" in reporte
    maxima = max((f[2] for f in filas), default=0.0)

    if hay_copia:
        veredicto, color = "Revisar: posible copia detectada", ROJO
    else:
        veredicto, color = "Sin niveles altos de similitud", VERDE

    filas_html = ""
    for a, n, s in filas:
        c = color_por_similitud(s)
        tag = '<span class="tag">POSIBLE COPIA</span>' if s >= 80 else ""
        filas_html += (
            f'<tr><td>{esc(a)}</td><td>{esc(n)}</td>'
            f'<td class="num" style="color:{c}">{s:.2f}%</td>'
            f'<td><div class="barra"><div style="width:{min(s, 100):.1f}%;background:{c}"></div></div></td>'
            f'<td>{tag}</td></tr>'
        )
    if not filas_html:
        filas_html = '<tr><td colspan="5" class="vacio">No hay tareas previas con similitud para comparar.</td></tr>'

    return PLANTILLA_HTML.substitute(
        crema=CREMA, tinta=TINTA, gris=GRIS, linea=LINEA, teal=TEAL, menta=MENTA,
        alumno=esc(alumno), archivo=esc(archivo), fecha=esc(fecha),
        veredicto=veredicto, color=color, total=len(filas), maxima=f"{maxima:.1f}",
        filas=filas_html,
    )


def main(page: ft.Page):
    page.title = "Hash_Tareas — Detector de similitud"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.bgcolor = CREMA
    page.padding = 0
    page.window.width = 1180
    page.window.height = 720
    page.window.min_width = 980
    page.window.min_height = 620

    estado = {"ruta": None, "reporte": "", "alumno": "", "fecha": ""}

    # Esta es la parte izquierda del programa
    txt_alumno = ft.TextField(
        label="Nombre del alumno",
        hint_text="Ej. Ana López",
        prefix_icon=ft.Icons.BADGE_OUTLINED,
        bgcolor=TEAL_2,
        border_color=TEAL_3,
        focused_border_color=MENTA,
        color=BLANCO,
        label_style=ft.TextStyle(color=MENTA),
        hint_style=ft.TextStyle(color="#7FA7A5"),
        border_radius=10,
    )

    icono_zona = ft.Icon(ft.Icons.CLOUD_UPLOAD_OUTLINED, size=38, color=MENTA)
    titulo_zona = ft.Text("Haz clic para elegir tu .docx", size=14,
                          weight=ft.FontWeight.W_600, color=BLANCO,
                          text_align=ft.TextAlign.CENTER)
    sub_zona = ft.Text("Solo archivos de Word", size=12, color="#7FA7A5",
                       text_align=ft.TextAlign.CENTER, max_lines=2,
                       overflow=ft.TextOverflow.ELLIPSIS)

    msg_icono = ft.Icon(ft.Icons.INFO_OUTLINE, size=16, color=MENTA)
    msg_texto = ft.Text("", size=12, color=MENTA, expand=True)
    mensaje = ft.Container(
        visible=False,
        padding=10,
        border_radius=8,
        bgcolor=TEAL_2,
        content=ft.Row(spacing=8, controls=[msg_icono, msg_texto]),
    )

    def aviso(texto: str, tipo: str = "info"):
        colores = {"info": MENTA, "ok": MENTA, "error": "#FFB4A5"}
        iconos = {"info": ft.Icons.INFO_OUTLINE,
                  "ok": ft.Icons.CHECK_CIRCLE_OUTLINE,
                  "error": ft.Icons.ERROR_OUTLINE}
        msg_icono.name = iconos.get(tipo, ft.Icons.INFO_OUTLINE)
        msg_icono.color = colores.get(tipo, MENTA)
        msg_texto.value = texto
        msg_texto.color = colores.get(tipo, MENTA)
        mensaje.visible = True
        page.update()

    # Esto es para poder seleccionar archivos tipo docx
    file_picker = ft.FilePicker()
    if hasattr(page, "services"):
        page.services.append(file_picker)
    else:
        page.overlay.append(file_picker)

    def aplicar_archivo(ruta):
        if not ruta:
            return
        estado["ruta"] = ruta
        icono_zona.name = ft.Icons.TASK_ALT
        titulo_zona.value = os.path.basename(ruta)
        sub_zona.value = "Clic para cambiar el archivo"
        aviso("Archivo listo para analizar.", "ok")

    async def abrir_selector(_):
        try:
            archivos = await file_picker.pick_files(
                dialog_title="Selecciona una tarea en Word",
                allowed_extensions=["docx"],
                allow_multiple=False,
            )
            if archivos:
                aplicar_archivo(archivos[0].path)
        except Exception:
            # Esto lo puse por si falla el programa, lo que hace es abrir otra interfaz pero con librerias tkinter
            import tkinter as tk
            import tkinter.filedialog as fd

            root = tk.Tk()
            root.withdraw()
            ruta = fd.askopenfilename(filetypes=[("Word files", "*.docx")])
            root.destroy()
            aplicar_archivo(ruta or None)

    zona_archivo = ft.Container(
        height=150,
        border_radius=14,
        bgcolor=TEAL_2,
        border=ft.Border.all(1, TEAL_3),
        ink=True,
        on_click=abrir_selector,
        alignment=ft.Alignment(0, 0),
        padding=16,
        content=ft.Column(
            spacing=6,
            alignment=ft.MainAxisAlignment.CENTER,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[icono_zona, titulo_zona, sub_zona],
        ),
    )

    # Este es el panel derecho, donde se muestran los resultados
    area_resultados = ft.Container(expand=True)

    def vista_vacia():
        return ft.Column(
            expand=True,
            alignment=ft.MainAxisAlignment.CENTER,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=10,
            controls=[
                ft.Container(
                    width=90, height=90, border_radius=45, bgcolor="#E9E4D6",
                    alignment=ft.Alignment(0, 0),
                    content=ft.Icon(ft.Icons.FACT_CHECK_OUTLINED, size=42, color=GRIS),
                ),
                ft.Text("Aún no hay resultados", size=20,
                        weight=ft.FontWeight.BOLD, color=TINTA),
                ft.Text("Elige un alumno y un archivo, luego pulsa «Analizar».",
                        size=13, color=GRIS),
            ],
        )

    def vista_cargando():
        return ft.Column(
            expand=True,
            alignment=ft.MainAxisAlignment.CENTER,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=16,
            controls=[
                ft.ProgressRing(width=44, height=44, stroke_width=4, color=CORAL),
                ft.Text("Analizando documento…", size=15, color=GRIS),
            ],
        )

    def tarjeta_dato(icono, etiqueta, valor, color):
        return ft.Container(
            expand=True,
            padding=16,
            bgcolor=BLANCO,
            border_radius=14,
            border=ft.Border.all(1, LINEA),
            content=ft.Row(
                spacing=12,
                controls=[
                    ft.Container(
                        width=42, height=42, border_radius=10,
                        bgcolor=color + "22",
                        alignment=ft.Alignment(0, 0),
                        content=ft.Icon(icono, size=22, color=color),
                    ),
                    ft.Column(
                        spacing=0,
                        controls=[
                            ft.Text(etiqueta, size=12, color=GRIS),
                            ft.Text(valor, size=20, weight=ft.FontWeight.BOLD, color=TINTA),
                        ],
                    ),
                ],
            ),
        )

    def fila_resultado(alumno, archivo, simil):
        c = color_por_similitud(simil)
        etiqueta = ft.Container(
            visible=simil >= 80,
            padding=ft.Padding(8, 3, 8, 3),
            border_radius=20,
            bgcolor=ROJO + "22",
            content=ft.Text("POSIBLE COPIA", size=10,
                            weight=ft.FontWeight.BOLD, color=ROJO),
        )
        return ft.Container(
            padding=16,
            bgcolor=BLANCO,
            border_radius=14,
            border=ft.Border.all(1, c if simil >= 80 else LINEA),
            content=ft.Column(
                spacing=10,
                controls=[
                    ft.Row(
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        controls=[
                            ft.Column(
                                expand=True,
                                spacing=2,
                                controls=[
                                    ft.Text(alumno, size=15, weight=ft.FontWeight.W_600, color=TINTA),
                                    ft.Text(archivo, size=12, color=GRIS, max_lines=1,
                                            overflow=ft.TextOverflow.ELLIPSIS),
                                ],
                            ),
                            etiqueta,
                            ft.Text(f"{simil:.2f}%", size=22, weight=ft.FontWeight.BOLD, color=c),
                        ],
                    ),
                    ft.ProgressBar(value=min(simil, 100) / 100, color=c, bgcolor="#EEEAE0", height=8),
                ],
            ),
        )

    async def copiar_reporte(_):
        if not estado["reporte"]:
            return
        try:
            await ft.Clipboard().set(estado["reporte"])
            aviso("Reporte copiado al portapapeles.", "ok")
        except Exception as err:
            aviso(f"No se pudo copiar: {err}", "error")

    async def descargar_reporte(_):
        if not estado["reporte"]:
            return
        base = os.path.splitext(os.path.basename(estado["ruta"] or "tarea"))[0]
        sugerido = re.sub(r"[^\w\-]+", "_", f"reporte_{estado['alumno']}_{base}") + ".html"
        try:
            destino = await file_picker.save_file(
                dialog_title="Guardar reporte",
                file_name=sugerido,
                allowed_extensions=["html"],
            )
        except Exception:
            # Respaldo con tkinter si el selector nativo falla
            import tkinter as tk
            import tkinter.filedialog as fd

            root = tk.Tk()
            root.withdraw()
            destino = fd.asksaveasfilename(defaultextension=".html", initialfile=sugerido,
                                           filetypes=[("Reporte HTML", "*.html")])
            root.destroy()
        if not destino:
            return
        if not destino.lower().endswith(".html"):
            destino += ".html"
        try:
            contenido = generar_html(estado["reporte"], estado["alumno"],
                                     os.path.basename(estado["ruta"] or ""), estado["fecha"])
            with open(destino, "w", encoding="utf-8") as f:
                f.write(contenido)
            aviso(f"Reporte guardado: {os.path.basename(destino)}", "ok")
        except Exception as err:
            aviso(f"No se pudo guardar: {err}", "error")

    def vista_resultado(reporte: str, alumno: str):
        filas = [f for f in parsear_reporte(reporte) if f[2] > 0]
        hay_copia = "POSIBLE COPIA" in reporte
        maxima = max((f[2] for f in filas), default=0.0)

        if hay_copia:
            veredicto, c_ver, ic_ver = "Revisar", ROJO, ft.Icons.WARNING_AMBER_ROUNDED
        else:
            veredicto, c_ver, ic_ver = "Sin alertas", VERDE, ft.Icons.VERIFIED_OUTLINED

        if filas:
            lista = [fila_resultado(*f) for f in filas]
        else:
            lista = [
                ft.Container(
                    padding=24, bgcolor=BLANCO, border_radius=14,
                    border=ft.Border.all(1, LINEA),
                    content=ft.Text(
                        "No hay tareas previas con similitud para comparar. "
                        "Si es el primer archivo registrado, es normal.",
                        size=13, color=GRIS),
                )
            ]

        return ft.Column(
            expand=True,
            spacing=18,
            controls=[
                ft.Row(
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ft.Column(
                            expand=True, spacing=0,
                            controls=[
                                ft.Text("Resultado del análisis", size=26,
                                        weight=ft.FontWeight.BOLD, color=TINTA),
                                ft.Text(f"Tarea de {alumno}", size=13, color=GRIS),
                            ],
                        ),
                        ft.Button(
                            "Descargar reporte",
                            icon=ft.Icons.DOWNLOAD,
                            style=ft.ButtonStyle(
                                bgcolor=TEAL,
                                color=BLANCO,
                                shape=ft.RoundedRectangleBorder(radius=10),
                            ),
                            on_click=descargar_reporte,
                        ),
                        ft.OutlinedButton(
                            "Copiar reporte",
                            icon=ft.Icons.CONTENT_COPY,
                            style=ft.ButtonStyle(
                                color=TINTA,
                                side=ft.BorderSide(1, LINEA),
                                shape=ft.RoundedRectangleBorder(radius=10),
                            ),
                            on_click=copiar_reporte,
                        ),
                    ],
                ),
                ft.Row(
                    spacing=14,
                    controls=[
                        tarjeta_dato(ft.Icons.COMPARE_ARROWS, "Comparadas", str(len(filas)), TEAL_3),
                        tarjeta_dato(ft.Icons.TRENDING_UP, "Máxima similitud", f"{maxima:.1f}%",
                                     color_por_similitud(maxima)),
                        tarjeta_dato(ic_ver, "Veredicto", veredicto, c_ver),
                    ],
                ),
                ft.Text("Coincidencias encontradas", size=14,
                        weight=ft.FontWeight.W_600, color=GRIS),
                ft.Column(expand=True, spacing=10, scroll=ft.ScrollMode.AUTO, controls=lista),
            ],
        )

    area_resultados.content = vista_vacia()

   # esta es la area de acciones
    btn_analizar = ft.Button(
        "Analizar tarea",
        icon=ft.Icons.SEARCH,
        height=52,
        style=ft.ButtonStyle(
            bgcolor=CORAL,
            color=BLANCO,
            overlay_color=CORAL_HOVER,
            shape=ft.RoundedRectangleBorder(radius=12),
        ),
    )

    async def ejecutar_analisis(_):
        alumno = (txt_alumno.value or "").strip()
        ruta = estado["ruta"]

        if not alumno:
            aviso("Escribe el nombre del alumno.", "error")
            return
        if not ruta:
            aviso("Selecciona un archivo .docx.", "error")
            return

        btn_analizar.disabled = True
        mensaje.visible = False
        area_resultados.content = vista_cargando()
        page.update()
        try:
            reporte = await asyncio.to_thread(procesar_tarea, alumno, ruta)
            estado["reporte"] = reporte
            estado["alumno"] = alumno
            estado["fecha"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            area_resultados.content = vista_resultado(reporte, alumno)
        except Exception as err:
            area_resultados.content = vista_vacia()
            aviso(f"Error al procesar: {err}", "error")
        finally:
            btn_analizar.disabled = False
            page.update()

    btn_analizar.on_click = ejecutar_analisis

    
    panel_izquierdo = ft.Container(
        width=380,
        bgcolor=TEAL,
        padding=32,
        content=ft.Column(
            spacing=22,
            scroll=ft.ScrollMode.AUTO,
            controls=[
                ft.Row(
                    spacing=12,
                    controls=[
                        ft.Container(
                            width=44, height=44, border_radius=12, bgcolor=MENTA,
                            alignment=ft.Alignment(0, 0),
                            content=ft.Icon(ft.Icons.FINGERPRINT, color=TEAL, size=26),
                        ),
                        ft.Column(
                            spacing=0,
                            controls=[
                                ft.Text("Hash_Tareas", size=20, weight=ft.FontWeight.BOLD, color=BLANCO),
                                ft.Text("Detector de similitud", size=12, color=MENTA),
                            ],
                        ),
                    ],
                ),
                ft.Divider(color=TEAL_3, height=10),
                ft.Text("1 · Alumno", size=12, weight=ft.FontWeight.W_600, color=MENTA),
                txt_alumno,
                ft.Text("2 · Documento", size=12, weight=ft.FontWeight.W_600, color=MENTA),
                zona_archivo,
                ft.Text("3 · Resultado", size=12, weight=ft.FontWeight.W_600, color=MENTA),
                btn_analizar,
                mensaje,
            ],
        ),
    )

    panel_derecho = ft.Container(
        expand=True,
        padding=ft.Padding(36, 32, 36, 28),
        content=area_resultados,
    )

    page.add(
        ft.Row(
            expand=True,
            spacing=0,
            controls=[panel_izquierdo, panel_derecho],
        )
    )


if __name__ == "__main__":
    ft.run(main)

"""Figuras a color con estilo sobrio.

Los colores tienen luminosidades distintas y, donde hay dos o más series, además llevan trama
(rayas, puntos), así que también se distinguen si el cuadernillo se imprime en blanco y negro.
Los valores y nombres van siempre escritos: nada depende solo del color."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle, Wedge

TINTA, GRIS, GRIS_CLARO = "#1a1a1a", "#7a7a7a", "#d9d9d9"
# Paleta (validada para daltonismo en el orden de uso): azul, naranja, aguamarina, amarillo, violeta
AZUL, NARANJA, AGUA, AMARILLO, VIOLETA = "#257de0", "#f47230", "#00b894", "#f2a600", "#6a4ce2"
AZUL_CLARO, NARANJA_CLARO = "#cfe2f8", "#fcd9c5"   # rellenos de figuras geométricas
BORDE_AZUL = "#1b5fae"
TRAMAS = ["", "///", "...", "xx", "\\\\"]

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": TINTA, "axes.linewidth": 0.8,
    "xtick.color": TINTA, "ytick.color": TINTA, "axes.labelcolor": TINTA, "text.color": TINTA,
    "axes.spines.top": False, "axes.spines.right": False, "savefig.dpi": 220, "savefig.bbox": "tight",
})


def _fmt(v):
    return f"{v:,.0f}".replace(",", ".")


def barras(categorias, valores, ylabel, titulo=None, ancho=4.6, alto=2.6):
    def dibujar(ruta):
        fig, ax = plt.subplots(figsize=(ancho, alto))
        ax.bar(categorias, valores, color=AZUL, edgecolor=BORDE_AZUL, linewidth=0.8, width=0.6)
        for x, v in zip(categorias, valores):
            ax.text(x, v, _fmt(v), ha="center", va="bottom", fontsize=8)
        ax.set_ylabel(ylabel)
        ax.set_ylim(0, max(valores) * 1.18)
        ax.grid(axis="y", color=GRIS_CLARO, lw=0.5)
        ax.set_axisbelow(True)
        if titulo:
            ax.set_title(titulo, fontsize=9)
        fig.savefig(ruta)
        plt.close(fig)
    return dibujar


def recta_tarifa(xs, ys, xlabel, ylabel, ancho=4.2, alto=2.8):
    def dibujar(ruta):
        fig, ax = plt.subplots(figsize=(ancho, alto))
        ax.plot(xs, ys, color=AZUL, lw=1.6, marker="o", ms=4.5, mfc=AZUL, mec=BORDE_AZUL)
        for x, y in zip(xs, ys):
            ax.annotate(_fmt(y), (x, y), textcoords="offset points", xytext=(-4, 6), fontsize=7.5, ha="right")
        ax.set_xlabel(xlabel)
        ax.set_ylabel(ylabel)
        ax.set_xticks(xs)
        ax.set_ylim(0, max(ys) * 1.2)
        ax.set_xlim(0, max(xs) * 1.08)
        ax.grid(color=GRIS_CLARO, lw=0.5)
        ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: _fmt(v)))
        fig.savefig(ruta)
        plt.close(fig)
    return dibujar


def opciones_barras(categorias, series, ylabel):
    """Cuatro gráficas pequeñas marcadas A, B, C, D (para preguntas cuyas opciones son gráficas)."""
    def dibujar(ruta):
        fig, axs = plt.subplots(2, 2, figsize=(6.2, 4.2))
        tope = max(max(s) for s in series) * 1.15
        for ax, letra, vals in zip(axs.flat, "ABCD", series):
            ax.bar(categorias, vals, color=AZUL, edgecolor=BORDE_AZUL, linewidth=0.7, width=0.6)
            ax.set_ylim(0, tope)
            ax.set_title(f"{letra}.", loc="left", fontsize=10, fontweight="bold")
            ax.tick_params(labelsize=7)
            ax.set_ylabel(ylabel, fontsize=7)
            ax.grid(axis="y", color=GRIS_CLARO, lw=0.5)
            ax.set_axisbelow(True)
        fig.tight_layout(h_pad=1.2, w_pad=1.5)
        fig.savefig(ruta)
        plt.close(fig)
    return dibujar


def escalera(base, alto, base_txt, alto_txt, largo_txt):
    """Dibujo a escala: base y alto en las mismas unidades."""
    def dibujar(ruta):
        k = 4.0 / max(base, alto)
        b, a = base * k, alto * k
        fig, ax = plt.subplots(figsize=(3.0, 3.0))
        ax.add_patch(Rectangle((b, 0), 0.22, a + 0.5, facecolor=AZUL_CLARO, edgecolor=TINTA, lw=0.8))  # muro
        ax.plot([-0.2, b + 0.3], [0, 0], color=TINTA, lw=1)                                              # piso
        ax.plot([0, b], [0, a], color=NARANJA, lw=3.2, solid_capstyle="round")                              # escalera
        ax.plot([0, b], [-0.25, -0.25], color=GRIS, lw=0.7)
        ax.text(b / 2, -0.6, base_txt, ha="center")
        ax.plot([b + 0.4, b + 0.4], [0, a], color=GRIS, lw=0.7)
        ax.text(b + 0.5, a / 2, alto_txt, va="center")
        import math
        ang = math.degrees(math.atan2(a, b))
        ax.text(b / 2 - 0.25, a / 2 + 0.15, largo_txt, rotation=ang, ha="center", va="bottom", rotation_mode="anchor")
        ax.add_patch(Rectangle((b - 0.2, 0), 0.2, 0.2, fill=False, edgecolor=TINTA, lw=0.6))
        ax.set_xlim(-0.6, b + 1.4)
        ax.set_ylim(-0.9, a + 0.7)
        ax.set_aspect("equal")
        ax.axis("off")
        fig.savefig(ruta)
        plt.close(fig)
    return dibujar


def rectangulo_semicirculo(largo, ancho, largo_txt, ancho_txt):
    """Rectángulo con un semicírculo sobre uno de sus lados cortos, a escala."""
    def dibujar(ruta):
        k = 3.4 / (largo + ancho / 2)
        L, A = largo * k, ancho * k
        fig, ax = plt.subplots(figsize=(4.0, 2.4))
        ax.add_patch(Rectangle((0, 0), L, A, facecolor=AZUL_CLARO, edgecolor=TINTA, lw=1))
        ax.add_patch(Wedge((L, A / 2), A / 2, -90, 90, facecolor=NARANJA_CLARO, edgecolor=TINTA, lw=1))
        ax.plot([L, L], [0, A], color=GRIS, lw=0.7, ls="--")
        ax.text(L / 2, -0.25, largo_txt, ha="center", va="top")
        ax.text(-0.12, A / 2, ancho_txt, ha="right", va="center")
        ax.set_xlim(-1.0, L + A / 2 + 0.3)
        ax.set_ylim(-0.6, A + 0.3)
        ax.set_aspect("equal")
        ax.axis("off")
        fig.savefig(ruta)
        plt.close(fig)
    return dibujar


def sombras(poste, sombra_p, alto_edificio, sombra_e, alto_poste_txt, sombra_poste_txt, sombra_edificio_txt):
    """Poste y edificio con sus sombras, a la misma escala (los triángulos son semejantes de verdad)."""
    def dibujar(ruta):
        k = 3.0 / max(alto_edificio, poste)
        P, SP, H, SE = poste * k, sombra_p * k, alto_edificio * k, sombra_e * k
        x0 = 0.5
        xe = x0 + SP + 1.2
        fig, ax = plt.subplots(figsize=(5.2, 2.6))
        ax.plot([-0.3, xe + 0.6 + SE + 0.3], [0, 0], color=TINTA, lw=1)
        ax.plot([x0, x0], [0, P], color=NARANJA, lw=2.8)
        ax.add_patch(Polygon([[x0, 0], [x0, P], [x0 + SP, 0]], closed=True, facecolor=AZUL_CLARO, edgecolor=AZUL, lw=0.6))
        ax.text(x0 - 0.22, P / 2, alto_poste_txt, ha="right", va="center")
        ax.text(x0 + SP / 2, -0.12, sombra_poste_txt, ha="center", va="top")
        ax.add_patch(Rectangle((xe, 0), 0.6, H, facecolor=NARANJA_CLARO, edgecolor=TINTA, lw=1))
        ax.add_patch(Polygon([[xe + 0.6, 0], [xe + 0.6, H], [xe + 0.6 + SE, 0]], closed=True, facecolor=AZUL_CLARO, edgecolor=AZUL, lw=0.6))
        ax.text(xe - 0.12, H / 2, "h", ha="right", va="center", fontstyle="italic", fontsize=11)
        ax.text(xe + 0.6 + SE / 2, -0.12, sombra_edificio_txt, ha="center", va="top")
        ax.set_xlim(-1.3, xe + 0.6 + SE + 0.4)
        ax.set_ylim(-0.6, max(H, P) + 0.3)
        ax.set_aspect("equal")
        ax.axis("off")
        fig.savefig(ruta)
        plt.close(fig)
    return dibujar


def tanques(r_txt, h_cil_txt, lado_txt, h_caja_txt):
    def dibujar(ruta):
        fig, axs = plt.subplots(1, 2, figsize=(4.8, 2.4))
        ax = axs[0]
        from matplotlib.patches import Ellipse
        ax.add_patch(Rectangle((0.2, 0.2), 1.6, 2.0, facecolor=AZUL_CLARO, edgecolor="none", zorder=0))
        ax.add_patch(Ellipse((1, 0.2), 1.6, 0.4, facecolor=AZUL_CLARO, edgecolor="none", zorder=0))
        ax.add_patch(Ellipse((1, 2.2), 1.6, 0.4, facecolor="#e8f1fc", edgecolor=TINTA, lw=1))
        ax.add_patch(Ellipse((1, 0.2), 1.6, 0.4, fill=False, edgecolor=TINTA, lw=1, ls="--"))
        ax.plot([0.2, 0.2], [0.2, 2.2], color=TINTA, lw=1)
        ax.plot([1.8, 1.8], [0.2, 2.2], color=TINTA, lw=1)
        ax.plot([1, 1.8], [2.2, 2.2], color=GRIS, lw=0.7)
        ax.text(1.0, 2.55, r_txt, ha="center", fontsize=8)
        ax.text(2.0, 1.2, h_cil_txt, va="center", fontsize=8)
        ax.text(1, -0.35, "Tanque 1", ha="center", fontsize=8)
        ax.set_xlim(-0.1, 2.9)
        ax.set_ylim(-0.6, 2.85)
        ax.set_aspect("equal")
        ax.axis("off")
        ax = axs[1]
        ax.add_patch(Polygon([[1.6, 0.2], [2.0, 0.6], [2.0, 2.4], [1.6, 2.0]], closed=True, facecolor="#a9c9ef", edgecolor="none"))
        ax.add_patch(Rectangle((0.2, 0.2), 1.4, 1.8, facecolor=AZUL_CLARO, edgecolor=TINTA, lw=1))
        ax.add_patch(Polygon([[0.2, 2.0], [0.6, 2.4], [2.0, 2.4], [1.6, 2.0]], closed=True, facecolor="#e8f1fc", edgecolor=TINTA, lw=1))
        ax.plot([1.6, 2.0, 2.0], [0.2, 0.6, 2.4], color=TINTA, lw=1)
        ax.text(0.9, 0.0, lado_txt, ha="center", va="top", fontsize=8)
        ax.text(2.1, 1.3, h_caja_txt, va="center", fontsize=8)
        ax.text(1.1, -0.45, "Tanque 2", ha="center", fontsize=8)
        ax.set_xlim(-0.1, 3.0)
        ax.set_ylim(-0.7, 2.7)
        ax.set_aspect("equal")
        ax.axis("off")
        fig.savefig(ruta)
        plt.close(fig)
    return dibujar


def lineas(xs, ys, xlabel, ylabel, ancho=4.6, alto=2.7):
    def dibujar(ruta):
        fig, ax = plt.subplots(figsize=(ancho, alto))
        ax.plot(xs, ys, color=AZUL, lw=1.6, marker="o", ms=4, mfc=AZUL, mec=BORDE_AZUL)
        for x, y in zip(xs, ys):
            ax.annotate(_fmt(y), (x, y), textcoords="offset points", xytext=(0, 6), fontsize=7.5, ha="center")
        ax.set_xlabel(xlabel)
        ax.set_ylabel(ylabel)
        ax.set_ylim(min(0, min(ys)), max(ys) * 1.2)
        ax.grid(color=GRIS_CLARO, lw=0.5)
        fig.savefig(ruta)
        plt.close(fig)
    return dibujar


def torta(etiquetas, porcentajes):
    def dibujar(ruta):
        fig, ax = plt.subplots(figsize=(3.4, 3.0))
        colores = [AZUL, NARANJA, AGUA, AMARILLO, VIOLETA][: len(porcentajes)]
        cuñas, _ = ax.pie(porcentajes, labels=[f"{e}\n{p} %" for e, p in zip(etiquetas, porcentajes)],
                          colors=colores, startangle=90, counterclock=False,
                          wedgeprops={"edgecolor": "white", "linewidth": 1.2}, textprops={"fontsize": 8})
        for c, trama in zip(cuñas, TRAMAS):  # trama para distinguir las porciones impresas en gris
            c.set_hatch(trama)
        ax.set_aspect("equal")
        fig.savefig(ruta)
        plt.close(fig)
    return dibujar


def plano_escala(largo_cm, ancho_cm, escala_txt, largo_txt, ancho_txt):
    """Plano de un salón (rectángulo) con sus medidas en el plano y la escala."""
    def dibujar(ruta):
        k = 3.2 / max(largo_cm, ancho_cm)
        L, A = largo_cm * k, ancho_cm * k
        fig, ax = plt.subplots(figsize=(4.0, 2.4))
        ax.add_patch(Rectangle((0, 0), L, A, facecolor=AZUL_CLARO, edgecolor=BORDE_AZUL, lw=1.4))
        ax.annotate("", xy=(0, -0.25), xytext=(L, -0.25), arrowprops={"arrowstyle": "<->", "color": GRIS, "lw": 0.8})
        ax.text(L / 2, -0.35, largo_txt, ha="center", va="top")
        ax.annotate("", xy=(L + 0.25, 0), xytext=(L + 0.25, A), arrowprops={"arrowstyle": "<->", "color": GRIS, "lw": 0.8})
        ax.text(L + 0.35, A / 2, ancho_txt, ha="left", va="center")
        ax.text(L / 2, A / 2, "Salón", ha="center", va="center", color=GRIS)
        ax.text(0, A + 0.15, escala_txt, ha="left", va="bottom", fontsize=9, fontweight="bold")
        ax.set_xlim(-0.2, L + 1.4)
        ax.set_ylim(-0.8, A + 0.5)
        ax.set_aspect("equal")
        ax.axis("off")
        fig.savefig(ruta)
        plt.close(fig)
    return dibujar


def plano_cartesiano(puntos, lim=6):
    """Cuadrícula con ejes y lugares marcados: puntos = [(x, y, 'Nombre'), ...]."""
    def dibujar(ruta):
        fig, ax = plt.subplots(figsize=(3.6, 3.6))
        ax.set_xlim(-lim - 0.5, lim + 0.5)
        ax.set_ylim(-lim - 0.5, lim + 0.5)
        ax.set_xticks(range(-lim, lim + 1))
        ax.set_yticks(range(-lim, lim + 1))
        ax.grid(color=GRIS_CLARO, lw=0.6)
        for s in ("left", "bottom"):
            ax.spines[s].set_position("zero")
        ax.spines["left"].set_color(TINTA)
        ax.spines["bottom"].set_color(TINTA)
        ax.tick_params(labelsize=7)
        ax.text(lim + 0.4, 0.3, "x", ha="right", fontstyle="italic")
        ax.text(0.3, lim + 0.2, "y", fontstyle="italic")
        for x, y, nombre in puntos:
            ax.plot([x], [y], "o", color=NARANJA, mec=TINTA, mew=0.6, ms=6)
            ax.text(x + 0.2, y + 0.25, nombre, fontsize=8,
                    bbox={"facecolor": "white", "edgecolor": "none", "pad": 0.5})
        ax.set_aspect("equal")
        fig.savefig(ruta)
        plt.close(fig)
    return dibujar


def venn2(nombre_a, nombre_b, solo_a, ambos, solo_b, ninguno):
    """Diagrama de Venn de dos conjuntos con las cantidades de cada región."""
    def dibujar(ruta):
        from matplotlib.patches import Circle
        fig, ax = plt.subplots(figsize=(4.2, 2.6))
        ax.add_patch(Rectangle((-2.3, -1.45), 4.6, 2.9, fill=False, edgecolor=TINTA, lw=0.8))
        ax.add_patch(Circle((-0.55, 0), 1.1, facecolor=AZUL, alpha=0.30, edgecolor=BORDE_AZUL, lw=1.2))
        ax.add_patch(Circle((0.55, 0), 1.1, facecolor=NARANJA, alpha=0.30, edgecolor=NARANJA, lw=1.2, hatch="///"))
        ax.text(-1.0, 0, str(solo_a), ha="center", va="center", fontsize=11)
        ax.text(0, 0, str(ambos), ha="center", va="center", fontsize=11)
        ax.text(1.0, 0, str(solo_b), ha="center", va="center", fontsize=11)
        ax.text(1.95, -1.2, str(ninguno), ha="center", va="center", fontsize=11)
        ax.text(-0.9, 1.2, nombre_a, ha="center", va="bottom", fontsize=9)
        ax.text(0.9, 1.2, nombre_b, ha="center", va="bottom", fontsize=9)
        ax.set_xlim(-2.4, 2.4)
        ax.set_ylim(-1.55, 1.6)
        ax.set_aspect("equal")
        ax.axis("off")
        fig.savefig(ruta)
        plt.close(fig)
    return dibujar


def rampa(angulo, largo_txt, angulo_txt):
    """Triángulo rectángulo: rampa de largo dado que forma un ángulo con el suelo; L es la distancia horizontal."""
    def dibujar(ruta):
        import math
        a = math.radians(angulo)
        L, H = 4 * math.cos(a), 4 * math.sin(a)
        fig, ax = plt.subplots(figsize=(4.0, 2.4))
        ax.plot([-0.3, L + 0.3], [0, 0], color=TINTA, lw=1)
        ax.plot([0, L], [H, 0], color=NARANJA, lw=3.2, solid_capstyle="round")
        ax.plot([0, 0], [0, H], color=GRIS, lw=0.8, ls="--")
        ax.add_patch(Rectangle((0, 0), 0.18, 0.18, fill=False, edgecolor=TINTA, lw=0.6))
        ax.text(L / 2 + 0.15, H / 2 + 0.1, largo_txt, ha="left", va="bottom")
        ax.annotate("", xy=(0, -0.3), xytext=(L, -0.3), arrowprops={"arrowstyle": "<->", "color": GRIS, "lw": 0.8})
        ax.text(L / 2, -0.4, "L", ha="center", va="top", fontstyle="italic", fontsize=11)
        from matplotlib.patches import Arc
        ax.add_patch(Arc((L, 0), 1.2, 1.2, theta1=180 - angulo, theta2=180, color=TINTA, lw=0.8))
        ax.text(L - 0.85, 0.12, angulo_txt, ha="right", va="bottom", fontsize=9)
        ax.set_xlim(-0.6, L + 0.5)
        ax.set_ylim(-0.9, H + 0.3)
        ax.set_aspect("equal")
        ax.axis("off")
        fig.savefig(ruta)
        plt.close(fig)
    return dibujar


def poligono_plano(vertices, lim=8):
    """Polígono en el plano cartesiano con vértices rotulados: vertices = [(x, y, 'A'), ...]."""
    def dibujar(ruta):
        fig, ax = plt.subplots(figsize=(3.6, 3.6))
        ax.set_xlim(-lim - 0.5, lim + 0.5)
        ax.set_ylim(-lim - 0.5, lim + 0.5)
        ax.set_xticks(range(-lim, lim + 1, 2))
        ax.set_yticks(range(-lim, lim + 1, 2))
        ax.set_xticks(range(-lim, lim + 1), minor=True)
        ax.set_yticks(range(-lim, lim + 1), minor=True)
        ax.grid(which="both", color=GRIS_CLARO, lw=0.5)
        for s in ("left", "bottom"):
            ax.spines[s].set_position("zero")
        ax.tick_params(labelsize=7)
        xs = [v[0] for v in vertices] + [vertices[0][0]]
        ys = [v[1] for v in vertices] + [vertices[0][1]]
        ax.fill(xs, ys, color=AZUL_CLARO)
        ax.plot(xs, ys, color=TINTA, lw=1.2)
        cx, cy = sum(v[0] for v in vertices) / len(vertices), sum(v[1] for v in vertices) / len(vertices)
        for x, y, nombre in vertices:
            dx, dy = (0.35 if x >= cx else -0.35), (0.35 if y >= cy else -0.45)
            ax.text(x + dx, y + dy, nombre, ha="center", va="center", fontsize=9, fontweight="bold")
        ax.text(lim + 0.4, 0.3, "x", ha="right", fontstyle="italic")
        ax.text(0.3, lim + 0.1, "y", fontstyle="italic")
        ax.set_aspect("equal")
        fig.savefig(ruta)
        plt.close(fig)
    return dibujar


# ------------------------------------------------------------------ figuras de las plantillas nuevas
def opciones_lineas(xs, series, xlabel, ylabel, etiquetas=None):
    """Cuatro gráficas de líneas A-D. Cada elemento de series es una lista de líneas (cada línea, lista de y)."""
    estilos = ["-", "--"]
    def dibujar(ruta):
        fig, axs = plt.subplots(2, 2, figsize=(6.2, 4.2))
        tope = max(max(max(l) for l in s) for s in series) * 1.15
        for ax, letra, lineas_ in zip(axs.flat, "ABCD", series):
            for k, ys in enumerate(lineas_):
                ax.plot(xs, ys, color=[AZUL, NARANJA][k % 2], lw=1.3, ls=estilos[k % 2], marker="os"[k % 2], ms=3,
                        label=etiquetas[k] if etiquetas else None)
            ax.set_ylim(0, tope)
            ax.set_title(f"{letra}.", loc="left", fontsize=10, fontweight="bold")
            ax.tick_params(labelsize=7)
            ax.set_xlabel(xlabel, fontsize=7)
            ax.set_ylabel(ylabel, fontsize=7)
            ax.set_xticks(xs)
            ax.grid(color=GRIS_CLARO, lw=0.5)
            if etiquetas:
                ax.legend(fontsize=6, frameon=False)
        fig.tight_layout(h_pad=1.2, w_pad=1.5)
        fig.savefig(ruta)
        plt.close(fig)
    return dibujar


def barras_eje(categorias, valores, ylabel, ymin, ancho=4.4, alto=2.6):
    """Barras con el eje vertical empezando en ymin (para preguntas sobre gráficas engañosas)."""
    def dibujar(ruta):
        fig, ax = plt.subplots(figsize=(ancho, alto))
        ax.bar(categorias, [v - ymin for v in valores], bottom=ymin, color=AZUL, edgecolor=BORDE_AZUL, lw=0.8, width=0.6)
        ax.set_ylim(ymin, max(valores) * 1.05)
        ax.set_ylabel(ylabel)
        ax.grid(axis="y", color=GRIS_CLARO, lw=0.5)
        ax.set_axisbelow(True)
        ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: _fmt(v)))
        fig.savefig(ruta)
        plt.close(fig)
    return dibujar


def barras_dobles(categorias, serie1, serie2, nombre1, nombre2, ylabel, ancho=4.8, alto=2.7):
    def dibujar(ruta):
        import numpy as np
        x = np.arange(len(categorias))
        fig, ax = plt.subplots(figsize=(ancho, alto))
        ax.bar(x - 0.18, serie1, 0.36, color=AZUL, edgecolor=BORDE_AZUL, lw=0.8, label=nombre1)
        ax.bar(x + 0.18, serie2, 0.36, color=NARANJA_CLARO, edgecolor=NARANJA, hatch="///", lw=0.8, label=nombre2)
        for xi, a, b in zip(x, serie1, serie2):
            ax.text(xi - 0.18, a, _fmt(a), ha="center", va="bottom", fontsize=7)
            ax.text(xi + 0.18, b, _fmt(b), ha="center", va="bottom", fontsize=7)
        ax.set_xticks(x)
        ax.set_xticklabels(categorias)
        ax.set_ylabel(ylabel)
        ax.set_ylim(0, max(max(serie1), max(serie2)) * 1.2)
        ax.legend(fontsize=7, frameon=False)
        ax.grid(axis="y", color=GRIS_CLARO, lw=0.5)
        ax.set_axisbelow(True)
        fig.savefig(ruta)
        plt.close(fig)
    return dibujar


def tramos(xs, ys, xlabel, ylabel, ancho=4.6, alto=2.7):
    """Gráfica por tramos sin rótulos de valores (se lee con la cuadrícula)."""
    def dibujar(ruta):
        fig, ax = plt.subplots(figsize=(ancho, alto))
        ax.plot(xs, ys, color=AZUL, lw=1.8)
        ax.set_xlabel(xlabel)
        ax.set_ylabel(ylabel)
        ax.set_xticks(sorted(set(xs)))
        paso = max(1, round(max(ys) / 8))
        ax.set_yticks(range(0, int(max(ys)) + paso + 1, paso))
        ax.set_xlim(min(xs), max(xs))
        ax.set_ylim(0, max(ys) + paso)
        ax.grid(color=GRIS_CLARO, lw=0.5)
        fig.savefig(ruta)
        plt.close(fig)
    return dibujar


def cuadrado_inscrito(lado_txt):
    """Cuadrado cuyos vértices son los puntos medios de los lados de otro cuadrado."""
    def dibujar(ruta):
        fig, ax = plt.subplots(figsize=(2.6, 2.6))
        ax.add_patch(Rectangle((0, 0), 4, 4, fill=False, edgecolor=TINTA, lw=1.1))
        ax.add_patch(Polygon([[2, 0], [4, 2], [2, 4], [0, 2]], closed=True, facecolor=AZUL_CLARO, edgecolor=TINTA, lw=1))
        for x, y in ((2, 0), (4, 2), (2, 4), (0, 2)):
            ax.plot([x], [y], "o", color=TINTA, ms=3)
        ax.text(2, -0.35, lado_txt, ha="center", va="top")
        ax.set_xlim(-0.4, 4.4)
        ax.set_ylim(-0.9, 4.3)
        ax.set_aspect("equal")
        ax.axis("off")
        fig.savefig(ruta)
        plt.close(fig)
    return dibujar


def prisma(a_txt, b_txt, c_txt):
    """Caja (prisma rectangular) en perspectiva con sus tres medidas."""
    def dibujar(ruta):
        fig, ax = plt.subplots(figsize=(3.2, 2.4))
        ax.add_patch(Polygon([[2.6, 0], [3.4, 0.6], [3.4, 2.0], [2.6, 1.4]], closed=True, facecolor="#a9c9ef", edgecolor="none"))
        ax.add_patch(Rectangle((0, 0), 2.6, 1.4, facecolor=AZUL_CLARO, edgecolor=TINTA, lw=1, zorder=1))
        ax.add_patch(Polygon([[0, 1.4], [0.8, 2.0], [3.4, 2.0], [2.6, 1.4]], closed=True, facecolor="#e8f1fc", edgecolor=TINTA, lw=1))
        ax.plot([2.6, 3.4, 3.4], [0, 0.6, 2.0], color=TINTA, lw=1)
        ax.plot([0, 0.8, 0.8], [0, 0.6, 2.0], color=GRIS, lw=0.7, ls="--")
        ax.plot([0.8, 3.4], [0.6, 0.6], color=GRIS, lw=0.7, ls="--")
        ax.text(1.3, -0.12, a_txt, ha="center", va="top", fontsize=8)
        ax.text(3.15, 0.2, b_txt, ha="left", va="center", fontsize=8)
        ax.text(3.5, 1.3, c_txt, ha="left", va="center", fontsize=8)
        ax.set_xlim(-0.3, 4.4)
        ax.set_ylim(-0.6, 2.3)
        ax.set_aspect("equal")
        ax.axis("off")
        fig.savefig(ruta)
        plt.close(fig)
    return dibujar


def cuarto_circulo(r_txt):
    def dibujar(ruta):
        fig, ax = plt.subplots(figsize=(2.6, 2.6))
        ax.add_patch(Wedge((0, 0), 3, 0, 90, facecolor=AZUL_CLARO, edgecolor=TINTA, lw=1))
        ax.text(1.5, -0.25, r_txt, ha="center", va="top")
        ax.add_patch(Rectangle((0, 0), 0.25, 0.25, fill=False, edgecolor=TINTA, lw=0.6))
        ax.set_xlim(-0.3, 3.3)
        ax.set_ylim(-0.8, 3.3)
        ax.set_aspect("equal")
        ax.axis("off")
        fig.savefig(ruta)
        plt.close(fig)
    return dibujar


def triangulo(vertices, rotulos_lados, rotulos_angulos=None, ancho=3.4, alto=2.6):
    """Triángulo con rótulos: vertices = [(x, y), ...] (3), rotulos_lados = [txt AB, txt BC, txt CA]."""
    def dibujar(ruta):
        fig, ax = plt.subplots(figsize=(ancho, alto))
        xs = [v[0] for v in vertices] + [vertices[0][0]]
        ys = [v[1] for v in vertices] + [vertices[0][1]]
        ax.fill(xs, ys, color=AZUL_CLARO)
        ax.plot(xs, ys, color=TINTA, lw=1.2)
        cx, cy = sum(xs[:3]) / 3, sum(ys[:3]) / 3
        for k, txt in enumerate(rotulos_lados):
            if not txt:
                continue
            (x1, y1), (x2, y2) = vertices[k], vertices[(k + 1) % 3]
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            ax.text(mx + (mx - cx) * 0.18, my + (my - cy) * 0.18, txt, ha="center", va="center", fontsize=8)
        for k, txt in enumerate(rotulos_angulos or []):
            if txt:
                x, y = vertices[k]
                ax.text(x + (cx - x) * 0.22, y + (cy - y) * 0.22, txt, ha="center", va="center", fontsize=8)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.margins(0.18)
        fig.savefig(ruta)
        plt.close(fig)
    return dibujar

from collections import Counter

from icfes_mate.armador import Historial, armar_corrida, capacidad, cupos, resumen_distribucion, situaciones
from icfes_mate.auditoria import auditar
from icfes_mate.generar import main
from icfes_mate.salida import exportar


def test_auditoria_sin_fallos():
    res = auditar(150, semilla=11, dibujar=2)
    assert all(r["fallos"] == 0 for r in res.values()), {k: r["ejemplo_fallo"] for k, r in res.items() if r["fallos"]}


def test_dos_versiones_de_50_balanceadas():
    for semilla in range(4):
        lotes, repetidas = armar_corrida(50, 2, semilla=semilla)
        assert repetidas == 0 and len(lotes) == 2
        for ps in lotes:
            assert len(ps) == 50
            assert Counter(p.competencia for p in ps) == cupos(50) == {"IR": 17, "FE": 22, "AR": 11}
            assert max(Counter(p.plantilla for p in ps).values()) == 1  # cada plantilla una sola vez por cuadernillo
            letras = Counter(p.letra_correcta for p in ps)
            assert max(letras.values()) - min(letras.values()) <= 2
            cont = Counter(p.contenido for p in ps)
            assert 17 <= cont["Estadística"] <= 20 and 17 <= cont["Álgebra y cálculo"] <= 20 and 10 <= cont["Geometría"] <= 17
            niveles = resumen_distribucion(ps)["niveles"]
            assert all(niveles.get(k, 0) >= 5 for k in (1, 2, 3)), niveles
        # las dos versiones de una misma corrida no comparten situaciones
        assert not ({p.clave for p in lotes[0]} & {p.clave for p in lotes[1]})


def test_corridas_seguidas_no_repiten_situaciones(tmp_path):
    h = Historial(tmp_path / "h.json")
    inicial = capacidad(h)
    assert inicial >= 3
    vistas = set()
    for k in range(inicial):
        lotes, repetidas = armar_corrida(50, 2, semilla=100 + k, historial=h)
        claves = {p.clave for lote in lotes for p in lote}
        assert repetidas == 0 and not (claves & vistas)
        vistas |= claves
        h.registrar([p for lote in lotes for p in lote], f"c{k}")
        h.guardar()
        h = Historial(tmp_path / "h.json")  # se vuelve a leer del disco, como en una corrida nueva
        assert capacidad(h) == inicial - k - 1 or capacidad(h) <= inicial - k - 1
    assert len(vistas) <= len(situaciones())


def test_exporta_cuatro_archivos(tmp_path):
    lotes, _ = armar_corrida(12, 1, semilla=3)
    ps = lotes[0]
    exportar(ps, tmp_path, "Prueba", "x")
    for suf in ("cuadernillo.pdf", "solucionario.pdf", "web.html", "datos.json"):
        assert (tmp_path / f"x_{suf}").stat().st_size > 1000
    assert resumen_distribucion(ps)["preguntas"] == 12


def test_comando(tmp_path):
    assert main(["--salida", str(tmp_path), "--auditoria", "20"]) == 0
    carpetas = [c for c in tmp_path.iterdir() if c.is_dir()]
    assert len(carpetas) == 1
    assert len(list(carpetas[0].glob("Version*_cuadernillo.pdf"))) == 2
    assert (tmp_path / "historial.json").exists()

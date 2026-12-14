"""Pruebas del verificador del Gate 3 (leccion 46-03, paso 10).

No ejecutan ninguna fuente (tardaria y dependeria del entorno): prueban
las funciones puras con resultados inventados.
"""

from pathlib import Path

import rubrica_gate3 as r
import verificar_gate3 as g


def perfectos():
    return {f: (5, 5) for f in g.FUENTES}


def test_los_pesos_suman_cien():
    assert sum(c["peso"] for c in r.CRITERIOS) == 100


def test_cada_fuente_de_la_rubrica_tiene_un_comando_y_viceversa():
    en_rubrica = {f for c in r.CRITERIOS for f in c["fuentes"]}
    en_rubrica |= {f for nc in r.NO_COMPENSABLES for f in nc["fuentes"]}
    assert en_rubrica == set(g.FUENTES)


def test_cada_comando_apunta_a_un_archivo_que_existe():
    for orden, _ in g.FUENTES.values():
        for parte in orden[1:]:
            if parte.endswith(".py"):
                assert Path(parte).is_file(), parte


def test_todo_perfecto_da_cien_y_aprueba():
    filas = g.puntuar(perfectos())
    puntaje = sum(p for _, p, _ in filas)
    assert puntaje == 100
    assert g.decidir(puntaje, [], [])[0] == "APRUEBA"


def test_una_fuente_a_medias_resta_solo_su_parte():
    resultados = perfectos()
    resultados["readme"] = (4, 8)
    por_id = {c["id"]: p for c, p, _ in g.puntuar(resultados)}
    assert por_id["C7"] == 5 * (0.5 + 1) / 2
    assert por_id["C1"] == 10


def test_un_criterio_sin_evidencia_vale_cero():
    resultados = {f: v for f, v in perfectos().items()
                  if f not in ("readme", "transferencia")}
    por_id = {c["id"]: p for c, p, _ in g.puntuar(resultados)}
    assert por_id["C7"] == 0


def test_un_secreto_expuesto_no_se_compensa_con_el_resto():
    resultados = perfectos()
    resultados["secretos"] = (4, 5)
    fallan = g.no_compensables_que_fallan(resultados)
    assert [nc["id"] for nc, _ in fallan] == ["NC-4"]
    assert g.decidir(95.0, fallan, [])[0] == "NO APRUEBA"


def test_sin_evidencia_de_un_no_compensable_tambien_falla():
    resultados = perfectos()
    del resultados["secretos"]
    fallan = g.no_compensables_que_fallan(resultados)
    assert "sin evidencia" in fallan[0][1]
    # lo que solo confirma el evaluador no lo decide ningun programa
    assert "NC-3" not in [nc["id"] for nc, _ in fallan]
    assert [i for i, _ in g.confirma_el_evaluador()] == ["NC-3", "NC-4"]


def test_sin_docker_el_resultado_es_provisional():
    assert g.decidir(100.0, [], ["stack"])[0] == "PROVISIONAL"


def test_la_nota_usa_la_escala_de_uno_a_siete_con_sesenta_por_ciento():
    assert g.nota(60) == 4.0
    assert g.nota(80) == 5.5
    assert g.nota(100) == 7.0
    assert g.nota(0) == 1.0


def test_leer_cifras_de_cada_forma_de_salida():
    assert g.leer_cifras("\n8 de 9 comprobaciones cumplidas", 1) == (8, 9)
    assert g.leer_cifras("7 de 7 reglas cumplidas", 0) == (7, 7)
    # la cuenta dice todo bien pero el codigo de salida no: algo fallo
    assert g.leer_cifras("5 de 5 pasos cumplidos", 1) == (5, 6)
    assert g.leer_cifras("Ficha verificada", 0) == (1, 1)
    assert g.leer_cifras("1 failed, 9 passed in 1s", 1, True) == (9, 10)


def test_la_primera_causa_junta_las_lineas_sangradas():
    salida = "PASA  A -> x\nFALLA GUION-5 cifras -> dice 1\n      y hay 2\n"
    assert g.primera_causa(salida, 1) == "GUION-5 cifras -> dice 1 y hay 2"


def test_las_fuentes_no_reciben_la_clave_de_gemini(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "clave-de-prueba")
    assert "GEMINI_API_KEY" not in g.entorno_de_las_fuentes()

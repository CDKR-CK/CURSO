"""Pruebas del ensayo de la demo (leccion 46-03, paso 6).

No arrancan ningun servicio: prueban las funciones puras con respuestas
inventadas, y que sin servicios ningun paso pase en vacio.
"""

import ensayo_demo as e


def paso(id_):
    return next(p for p in e.PASOS if p["id"] == id_)


def test_hay_siete_pasos_con_identificador_y_titulo():
    assert [p["id"] for p in e.PASOS] == [f"PASO-{n}" for n in range(1, 8)]
    assert all(p["titulo"] and p["dices"] for p in e.PASOS)


def test_un_paso_con_la_respuesta_esperada_pasa():
    ok, _ = e.evaluar(
        paso("PASO-4"), 404, '{"codigo":"no_encontrado"}', 0.1
    )
    assert ok


def test_un_estado_distinto_falla():
    ok, evidencia = e.evaluar(paso("PASO-4"), 200, "{}", 0.1)
    assert not ok
    assert "se esperaba 404" in evidencia


def test_un_texto_ausente_falla():
    ok, evidencia = e.evaluar(paso("PASO-6"), 200, '{"respuesta":"x"}', 0.1)
    assert not ok
    assert "No tengo información suficiente" in evidencia


def test_una_respuesta_lenta_falla():
    ok, evidencia = e.evaluar(
        paso("PASO-4"), 404, '{"codigo":"no_encontrado"}', 3.0
    )
    assert not ok
    assert "tardo" in evidencia


def test_si_el_servicio_no_arranca_ningun_paso_pasa_en_vacio():
    resultados, _, _ = e.ensayar({"con_modelo": None,
                                  "sin_modelo": None})
    assert len(resultados) == len(e.PASOS)
    assert not any(ok for _, _, ok, _ in resultados)


def test_hablar_mas_de_la_cuenta_no_cabe():
    ok, _ = e.tiempo(habla=70, servicio=0.0)
    assert not ok
    ok, _ = e.tiempo(habla=40, servicio=0.0)
    assert ok


def test_el_respaldo_cambia_si_cambia_una_respuesta():
    registros = [[200, "a"]] * len(e.PASOS)
    otro = [[200, "b"]] + registros[1:]
    assert e.huella(registros) != e.huella(otro)
    assert e.documento(registros) != e.documento(otro)


def test_el_paso_7_arranca_el_modelo_real_sin_clave():
    assert paso("PASO-7")["servidor"] == "sin_modelo"
    assert paso("PASO-7")["estado"] == 503

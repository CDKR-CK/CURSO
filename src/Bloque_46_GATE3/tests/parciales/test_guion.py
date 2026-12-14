"""Pruebas del medidor del guion (lecciones 46-02 y 46-03).

Cada prueba parte del guion real (docs/defensa.md), le provoca un fallo y
comprueba que el medidor lo nombra. Las pruebas de las cifras no ejecutan
pytest dentro de pytest: reemplazan pruebas_que_pasan con monkeypatch.
"""

import re

import medir_guion as m

TEXTO = m.GUION.read_text(encoding="utf-8")
DICE = int(re.search(r"(\d+)\s+pruebas", TEXTO).group(1))


def test_el_guion_del_proyecto_cumple_las_reglas_baratas():
    for regla in (
        m.secciones_y_tiempo, m.palabras_por_seccion,
        m.identificadores, m.riesgos_mayores, m.diapositivas,
        m.demo_coincide, m.pendientes_y_secretos,
    ):
        ok, evidencia = regla(TEXTO)
        assert ok, evidencia


def test_una_seccion_que_no_cabe_en_su_tiempo_falla():
    largo = TEXTO.replace(
        "## 2. Arquitectura",
        "Otra frase de relleno. " * 12 + "\n\n## 2. Arquitectura",
    )
    ok, evidencia = m.palabras_por_seccion(largo)
    assert not ok
    assert "problema" in evidencia


def test_un_tiempo_que_no_suma_ocho_falla():
    ok, evidencia = m.secciones_y_tiempo(
        TEXTO.replace("## 2. Arquitectura (2 min)",
                      "## 2. Arquitectura (3 min)")
    )
    assert not ok
    assert "9" in evidencia


def test_una_seccion_fuera_de_orden_falla():
    cambiado = TEXTO.replace("## 1. Problema", "## 1. Cierre previo", 1)
    ok, _ = m.secciones_y_tiempo(cambiado)
    assert not ok


def test_un_identificador_que_no_existe_falla():
    ok, evidencia = m.identificadores(TEXTO.replace("(D-06)", "(D-99)"))
    assert not ok
    assert "D-99 no existe" in evidencia


def test_ch_1001_no_se_confunde_con_un_identificador():
    # Sin los limites de palabra, "CH-1001" se leeria como un identificador
    assert m.citados("El pedido CH-1001 va en transito.") == set()


def test_omitir_el_riesgo_mayor_falla():
    sin_r10 = TEXTO.replace("R-10", "R-02")
    ok, evidencia = m.riesgos_mayores(sin_r10)
    assert not ok
    assert "R-10" in evidencia


def test_una_cifra_vieja_falla(monkeypatch):
    monkeypatch.setattr(m, "pruebas_que_pasan", lambda: DICE + 1)
    ok, evidencia = m.cifras(TEXTO)
    assert not ok
    assert f"dice {DICE} pruebas y hay {DICE + 1}" in evidencia


def test_las_cifras_vigentes_pasan(monkeypatch):
    monkeypatch.setattr(m, "pruebas_que_pasan", lambda: DICE)
    ok, evidencia = m.cifras(TEXTO)
    assert ok, evidencia


def test_un_guion_sin_cifras_no_pasa_en_vacio():
    ok, _ = m.cifras("Un guion sin numeros.")
    assert not ok


def test_una_tecnologia_que_no_se_construyo_falla():
    ok, evidencia = m.tecnologias(TEXTO + "\nEl indice vive en Chroma.")
    assert not ok
    assert "Chroma" in evidencia


def test_una_marca_de_pendiente_falla():
    ok, evidencia = m.pendientes_y_secretos(TEXTO + "\n[COMPLETAR]")
    assert not ok
    assert "pendiente" in evidencia


def test_demasiadas_diapositivas_falla():
    filas = "".join(f"| {n} | Cierre | extra |\n" for n in range(7, 10))
    ok, evidencia = m.diapositivas(TEXTO.rstrip() + "\n" + filas)
    assert not ok
    assert "9 diapositivas" in evidencia


# --- Regla 8 (46-03): el guion lista los mismos pasos que la demo ---

def test_un_paso_que_no_coincide_con_la_demo_falla():
    cambiado = TEXTO.replace(
        "- PASO-3 El estado de un pedido", "- PASO-3 Otro paso"
    )
    ok, evidencia = m.demo_coincide(cambiado)
    assert not ok
    assert "PASO-3" in evidencia


def test_un_paso_de_menos_falla():
    cambiado = TEXTO.replace("- PASO-7 Una falla honesta sin modelo\n", "")
    ok, evidencia = m.demo_coincide(cambiado)
    assert not ok
    assert "lista 6 pasos" in evidencia


def test_un_guion_sin_pasos_falla():
    sin_pasos = re.sub(r"^- PASO-\d+ .*\n", "", TEXTO, flags=re.M)
    ok, evidencia = m.demo_coincide(sin_pasos)
    assert not ok
    assert "no lista pasos" in evidencia

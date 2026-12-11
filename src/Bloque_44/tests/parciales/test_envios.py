from servicio.logica import estado_pedido


def test_pedido_en_transito():
    assert estado_pedido("CH-1001") == (
        "en tránsito, llega en 2 días hábiles"
    )


def test_pedido_entregado():
    assert estado_pedido("CH-1002") == "entregado"


def test_pedido_inexistente_devuelve_none():
    assert estado_pedido("CH-9999") is None


def test_no_corrige_identificadores_mal_escritos():
    assert estado_pedido("ch-1001") is None


def test_contrato_el_estado_es_texto_o_none():
    for pedido in ("CH-1001", "CH-1002", "CH-9999"):
        estado = estado_pedido(pedido)
        assert estado is None or isinstance(estado, str)

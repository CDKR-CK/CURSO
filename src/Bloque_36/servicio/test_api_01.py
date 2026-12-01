import pytest
from fastapi.testclient import TestClient

from servicio.casos_01 import CASOS, ejecutar_caso
from servicio.main_02 import app

# Una excepcion interna se convierte en un 500, como en el servicio real
cliente = TestClient(app, raise_server_exceptions=False)


@pytest.mark.parametrize("caso", CASOS, ids=[c["id"] for c in CASOS])
def test_caso(caso):
    ok, estado, cuerpo = ejecutar_caso(cliente, caso)
    assert ok, (
        f"{caso['id']}: esperado {caso['estado']} con "
        f"{caso['contiene']!r}, obtenido {estado}: {cuerpo[:80]}"
    )

from app.llm.anonymizer import anonimizar
from app.llm.base import LLMProvider


class ProveedorFalso(LLMProvider):
    nombre = "falso"
    modelo = "falso-1"

    def __init__(self, respuestas):
        self._respuestas = list(respuestas)

    def _llamar(self, prompt_sistema, prompt_usuario):
        return self._respuestas.pop(0)


def test_json_valido_se_interpreta_correctamente():
    proveedor = ProveedorFalso(['{"hechos":["a"],"hipotesis":[],"limitaciones":[],"accion_recomendada":"escalar","confianza":0.4,"explicacion":"x"}'])
    salida = proveedor.diagnosticar({"x": 1}, ["COD1"])
    assert salida.accion_recomendada == "escalar"
    assert salida.confianza == 0.4


def test_json_invalido_dos_veces_escala_por_seguridad():
    proveedor = ProveedorFalso(["no es json", "tampoco esto"])
    salida = proveedor.diagnosticar({"x": 1}, ["COD1"])
    assert salida.accion_recomendada == "escalar"
    assert salida.confianza == 0.0


def test_anonimizador_oculta_ips_y_credenciales():
    texto = "El equipo 10.10.10.33 tiene password: secreto123"
    resultado = anonimizar(texto)
    assert "10.10.10.33" not in resultado
    assert "secreto123" not in resultado

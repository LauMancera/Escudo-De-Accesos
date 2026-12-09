import unittest
from datetime import datetime, timedelta
from dominio.detector_amenazas import DetectorAmenazas
from modelo import parametros_servicio
from modelo.fallo_acceso import FalloAcceso
from modelo.parametros_servicio import ParametrosServicio
from modelo.sancion_red import SancionRed


class TestDetectorAmenazas(unittest.TestCase):
    def setUp(self) -> None:
        self._base = datetime(2026,1,12,0,0,0)
        ips_protegidas = ("10.0.0.1", "192.168.5.0/24")
        self._parametros = ParametrosServicio("auth.log", 3 , 60, 300, ips_protegidas, True)
        self._detector = DetectorAmenazas(self._parametros)
        self._ip="10.0.3.7"

    def _crear_fallo(self, direccion_ip: str, segundos: int) -> FalloAcceso:
        return FalloAcceso(direccion_ip, "usuario", self._base + timedelta(seconds=segundos))

    def _registrar_fallos(self, direccion_ip: str, cantidad: int) -> SancionRed | None:
        resultado = None
        for segundos in range(cantidad):
            resultado = self._detector.evaluar_fallo(self._crear_fallo(direccion_ip, segundos))
        return resultado

    def test_por_debajo_del_maximo_no_sanciona(self) -> None:
        self.assertIsNone(self._registrar_fallos(self._ip, 2))

    def test_al_llegar_al_maximo_devuelve_sancion(self) -> None:
        self.assertIsInstance(self._registrar_fallos(self._ip, 3), SancionRed)

    def test_sancion_tiene_ip_y_fechas_correctas(self) -> None:
        pass

    def test_intentos_fuera_de_la_ventana_no_suman(self) -> None:
        pass

    def test_ip_bloqueada_no_se_sanciona_otra_vez_mientras_dure(self) -> None:
        pass

    def test_ip_protegida_individual_nunca_se_sanciona(self) -> None:
        pass

    def test_ip_dentro_de_red_protegida_nunca_se_sanciona(self) -> None:
        pass

    def test_purgar_devuelve_las_ips_vencidas(self) -> None:
        pass

    def test_purgar_no_libera_bloqueos_vigentes(self) -> None:
        pass

    def test_purgar_en_el_instante_exacto_libera(self) -> None:
        pass

    def test_cancelar_bloqueo_permite_sancionar_otra_vez(self) -> None:
        pass

    def test_restaurar_sancion_impide_una_nueva_sancion(self) -> None:
        pass


if __name__ == "__main__":
    unittest.main()
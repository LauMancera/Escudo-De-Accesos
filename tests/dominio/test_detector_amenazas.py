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
        sancion = self._registrar_fallos(self._ip, 3)
        self.assertEqual(sancion.direccion_ip,self._ip)
        self.assertEqual(sancion.fecha_inicio,self._base+timedelta(seconds=2))
        self.assertEqual(sancion.fecha_expiracion,self._base + timedelta(seconds=302))

    def test_intentos_fuera_de_la_ventana_no_suman(self) -> None:
        self._detector.evaluar_fallo(self._crear_fallo(self._ip, 0))
        self._detector.evaluar_fallo(self._crear_fallo(self._ip, 30))
        resultado = self._detector.evaluar_fallo(self._crear_fallo(self._ip, 70))
        self.assertIsNone(resultado)

    def test_ip_bloqueada_no_se_sanciona_otra_vez_mientras_dure(self) -> None:
        self._registrar_fallos(self._ip, 3)
        self.assertIsNone(self._detector.evaluar_fallo(self._crear_fallo(self._ip, 10)))
        self.assertIsNone(self._detector.evaluar_fallo(self._crear_fallo(self._ip, 11)))
        self.assertIsNone(self._detector.evaluar_fallo(self._crear_fallo(self._ip, 12)))

    def test_ip_protegida_individual_nunca_se_sanciona(self) -> None:
        self.assertIsNone(self._registrar_fallos("10.0.0.1", 10))

    def test_ip_dentro_de_red_protegida_nunca_se_sanciona(self) -> None:
        self.assertIsNone(self._registrar_fallos("192.168.5.77", 10))

    def test_purgar_devuelve_las_ips_vencidas(self) -> None:
        self._registrar_fallos(self._ip, 3)
        ips_liberadas = self._detector.purgar_bloqueos_vencidos(self._base + timedelta(seconds=400))
        self.assertEqual(ips_liberadas, ["10.0.3.7"])

    def test_purgar_no_libera_bloqueos_vigentes(self) -> None:
        self._registrar_fallos(self._ip, 3)
        ips_liberadas = self._detector.purgar_bloqueos_vencidos(self._base + timedelta(seconds=100))
        self.assertEqual(ips_liberadas, [])

    def test_purgar_en_el_instante_exacto_libera(self) -> None:
        sancion = self._registrar_fallos(self._ip, 3)
        ips_liberadas = self._detector.purgar_bloqueos_vencidos(sancion.fecha_expiracion)
        self.assertEqual(ips_liberadas, ["10.0.3.7"])

    def test_cancelar_bloqueo_permite_sancionar_otra_vez(self) -> None:
        self._registrar_fallos(self._ip, 3)
        self._detector.cancelar_bloqueo(self._ip)
        resultado = self._registrar_fallos(self._ip, 3)
        self.assertIsInstance(resultado, SancionRed)

    def test_restaurar_sancion_impide_una_nueva_sancion(self) -> None:
        sancion = SancionRed(self._ip, "motivo", self._base, self._base + timedelta(seconds=300))
        self._detector.restaurar_sancion(sancion)
        self.assertIsNone(self._registrar_fallos(self._ip, 3))

if __name__ == "__main__":
    unittest.main()
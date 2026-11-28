"""Testes de modelo/registro.py e da geração de registros em dados/gerador.py."""

import dataclasses
import random
import unittest

from dados.gerador import embaralhar, gerar_registros
from modelo.registro import STATUS_VALIDOS, IdRepetidoError, Registro, carregar_lote


def registro(id_registro: str, zona: int = 1, secao: int = 1) -> Registro:
    """Cria um registro de teste variando só o que interessa."""
    return Registro(id_registro, zona, secao, 101, "18:00:00", "PENDENTE")


class TestCarga(unittest.TestCase):

    def test_vetor_vazio(self):
        self.assertEqual(carregar_lote([]), [])

    def test_um_registro(self):
        unico = registro("VR-0001")
        self.assertEqual(carregar_lote([unico]), [unico])

    def test_carga_valida_devolve_os_mesmos_registros_na_mesma_ordem(self):
        entrada = [registro("VR-0003"), registro("VR-0001"), registro("VR-0002")]
        self.assertEqual(carregar_lote(entrada), entrada)

    def test_carga_devolve_um_vetor_novo(self):
        entrada = [registro("VR-0001"), registro("VR-0002")]
        lote = carregar_lote(entrada)
        self.assertIsNot(lote, entrada)

    def test_id_repetido_e_rejeitado(self):
        entrada = [registro("VR-0001", zona=1), registro("VR-0002"), registro("VR-0001", zona=2)]
        with self.assertRaises(IdRepetidoError) as contexto:
            carregar_lote(entrada)
        self.assertIn("VR-0001", str(contexto.exception))

    def test_registro_e_imutavel(self):
        unico = registro("VR-0001")
        with self.assertRaises(dataclasses.FrozenInstanceError):
            unico.zona = 9


class TestGeradorDeRegistros(unittest.TestCase):

    def test_mesma_seed_gera_o_mesmo_lote(self):
        primeiro = gerar_registros(12, random.Random(2042))
        segundo = gerar_registros(12, random.Random(2042))
        self.assertEqual(primeiro, segundo)

    def test_seeds_diferentes_geram_lotes_diferentes(self):
        primeiro = gerar_registros(12, random.Random(1))
        segundo = gerar_registros(12, random.Random(2))
        self.assertNotEqual(primeiro, segundo)

    def test_quantidade_zero_e_um(self):
        self.assertEqual(gerar_registros(0, random.Random(7)), [])
        self.assertEqual(len(gerar_registros(1, random.Random(7))), 1)

    def test_quantidade_invalida(self):
        with self.assertRaises(ValueError):
            gerar_registros(-1, random.Random(7))
        with self.assertRaises(ValueError):
            gerar_registros(10000, random.Random(7))

    def test_lote_gerado_passa_na_carga(self):
        for seed in range(20):
            lote = gerar_registros(500, random.Random(seed))
            self.assertEqual(len(carregar_lote(lote)), 500)

    def test_campos_tem_formato_esperado(self):
        for r in gerar_registros(200, random.Random(3)):
            self.assertRegex(r.id_registro, r"^VR-\d{4}$")
            self.assertRegex(r.timestamp, r"^\d{2}:\d{2}:\d{2}$")
            self.assertIn(r.status, STATUS_VALIDOS)
            self.assertGreaterEqual(r.zona, 1)
            self.assertGreaterEqual(r.secao, 1)

    def test_lote_tem_par_de_mesma_zona_e_secao_com_horarios_diferentes(self):
        for seed in range(50):
            lote = gerar_registros(12, random.Random(seed))
            achou = any(
                a.zona == b.zona and a.secao == b.secao and a.timestamp != b.timestamp
                for a in lote for b in lote if a is not b
            )
            self.assertTrue(achou, f"seed {seed}")

    def test_lote_tem_par_de_mesmo_horario_e_zonas_diferentes(self):
        for seed in range(50):
            lote = gerar_registros(12, random.Random(seed))
            achou = any(
                a.timestamp == b.timestamp and a.zona != b.zona
                for a in lote for b in lote if a is not b
            )
            self.assertTrue(achou, f"seed {seed}")


class TestEmbaralhar(unittest.TestCase):

    def test_mesma_seed_gera_a_mesma_ordem(self):
        primeiro = list(range(30))
        segundo = list(range(30))
        embaralhar(primeiro, random.Random(11))
        embaralhar(segundo, random.Random(11))
        self.assertEqual(primeiro, segundo)

    def test_nao_perde_nem_duplica_elementos(self):
        vetor = list(range(30))
        embaralhar(vetor, random.Random(11))
        self.assertEqual(sorted(vetor), list(range(30)))

    def test_muda_a_ordem(self):
        vetor = list(range(30))
        embaralhar(vetor, random.Random(11))
        self.assertNotEqual(vetor, list(range(30)))

    def test_vazio_e_um_elemento(self):
        vazio = []
        embaralhar(vazio, random.Random(11))
        self.assertEqual(vazio, [])
        unico = ["a"]
        embaralhar(unico, random.Random(11))
        self.assertEqual(unico, ["a"])


if __name__ == "__main__":
    unittest.main()

"""Progresso da partida: selos de auditoria, reinícios de fase e histórico de ações."""

from typing import Iterator

from estruturas.lista_ligada import ListaDupla

NOMES_DAS_FASES = (
    "O Arquivo Embaralhado",
    "A Central de Triagem",
    "O Mapa das Seções",
    "O Cofre dos Estados",
    "A Auditoria Final",
)
TOTAL_DE_FASES = len(NOMES_DAS_FASES)


class Progresso:
    """Guarda o que o jogador já conquistou e o que fez durante a partida."""

    def __init__(self, seed: int) -> None:
        self.seed = seed
        self._selos = [False] * TOTAL_DE_FASES
        self._reinicios = [0] * TOTAL_DE_FASES
        self._historico = ListaDupla()

    def conceder_selo(self, fase: int) -> bool:
        """Marca o selo da fase (1 a 5). Devolve False se ele já existia. O(1)."""
        indice = self._indice(fase)
        if self._selos[indice]:
            return False
        self._selos[indice] = True
        self.registrar(fase, "selo conquistado")
        return True

    def tem_selo(self, fase: int) -> bool:
        """Diz se o selo da fase já foi conquistado. O(1)."""
        return self._selos[self._indice(fase)]

    def total_de_selos(self) -> int:
        """Quantidade de selos conquistados. O(1), pois são sempre cinco fases."""
        total = 0
        for conquistado in self._selos:
            if conquistado:
                total += 1
        return total

    def cofre_aberto(self) -> bool:
        """O Cofre de Verificação abre quando os cinco selos foram reunidos. O(1)."""
        return self.total_de_selos() == TOTAL_DE_FASES

    def registrar_reinicio(self, fase: int) -> None:
        """Conta um reinício da fase; o selo, se já existia, é mantido. O(1)."""
        self._reinicios[self._indice(fase)] += 1
        self.registrar(fase, "fase reiniciada")

    def reinicios(self, fase: int) -> int:
        """Quantas vezes a fase foi reiniciada. O(1)."""
        return self._reinicios[self._indice(fase)]

    def registrar(self, fase: int, descricao: str) -> None:
        """Acrescenta uma ação relevante ao fim do histórico. O(1)."""
        self._indice(fase)
        self._historico.inserir_fim(f"Fase {fase}: {descricao}")

    def historico(self) -> Iterator[str]:
        """Percorre o histórico da ação mais antiga para a mais nova. O(n)."""
        return iter(self._historico)

    def tamanho_do_historico(self) -> int:
        """Quantidade de ações registradas. O(1)."""
        return len(self._historico)

    def _indice(self, fase: int) -> int:
        """Converte o número da fase (1 a 5) em índice dos vetores internos."""
        if fase < 1 or fase > TOTAL_DE_FASES:
            raise ValueError(f"fase inválida: {fase}")
        return fase - 1

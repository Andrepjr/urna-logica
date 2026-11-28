"""Estado do percurso no mapa: o que o solver explora e o que a AVL indexa."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Estado:
    """Uma configuração completa do jogador no mapa. Imutável: cada ação gera um estado novo."""

    posicao: str
    pistas: frozenset[str]
    portas: frozenset[str]     # portas já liberadas, no formato "C-E"
    energia: int

    def chave(self) -> tuple:
        """Chave canônica e comparável do estado.

        Os conjuntos viram tuplas ordenadas para que {SEQ, AUT} e {AUT, SEQ}
        deem a mesma chave. O `sorted` aqui é a única exceção permitida fora
        dos testes: ordena no máximo algumas pistas e não substitui nenhum
        algoritmo avaliado. O(p log p), com p = número de pistas e portas.
        """
        return (
            self.posicao,
            tuple(sorted(self.pistas)),
            tuple(sorted(self.portas)),
            self.energia,
        )

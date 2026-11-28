"""Grafo não dirigido representado por lista de adjacência."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Aresta:
    """Uma ligação que sai de um vértice: para onde vai, quanto custa e que pista exige."""

    destino: str
    custo: int = 1
    porta: str | None = None   # pista exigida para atravessar; None se a passagem é livre


class Grafo:
    """Grafo não dirigido: cada vértice guarda a lista das arestas que saem dele.

    A lista de cada vértice fica em ordem alfabética de destino. Isso fixa
    a ordem em que as buscas visitam os vizinhos e deixa os testes determinísticos.
    """

    def __init__(self) -> None:
        self._adjacencia: dict[str, list[Aresta]] = {}
        self._nomes: dict[str, str] = {}
        self._pistas: dict[str, str | None] = {}

    def adicionar_vertice(self, vertice: str, nome: str = "", pista: str | None = None) -> None:
        """Cria o vértice, ainda sem vizinhos, com seu nome e a pista que guarda. O(1).

        Se o vértice já existe, não faz nada.
        """
        if vertice not in self._adjacencia:
            self._adjacencia[vertice] = []
            self._nomes[vertice] = nome
            self._pistas[vertice] = pista

    def adicionar_aresta(self, origem: str, destino: str, custo: int = 1,
                         porta: str | None = None) -> None:
        """Liga origem e destino nos dois sentidos. O(grau) dos dois vértices.

        Aresta repetida é ignorada: vale a primeira que foi adicionada.
        Levanta ValueError se um dos vértices não existe ou se origem == destino.
        """
        self._exigir_vertice(origem)
        self._exigir_vertice(destino)
        if origem == destino:
            raise ValueError(f"aresta de {origem} para ele mesmo não é permitida")
        if self.aresta(origem, destino) is not None:
            return
        self._inserir_em_ordem(self._adjacencia[origem], Aresta(destino, custo, porta))
        self._inserir_em_ordem(self._adjacencia[destino], Aresta(origem, custo, porta))

    def vertices(self) -> list[str]:
        """Devolve os vértices na ordem em que foram criados. O(V)."""
        return list(self._adjacencia)

    def tem_vertice(self, vertice: str) -> bool:
        """Diz se o vértice existe. O(1)."""
        return vertice in self._adjacencia

    def vizinhos(self, vertice: str) -> list[Aresta]:
        """Devolve as arestas que saem do vértice, em ordem alfabética de destino. O(grau)."""
        self._exigir_vertice(vertice)
        return list(self._adjacencia[vertice])

    def aresta(self, origem: str, destino: str) -> Aresta | None:
        """Devolve a aresta de origem para destino, ou None se não existe. O(grau)."""
        self._exigir_vertice(origem)
        for aresta in self._adjacencia[origem]:
            if aresta.destino == destino:
                return aresta
        return None

    def nome(self, vertice: str) -> str:
        """Devolve o nome do local representado pelo vértice. O(1)."""
        self._exigir_vertice(vertice)
        return self._nomes[vertice]

    def pista(self, vertice: str) -> str | None:
        """Devolve a pista guardada no vértice, ou None se não há. O(1)."""
        self._exigir_vertice(vertice)
        return self._pistas[vertice]

    def total_de_arestas(self) -> int:
        """Quantidade de ligações. O(V), somando os graus e dividindo por 2."""
        soma_dos_graus = 0
        for arestas in self._adjacencia.values():
            soma_dos_graus += len(arestas)
        return soma_dos_graus // 2

    def _exigir_vertice(self, vertice: str) -> None:
        """Levanta ValueError se o vértice não foi criado."""
        if vertice not in self._adjacencia:
            raise ValueError(f"vértice desconhecido: {vertice}")

    def _inserir_em_ordem(self, arestas: list[Aresta], nova: Aresta) -> None:
        """Insere a aresta mantendo a lista em ordem alfabética de destino."""
        posicao = 0
        while posicao < len(arestas) and arestas[posicao].destino < nova.destino:
            posicao += 1
        arestas.insert(posicao, nova)


@dataclass(frozen=True)
class Mapa:
    """Um cenário da Fase 3: o grafo e os dados de partida do percurso."""

    nome: str
    grafo: Grafo
    inicio: str
    destino: str
    energia_inicial: int

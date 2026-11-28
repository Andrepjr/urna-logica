"""Urna Lógica — O Enigma da Eleição de Verídia. Ponto de entrada do jogo.

Uso:
    python main.py                               jogo no terminal
    python main.py --web                         jogo no navegador
    python main.py --web --seed 7 --porta 8000
"""

import argparse
import sys

from interface import menu, render
from jogo.progresso import Progresso

SEED_PADRAO = 2042
MAIOR_PORTA = 65535

APRESENTACAO = """\
Verídia, ano de 2042. Uma falha de sincronização atingiu o sistema de
auditoria da cidade. Nenhum registro foi necessariamente alterado, mas os
dados ficaram fora de ordem e a trilha de processamento se fragmentou.
Tudo aqui é fictício e apartidário: o desafio é de lógica."""


def menu_principal(progresso: Progresso) -> None:
    """Laço do menu inicial; só termina quando o jogador escolhe Sair."""
    while True:
        print(render.titulo("URNA LÓGICA - O Enigma da Eleição de Verídia"))
        print(render.cabecalho(progresso))
        print("  1. Jogar")
        print("  2. Resolver")
        print("  3. Instruções")
        print("  4. Resultados")
        print("  0. Sair")
        opcao = menu.ler_opcao("> ", ["1", "2", "3", "4", "0"])
        if opcao == "1":
            menu.menu_jogar(progresso)
        elif opcao == "2":
            menu.resolver_mapa(progresso)
        elif opcao == "3":
            menu.mostrar_instrucoes()
        elif opcao == "4":
            menu.mostrar_resultados(progresso)
        else:
            print("Até a próxima auditoria.")
            return


def ler_argumentos() -> argparse.Namespace:
    """Lê as opções da linha de comando. Sem opções, o jogo abre no terminal."""
    leitor = argparse.ArgumentParser(description="Urna Lógica - O Enigma da Eleição de Verídia")
    leitor.add_argument("--web", action="store_true", help="abre o jogo no navegador")
    leitor.add_argument("--seed", type=int, default=None,
                        help=f"seed da partida, de 0 a {menu.MAIOR_SEED} (na web, o padrão é {SEED_PADRAO})")
    leitor.add_argument("--porta", type=int, default=0,
                        help="porta do servidor web (o padrão é uma porta livre qualquer)")
    argumentos = leitor.parse_args()
    if argumentos.seed is not None and not 0 <= argumentos.seed <= menu.MAIOR_SEED:
        leitor.error(f"--seed deve ficar entre 0 e {menu.MAIOR_SEED}")
    if not 0 <= argumentos.porta <= MAIOR_PORTA:
        leitor.error(f"--porta deve ficar entre 0 e {MAIOR_PORTA}")
    return argumentos


def main() -> None:
    """Abre a versão web (com --web) ou pergunta a seed e abre o menu do terminal."""
    argumentos = ler_argumentos()
    # Em terminal com codificação antiga, um caractere sem representação
    # vira "?" em vez de derrubar o jogo.
    sys.stdout.reconfigure(errors="replace")
    if argumentos.web:
        # Importado só aqui: quem joga no terminal não carrega o servidor.
        from interface_web import servidor
        seed = SEED_PADRAO if argumentos.seed is None else argumentos.seed
        try:
            servidor_web = servidor.criar_servidor(seed, argumentos.porta)
        except OSError as erro:
            # Acontece, por exemplo, quando a porta escolhida já está em uso.
            print(f"Não foi possível abrir a porta {argumentos.porta}: {erro}")
            sys.exit(1)
        print(f"Urna Lógica na web, seed {seed}.")
        print(f"Abra no navegador: {servidor.endereco_de(servidor_web)}")
        print("Para encerrar, escolha Sair na página ou aperte Ctrl+C nesta janela.")
        try:
            servidor.atender(servidor_web)
            print("Partida encerrada pela página. Até a próxima auditoria.")
        except KeyboardInterrupt:
            print("\nServidor encerrado.")
        return
    try:
        print(render.titulo("URNA LÓGICA - O Enigma da Eleição de Verídia"))
        print(APRESENTACAO)
        if argumentos.seed is None:
            seed = menu.ler_inteiro(
                f"\nSeed da partida, de 0 a {menu.MAIOR_SEED} (Enter para {SEED_PADRAO}): ",
                0, menu.MAIOR_SEED, SEED_PADRAO,
            )
        else:
            seed = argumentos.seed
        menu_principal(Progresso(seed))
    except (EOFError, KeyboardInterrupt):
        print("\nPartida encerrada.")


if __name__ == "__main__":
    main()

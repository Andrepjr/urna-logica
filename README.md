# Urna Lógica — O Enigma da Eleição de Verídia

Exercício Programa de EDA-001 (Estruturas de Dados e Análise de Algoritmos), Mestrado Profissional em Computação Aplicada do IPT.

Jogo de lógica e investigação em 5 fases, com modo manual e solver automático. Verídia, seus locais, registros e candidatos são inteiramente fictícios.

## Requisitos

Python 3.11 ou superior. Nenhuma dependência externa.

## Como executar

```powershell
python main.py
```

## Como testar

```powershell
python -m unittest discover -s tests -v
```

## Documentação

- `docs/enunciado.pdf`: enunciado original do EP.
- `docs/arquitetura.md`: arquitetura, assinaturas, regras de cada fase e plano de testes.
- `docs/log_iag.md`: registro do uso de IA generativa.
- `docs/prompts/`: prompts usados em cada incremento.
- `docs/revisao/`: material de revisão de cada incremento (saída dos testes, explicações, perguntas de verificação, decisões e pendências).

## Estado do projeto

- [x] 1. Estruturas lineares
- [x] 2. Registros e ordenação
- [ ] 3. Fases 1 e 2 jogáveis
- [ ] 4. Grafo e busca no grafo pequeno
- [ ] 5. Estado e regras do mapa
- [ ] 6. AVL e solver
- [ ] 7. Integração e medição

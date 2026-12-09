# Desafio: revise o desenho do grafo

Na Aula 5 o fluxo do agente é um **grafo**. Um desenho errado só aparece em produção: um laço que nunca para, uma ação irreversível sem aprovação, um paralelo que ninguém junta. Aqui você escreve **código comum** que **revisa o desenho** antes de rodar. Sem nuvem, sem chave, sem modelo.

## Em 3 passos
```bash
pip install -r requirements-dev.txt
python desafios/grafos/avaliar_grafos.py      # placar inicial: 1/5
# edite desafios/grafos/regras_aluno_grafos.py e repita até 5/5 com 0 falso positivo
```

## O que há de errado em cada desenho
| Desenho | O que se espera achar |
|---|---|
| `triagem_correta` | nada (é o grafo da aula) |
| `loop_sem_saida` | `ciclo_sem_saida` |
| `loop_com_saida` | nada (laço com saída é permitido) |
| `no_solto` | `no_inalcancavel` |
| `executa_sem_humano` | `acao_sem_aprovacao` |
| `paralelo_sem_juncao` | `paralelo_sem_juncao` |
| `ciclo_com_saida_e_acao_solta` | `acao_sem_aprovacao` |

Achado a mais (falso positivo) tira ponto: o `loop_com_saida` e a `triagem_correta` não podem ser acusados.

## Por que isto importa
O ADK não limita ciclos de um grafo sozinho, e a aprovação humana é uma etapa do desenho. Uma revisão automática do **desenho** (em um pull request) pega o erro antes de gastar token.

## Sobre a solução
A solução fica com o professor e **não faz parte deste repositório**.

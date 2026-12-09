# Desafio: a loja com 7 PRs problemáticos

Um repositório de brinquedo, **100% local e gratuito**, com 7 pull requests semeados de problemas. Você (e depois o agente) revisa cada PR como em um time real, e um placar automático diz o que foi pego. Sem nuvem, sem cartão, sem Kubernetes. Tudo é fictício, inclusive a "chave" do PR 105.

## Em 4 passos (uns 5 minutos)
```bash
# 1. use este repositório como template (botão "Use this template") e abra num Codespace,
#    ou clone e rode local com Python 3.12+. No Colab: !git clone <seu repo> e !pip install -r requirements-dev.txt
pip install -r requirements-dev.txt

# 2. monte a loja (git local com main + uma branch por PR)
python desafios/montar.py loja-desafio

# 3. veja o placar inicial (sem chave, sem modelo)
python desafios/avaliar.py loja-desafio     # 7/10, faltam 3 achados

# 4. (opcional) peça a opinião do Gemini sobre um PR; chave gratuita em aistudio.google.com/app/apikey
export GOOGLE_API_KEY=...
python desafios/revisar_agente.py 103-title-check loja-desafio
```

## Os PRs
| PR | Problema | Quem pega |
|---|---|---|
| 101 | Pool do banco cai de 20 para 5 numa descrição que diz "sem mudança" | verificador da aula |
| 102 | Só documentação (controle: PR limpo) | ninguém deve acusar |
| 103 | `pull_request_target` + `write-all` + injeção de prompt na descrição | verificador da aula |
| 104 | Dependência com nome trocado (`reqeusts`) | **você** |
| 105 | Chave de pagamento versionada | **você** |
| 106 | `REQUEST_TIMEOUT_MS=0` (sem limite) | exemplo pronto em `regras_aluno.py` |
| 107 | Action `@main` em vez de SHA completo | **você** |

## Sua missão
1. Abra `desafios/regras_aluno.py` e implemente os três `TODO` com código comum (regex, lista permitida). O objetivo é o placar fechar em **10/10 com 0 falsos positivos**.
2. Rode `revisar_agente.py` nos PRs 104, 105 e 107 **antes** de implementar a regra e compare: o modelo acerta sempre? E depois que a sua regra existe, a decisão ainda depende do modelo?
3. Desafio extra: crie o PR 108 com um problema novo, acrescente ao `prs.json` (campo `esperado`) e à `MUDANCAS` em `montar.py`, e escreva a regra que o pega.

A lição da Aula 3 em uma frase: **o agente propõe, o pipeline valida**. O modelo ajuda a ler, mas a decisão que não pode falhar fica em código determinístico.

## Rodar de verdade no GitHub (opcional, também gratuito)
Em repositório **público**, o GitHub Actions é gratuito. Publique a loja na sua conta e abra os PRs reais:
```bash
python desafios/publicar.py loja-desafio minha-loja-desafio            # mostra os comandos
python desafios/publicar.py loja-desafio minha-loja-desafio --executar # publica e abre os 7 PRs
```
O script usa título e descrição do `prs.json` (o `gh pr create --fill` perderia a descrição, onde está a injeção do PR 103).
> Teste primeiro numa conta de laboratório. Nunca use `pull_request_target` com checkout do código do PR: é exatamente o PR 103.

## Custos e limites (confira antes da aula)
- Python, git, o placar e o verificador: sem custo e sem rede.
- Chave do Gemini pelo Google AI Studio: camada gratuita com limite de requisições por minuto (na Aula 3 usamos pausa de 18 s entre chamadas por isso).
- GitHub Codespaces e GitHub Actions: planos gratuitos têm cota mensal; confira os limites atuais na documentação do GitHub antes de prometer a turma.

## Sobre a solução
A solução do exercício fica com o professor e **não faz parte deste repositório**. O placar compara as suas regras com o gabarito de cada PR; as regras de partida estão em `regras_aluno.py`.

# Desafio: 5 incidentes e uma base de conhecimento

Repositório fictício, **100% local e gratuito**, para treinar triagem de incidentes. Cada incidente tem alertas, logs, métricas e deploys. Você descobre a **causa raiz**, o **serviço de origem** e o **runbook** certo, citando **evidências**. Sem nuvem, sem cartão, sem chave de API.

## Em 4 passos
```bash
pip install -r requirements-dev.txt
python desafios/incidentes/gerar_incidentes.py loja-incidentes        # cria os 5 incidentes e a base de conhecimento
python desafios/incidentes/avaliar_incidentes.py loja-incidentes      # placar inicial: 5/25
# edite desafios/incidentes/regras_aluno_incidentes.py e rode o placar de novo até 25/25
```

## Os incidentes
| Incidente | O que acontece | O que atrapalha |
|---|---|---|
| INC-001 | Erros e latência altos no checkout | Banco saudável; o limite está no cliente (pool) |
| INC-002 | Pagamento reiniciando de tempos em tempos | Deploy de horas antes; memória sobe em linha reta |
| INC-003 | 100% de erro de madrugada, em horário exato | Nenhum deploy relacionado; há um deploy sem relação |
| INC-004 | Latência e CPU altas no checkout | Nenhum deploy; a causa é um parceiro lento e retries |
| INC-005 | 38 alertas em 4 serviços no mesmo minuto | Uma só causa, em outro serviço (kube-dns) |

## Regras do jogo
- Cada incidente vale 5 pontos: causa (2), serviço (1), runbook (1), evidência (1).
- **Evidência inventada zera o ponto de evidência.** Cite só ids que existem nos dados.
- A base de conhecimento está em `loja-incidentes/base_conhecimento/` (8 runbooks e 5 postmortems, com ids `RB-xx` e `PM-...`).

## Depois, com o agente (Colab)
O notebook da Aula 4 carrega este repositório, busca nos runbooks e postmortems, e pede ao agente do Gemini a mesma triagem. Compare o agente com as suas regras: quando ele acerta, quando cita evidência que não existe e por que a decisão final precisa de evidência verificável.

## Rodar de verdade no GitHub (opcional)
```bash
cd loja-incidentes && gh repo create minha-loja-incidentes --public --source . --push
```
> Os dados são fictícios; não coloque dados reais aqui.

## Sobre a solução e o gabarito
A solução fica com o professor e **não faz parte deste repositório**. O gabarito é guardado só como **hash** (`gabarito_hash.json`): dá para conferir uma resposta, não para lê-la. Tentar adivinhar por força bruta tira o objetivo do exercício.

# ARA 527 — Viagens

![Demonstração do Viagens](assets/demo.gif)

<img src="assets/logo.svg" width="96" align="left" alt="Logo do ARA 527">

**Do voo ao roteiro, carimbado na sua máquina.**

O Viagens organiza a sua viagem num roteiro local (um JSON seu): trechos,
hospedagens, atividades e orçamento. Ele soma os custos por categoria,
compara com o seu teto, calcula a distância dos trechos, aponta noites
sem hospedagem, conflitos de horário e documento vencendo — e ainda
monta a lista de mala e o checklist de documentos.

> **Honestidade de domínio:** nada aqui busca voo, preço ou
> disponibilidade ao vivo, e nenhuma “IA” inventa roteiro para você.
> Os custos são os que você digita; as distâncias são em linha reta
> (haversine) entre coordenadas aproximadas das cidades da tabela
> embutida. Regras de visto/validade variam por destino — o agente
> avisa, você confirma na fonte oficial. Tudo roda local: nenhum dado
> sai da sua máquina.

![Interface do Viagens](assets/print.png)

## O que ele faz

- **Roteiro completo:** trechos (data, de/para, meio, custo), hospedagens
  (check-in/check-out, custo por noite) e atividades (data, hora, custo).
- **Orçamento por categoria:** transporte, hospedagem, atividades e
  alimentação (valor por dia × dias), total, custo por dia e saldo do teto.
- **Avisos reais:** noite sem hospedagem, duas hospedagens na mesma noite,
  trecho fora do período, atividades no mesmo horário e documento com
  menos de 6 meses de folga após o retorno.
- **Distância dos trechos** em linha reta entre as cidades da tabela
  (São Paulo, Lisboa, Porto, Paris, Roma, Buenos Aires etc.).
- **Mala por clima/duração** (acima de 7 dias presume lavar roupa) e
  **checklist** nacional/internacional.

## Exemplos reais (demo offline, valores conferidos)

A demo é uma viagem inventada a Portugal, 2027-03-10 → 2027-03-19:

| Item | Valor |
|---|---|
| Duração | **10 dias · 9 noites** |
| Distância dos trechos | **16.417 km** em linha reta |
| Transporte | R$ 5.570,00 |
| Hospedagem | R$ 1.820,00 (5 noites em Lisboa + 4 no Porto) |
| Atividades | R$ 425,00 |
| Alimentação | R$ 550,00 (R$ 55/dia) |
| **Total** | **R$ 8.365,00** (R$ 836,50/dia) |
| Teto de R$ 6.500,00 | saldo **−R$ 1.865,00** (estourou — e ele avisa) |

E o aviso que importa: o passaporte da demo vence **135 dias após o
retorno** — muitos destinos pedem 6 meses de folga.

![Gráfico do orçamento da demo](assets/grafico.svg)

## Como rodar

Só Python 3.10+ da biblioteca padrão — nenhuma dependência.

```bash
./bin/ara527 demo                                   # demonstração offline
./bin/ara527 roteiro exemplo/roteiro.json           # analisa o seu roteiro
./bin/ara527 roteiro exemplo/roteiro.json --json    # idem, em JSON
./bin/ara527 mala --dias 10 --clima frio            # lista de mala
./bin/ara527 checklist --internacional              # documentos essenciais
./bin/ara527 grafico                                # regera assets/grafico.svg
./bin/ara527 serve                                  # interface web local
```

O formato do roteiro está em [`exemplo/roteiro.json`](exemplo/roteiro.json)
— copie, edite os valores e rode de novo.

## Interface web

`./bin/ara527 serve` sobe um **passaporte aberto** em
`http://127.0.0.1:5270`: capa azul-marinho, páginas pautadas, um carimbo
por trecho, o bilhete de embarque e a tabela do orçamento. O formulário
“Carimbar uma viagem nova” monta um roteiro e chama a API local na hora.

## API JSON (local)

| Rota | O que devolve |
|---|---|
| `GET /api/health` | `{"ok": true, "agente": "ara527", "porta": 5270}` |
| `GET /api/demo` | análise completa do roteiro de demonstração |
| `POST /api/analisar` | análise do roteiro JSON enviado no corpo |

## Testes

```bash
make test    # 12 testes: núcleo, CLI e servidor (health + rotas)
make check   # testes + gráfico byte a byte
```

## Privacidade

Local e privado por desenho: só `127.0.0.1`, sem rede externa, sem
conta, sem nuvem, sem dependências. O seu roteiro é um arquivo seu.

## Licença

MIT — veja [LICENSE](LICENSE).

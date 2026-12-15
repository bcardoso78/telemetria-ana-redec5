# Calculadora de Propagação de Vazão — Rio Paraíba do Sul (SEDEC-RJ / REDEC 5 - Sul I)

Este repositório guarda a calculadora (página para o Google Sites) e o coletor que busca as leituras da ANA a cada 30 minutos.

**Dossiê completo do projeto (regras, decisões, pendências):** [`DOSSIE.md`](DOSSIE.md)

## Arquivos
| Arquivo | Para que serve |
|---|---|
| `calculadora_google_sites.html` | Página da calculadora. Copie e cole no Google Sites em **Inserir → Incorporar → Incorporar código**. |
| `config/estacoes.json` | Códigos das estações da ANA, cotas de referência e parâmetros de Santa Cecília. **É o único arquivo que se edita à mão.** |
| `data/ana_redec5.json` | Gerado automaticamente a cada 30 min. Não edite. |
| `scripts/atualizar_ana.py` | Coletor das leituras da ANA (roda no GitHub Actions). |
| `scripts/descobrir_estacoes.py` | Lista as estações telemétricas da ANA nos municípios da REDEC 5. |
| `.github/workflows/atualizar-ana.yml` | Agenda a coleta (minutos 7 e 37 de cada hora). |
| `.github/workflows/descobrir-estacoes.yml` | Roda o descobridor de estações sob demanda. |

## Link dos dados (usado pela calculadora)
`https://raw.githubusercontent.com/bcardoso78/telemetria-ana-redec5/main/data/ana_redec5.json`

## Tarefas comuns
- **Atualizar a calculadora no Google Sites:** abra `calculadora_google_sites.html` aqui → botão **Raw** → Ctrl+A, Ctrl+C → cole no bloco "Incorporar código" do Sites → Publicar.
- **Forçar uma coleta agora:** Actions → *Atualizar Telemetria ANA* → Run workflow.
- **Informar cotas oficiais:** edite `config/estacoes.json`, troque os valores de `cotasRef` da estação e mude `cotasConfirmadas` para `true`.
- **Conferir se a coleta está rodando:** Actions → a última execução deve ter menos de 1 hora. A calculadora também avisa quando o dado tem mais de 3 horas.

## Se algo falhar
- **Workflow vermelho no `git push`:** Settings → Actions → General → *Read and write permissions* precisa estar marcado.
- **Estação com `"erro": "falha na consulta"` no JSON:** a ANA não respondeu naquela coleta; o último valor válido é mantido.
- **Agendamento parou:** o GitHub desativa agendamentos após 60 dias sem atividade no repositório. Reative em Actions.
- **GitHub Desktop ou linha de comando travando:** há relatos de bloqueio do `api.github.com` em provedores brasileiros desde junho/2026. Use o site github.com no navegador.

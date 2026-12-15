# Dossiê — Calculadora de Propagação de Vazão do Rio Paraíba do Sul
**SEDEC-RJ / REDEC 5 - Sul I** · Versão de 15/12/2026 · Substitui o dossiê anterior gerado no Gemini (que tinha códigos de estação e regras incorretos).

---

## 1. Instruções para a IA que continuar o trabalho
Você está dando continuidade a uma calculadora operacional que estima a propagação da onda de cheia no Rio Paraíba do Sul, da UHE Funil (Itatiaia) até Comendador Levy Gasparian, para a Defesa Civil do Estado do RJ (REDEC 5 - Sul I).

- **Repositório (fonte oficial de todo o código):** https://github.com/bcardoso78/telemetria-ana-redec5
- **Dados atualizados a cada 30 min:** https://raw.githubusercontent.com/bcardoso78/telemetria-ana-redec5/main/data/ana_redec5.json
- **Publicação:** a página `calculadora_google_sites.html` é colada no Google Sites (Inserir → Incorporar → Incorporar código).
- **Usuário:** Bruno. Prefere tudo em português, com explicações passo a passo; não é programador.
- Antes de mudar qualquer regra, leia as seções 3 e 6. Teste com dados reais do JSON antes de entregar.
- Para editar o GitHub sem programas instalados, o caminho que funciona é o site github.com no navegador (o `api.github.com` pode estar bloqueado no Brasil).

---

## 2. Eixo de propagação (montante → jusante)
| Município | km desde a UHE Funil | Peso de afluentes | Observação |
|---|---|---|---|
| Itatiaia | 12 | 0,10 | |
| Resende | 28 | 0,25 | sem estação telemétrica da ANA no Paraíba do Sul |
| Porto Real | 44 | 0,35 | |
| Quatis | 50 | 0,40 | |
| Barra Mansa | 74 | 0,60 | |
| Volta Redonda | 88 | 0,72 | |
| Pinheiral | 102 | 0,85 | |
| Barra do Piraí (chegada a Santa Cecília) | 115 | 1,00 | ponto de bifurcação |
| Vassouras | 142 | 1,08 | pós-desvio |
| Paraíba do Sul | 178 | 1,18 | pós-desvio |
| Três Rios | 205 | 1,28 | pós-desvio |
| Comendador Levy Gasparian | 218 | 1,35 | pós-desvio |

---

## 3. Regras de cálculo (como está implementado)
1. **Entrada principal:** vazão defluente da UHE Funil (m³/s), vinda do boletim (manual, texto colado ou print com OCR). A ANA **não** fornece a defluência do Funil ao coletor.
2. **Velocidade da onda por regime do Funil:** < 400 → 3,0 km/h; 400–799 → 4,5; 800–1.199 → 6,0; ≥ 1.200 → 7,0.
3. **Afluentes locais:** vazão projetada = Funil × (1 + fator × peso). Fator selecionável: 0%, +15%, +30%, +45%.
4. **Ajuste pela telemetria:** em cada estação com leitura, o excesso = medida − projetada (mínimo 0). Entre duas estações medidas, o excesso é **interpolado pela distância**; depois da última estação, mantém-se o último excesso. *(Antes valia o maior excesso visto, o que inflava Pinheiral.)*
5. **Santa Cecília (km 115):** ordem de prioridade para o volume desviado ao Rio Piraí/Sistema Light:
   1. vazão medida na **saída do túnel** (estação 58318001);
   2. se faltar: **chegada medida (58315000) − vazão medida a jusante da barragem (58318002)**;
   3. se faltarem medições: **menor valor entre 62% da chegada e a capacidade de bombeamento (160 m³/s, Decreto 68.324/1971)**.
   O usuário pode desligar a medição e forçar a regra 3. O restante segue na calha do Paraíba do Sul para Vassouras, Paraíba do Sul, Três Rios e Levy Gasparian.
6. **Estágio por trecho:** o mais grave entre vazão (< 400 normal; 400–799 atenção; 800–1.199 alerta; ≥ 1.200 emergência) e cota. **A cota só conta quando `cotasConfirmadas` = true** na configuração.
7. **Estágio geral:** o mais grave entre o regime do Funil e todos os trechos.
8. **Banner de Santa Cecília:** alerta com chegada ≥ 800 m³/s; emergência com ≥ 1.200 m³/s ou cota de transbordo.
9. Ultrapassar o percentual de referência não é, por si só, emergência. Emergência = gatilhos combinados (vazão ≥ 1.200, cota de transbordo, chuva acumulada, impacto humano/material).

---

## 4. Estações telemétricas em uso (confirmadas pela lista da ANA em 15/12/2026)
| Trecho na calculadora | Código | Nome na ANA |
|---|---|---|
| Itatiaia | 58242000 | UHE Funil Jusante 1 |
| Resende | — | não há estação telemétrica no Paraíba do Sul |
| Barra Mansa | 58300000 | UHE Funil Jusante 2 |
| Volta Redonda | 58305000 | UEL Santa Cecília Volta Redonda |
| Barra do Piraí (montante da barragem) | 58315000 | UEL Santa Cecília Vargem Alegre |
| Santa Cecília — bombeamento | 58318001 | UEL Santa Cecília Saída Túnel *(em 15/12 só informava nível, sem vazão)* |
| Santa Cecília — jusante | 58318002 | UEL Santa Cecília Jusante |

Outras estações telemétricas úteis, ainda não usadas: 58240080 UHE Funil Barramento; 58318000 UEL Santa Cecília Barramento; 58370000 UEL Santa Cecília Barra do Piraí (jusante); 58358000 Reservatório Santana (Rio Piraí); 58286000/58286800 Rio Bananal; 58288000 Rio Barra Mansa.

**Erros do dossiê do Gemini (não reutilizar):** os códigos 58110002, 58130000, 58183000, 58190002 e 58218000 não correspondem às estações indicadas (58183000, por exemplo, é Pindamonhangaba-SP). As cotas de atenção/alerta/transbordo do dossiê antigo foram inventadas.

---

## 5. Primeira leitura real (15/12/2026, 15h)
Itatiaia 549 m³/s · Barra Mansa 739 · Volta Redonda 790 · Barra do Piraí (chegada) 724 · Jusante de Santa Cecília 678 → desvio estimado ≈ 46 m³/s.
Atenção: o valor ficou abaixo do mínimo de bombeamento de 119 m³/s citado pela ANA; pode ser defasagem entre leituras ou aporte entre Vargem Alegre e a barragem. Confirmar com Light/ONS.

Volta Redonda e Vargem Alegre informam a **cota como altitude** (ex.: 36999 cm ≈ 370 m). As cotas de referência dessas estações precisam estar no mesmo padrão.

---

## 6. Pendências
1. **Cotas oficiais** de atenção, alerta e transbordo de cada régua (INEA / SGB / COMPDECs), no mesmo padrão de medida que a ANA informa. Depois, marcar `cotasConfirmadas: true` em `config/estacoes.json`.
2. Confirmar com Light/ONS a vazão bombeada em Santa Cecília e por que a estação do túnel não envia vazão.
3. Avaliar usar 58240080 (UHE Funil Barramento) para preencher a defluência do Funil automaticamente.
4. Calibrar os pesos de afluentes e as velocidades da onda com eventos de cheia passados (hoje são valores de referência, não calibrados).
5. Possível habilidade futura: gerar o boletim para WhatsApp a partir do JSON do GitHub.

---

## 7. Procedimento operacional de Santa Cecília (texto fixo na página)
01. Confirmação imediata da operação do desvio (Light / ONS / INEA).
02. Efeito cascata no eixo Rio Piraí / Sistema Guandu.
03. Sincronismo UHE Funil e aportes incrementais (CEMADEN / INEA / ANA).
04. Prontidão REDEC 5 - Sul I, COMPDECs e registro no SISGEO.

---

## 8. Histórico de decisões
- Calculadora original recuperada; inclusão do desvio de 62% em Barra do Piraí; entrada por texto e por print (OCR local, Tesseract.js); versão única em HTML para o Google Sites; procedimento de Santa Cecília; integração com a ANA via GitHub Actions *(fase Gemini)*.
- 15/12/2026 *(fase Claude)*: HTML refeito sem Tailwind; desvio limitado pela capacidade de bombeamento; códigos de estação corrigidos a partir da lista oficial da ANA; cotas sem referência oficial deixam de mudar o estágio; interpolação entre estações; uso do desvio medido em Santa Cecília; OCR só aplica valor sozinho quando acha "defluência" ou "turbinada + vertida"; cópia para WhatsApp com alternativa manual; repositório publicado e coletando dados reais.

# 07 — Decisões Pendentes do Autor

**🎯 Preencha este documento antes de começar a edição no VS Code.**

Cada decisão aqui tem impacto direto no workflow. Deixar em branco pode bloquear a execução do Claude Code / Codex.

---

## 🔴 DECISÕES CRÍTICAS (bloqueiam execução)

### ❓ DECISÃO 1: Gerenciador de Referências

**Contexto:** você mencionou que "acredita que deva ter as referências em algum LaTeX, mas talvez tenha perdido ou não esteja tão fácil de encontrar."

**Status:** não localizei arquivo `.bib` nos uploads desta conversa.

**Opções:**

- [X] **A.** Uso Mendeley + plugin Word (field codes dinâmicos)
- [ ] **B.** Uso Zotero + plugin Word (field codes dinâmicos)
- [ ] **C.** Uso EndNote + plugin Word
- [ ] **D.** Tenho um arquivo `.bib` separado que ainda vou enviar
- [X] **E.** As referências estão escritas manualmente no docx (texto plano `[1]`, `[2]`, ...) MANTENHA O TRACKING INDEPENDENTEMENTE ASSIM, PARA QUE SE PRECISO MODIFICAR, O TEXTO NAO FICAR COM TUDO DESCONFIGURADO
- [ ] **F.** Não lembro / preciso verificar

**Se escolheu A/B/C:**

- [X] Decidir se aceita que Claude/Codex **NÃO** mexa nos field codes (apenas texto ao redor)
- [ ] Você se responsabiliza por rodar "Update Fields" (F9) no Word após edições

**Se escolheu D:**

- [ ] Envie o `.bib` nos uploads
- [ ] Informe o CSL style exato: `nucleic-acids-research-web-server-issue.csl` (disponível no Zotero)

**Se escolheu E:**

- [X] Claude/Codex pode renumerar/reorganizar referências se necessário
- [X] Verificar estilo NAR: sequential numbers, no grouped citations, first 3 authors + et al.

**Sua resposta:** _______________

---

### ❓ DECISÃO 2: Método de Marcação de Alterações

**Contexto:** NAR exige "Any text in the manuscript that you change or add in response to referee or Editor comments should be marked in red."

**Opções:**

- [X] **A.** Fonte vermelha simples RGB (255, 0, 0) — **RECOMENDADO**
- [ ] **B.** Track Changes nativo do Word (riscado + balões)
- [ ] **C.** Ambos (red font + track changes)

**Minha recomendação:** **A**. É mais limpo, atende literalmente à exigência NAR, sem conflitos visuais.

**Sua resposta:** _______________

---

### ❓ DECISÃO 3: Figura Experimental Nova (Douglas_2)

**Contexto:** você vai adicionar nova figura composta (6 painéis A-F) dos experimentos de validação prospectiva.

**Opções:**

- [X] **A.** Claude/Codex insere a figura diretamente no docx (PNG/TIFF embedded)
- [ ] **B.** Claude/Codex deixa placeholder marcado em vermelho tipo `[INSERT NEW FIGURE — Growth/biodegradation panels A-F]` e você insere manualmente no Word

**Considerações:**

- Opção A é mais automatizada mas pode exigir ajuste fino de posicionamento depois
- Opção B é mais segura mas exige ação manual sua

**Minha recomendação:** **B** para manter controle de layout no Word.

**Sua resposta:** _______________

---

### ❓ DECISÃO 4: Base Para R2

**Contexto:** qual docx usar como ponto de partida para a R2?

**Opções:**

- [X] **A.** O docx submetido ao NAR como R1 (versão que recebeu o parecer) E É A VERSÃO MANUSCRIPT\Silva and Agnez 2026 NAR web service R1.docx
- [ ] **B.** Uma versão mais recente que você já começou a editar manualmente
- [ ] **C.** Base limpa, aplicar tudo do zero

**Minha recomendação:** **A** — garante rastreabilidade com os comentários dos reviewers e permite marcação em vermelho de forma inequívoca.

**Sua resposta:** _______________

---

### ❓ DECISÃO 5: Ponto de Partida

**Contexto:** por onde começar a edição?

**Opções:**

- [ ] **A.** **P0 #1** direto (nova subsection de validação prospectiva com Douglas_1/2) — entrega central
- [X] **B.** **Warm-up P3 #9** (padronização de terminologia pollutants→contaminants) — teste de workflow antes de edições pesadas
- [ ] **C.** **P2 #9** (consolidação Introduction P2/P3) — edição editorial leve

**Minha recomendação:** **B** como warm-up, depois **A** como core. Isto permite validar o pipeline técnico (Claude/Codex editando docx + você vendo resultado no Word) com uma edição de baixo risco antes do trabalho pesado.

**Sua resposta:** _______________

---

## 🟠 DECISÕES IMPORTANTES (mas não bloqueiam início)

### ❓ DECISÃO 6: Autoria e CRediT

**Contexto:** novos experimentos Douglas_1/2 podem envolver outros estudantes/pesquisadores do LBMG.

**Perguntas:**

- [ ] Os experimentos Douglas_1/2 foram conduzidos por quem?
  - Resposta: _______________
- [ ] Os isolados foram providenciados por outros pesquisadores?
  - Resposta: _______________
- [ ] Novos co-autores precisam ser adicionados?
  - [X] Sim — nomes: _______________ DEPOIS FORNECO
  - [ ] Não (apenas Douglas Silva + Lucymara Agnez-Lima)
- [ ] CRediT atualizado para novos autores?
  - Resposta: _______________

---

### ❓ DECISÃO 7: Isolados — Origem e Independência

**Contexto crítico:** o framing para R1-#1 depende de declarar que os isolados usados **não fazem parte** dos dados usados para construir o BioRemPP.

**Preencha a origem de cada isolado:**

| Isolado | Origem | Publicação prévia (se houver) | Parte dos dados BioRemPP? |
| ------- | ------ | -------------------------------- | ------------------------- |
| BD2     |        |                                  | ⚠️ sim/não             |
| BD54    |        |                                  | ⚠️ sim/não             |
| BD117   |        |                                  | ⚠️ sim/não             |
| BD120   |        |                                  | ⚠️ sim/não             |
| BD127   |        |                                  | ⚠️ sim/não             |
| BD147   |        |                                  | ⚠️ sim/não             |
| BD161   |        |                                  | ⚠️ sim/não             |
| E7      |        |                                  | ⚠️ sim/não             |

**Se algum isolado FOI parte dos dados de construção do BioRemPP: NENHUM DADO DE ISOLADO TEM RELACAO COM A CONSTRUCAO DO BIOREMPP**

- ⚠️ Risco alto de Reviewer #1 rejeitar a validação como "não independente"
- Discutir mitigação antes de prosseguir

---

### ❓ DECISÃO 8: Leite et al. 2026 — Status Atual

**Contexto:** Reviewer #1 rejeitou citar "Leite et al., 2026 (submitted)" como validação na R1.

**Opções (escolha o status atual em Dez-2026):**

- [X] **A.** Leite 2026 foi aceito e publicado em J. Hazard. Mater. → citar como referência publicada normal
- [ ] **B.** Leite 2026 continua submitted / sob revisão → remover TODAS as menções como evidência de validação
- [ ] **C.** Leite 2026 foi preprinted (ex: bioRxiv) → discutir se citar como preprint é aceitável

**Sua resposta:** _______________

---

### ❓ DECISÃO 9: Compliance Score — Definição Matemática

**Contexto:** Reviewer #1-#2 e Reviewer #2-#1 pedem explicação explícita da matemática do compliance score.

**Preencha a fórmula atual do BioRemPP:**

```
Compliance score = ______________________________________
```

Onde:

- Numerador: _______________
- Denominador: _______________
- Thresholds: _______________
- Normalizações: _______________

**Se ainda não há definição formalizada:**

- [X] Precisa definir antes de escrever a nova subsection de transparência: SERÁ DEFINIDO COMO MATERIUAL SUPLEMENTAR
- [ ] Discutir com Claude Code / Codex para formalização

---

### ❓ DECISÃO 10: Inferências Não-Óbvias (R1-#3) : ME TRAGA ALTERNATIVAS FUNDAMENTADAS BASEADO NO CONTEXTO

**Contexto:** Reviewer #1 pede 2-3 inferências não-óbvias que SÓ são possíveis via BioRemPP.

**Preencha ao menos 2:**

**Inferência A:** _____________________________

**Inferência B:** _____________________________

**Inferência C (opcional):** _____________________________

**Minhas sugestões iniciais (para você validar/ajustar):**

- Cross-referência simultânea regulatory priority ↔ catabolic potential ↔ predicted toxicity em uma única query compound-level
- Identificação de "knowledge gaps acionáveis" — compounds no universo regulatório que carecem de evidência funcional
- Pré-screening de consortium members antes de bancada via overlap compound-KO (validado pelos Douglas_1/2)

---

### ❓ DECISÃO 11: Análise Estatística dos Douglas_1/2: O EDITORIAL MATERIAL JÁ ESTA ESCRITO, DEVE SER UTILIZADO O TEXTO DELE

**Contexto:** precisa detalhar o teste estatístico usado na nova subsection.

**Preencha:**

- Teste estatístico: _______________ (ANOVA? t-test? Kruskal-Wallis?)
- Post-hoc: _______________ (Tukey? Bonferroni?)
- Software: _______________ (GraphPad Prism? R? SPSS?)
- Versão: _______________
- Replicatas por condição: _______________
- Thresholds: *p<0.05, **p<0.01, ***p<0.001, ****p<0.0001 ✅

---

### ❓ DECISÃO 12: Design Tool para Graphical Abstract: AINDA PENDENTE, VOU RESOLVER

**Contexto:** Reviewer #2 pede redesign do graphical abstract.

**Opções:**

- [ ] **A.** BioRender (requer licença acadêmica + crédito NAR obrigatório)
- [ ] **B.** Inkscape (open-source, SVG nativo)
- [ ] **C.** Figma
- [ ] **D.** Adobe Illustrator
- [ ] **E.** Outra: _______________

**Specs NAR:** 5:2 landscape, 127×50mm mín., 300-600 dpi, Arial 12-16pt, TIFF/EPS/PDF

---

## 🟡 DECISÕES OPCIONAIS (podem ser tomadas conforme avança)

### ❓ DECISÃO 13: Terminologia Canônica

**Contexto:** Reviewer #3-#4 pede consistência entre "priority pollutants" e "priority compounds".

**Opções:**

- [X] **A.** "priority contaminants" — **RECOMENDADO** (alinha com o manuscrito B e framing hazard)
- [ ] **B.** "priority pollutants" — alinhado com nomes de regulatory lists (EPA Priority Pollutants)
- [ ] **C.** "priority compounds" — neutro

**Minha recomendação:** **A** para consistência com o framing JHM no manuscrito B e por ser mais inclusivo (contaminantes podem ser poluentes ou não).

**Sua resposta:** _______________

---

### ❓ DECISÃO 14: Workflow de Edição

**Contexto:** você mencionou usar Claude Code + Codex no VS Code.

**Prefere:**

- [X] **A.** Claude Code faz edições pesadas (novas subsections), Codex para refinamentos/auto-complete
- [ ] **B.** Codex faz edições pesadas, Claude Code para planejamento
- [ ] **C.** Ambos em paralelo em sub-tarefas diferentes
- [ ] **D.** Decidir caso a caso

**Minha recomendação:** **A** — Claude Code é melhor para redações complexas longas com múltiplas restrições, Codex é melhor para refinamentos pontuais.

**Sua resposta:** _______________

---

### ❓ DECISÃO 15: Extensão VS Code para Visualizar Docx

**Contexto:** você mencionou usar extensão para visualizar docx no VS Code.

**Qual extensão vai usar?**

- Resposta: **Office Viewer**

**Observação:** algumas extensões populares:

- **vscode-office** — preview docx inline
- **Office Viewer** — preview docx/xlsx/pptx
- **Markdown All in One** — para os docs md

---

## 📬 Como responder este documento

**Opção 1:** preencha diretamente este `.md` no VS Code e versione (git) ou guarde localmente

**Opção 2:** copie as decisões para um arquivo separado `DECISIONS_ANSWERED.md` ao lado deste

**Opção 3:** responda ponto a ponto na próxima mensagem comigo e eu atualizo o arquivo

---

## 🎯 Prioridade de preenchimento

**Antes de começar a edição do docx:**

- ✅ DECISÕES 1, 2, 3, 4, 5 (bloqueiam execução)

**Durante os primeiros dias de trabalho:**

- ⚠️ DECISÕES 6, 7, 8, 9, 10, 11 (necessárias para a subsection de validação)

**Durante a fase visual:**

- ⚠️ DECISÕES 12 (graphical abstract)

**Durante polish:**

- ⚠️ DECISÕES 13 (terminologia)

**A qualquer momento:**

- 📝 DECISÕES 14, 15 (workflow)

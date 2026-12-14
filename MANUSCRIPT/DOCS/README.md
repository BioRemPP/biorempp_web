# BioRemPP NAR R2 Revision — Documentation Package

**Projeto:** BioRemPP (Bioremediation Potential Profiling)
**Manuscript ID:** NAR-00839-Web-S-2026.R1
**Status:** Preparação de Revisão Maior (R2)
**Deadline:** 27-Jan-2027
**Autores:** Douglas Felipe de Lima Silva (D.F.L.S.) + Dra. Lucymara Fassarella Agnez-Lima (L.F.A.-L.)
**Afiliação:** LBMG/UFRN (Laboratório de Biologia Molecular e Genômica, Universidade Federal do Rio Grande do Norte)

---

## 📂 Mapa de Navegação dos Documentos

| # | Arquivo | Finalidade | Prioridade de leitura |
|---|---|---|---|
| 00 | [`00_PROJECT_CONTEXT.md`](./00_PROJECT_CONTEXT.md) | Contexto completo: dois manuscritos paralelos (NAR R2 + ES&T→JHM), histórico editorial, decisões já tomadas | 🔴 CRÍTICO — ler primeiro |
| 01 | [`01_NAR_R2_REVIEWERS_VERBATIM.md`](./01_NAR_R2_REVIEWERS_VERBATIM.md) | Parecer NAR completo transcrito + análise de cada concern dos 3 reviewers | 🔴 CRÍTICO |
| 02 | [`02_NAR_R2_PRIORITY_MATRIX.md`](./02_NAR_R2_PRIORITY_MATRIX.md) | Matriz de prioridade P0/P1/P2/P3 dos 11 concerns, com esforço e impacto | 🔴 CRÍTICO |
| 03 | [`03_NAR_R2_CHECKLIST.md`](./03_NAR_R2_CHECKLIST.md) | Checklist executável item por item (para Claude Code / Codex seguirem) | 🔴 CRÍTICO |
| 04 | [`04_NAR_FORMATTING_GUIDELINES.md`](./04_NAR_FORMATTING_GUIDELINES.md) | Compliance completo das guidelines NAR Web Server Issue | 🟠 ALTA |
| 05 | [`05_EXPERIMENTAL_DATA_DOUGLAS.md`](./05_EXPERIMENTAL_DATA_DOUGLAS.md) | Dados experimentais Douglas_1/2 estruturados para integrar à R2 | 🟠 ALTA |
| 06 | [`06_ESTJHM_PARALLEL_TRACK.md`](./06_ESTJHM_PARALLEL_TRACK.md) | Status do track paralelo ES&T→JHM (manuscrito DBX) | 🟡 MÉDIA |
| 07 | [`07_PENDING_DECISIONS.md`](./07_PENDING_DECISIONS.md) | Checklist de decisões/pendências que precisam da sua resposta | 🔴 CRÍTICO — preencher primeiro |
| 08 | [`08_EDITING_WORKFLOW.md`](./08_EDITING_WORKFLOW.md) | Workflow sugerido para trabalhar no VS Code com Claude Code + Codex | 🟠 ALTA |
| 09 | [`09_SUPPLEMENTARY_MATERIAL_SPECS.md`](./09_SUPPLEMENTARY_MATERIAL_SPECS.md) | Specs completas de material suplementar: migração de figuras, fórmulas, tabelas, notes, cross-ref | 🟠 ALTA — para R2 |
| 10 | [`10_RESPONSE_MATRIX.md`](./10_RESPONSE_MATRIX.md) | Matriz de rastreio: cada comentário (R1-1…R3-5) ligado às modificações (M1…M13) e à resposta proposta | 🔴 CRÍTICO — base da response letter |

---

## ⚡ Quick Start — Sequência Sugerida

### Dia 1 (hoje)
1. **Leia `07_PENDING_DECISIONS.md`** e preencha as decisões pendentes
2. **Confirme as decisões** passando o arquivo preenchido ao Claude Code / Codex
3. **Leia `00_PROJECT_CONTEXT.md`** para calibrar o contexto completo
4. **Leia `02_NAR_R2_PRIORITY_MATRIX.md`** para saber por onde começar

### Dias 2-7 (Semana 1-2)
5. Trabalhe **P0 #1** (validação experimental prospectiva) usando `05_EXPERIMENTAL_DATA_DOUGLAS.md` como base
6. Use `04_NAR_FORMATTING_GUIDELINES.md` como referência técnica para formatação

### Dias 8-30 (Semanas 3-4)
7. Execute P1 e P2 conforme `03_NAR_R2_CHECKLIST.md`
8. Mantenha o track paralelo ES&T→JHM pausado ou em baixa prioridade

### Dias 31-45 (Semana 5-6)
9. Response letter point-by-point
10. Pre-submission check (Paperpal Preflight)
11. Submissão final

---

## 🎯 Resposta-chave que destrava a aceitação

Do parecer NAR:

> **Reviewer #1** (Round 2): *"I see no path to acceptance without entirely new experimental data"*

Da sua posse de dados (Douglas_1 + Douglas_2):

> ✅ **Experimentos prospectivos novos já executados**: consórcios sintéticos aromáticos (BD120+BD54+BD117) e alifáticos (BD127+E7+BD117), com controle negativo não-degradador (BD2+BD161+BD147), ensaios DCPIP de biodegradação, análise estatística p < 0.0001.

Das guidelines NAR Web Server:

> *"Predictive tools need validation on new data not used in training. N-fold cross-validation alone won't be considered sufficient."*

**Conclusão:** você tem exatamente o que o Reviewer #1 pediu E o que a diretriz oficial NAR exige. A resposta à R2 gira em torno de materializar esses experimentos em uma nova subsection do manuscrito.

---

## 📝 Observação importante do usuário

O usuário mencionou:
> *"Eu acredito que deva ter as referências em algum LaTeX, mas talvez eu tenha perdido ou não esteja tão fácil de encontrar."*

**Status atual:** não localizei arquivo `.bib` nos uploads desta conversa. Veja `07_PENDING_DECISIONS.md` seção "Referências" para o que fazer a respeito.

---

## 🔧 Como esta documentação deve ser usada com Claude Code / Codex

### Para o Claude Code / Codex:
```
Leia primeiro:
- README.md (este arquivo)
- 00_PROJECT_CONTEXT.md
- 02_NAR_R2_PRIORITY_MATRIX.md
- 03_NAR_R2_CHECKLIST.md

Ao editar o manuscript:
- Consulte sempre 04_NAR_FORMATTING_GUIDELINES.md
- Dados experimentais em 05_EXPERIMENTAL_DATA_DOUGLAS.md

Decisões do autor em:
- 07_PENDING_DECISIONS.md (verificar status das respostas)
```

### Convenções usadas
- 🔴 P0 BLOQUEADOR — resolver primeiro
- 🟠 P1 CRÍTICO — necessário para aceitação
- 🟡 P2 IMPORTANTE — melhora qualidade
- 🟢 P3 COSMÉTICO — polish final

---

**Gerado em:** 2026-12-13
**Última atualização:** 2026-12-13
**Autor da documentação:** Claude (Anthropic) + Douglas F. L. Silva

# ai-skills

Coleção de skills no padrão [Agent Skills](https://agentskills.io) para agentes de codificação (Devin, Claude Code, Gemini CLI, Codex, Cursor etc.).

## Skills disponíveis

| Skill | Descrição |
| --- | --- |
| `product-manager` | Product Manager sênior e generalista: estratégia, discovery, pesquisa de mercado, priorização, roadmaps, requisitos, analytics, delivery e growth. |
| `find-skills` | Descoberta e instalação de skills do ecossistema aberto (vendorizada de `vercel-labs/skills`). |
| `vercel-react-best-practices` | Diretrizes de performance React/Next.js da Vercel Engineering (vendorizada de `vercel-labs/agent-skills`). |
| `web-design-guidelines` | Review de UI contra as Web Interface Guidelines (vendorizada de `vercel-labs/agent-skills`). |

Skills de terceiros são listadas com provenance em [`VENDORED.md`](VENDORED.md).

## Instalação

Use a CLI [skills](https://skills.sh) da Vercel (requer Node.js ≥ 22.20):

```bash
# Interativo: escolhe as skills e os agentes detectados
npx skills add renanlJ/ai-skills

# Listar as skills do repo sem instalar
npx skills add renanlJ/ai-skills --list

# Skill específica para agentes específicos
npx skills add renanlJ/ai-skills --skill product-manager -a devin -a claude-code

# Escopo global (disponível em todos os projetos)
npx skills add renanlJ/ai-skills --skill product-manager -a claude-code -g

# A partir do clone local
npx skills add . --skill product-manager -a devin
```

O instalador detecta os agentes instalados na máquina e cria uma cópia canônica mais symlinks (ou cópias, com `--copy`) no diretório de skills de cada agente — `.claude/skills/`, `.devin/skills/`, `.agents/skills/` etc.

### Comandos úteis

```bash
npx skills list       # skills instaladas
npx skills check      # verificar atualizações
npx skills update     # atualizar skills instaladas
npx skills remove     # remover skills
npx skills install    # restaurar a partir do skills-lock.json
```

Instalações em projeto geram um `skills-lock.json` — commite-o para que o time (ou o CI) restaure as mesmas skills com `npx skills install`.

### Agentes suportados

Alguns dos ~79 agentes suportados e seus diretórios:

| Agente | `-a` | Projeto | Global |
| --- | --- | --- | --- |
| Devin CLI | `devin` | `.devin/skills/` | `~/.config/devin/skills/` |
| Claude Code | `claude-code` | `.claude/skills/` | `~/.claude/skills/` |
| Gemini CLI | `gemini-cli` | `.agents/skills/` | `~/.gemini/skills/` |
| Codex | `codex` | `.agents/skills/` | `~/.agents/skills/` |
| Cursor | `cursor` | `.agents/skills/` | `~/.cursor/skills/` |
| Universal | `universal` | `.agents/skills/` | `~/.config/agents/skills/` |

Lista completa: [supported agents](https://github.com/vercel-labs/skills/blob/main/docs/agents.md).

## Adicionando uma nova skill

```bash
mkdir -p skills/minha-skill
```

Crie `skills/minha-skill/SKILL.md` com o frontmatter do padrão:

```markdown
---
name: minha-skill
description: O que a skill faz e quando deve ser usada.
---

Instruções da skill...
```

Arquivos auxiliares podem ficar em `references/`, `templates/`, `scripts/` etc. dentro da pasta da skill. O `npx skills add` descobre automaticamente qualquer diretório com `SKILL.md` sob `skills/`.

Referência do formato: [Agent Skills specification](https://agentskills.io) · [creating skills](https://github.com/vercel-labs/skills/blob/main/docs/creating-skills.md).

## Segurança

Este repo é o gate central: **toda skill instalada nos projetos deve vir daqui** e passar pelo scan do [SkillSpector](https://github.com/NVIDIA/SkillSpector) (NVIDIA, Apache-2.0) no CI (`.github/workflows/skill-scan.yml`).

### Política do gate

| Resultado | Ação |
| --- | --- |
| `SAFE` (score 0–20) | passa |
| `CAUTION` (score 21–50) | passa com warning no PR; findings ficam no Code Scanning |
| `DO_NOT_INSTALL` (score >50) | **bloqueia o merge** |
| análise incompleta / erro | **bloqueia** (fail-closed, `--fail-on-incomplete`) |

O job `static-scan` roda em todo PR que toca `skills/`, comenta no PR com um resumo por skill (score, severidade, veredito) e publica SARIF em **Security → Code scanning** — só findings não resolvidos (baselineados são suprimidos do upload).

### Enforcement no GitHub

`main` é protegida pela ruleset **`skills-static-scan`** (Settings → Rules), ativa:

- **Required check**: `Static scan (required)` — sem job verde não há merge
- **Code scanning**: alertas do tool `SkillSpector` bloqueiam em `high_or_higher`/`errors`
- `deletion` + `non_fast_forward` — proteção básica de branch; sem bypass actors
- `strict_required_status_checks_policy: false` — o PR não precisa estar sincronizado com `main`, só com o check verde

### Scan semântico (LLM) — opt-in, desligado

O job `llm-scan` está **desligado** (`SKILLSPECTOR_LLM_ENABLED=false`). Para ativar: var `SKILLSPECTOR_LLM_ENABLED=true`, `SKILLSPECTOR_PROVIDER` e o secret correspondente. Config atual: `SKILLSPECTOR_PROVIDER=openai_compatible` + vars `SKILLSPECTOR_COMPAT_BASE_URL`/`SKILLSPECTOR_MODEL` (Gemini via endpoint OpenAI-compat) + secret `SKILLSPECTOR_COMPAT_API_KEY`. Outros providers usam a key nativa (ex.: `ANTHROPIC_API_KEY`).

Com LLM ativo, o conteúdo dos arquivos vai ao provider; sem LLM, só coordenadas de dependências vão ao OSV.dev. O estágio LLM faz dezenas de chamadas por skill — em skills grandes o job pode levar dezenas de minutos; o progresso fica no log (`SKILLSPECTOR_LOG_LEVEL=INFO`). **Tiers free de API têm RPM baixo**: o job roda serializado (`SKILLSPECTOR_MAX_LLM_CONCURRENCY=1`, overridable por repo var) porque o burst default de 10 requests gera 429s.

### Rodando o scan localmente

```bash
uv tool install --python 3.13 'git+https://github.com/NVIDIA/SkillSpector.git'
bash scripts/scan-skills.sh                      # reports/<skill>.{sarif,json}
python3 scripts/check-scan-report.py reports     # aplica a política do gate
```

### Falsos positivos

Findings aceitos após revisão humana viram baseline (o scan usa automaticamente `baselines/<nome>.yaml`):

```bash
skillspector baseline skills/<nome> -o baselines/<nome>.yaml
```

### Enforcement do lado do consumidor

O `npx skills` aceita qualquer source — o gate sozinho não impõe a política. Rode a auditoria em cada repo consumidor (manual ou no CI dele):

```bash
bash scripts/check-install-source.sh /caminho/do/repo
# ou remoto: curl -sSL https://raw.githubusercontent.com/renanlJ/ai-skills/main/scripts/check-install-source.sh | bash -s -- .
```

Falha se `skills-lock.json` tiver `source != renanlJ/ai-skills` ou se `.agents/skills/` tiver conteúdo sem lockfile. Diretórios fora do lockfile (skills locais do projeto) geram warning; `SKILLS_AUDIT_STRICT=1` transforma em erro. Para instalações globais:

```bash
SKILLS_AUDIT_LOCK=~/.agents/.skill-lock.json SKILLS_AUDIT_DIR=~/.agents/skills \
  bash scripts/check-install-source.sh
```

Estado atual: `ivar` e o escopo global já consomem deste repo (`source: renanlJ/ai-skills`), auditor verde nos dois. Skills locais de projeto (`devexio-*`, `testing-vidafinanceira`) são warnings conhecidos — decisão por projeto se migram pra cá ou ficam como exceção.

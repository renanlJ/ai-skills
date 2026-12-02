# ai-skills

Coleção de skills no padrão [Agent Skills](https://agentskills.io) para agentes de codificação (Devin, Claude Code, Gemini CLI, Codex, Cursor etc.).

## Skills disponíveis

| Skill | Descrição |
| --- | --- |
| `product-manager` | Product Manager sênior e generalista: estratégia, discovery, pesquisa de mercado, priorização, roadmaps, requisitos, analytics, delivery e growth. |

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

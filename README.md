# ai-skills

Coleção de skills no padrão [Agent Skills](https://agentskills.io) + CLI em Bash para instalá-las em qualquer projeto.

## Estrutura

```
ai-skills            CLI de instalação (Bash, sem dependências)
skills/
  product-manager/   SKILL.md + references/ + templates/
  <futuras-skill>/
```

## Uso

### Interativo

```bash
./ai-skills
```

1. Seleciona a(s) skill(s) por número (`1 3`, ou `a` para todas)
2. Escolhe o destino: projeto atual, outro diretório ou global (`~/.agents/skills`)
3. Copia para `<destino>/.agents/skills/` e registra um manifesto

### Não-interativo

```bash
./ai-skills install --skill product-manager --path ~/repos/meu-app --force
./ai-skills list
./ai-skills update --path ~/repos/meu-app      # reinstala a partir do manifesto
./ai-skills uninstall --skill product-manager --global
```

| Flag | Descrição |
| --- | --- |
| `--skill NOME` | Skill a instalar/remover (pode repetir) |
| `--path DIR` | Diretório do projeto de destino |
| `--global` | Instala em `~/.agents/skills` (vale para todos os projetos) |
| `--force` | Sobrescreve/remove sem confirmação |

O manifesto `.agents/.ai-skills-manifest` no destino guarda a origem e as skills instaladas, permitindo `update` e `uninstall` depois.

## Onde as skills funcionam

`.agents/skills/` é o diretório do padrão aberto Agent Skills, lido nativamente por:

- **Devin CLI**
- **Gemini CLI**
- **Codex**
- **Cursor**
- **Kiro**
- **OpenCode**

> **Limitação:** Claude Code só lê `.claude/skills/` e `~/.claude/skills/` — skills instaladas em `.agents/skills/` não são carregadas por ele.

## Adicionando uma nova skill

```bash
mkdir -p skills/minha-skill
```

Crie `skills/minha-skill/SKILL.md` com frontmatter:

```markdown
---
name: minha-skill
description: O que a skill faz e quando deve ser usada.
---

Instruções da skill...
```

Arquivos auxiliares podem ficar em `references/`, `templates/`, `scripts/` etc. dentro da pasta da skill — tudo é copiado na instalação.

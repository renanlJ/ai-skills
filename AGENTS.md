# AGENTS.md

## Propósito

Registry curado de Agent Skills. Toda skill instalada nos projetos do autor
deve vir daqui (`npx skills add renanlJ/ai-skills`), depois de passar pelo
gate de segurança com SkillSpector (`.github/workflows/skill-scan.yml`).

## Estrutura

- `skills/<nome>/SKILL.md` — uma skill por diretório; o `name:` do frontmatter
  deve bater com o nome do diretório
- `scripts/` — ferramentas do gate e de auditoria
- `baselines/` — supressões de falsos positivos aceitas (`baselines/<nome>.yaml`)
- `VENDORED.md` — provenance das skills copiadas de upstream
- `reports/` — saída local dos scans (gitignored)

## Gate de segurança

CI roda `scripts/scan-skills.sh` + `scripts/check-scan-report.py` em todo PR
que toca `skills/`. Política: `DO_NOT_INSTALL`, análise incompleta ou erro de
scan bloqueiam; `CAUTION` passa com warning. Rodar localmente antes de abrir PR:

```bash
uv tool install --python 3.13 'git+https://github.com/NVIDIA/SkillSpector.git'
bash scripts/scan-skills.sh
python3 scripts/check-scan-report.py reports
```

Para suprimir um falso positivo após revisão humana:

```bash
skillspector baseline skills/<nome> -o baselines/<nome>.yaml
```

## Adicionando skills

- Skill própria: `mkdir -p skills/<nome>` + `SKILL.md` com frontmatter
  `name`/`description`. Arquivos auxiliares em `references/`, `templates/` etc.
- Skill de terceiros: vendorizar conforme `VENDORED.md` (scan prévio +
  registro de source/commit/licença).

## Git

- Nunca commitar direto em `main`; trabalhar em branch `feat/...`, `fix/...`
  ou `chore/...` a partir de `origin/main`.
- Commitar apenas na branch de trabalho; abrir PR ao final.

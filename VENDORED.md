# Vendored skills

Skills copiadas de fontes upstream para `skills/`. O gate de segurança
(SkillSpector, `.github/workflows/skill-scan.yml`) roda sobre elas a cada PR —
o vendor passa pelo mesmo processo de validação de qualquer skill nova.

| Skill | Upstream | Commit pinado | Licença | Vendorizado em |
|---|---|---|---|---|
| `vercel-react-best-practices` | [vercel-labs/agent-skills](https://github.com/vercel-labs/agent-skills) (`skills/react-best-practices`) | `5a37a6329fbad3666c3207392a6a7c0110e92efb` | MIT (frontmatter) | 2026-12-10 |
| `web-design-guidelines` | [vercel-labs/agent-skills](https://github.com/vercel-labs/agent-skills) (`skills/web-design-guidelines`) | `5a37a6329fbad3666c3207392a6a7c0110e92efb` | não declarada upstream (repo sem LICENSE; autor: vercel) | 2026-12-10 |
| `find-skills` | [vercel-labs/skills](https://github.com/vercel-labs/skills) (`skills/find-skills`) | `e097e34892e30a76539f93a228a84a321321c2f7` | MIT | 2026-12-10 |

## Como atualizar uma skill vendorizada

1. Descubra o novo commit upstream (`git ls-remote https://github.com/<owner>/<repo> HEAD`).
2. Substitua o conteúdo de `skills/<nome>/` pelo do novo commit.
3. Atualize a linha desta tabela (commit + data).
4. Abra PR — o gate reescaneia a skill atualizada.

## Como vendorizar uma skill nova

1. Escaneie a fonte **antes** de copiar:

   ```bash
   skillspector scan https://github.com/<owner>/<repo> --no-llm
   ```

2. Copie o diretório da skill para `skills/<nome>/` (o `name:` do frontmatter
   deve bater com o nome do diretório).
3. Adicione uma linha nesta tabela com source, commit, licença e data.
4. Abra PR — o gate valida o conteúdo.

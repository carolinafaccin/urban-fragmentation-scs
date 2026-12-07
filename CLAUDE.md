# CLAUDE.md

**urb-frag**. Leia o README.md para o que o repositório faz.

## Dados (cópia local em ~/data, dados-tools)

- Os dados de `Workspace/Data` não são lidos pelo app do Google Drive (`~/Library/CloudStorage/...`), que guarda escondido tudo o que é lido e encheu o disco em 2026-11. O `config/config.local.json` aponta para a cópia local parcial `~/data`, com a mesma estrutura (`~/data/sources/...`, `~/data/outputs/<projeto>/...`).
- O que este repositório lê e escreve está em `config/dados.json`. Quem move os dados é `python3 ~/Repositories/dados-tools/dados.py` (rode de dentro do repositório). Leia `~/Repositories/dados-tools/README.md` antes de mexer nisso.
- Antes de rodar um pipeline: `dados.py listar` para ver o que já está local, e `dados.py trazer [conjunto]` se faltar algo. Diga quantos GB serão baixados antes de um `trazer` grande.
- Se um script falhar com arquivo não encontrado em `~/data/...`: `dados.py caminho <caminho relativo a Workspace/Data>` e acrescente o caminho em `ler` no `config/dados.json`. Script novo que lê uma fonte nova atualiza o `dados.json` no mesmo commit.
- Depois que um script escrever em `~/data`: `dados.py devolver` (simulação), mostre o resultado, e só então `dados.py devolver --executar`. Não termine uma tarefa com outputs só no Mac.
- Nunca usar `rclone sync`, `move`, `delete` ou `purge` contra o Drive, nem `rm` em `~/data` sem `dados.py pendente` antes. Para liberar espaço: `dados.py limpar` (simula por padrão).
- Nunca escrever um caminho `~/Library/CloudStorage/.../Workspace/Data` em config ou script.

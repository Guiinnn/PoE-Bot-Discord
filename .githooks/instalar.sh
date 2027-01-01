#!/usr/bin/env bash
# Instala a trava contra senhas no repositório da pasta atual.
# Copia para .git/hooks porque essa pasta vale em qualquer branch, até nas que não têm a trava.

set -u
origem="$(cd "$(dirname "$0")" && pwd)/pre-push" || exit 1

recusar() {
  echo "NÃO INSTALADA: $1" >&2
  exit 1
}

atual=$(git config core.hooksPath)
if [ -n "$atual" ] && [ "$atual" != ".githooks" ]; then
  recusar "o Git já usa outra pasta de hooks ($atual)."
fi

# --git-common-dir ignora core.hooksPath e serve também para worktrees.
pasta="$(git rev-parse --path-format=absolute --git-common-dir)/hooks" || recusar "esta pasta não é um repositório Git."
destino="$pasta/pre-push"
if [ -e "$destino" ] && ! grep -q "trava-contra-senhas" "$destino"; then
  recusar "já existe outro pre-push em $destino."
fi
mkdir -p "$pasta" && cp "$origem" "$destino" && chmod +x "$destino" && cmp -s "$origem" "$destino" || recusar "falha ao copiar."

# Só desliga a configuração antiga depois que a cópia está pronta, para nunca ficar sem trava.
if [ "$atual" = ".githooks" ]; then
  git config --unset core.hooksPath || recusar "não consegui remover core.hooksPath."
fi
echo "Trava contra senhas instalada em $destino"

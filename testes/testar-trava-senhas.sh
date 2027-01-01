#!/usr/bin/env bash
# Testa a trava .githooks/pre-push com senhas falsas, em repositórios temporários.
# Os "envios" vão para uma pasta deste computador, nunca para a internet.
# As senhas falsas são montadas em pedaços para a trava não barrar este arquivo.

set -u
raiz=$(cd "$(dirname "$0")/.." && pwd) || exit 1
area=$(mktemp -d) || exit 1
trap 'rm -rf "$area"' EXIT
falhas=0
total=0
F='FalsaDeTeste123'

novo_projeto() {
  total=$((total + 1))
  dir="$area/$total"
  git init -q --bare "$dir/remoto.git" && git init -q "$dir/projeto" && cd "$dir/projeto" || exit 1
  git config user.name teste
  git config user.email teste@example.com
  git config commit.gpgsign false
  git config core.autocrlf false
  bash "$raiz/.githooks/instalar.sh" > /dev/null || exit 1
  git remote add origin "$dir/remoto.git"
  salvar "leia.txt" "projeto limpo"
}

salvar() { # arquivo, conteúdo, mensagem opcional
  mkdir -p "$(dirname "$1")"
  printf '%s\n' "$2" > "$1"
  git add -A -f && git commit -q -m "${3:-commit de teste}" || exit 1
}

conferir() { # esperado (passa ou bloqueia), nome do caso, o que enviar (opcional)
  local saida resultado
  if saida=$(git push -q origin "${3:-HEAD:refs/heads/teste}" 2>&1); then resultado=passa; else resultado=bloqueia; fi
  # Exige a mensagem da trava, para um push que falhou por outro motivo não contar como bloqueio.
  if [ "$resultado" = bloqueia ] && [[ "$saida" != *"ENVIO BLOQUEADO"* ]]; then resultado="erro inesperado"; fi
  if [[ "$saida" == *"$F"* ]]; then resultado="mostrou a senha"; fi
  if [ "$resultado" = "$1" ]; then
    echo "ok     - $2"
  else
    falhas=$((falhas + 1))
    echo "FALHOU - $2 (esperado: $1; obtido: $resultado)"
    echo "$saida"
  fi
}

barrar() { # nome do caso, arquivo, conteúdo
  novo_projeto
  salvar "$2" "$3"
  conferir bloqueia "$1"
}

novo_projeto
conferir passa "projeto limpo"

novo_projeto
salvar "olhos.ino" 'const int totalFrames = 4; // passa para o próximo frame'
salvar "wifi.ino" 'WiFi.begin(ssid, password);'
conferir passa "código comum que só cita password"

novo_projeto
salvar "tarefa.md" 'Trocar "é um chaveiro" por "será um chaveiro" no texto'
conferir passa "texto com a palavra chaveiro entre aspas"

novo_projeto
salvar "a.ino" 'const char* chaveiro = "Ron o robo"; String compass = "norte"; String passo = "direita";'
salvar "b.ino" 'Serial.println("Digite a senha: "); Serial.println("obrigado");'
salvar "c.ino" 'String password = lerSenha(); token = proximo;'
salvar "d.txt" "MAX_TOKENS=2048000"
salvar "e.txt" 'password = "SUA_SENHA_AQUI"'
salvar "f.txt" "API_KEY=sua_chave_aqui"
salvar ".env.example" "WIFI_PASS="
conferir passa "código comum e modelos para preencher"

barrar "senha em variável C++" "a.ino" "const char* pass""word = \"$F\";"
barrar "senha em vetor" "a.ino" "char sen""ha[] = \"$F\";"
barrar "senha em define" "a.ino" "#define WIFI_PA""SS \"$F\""
barrar "senha direto no WiFi.begin" "a.ino" "WiFi.beg""in(\"casa\", \"$F\");"
barrar "senha em JSON" "a.json" "{\"tok""en\": \"$F\"}"
barrar "variável sem aspas" "config.txt" "DB_PASS""WORD=$F"
barrar "minúsculas sem aspas" "a.txt" "sen""ha=$F"
barrar "configuração YAML" "a.yml" "pass""word: $F"
barrar "comentário no código" "a.ino" "// pass""word: $F"
barrar "espaços em volta do igual" "a.txt" "WIFI_PA""SS = $F"
barrar "senha só com letras em configuração" "a.txt" "sen""ha=minhacasa"
barrar "wifiMulti.addAP" "a.ino" "wifiMul""ti.addAP(\"casa\", \"$F\");"
barrar "vetor com PROGMEM" "a.ino" "const char pass""word[] PROGMEM = \"$F\";"
barrar "String com PROGMEM" "a.ino" "static const String WIFI_PASS""WORD PROGMEM = \"$F\";"
barrar "senha com apóstrofo" "a.ino" "pass""word = \"d'$F\""
barrar "String com parênteses" "a.ino" "String pass""word(\"$F\");"
barrar "arduino_secrets.h" "arduino_secrets.h" "qualquer coisa"
barrar "chave da AWS" "a.txt" "AKI""AABCDEFGHIJKLMNOP"
barrar "chave do GitHub" "a.txt" "gh""p_abcdefghijklmnopqrstuvwxyz0123456789"
barrar "chave de IA" "a.txt" "s""k-abcdefghijklmnopqrstuvwxyz"
barrar "chave privada" "a.txt" "-----BEGIN RSA PRIV""ATE KEY-----"
barrar "arquivo .env" ".env" "qualquer coisa"
D="MT""AwMDAwMDAwMDAwMDAwMDAw.GFa""lso.FalsaDeTeste123FalsaDeTeste123FalsaDe"
barrar "token do Discord direto no bot.run" "main.py" "bot.run(\"$D\")"
barrar "token do Discord em variável de outro nome" "main.py" "x = '$D'"
barrar "DC_TOKEN em Python" "main.py" "DC_TOK""EN = \"$F\""
barrar "webhook do Discord" "a.py" "url = 'https://discord.com/api/web""hooks/123456789012345678/${F}FalsaDeTeste123'"

novo_projeto
salvar "main.py" 'bot.run(os.environ["DC_TOKEN"], log_handler=None)'
salvar "leia.md" 'Crie o `.env` com `DC_TOKEN` e `ID_SERVIDOR_TESTE`.'
conferir passa "código que lê o token do ambiente"
barrar "pasta com espaço e acento" "Olhos PNG/ação.ino" "sen""ha = \"$F\""

novo_projeto
salvar "a.ino" "sen""ha = \"$F\""
salvar "a.ino" "limpo"
conferir bloqueia "senha apagada em commit posterior"

novo_projeto
salvar "a.txt" "limpo" "sen""ha: \"$F\""
conferir bloqueia "senha na mensagem do commit"

novo_projeto
conferir passa "primeiro envio limpo"
salvar "a.ino" "sen""ha = \"$F\""
conferir bloqueia "senha no segundo envio"

novo_projeto
git switch -q -c outra
salvar "a.ino" "sen""ha = \"$F\""
git switch -q -
salvar "b.txt" "limpo"
git merge -q --no-edit outra || exit 1
conferir bloqueia "senha que veio de um merge"

novo_projeto
printf "sen""ha = \"$F\"\n" | iconv -f UTF-8 -t UTF-16LE > a.txt || exit 1
git add a.txt && git commit -q -m "utf16" || exit 1
conferir bloqueia "arquivo em UTF-16"

novo_projeto
git tag -a v1 -m "sen""ha: $F"
conferir bloqueia "senha na mensagem da tag" refs/tags/v1

# A trava já dependeu de uma pasta que só existia em algumas branches.
novo_projeto
mkdir .githooks && cp "$raiz/.githooks/"* .githooks/ && git add -A && git commit -q -m "com a trava" || exit 1
git switch -q -c antiga HEAD~1
test ! -e .githooks || exit 1
salvar "a.ino" "sen""ha = \"$F\""
conferir bloqueia "branch que não tem a pasta da trava"

# Muitas formas de uma vez: cada linha vira um arquivo, e todos precisam ser acusados.
barrar_todas() { # nome do caso; linhas na entrada, com @ no lugar da senha e ~ para quebrar palavras
  local n=0 linha saida faltou=""
  novo_projeto
  while IFS= read -r linha; do
    n=$((n + 1))
    linha=${linha//\~/}
    printf '%s\n' "${linha//@/$F}" > "forma$n.txt"
  done
  git add -A && git commit -q -m "formas" || exit 1
  saida=$(git push -q origin HEAD:refs/heads/teste 2>&1) && faltou=" todas"
  for ((i = 1; i <= n; i++)); do
    [[ "$saida" == *" forma$i.txt:"* ]] || faltou="$faltou [$(cat "forma$i.txt")]"
  done
  [[ "$saida" == *"$F"* ]] && faltou="$faltou (mostrou a senha)"
  if [ -z "$faltou" ]; then
    echo "ok     - $1 ($n formas)"
  else
    falhas=$((falhas + 1))
    echo "FALHOU - $1, não acusou:$faltou"
  fi
}

barrar_todas "nomes de senha" <<'LINHAS'
const char* pass~phrase = "@";
const char* wifiPass~phrase = "@";
const char* pass~wifi = "@";
#define pass~phrase "@"
String pass~code = "@";
const char* token~bot = "@";
const char* pa~ss = "@";
const char* wifiPa~ss = "@";
const char* PASS~WD = "@";
const char* p~sk = "@";
const char* wifi_p~wd = "@";
const char* senha~wifi = "@";
const char* chave~Api = "@";
const char* api~Key = "@";
const char* api~_key = "@";
const char* client_sec~ret = "@";
const char* seg~redo = "@";
const char* tok~en = "@";
LINHAS

barrar_todas "jeitos de escrever" <<'LINHAS'
doc["sen~ha"] = "@";
prefs.putString("pass~word", "@");
WiFi.beg~in( "casa" , "@" );
WiFi.beg~in(ssid, "@");
WiFi.soft~AP("Ron", "@");
String sen~ha = String("@");
String sen~ha = F("@");
#define WIFI_PA~SS ("@")
// sen~ha: 12345678
wifi_pass~word: minhacasa  # rede de casa
export API_K~EY=@
sen~ha = "sua_casa"
sen~ha = '@'
LINHAS

novo_projeto
salvar "a.txt" 'password = "YOUR-PASSWORD"
senha = "<sua senha>"
senha = "********"
Serial.println("Senha: " + s + "recebida");
palavra-chave: "robo amigo"
const int PASSO = 100000; const char* passos = "esquerda";
int tokenizer = 2; const char* tokens = "abcdef";'
conferir passa "outros modelos e palavras parecidas"

conferir_instalador() { # nome do caso, trava antiga continua ativa?
  total=$((total + 1))
  if saida=$(bash "$raiz/.githooks/instalar.sh" 2>&1) || [[ "$saida" != *"NÃO INSTALADA"* ]] || ! eval "$2"; then
    falhas=$((falhas + 1))
    echo "FALHOU - $1: $saida"
  else
    echo "ok     - $1"
  fi
}

novo_projeto
echo "outro" > .git/hooks/pre-push
git config core.hooksPath .githooks
conferir_instalador "instalador preserva hook alheio e configuração antiga" \
  '[ "$(cat .git/hooks/pre-push)" = outro ] && [ "$(git config core.hooksPath)" = .githooks ]'

novo_projeto
git config core.hooksPath outra-pasta
conferir_instalador "instalador respeita outra pasta de hooks" '[ "$(git config core.hooksPath)" = outra-pasta ]'

novo_projeto
export TMPDIR="$dir/nao-existe"
conferir bloqueia "falha da própria verificação"
unset TMPDIR

echo
if [ "$falhas" -gt 0 ]; then
  echo "$falhas teste(s) falharam."
  exit 1
fi
echo "Todos os testes passaram."

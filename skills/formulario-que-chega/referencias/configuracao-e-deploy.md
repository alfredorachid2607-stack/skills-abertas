# Configurar o serviço e injetar a chave no deploy

## Escolher o serviço

| | Web3Forms | Formspree |
|---|---|---|
| Como identifica o destino | chave de acesso (UUID) ligada a um e-mail | id do formulário (`/f/abcdwxyz`) |
| Endpoint | `POST https://api.web3forms.com/submit` | `POST https://formspree.io/f/{id}` |
| Corpo | JSON com `access_key`, `subject`, `from_name`, `botcheck` e os campos | JSON com os campos; `_subject` opcional |
| Sucesso | `{"success": true}` | HTTP 200 e `{"ok": true}` (erros vêm em `errors`) |
| Antirrobô | `botcheck` (pote de mel), captcha opcional | `_gotcha` (pote de mel), captcha opcional |

Os dois têm plano gratuito com limite mensal de envios; confira os limites atuais no site de cada um antes de prometer volume ao cliente. Crie a conta **com o e-mail do cliente** (ou um e-mail do negócio), não com o seu.

## Onde a configuração mora

No repositório fica só o marcador:

```html
<script>window.FORM_CONFIG = window.FORM_CONFIG || null; /*__FORM_CONFIG__*/</script>
```

Na hospedagem, guarde a configuração como variável de ambiente ou segredo, por exemplo:

```
FORM_CONFIG={"provedor":"web3forms","chave":"<chave do cliente>"}
```

### Opção A: troca no build/deploy (qualquer hospedagem com etapa de build)

```bash
# deploy.sh (roda na hospedagem ou no CI, com FORM_CONFIG vindo dos segredos)
set -euo pipefail
: "${FORM_CONFIG:?defina FORM_CONFIG nos segredos do deploy}"
mkdir -p dist && cp -r site/* dist/
python3 - "$FORM_CONFIG" <<'PY'
import sys, json, pathlib
cfg = json.dumps(json.loads(sys.argv[1]))          # valida o JSON antes de publicar
p = pathlib.Path("dist/index.html")
s = p.read_text(encoding="utf-8")
assert "/*__FORM_CONFIG__*/" in s, "marcador não encontrado"
p.write_text(s.replace("/*__FORM_CONFIG__*/", f"window.FORM_CONFIG = {cfg};"), encoding="utf-8")
PY
```

No GitHub Actions, o valor vem de `${{ secrets.FORM_CONFIG }}`; na Netlify/Vercel/Cloudflare Pages, de uma variável de ambiente do projeto.

### Opção B: injeção de trecho da hospedagem

Algumas hospedagens permitem injetar um `<script>` no `<head>` de todas as páginas (na Netlify, "Snippet injection"). Injete `window.FORM_CONFIG = {...}` antes do marcador.

### Opção C: arquivo local fora do controle de versão

```
# .gitignore
config.local.js
```

```html
<script src="config.local.js"></script>   <!-- só no pacote publicado -->
```

Só use se o processo de publicação inclui esse arquivo; se ele faltar, o navegador registra erro 404. Para abrir o site do disco sem erro, prefira A ou B.

## Testar sem gastar envios

Intercepte a requisição no Playwright (`context.route("https://api.web3forms.com/submit", ...)`) e responda `success:true`, `success:false` e status 500. Confira o corpo enviado. Faça **um** envio real no fim, com o cliente olhando a caixa de entrada.

## Entregabilidade

- Peça ao cliente para marcar o primeiro e-mail como "não é spam".
- Use `subject` que identifica a origem ("Contato pelo site: {nome}") para ele criar um filtro.
- Ponha o e-mail do visitante no campo que o serviço usa como "responder para" (Web3Forms: `email`), assim o cliente responde direto.

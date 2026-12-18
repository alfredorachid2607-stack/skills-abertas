#!/usr/bin/env python3
"""Cliente mínimo das APIs oficiais do TikTok for Developers (v2).

Só biblioteca padrão do Python 3. Cobre:
  - Login Kit (OAuth 2.0): auth-url, trocar-codigo, renovar
  - Display API: perfil, videos
  - Content Posting API: criador, publicar-video, publicar-foto, status
  - Utilitário offline: legenda (monta e valida legenda + hashtags)

Segredos:
  TIKTOK_CLIENT_KEY, TIKTOK_CLIENT_SECRET  -> credenciais do app (portal do desenvolvedor)
  TIKTOK_ACCESS_TOKEN                      -> token do usuário (opcional se houver arquivo de token)
  TIKTOK_TOKEN_FILE                        -> caminho do arquivo de token (padrão abaixo)

Nenhum comando imprime token ou segredo. Publicar só acontece com --confirmar.
"""

import argparse
import base64
import getpass
import hashlib
import json
import math
import os
import secrets
import stat
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

AUTH_URL = "https://www.tiktok.com/v2/auth/authorize/"
API = "https://open.tiktokapis.com/v2"
CONFIG_DIR = os.path.join(os.path.expanduser("~"), ".config", "tiktok-total")
TOKEN_FILE = os.environ.get("TIKTOK_TOKEN_FILE", os.path.join(CONFIG_DIR, "token.json"))
STATE_FILE = os.path.join(CONFIG_DIR, "oauth_state.json")
LAST_POST_FILE = os.path.join(CONFIG_DIR, "ultimo_post.txt")

ESCOPOS_PADRAO = "user.info.basic,user.info.profile,user.info.stats,video.list,video.upload,video.publish"
CAMPOS_PERFIL = ("open_id,union_id,avatar_url,display_name,bio_description,profile_deep_link,"
                 "is_verified,username,follower_count,following_count,likes_count,video_count")
CAMPOS_VIDEO = ("id,title,video_description,create_time,duration,cover_image_url,share_url,"
                "view_count,like_count,comment_count,share_count")

# Limites de upload em partes (conferir na documentação da Content Posting API).
MB = 1024 * 1024
CHUNK_MIN = 5 * MB
CHUNK_MAX = 64 * MB
LEGENDA_MAX = 2200  # limite de legenda de vídeo (conferir na documentação)


# ---------------------------------------------------------------- utilidades

def erro(msg, codigo=1):
    print(f"ERRO: {msg}", file=sys.stderr)
    sys.exit(codigo)


def env(nome, obrigatorio=True):
    valor = os.environ.get(nome, "").strip()
    if obrigatorio and not valor:
        erro(f"defina a variável de ambiente {nome} (nunca cole o valor no chat).")
    return valor


def mascarar(valor):
    if not valor:
        return "(vazio)"
    return valor[:4] + "…" + f"({len(valor)} caracteres)"


def salvar_privado(caminho, dados):
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    fd = os.open(caminho, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, stat.S_IRUSR | stat.S_IWUSR)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=2)


def ler_json(caminho):
    try:
        with open(caminho, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return None


def token_acesso():
    token = os.environ.get("TIKTOK_ACCESS_TOKEN", "").strip()
    if token:
        return token
    dados = ler_json(TOKEN_FILE)
    if dados and dados.get("access_token"):
        return dados["access_token"]
    erro("sem token. Rode 'auth-url' e 'trocar-codigo' (no seu terminal) ou defina TIKTOK_ACCESS_TOKEN.")


def requisicao(metodo, url, corpo=None, form=None, token=None, cabecalhos=None, bruto=None):
    headers = dict(cabecalhos or {})
    data = None
    if token:
        headers["Authorization"] = f"Bearer {token}"
    if form is not None:
        data = urllib.parse.urlencode(form).encode()
        headers["Content-Type"] = "application/x-www-form-urlencoded"
    elif corpo is not None:
        data = json.dumps(corpo).encode()
        headers["Content-Type"] = "application/json; charset=UTF-8"
    elif bruto is not None:
        data = bruto
    req = urllib.request.Request(url, data=data, method=metodo, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            texto = resp.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        texto = e.read().decode("utf-8", "replace")
        if e.code == 429:
            erro("limite de requisições atingido (HTTP 429). Espere alguns minutos antes de tentar de novo.")
        try:
            return json.loads(texto)
        except ValueError:
            erro(f"HTTP {e.code}: {texto[:500]}")
    except urllib.error.URLError as e:
        erro(f"falha de rede: {e.reason}")
    if not texto:
        return {}
    try:
        return json.loads(texto)
    except ValueError:
        return {"bruto": texto[:500]}


def checar_erro_api(resposta):
    """A API v2 devolve {"data":..., "error":{"code":"ok"|...,"message":...,"log_id":...}}."""
    err = (resposta or {}).get("error") or {}
    codigo = err.get("code")
    if codigo and codigo != "ok":
        erro(f"API do TikTok respondeu '{codigo}': {err.get('message', '')} (log_id {err.get('log_id', '-')})")
    return resposta.get("data", resposta)


def imprimir(obj):
    print(json.dumps(obj, ensure_ascii=False, indent=2))


# ---------------------------------------------------------------- OAuth

def pkce_par(formato):
    verificador = secrets.token_urlsafe(64)[:96]
    digest = hashlib.sha256(verificador.encode()).digest()
    if formato == "hex":
        desafio = digest.hex()
    else:
        desafio = base64.urlsafe_b64encode(digest).decode().rstrip("=")
    return verificador, desafio


def montar_auth_url(client_key, redirect_uri, escopos, state, code_challenge=None):
    params = {
        "client_key": client_key,
        "scope": escopos,
        "response_type": "code",
        "redirect_uri": redirect_uri,
        "state": state,
    }
    if code_challenge:
        params["code_challenge"] = code_challenge
        params["code_challenge_method"] = "S256"
    return AUTH_URL + "?" + urllib.parse.urlencode(params)


def extrair_codigo(texto):
    """Aceita o código puro ou a URL de retorno inteira (…?code=XYZ&state=…)."""
    texto = texto.strip()
    if "code=" in texto:
        consulta = urllib.parse.urlparse(texto).query or texto.split("?", 1)[-1]
        qs = urllib.parse.parse_qs(consulta)
        return qs.get("code", [""])[0], qs.get("state", [""])[0]  # parse_qs já decodifica
    return urllib.parse.unquote(texto), ""


def cmd_auth_url(a):
    client_key = env("TIKTOK_CLIENT_KEY")
    state = secrets.token_urlsafe(24)
    verificador = desafio = None
    if a.pkce:
        verificador, desafio = pkce_par(a.pkce_formato)
    salvar_privado(STATE_FILE, {"state": state, "code_verifier": verificador,
                                "redirect_uri": a.redirect_uri, "criado_em": int(time.time())})
    print(montar_auth_url(client_key, a.redirect_uri, a.escopos, state, desafio))
    print("\nAbra o link, faça login com as SUAS mãos e autorize. Depois rode, no seu terminal:"
          "\n  python3 tiktok_api.py trocar-codigo", file=sys.stderr)


def salvar_token(resp):
    if not resp.get("access_token"):
        erro(f"resposta sem access_token: {resp.get('error', '')} {resp.get('error_description', '')}")
    agora = int(time.time())
    resp["obtido_em"] = agora
    salvar_privado(TOKEN_FILE, resp)
    print(f"Token salvo em {TOKEN_FILE} (permissão 600).")
    print(f"open_id: {resp.get('open_id', '-')}")
    print(f"escopos: {resp.get('scope', '-')}")
    print(f"access_token: {mascarar(resp['access_token'])}, expira em {resp.get('expires_in', '?')} s")
    print(f"refresh_token expira em {resp.get('refresh_expires_in', '?')} s")


def cmd_trocar_codigo(a):
    client_key = env("TIKTOK_CLIENT_KEY")
    client_secret = env("TIKTOK_CLIENT_SECRET")
    estado = ler_json(STATE_FILE) or {}
    entrada = os.environ.get("TIKTOK_AUTH_CODE", "").strip()
    if not entrada:
        if not sys.stdin.isatty():
            erro("rode este comando no SEU terminal (ele pede a URL de retorno sem mostrar na tela) "
                 "ou defina TIKTOK_AUTH_CODE.")
        entrada = getpass.getpass("Cole a URL de retorno (ou só o código) e tecle Enter: ")
    codigo, state = extrair_codigo(entrada)
    if not codigo:
        erro("não achei o parâmetro code.")
    if state and estado.get("state") and state != estado["state"]:
        erro("o parâmetro state não confere: possível ataque CSRF. Gere um novo link com auth-url.")
    form = {
        "client_key": client_key,
        "client_secret": client_secret,
        "code": codigo,
        "grant_type": "authorization_code",
        "redirect_uri": a.redirect_uri or estado.get("redirect_uri", ""),
    }
    if estado.get("code_verifier"):
        form["code_verifier"] = estado["code_verifier"]
    salvar_token(requisicao("POST", f"{API}/oauth/token/", form=form))


def cmd_renovar(a):
    client_key = env("TIKTOK_CLIENT_KEY")
    client_secret = env("TIKTOK_CLIENT_SECRET")
    dados = ler_json(TOKEN_FILE) or {}
    refresh = os.environ.get("TIKTOK_REFRESH_TOKEN", "").strip() or dados.get("refresh_token")
    if not refresh:
        erro("sem refresh_token (arquivo de token ou TIKTOK_REFRESH_TOKEN).")
    form = {"client_key": client_key, "client_secret": client_secret,
            "grant_type": "refresh_token", "refresh_token": refresh}
    salvar_token(requisicao("POST", f"{API}/oauth/token/", form=form))


# ---------------------------------------------------------------- Display API

def cmd_perfil(a):
    url = f"{API}/user/info/?" + urllib.parse.urlencode({"fields": a.campos})
    imprimir(checar_erro_api(requisicao("GET", url, token=token_acesso())))


def cmd_videos(a):
    url = f"{API}/video/list/?" + urllib.parse.urlencode({"fields": a.campos})
    corpo = {"max_count": a.quantidade}
    if a.cursor:
        corpo["cursor"] = a.cursor
    imprimir(checar_erro_api(requisicao("POST", url, corpo=corpo, token=token_acesso())))


# ---------------------------------------------------------------- Content Posting API

def cmd_criador(a):
    imprimir(checar_erro_api(requisicao("POST", f"{API}/post/publish/creator_info/query/",
                                        corpo={}, token=token_acesso())))


def montar_legenda(texto, hashtags):
    tags = []
    for h in hashtags or []:
        for parte in h.replace(",", " ").split():
            parte = parte.strip().lstrip("#")
            if parte and f"#{parte}".lower() not in [t.lower() for t in tags]:
                tags.append(f"#{parte}")
    legenda = texto.strip()
    if tags:
        legenda = (legenda + "\n\n" if legenda else "") + " ".join(tags)
    return legenda


def plano_partes(tamanho, chunk=None):
    """Calcula chunk_size e total_chunk_count para FILE_UPLOAD."""
    if tamanho <= 0:
        erro("arquivo vazio.")
    if tamanho <= CHUNK_MAX:
        return tamanho, 1  # arquivos pequenos vão inteiros, numa parte só
    chunk = chunk or 10 * MB
    chunk = max(CHUNK_MIN, min(chunk, CHUNK_MAX))
    total = max(1, tamanho // chunk)  # a última parte absorve o resto
    return chunk, total


def respeitar_ritmo(intervalo_min):
    if intervalo_min <= 0:
        return
    try:
        with open(LAST_POST_FILE, encoding="utf-8") as f:
            ultimo = float(f.read().strip() or 0)
    except (FileNotFoundError, ValueError):
        ultimo = 0
    falta = ultimo + intervalo_min * 60 - time.time()
    if falta > 0:
        erro(f"ritmo: a última publicação foi há pouco. Espere {math.ceil(falta / 60)} min "
             f"(ou ajuste --intervalo-min, com bom senso).", codigo=3)


def marcar_post():
    os.makedirs(CONFIG_DIR, exist_ok=True)
    with open(LAST_POST_FILE, "w", encoding="utf-8") as f:
        f.write(str(time.time()))


def mostrar_previa(titulo, dados):
    print(f"=== PRÉVIA ({titulo}) — nada foi enviado ===")
    imprimir(dados)
    print("\nMostre esta prévia ao usuário. Só depois do 'pode publicar' dele, rode de novo com --confirmar.")


def enviar_arquivo(upload_url, caminho, chunk, total):
    if urllib.parse.urlparse(upload_url).scheme != "https":
        erro("upload_url recebida não é https; envio cancelado.")
    tamanho = os.path.getsize(caminho)
    with open(caminho, "rb") as f:
        for i in range(total):
            inicio = i * chunk
            fim = tamanho - 1 if i == total - 1 else inicio + chunk - 1
            f.seek(inicio)
            parte = f.read(fim - inicio + 1)
            cab = {"Content-Type": "video/mp4", "Content-Length": str(len(parte)),
                   "Content-Range": f"bytes {inicio}-{fim}/{tamanho}"}
            requisicao("PUT", upload_url, bruto=parte, cabecalhos=cab)
            print(f"parte {i + 1}/{total} enviada", file=sys.stderr)


def cmd_publicar_video(a):
    legenda = montar_legenda(a.legenda or "", a.hashtags)
    if len(legenda) > LEGENDA_MAX:
        erro(f"legenda com {len(legenda)} caracteres; o limite é {LEGENDA_MAX}.")
    if bool(a.arquivo) == bool(a.url):
        erro("informe --arquivo (envio do arquivo) OU --url (o TikTok baixa de um domínio verificado).")
    if a.arquivo:
        if not os.path.isfile(a.arquivo):
            erro(f"arquivo não encontrado: {a.arquivo}")
        tamanho = os.path.getsize(a.arquivo)
        chunk, total = plano_partes(tamanho, a.chunk_mb * MB if a.chunk_mb else None)
        fonte = {"source": "FILE_UPLOAD", "video_size": tamanho, "chunk_size": chunk,
                 "total_chunk_count": total}
    else:
        fonte = {"source": "PULL_FROM_URL", "video_url": a.url}

    if a.modo == "rascunho":
        endpoint = f"{API}/post/publish/inbox/video/init/"
        corpo = {"source_info": fonte}
        aviso = ("Modo rascunho: o vídeo vai para a caixa de entrada do app do TikTok; o usuário "
                 "edita a legenda e publica pelo app. A legenda abaixo é só sugestão.")
    else:
        if not a.privacidade:
            erro("no modo direto, --privacidade é obrigatório e deve ser uma das opções que o comando "
                 "'criador' devolve (privacy_level_options). Pergunte ao usuário qual usar.")
        endpoint = f"{API}/post/publish/video/init/"
        post_info = {"title": legenda, "privacy_level": a.privacidade,
                     "disable_comment": a.sem_comentarios, "disable_duet": a.sem_dueto,
                     "disable_stitch": a.sem_costura}
        if a.capa_ms is not None:
            post_info["video_cover_timestamp_ms"] = a.capa_ms
        if a.conteudo_marca:
            post_info["brand_content_toggle"] = True
        if a.marca_propria:
            post_info["brand_organic_toggle"] = True
        corpo = {"post_info": post_info, "source_info": fonte}
        aviso = "Modo direto: o vídeo será publicado na conta com a privacidade escolhida."

    if not a.confirmar:
        mostrar_previa("publicar-video", {"aviso": aviso, "legenda_sugerida": legenda,
                                          "endpoint": endpoint, "corpo": corpo})
        return
    respeitar_ritmo(a.intervalo_min)
    dados = checar_erro_api(requisicao("POST", endpoint, corpo=corpo, token=token_acesso()))
    if a.arquivo:
        if not dados.get("upload_url"):
            erro(f"a API não devolveu upload_url: {dados}")
        enviar_arquivo(dados["upload_url"], a.arquivo, fonte["chunk_size"], fonte["total_chunk_count"])
    marcar_post()
    print(f"publish_id: {dados.get('publish_id')}")
    print("Acompanhe com: python3 tiktok_api.py status --publish-id <id>")


def cmd_publicar_foto(a):
    if not a.url:
        erro("informe ao menos uma --url de imagem (o TikTok só puxa fotos de URL em domínio verificado).")
    modo = "MEDIA_UPLOAD" if a.modo == "rascunho" else "DIRECT_POST"
    descricao = montar_legenda(a.descricao or "", a.hashtags)
    post_info = {"title": (a.titulo or "")[:90], "description": descricao,
                 "disable_comment": a.sem_comentarios, "auto_add_music": a.musica_auto}
    if modo == "DIRECT_POST":
        if not a.privacidade:
            erro("no modo direto, --privacidade é obrigatório (use uma das opções do comando 'criador').")
        post_info["privacy_level"] = a.privacidade
    corpo = {"post_info": post_info,
             "source_info": {"source": "PULL_FROM_URL", "photo_cover_index": a.capa,
                             "photo_images": a.url},
             "post_mode": modo, "media_type": "PHOTO"}
    endpoint = f"{API}/post/publish/content/init/"
    if not a.confirmar:
        mostrar_previa("publicar-foto", {"endpoint": endpoint, "corpo": corpo})
        return
    respeitar_ritmo(a.intervalo_min)
    dados = checar_erro_api(requisicao("POST", endpoint, corpo=corpo, token=token_acesso()))
    marcar_post()
    print(f"publish_id: {dados.get('publish_id')}")


def cmd_status(a):
    imprimir(checar_erro_api(requisicao("POST", f"{API}/post/publish/status/fetch/",
                                        corpo={"publish_id": a.publish_id}, token=token_acesso())))


def cmd_legenda(a):
    legenda = montar_legenda(a.texto, a.hashtags)
    imprimir({"legenda": legenda, "caracteres": len(legenda), "limite": LEGENDA_MAX,
              "ok": len(legenda) <= LEGENDA_MAX,
              "hashtags": [p for p in legenda.split() if p.startswith("#")]})


# ---------------------------------------------------------------- CLI

def main(argv=None):
    p = argparse.ArgumentParser(
        prog="tiktok_api.py",
        description="APIs oficiais do TikTok (Login Kit, Display API, Content Posting API). "
                    "Credenciais só por variável de ambiente; publicar exige --confirmar.")
    sub = p.add_subparsers(dest="comando", required=True)

    s = sub.add_parser("auth-url", help="gera o link de autorização OAuth (Login Kit)")
    s.add_argument("--redirect-uri", required=True, help="URI de retorno cadastrada no app")
    s.add_argument("--escopos", default=ESCOPOS_PADRAO, help="escopos separados por vírgula")
    s.add_argument("--pkce", action="store_true", help="incluir PKCE (apps desktop/mobile)")
    s.add_argument("--pkce-formato", choices=["base64url", "hex"], default="base64url",
                   help="codificação do code_challenge (conferir na documentação do seu tipo de app)")
    s.set_defaults(func=cmd_auth_url)

    s = sub.add_parser("trocar-codigo", help="troca o code por tokens (rode no SEU terminal)")
    s.add_argument("--redirect-uri", default="", help="mesma URI usada no auth-url (padrão: a salva)")
    s.set_defaults(func=cmd_trocar_codigo)

    s = sub.add_parser("renovar", help="renova o access_token com o refresh_token")
    s.set_defaults(func=cmd_renovar)

    s = sub.add_parser("perfil", help="dados do perfil (user/info)")
    s.add_argument("--campos", default=CAMPOS_PERFIL)
    s.set_defaults(func=cmd_perfil)

    s = sub.add_parser("videos", help="lista os vídeos do usuário (video/list)")
    s.add_argument("--quantidade", type=int, default=20, help="máx. 20 por página")
    s.add_argument("--cursor", type=int)
    s.add_argument("--campos", default=CAMPOS_VIDEO)
    s.set_defaults(func=cmd_videos)

    s = sub.add_parser("criador", help="consulta creator_info (obrigatório antes de publicar direto)")
    s.set_defaults(func=cmd_criador)

    def comuns_publicacao(sp):
        sp.add_argument("--modo", choices=["direto", "rascunho"], default="rascunho",
                        help="rascunho = vai para a caixa de entrada do app (padrão, mais seguro)")
        sp.add_argument("--privacidade",
                        help="PUBLIC_TO_EVERYONE, MUTUAL_FOLLOW_FRIENDS, FOLLOWER_OF_CREATOR ou SELF_ONLY "
                             "(use o que 'criador' listar)")
        sp.add_argument("--hashtags", nargs="*", default=[], help="ex.: receita 'cafe da manha'")
        sp.add_argument("--sem-comentarios", action="store_true")
        sp.add_argument("--intervalo-min", type=int, default=10,
                        help="intervalo mínimo entre publicações, em minutos (padrão 10)")
        sp.add_argument("--confirmar", action="store_true",
                        help="envia de verdade. Sem isto, só mostra a prévia.")

    s = sub.add_parser("publicar-video", help="publica vídeo (direto) ou envia como rascunho")
    s.add_argument("--arquivo", help="caminho do .mp4 local")
    s.add_argument("--url", help="URL pública do vídeo em domínio verificado no app")
    s.add_argument("--legenda", default="")
    s.add_argument("--sem-dueto", action="store_true")
    s.add_argument("--sem-costura", action="store_true", help="desativa Stitch")
    s.add_argument("--capa-ms", type=int, help="momento do vídeo (ms) usado como capa")
    s.add_argument("--chunk-mb", type=int, help="tamanho da parte em MB (5 a 64)")
    s.add_argument("--conteudo-marca", action="store_true", help="conteúdo pago de terceiros (branded)")
    s.add_argument("--marca-propria", action="store_true", help="promove o próprio negócio")
    comuns_publicacao(s)
    s.set_defaults(func=cmd_publicar_video)

    s = sub.add_parser("publicar-foto", help="publica carrossel de fotos (direto) ou rascunho")
    s.add_argument("--url", action="append", default=[], help="URL de imagem (repita para várias)")
    s.add_argument("--titulo", default="", help="título curto (até 90 caracteres)")
    s.add_argument("--descricao", default="")
    s.add_argument("--capa", type=int, default=0, help="índice da foto de capa")
    s.add_argument("--musica-auto", action="store_true", help="auto_add_music")
    comuns_publicacao(s)
    s.set_defaults(func=cmd_publicar_foto)

    s = sub.add_parser("status", help="status de uma publicação (publish/status/fetch)")
    s.add_argument("--publish-id", required=True)
    s.set_defaults(func=cmd_status)

    s = sub.add_parser("legenda", help="(offline) monta legenda + hashtags e confere o tamanho")
    s.add_argument("--texto", default="")
    s.add_argument("--hashtags", nargs="*", default=[])
    s.set_defaults(func=cmd_legenda)

    a = p.parse_args(argv)
    a.func(a)


if __name__ == "__main__":
    main()

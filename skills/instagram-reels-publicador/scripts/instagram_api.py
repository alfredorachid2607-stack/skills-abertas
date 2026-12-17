#!/usr/bin/env python3
"""Publica Reels, foto e carrossel pela Instagram Graph API (content publishing).

Fluxo oficial: criar container (POST /{ig-user-id}/media) -> esperar status_code FINISHED
-> publicar (POST /{ig-user-id}/media_publish). Só biblioteca padrão.

Variáveis de ambiente:
  IG_ACCESS_TOKEN   token com permissão de publicação (nunca no chat)
  IG_USER_ID        ID da conta profissional do Instagram
  IG_GRAPH_HOST     graph.facebook.com (login do Facebook, padrão) ou graph.instagram.com
                    (Instagram API com login do Instagram)
  IG_GRAPH_VERSION  versão da API, ex. v23.0 (conferir a versão atual na documentação)

Nada é publicado sem --confirmar. Sem ele, o comando só mostra a prévia.
"""

import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

LEGENDA_MAX = 2200
HASHTAGS_MAX = 30
MENCOES_MAX = 20
HOSTS_PERMITIDOS = {"graph.facebook.com", "graph.instagram.com"}
CARROSSEL_MAX = 10  # conferir na documentação: o app aceita mais, a API pode aceitar outro número


def erro(msg, codigo=1):
    print(f"ERRO: {msg}", file=sys.stderr)
    sys.exit(codigo)


def cfg():
    token = os.environ.get("IG_ACCESS_TOKEN", "").strip()
    uid = os.environ.get("IG_USER_ID", "").strip()
    if not token or not uid:
        erro("defina IG_ACCESS_TOKEN e IG_USER_ID nas configurações do ambiente (não cole no chat).")
    host = os.environ.get("IG_GRAPH_HOST", "graph.facebook.com").strip()
    if host not in HOSTS_PERMITIDOS:
        erro(f"IG_GRAPH_HOST deve ser um de {sorted(HOSTS_PERMITIDOS)}: o token só vai para a Meta.")
    versao = os.environ.get("IG_GRAPH_VERSION", "v23.0").strip()
    if not re.fullmatch(r"v\d+\.\d+", versao):
        erro("IG_GRAPH_VERSION deve ter o formato vNN.N (ex.: v23.0).")
    validar_id(uid, "IG_USER_ID")
    return token, uid, f"https://{host}/{versao}"


def validar_id(valor, nome="id"):
    if not re.fullmatch(r"\d{1,40}", valor or ""):
        erro(f"{nome} inválido: deve conter só dígitos.")
    return valor


def chamar(metodo, caminho, params=None):
    token, _, base = cfg()
    url = f"{base}/{caminho.lstrip('/')}"
    data = None
    headers = {"Authorization": f"Bearer {token}"}
    if metodo == "GET" and params:
        url += "?" + urllib.parse.urlencode(params)
    elif params:
        data = urllib.parse.urlencode(params).encode()
        headers["Content-Type"] = "application/x-www-form-urlencoded"
    req = urllib.request.Request(url, data=data, method=metodo, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        try:
            info = json.loads(e.read().decode("utf-8")).get("error", {})
        except ValueError:
            info = {}
        erro(f"HTTP {e.code}: {info.get('message', '')} (code {info.get('code')}, "
             f"subcode {info.get('error_subcode')}, fbtrace {info.get('fbtrace_id')})")
    except urllib.error.URLError as e:
        erro(f"falha de rede: {e.reason}")


def validar_legenda(legenda):
    problemas = []
    if len(legenda) > LEGENDA_MAX:
        problemas.append(f"legenda com {len(legenda)} caracteres (máx. {LEGENDA_MAX})")
    tags = re.findall(r"#\w+", legenda)
    if len(tags) > HASHTAGS_MAX:
        problemas.append(f"{len(tags)} hashtags (máx. {HASHTAGS_MAX})")
    mencoes = re.findall(r"@[\w.]+", legenda)
    if len(mencoes) > MENCOES_MAX:
        problemas.append(f"{len(mencoes)} menções (máx. {MENCOES_MAX})")
    return {"caracteres": len(legenda), "hashtags": len(tags), "mencoes": len(mencoes),
            "ok": not problemas, "problemas": problemas}


def checar_legenda_ou_sair(legenda):
    v = validar_legenda(legenda)
    if not v["ok"]:
        erro("; ".join(v["problemas"]))


def checar_url(u):
    if not u.lower().startswith("https://"):
        erro(f"a mídia precisa estar numa URL pública https (o Instagram baixa de lá): {u}")


def esperar(container_id, tentativas=30, intervalo=10):
    for i in range(tentativas):
        info = chamar("GET", container_id, {"fields": "status_code,status"})
        codigo = info.get("status_code")
        print(f"[{i + 1}] container {container_id}: {codigo}", file=sys.stderr)
        if codigo == "FINISHED":
            return info
        if codigo in ("ERROR", "EXPIRED"):
            erro(f"container {codigo}: {info.get('status', '')}")
        time.sleep(intervalo)
    erro("o processamento demorou demais; consulte depois com 'status' e publique com 'publicar'.")


def publicar(creation_id):
    _, uid, _ = cfg()
    r = chamar("POST", f"{uid}/media_publish", {"creation_id": creation_id})
    print(json.dumps({"publicado": True, "media_id": r.get("id")}, indent=2))
    print("Confira o link com: instagram_api.py midia --id <media_id>", file=sys.stderr)


def previa(titulo, dados):
    print(f"=== PRÉVIA ({titulo}) — nada foi enviado ===")
    print(json.dumps(dados, ensure_ascii=False, indent=2))
    print("\nMostre ao usuário. Só depois do 'pode publicar', rode de novo com --confirmar.")


def cmd_conta(_a):
    _, uid, _ = cfg()
    print(json.dumps(chamar("GET", uid, {"fields": "id,username,name,media_count,followers_count"}),
                     ensure_ascii=False, indent=2))


def cmd_limite(_a):
    _, uid, _ = cfg()
    print(json.dumps(chamar("GET", f"{uid}/content_publishing_limit",
                            {"fields": "config,quota_usage"}), indent=2))


def cmd_reels(a):
    checar_url(a.video_url)
    checar_legenda_ou_sair(a.legenda)
    params = {"media_type": "REELS", "video_url": a.video_url, "caption": a.legenda,
              "share_to_feed": "true" if not a.so_aba_reels else "false"}
    if a.capa_url:
        checar_url(a.capa_url)
        params["cover_url"] = a.capa_url
    if a.capa_ms is not None:
        params["thumb_offset"] = str(a.capa_ms)
    if not a.confirmar:
        previa("reels", params)
        return
    _, uid, _ = cfg()
    cid = chamar("POST", f"{uid}/media", params)["id"]
    esperar(cid)
    publicar(cid)


def cmd_foto(a):
    checar_url(a.imagem_url)
    checar_legenda_ou_sair(a.legenda)
    params = {"image_url": a.imagem_url, "caption": a.legenda}
    if not a.confirmar:
        previa("foto", params)
        return
    _, uid, _ = cfg()
    cid = chamar("POST", f"{uid}/media", params)["id"]
    esperar(cid, intervalo=3)
    publicar(cid)


def itens_carrossel(imagens, videos):
    itens = [{"image_url": u, "is_carousel_item": "true"} for u in imagens]
    itens += [{"media_type": "VIDEO", "video_url": u, "is_carousel_item": "true"} for u in videos]
    return itens


def cmd_carrossel(a):
    itens = itens_carrossel(a.imagem, a.video)
    if not 2 <= len(itens) <= CARROSSEL_MAX:
        erro(f"carrossel precisa de 2 a {CARROSSEL_MAX} itens (recebi {len(itens)}).")
    for it in itens:
        checar_url(it.get("image_url") or it.get("video_url"))
    checar_legenda_ou_sair(a.legenda)
    if not a.confirmar:
        previa("carrossel", {"itens": itens, "legenda": a.legenda})
        return
    _, uid, _ = cfg()
    filhos = []
    for it in itens:
        cid = chamar("POST", f"{uid}/media", it)["id"]
        esperar(cid, intervalo=5 if "video_url" in it else 3)
        filhos.append(cid)
    pai = chamar("POST", f"{uid}/media", {"media_type": "CAROUSEL", "children": ",".join(filhos),
                                          "caption": a.legenda})["id"]
    esperar(pai, intervalo=3)
    publicar(pai)


def cmd_status(a):
    print(json.dumps(chamar("GET", validar_id(a.id), {"fields": "status_code,status"}), indent=2))


def cmd_publicar(a):
    if not a.confirmar:
        erro("publicar exige --confirmar (depois do 'sim' do usuário).")
    publicar(validar_id(a.creation_id, "creation-id"))


def cmd_midia(a):
    print(json.dumps(chamar("GET", validar_id(a.id), {"fields": "id,media_type,permalink,timestamp,caption,"
                                                    "like_count,comments_count"}),
                     ensure_ascii=False, indent=2))


def cmd_legenda(a):
    print(json.dumps(validar_legenda(a.texto), ensure_ascii=False, indent=2))


def main(argv=None):
    p = argparse.ArgumentParser(prog="instagram_api.py",
                                description="Instagram Graph API: Reels, foto e carrossel (container -> publish).")
    sub = p.add_subparsers(dest="comando", required=True)
    sub.add_parser("conta", help="dados da conta profissional").set_defaults(func=cmd_conta)
    sub.add_parser("limite", help="uso da cota de publicação nas últimas 24 h").set_defaults(func=cmd_limite)

    s = sub.add_parser("reels", help="publica um Reels a partir de uma URL pública de vídeo")
    s.add_argument("--video-url", required=True)
    s.add_argument("--legenda", default="")
    s.add_argument("--capa-url", help="imagem de capa (https)")
    s.add_argument("--capa-ms", type=int, help="momento do vídeo usado como capa (ms)")
    s.add_argument("--so-aba-reels", action="store_true", help="não mostrar também no feed")
    s.add_argument("--confirmar", action="store_true")
    s.set_defaults(func=cmd_reels)

    s = sub.add_parser("foto", help="publica uma foto (JPEG em URL pública)")
    s.add_argument("--imagem-url", required=True)
    s.add_argument("--legenda", default="")
    s.add_argument("--confirmar", action="store_true")
    s.set_defaults(func=cmd_foto)

    s = sub.add_parser("carrossel", help="publica carrossel de imagens e/ou vídeos")
    s.add_argument("--imagem", action="append", default=[], help="URL de imagem (repita)")
    s.add_argument("--video", action="append", default=[], help="URL de vídeo (repita)")
    s.add_argument("--legenda", default="")
    s.add_argument("--confirmar", action="store_true")
    s.set_defaults(func=cmd_carrossel)

    s = sub.add_parser("status", help="status_code de um container")
    s.add_argument("--id", required=True)
    s.set_defaults(func=cmd_status)

    s = sub.add_parser("publicar", help="publica um container já FINISHED")
    s.add_argument("--creation-id", required=True)
    s.add_argument("--confirmar", action="store_true")
    s.set_defaults(func=cmd_publicar)

    s = sub.add_parser("midia", help="link e números de uma mídia publicada")
    s.add_argument("--id", required=True)
    s.set_defaults(func=cmd_midia)

    s = sub.add_parser("legenda", help="(offline) confere tamanho, hashtags e menções")
    s.add_argument("--texto", required=True)
    s.set_defaults(func=cmd_legenda)

    a = p.parse_args(argv)
    a.func(a)


if __name__ == "__main__":
    main()

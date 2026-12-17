#!/usr/bin/env python3
"""Modo navegador do tiktok-total (alternativo, use só quando a API oficial não cobre a tarefa).

Roda NO COMPUTADOR DO USUÁRIO, com janela visível e perfil persistente do navegador.
O usuário faz login UMA vez com as próprias mãos (comando `entrar`); este script nunca
lê, pede, digita nem guarda senha, e nunca clica em "Publicar": ele prepara a tela e
para, para a pessoa revisar e clicar.

Aviso: automatizar o site do TikTok fora da API oficial pode violar os Termos de Serviço
e levar a bloqueio da conta. Use com moderação e por sua conta e risco.

Requisito (instalado pelo próprio usuário, fora desta skill):
    pip install playwright && python -m playwright install chromium
"""

import argparse
import os
import random
import sys
import time

PERFIL_DIR = os.environ.get(
    "TIKTOK_NAVEGADOR_DIR",
    os.path.join(os.path.expanduser("~"), ".config", "tiktok-total", "navegador"))
URL_UPLOAD = "https://www.tiktok.com/tiktokstudio/upload"
URL_TENDENCIAS = ("https://ads.tiktok.com/business/creativecenter/inspiration/popular/"
                  "hashtag/pc/pt")


def pausa(minimo=1.5, maximo=4.0):
    """Pausas humanas entre ações: reduz carga e risco de bloqueio."""
    time.sleep(random.uniform(minimo, maximo))


def abrir_contexto():
    try:
        from playwright.sync_api import sync_playwright  # import tardio: só o modo navegador precisa
    except ImportError:
        print("Playwright não está instalado. No SEU computador, rode:\n"
              "  pip install playwright && python -m playwright install chromium", file=sys.stderr)
        sys.exit(2)
    os.makedirs(PERFIL_DIR, exist_ok=True)
    pw = sync_playwright().start()
    ctx = pw.chromium.launch_persistent_context(PERFIL_DIR, headless=False,
                                                locale="pt-BR", viewport={"width": 1280, "height": 860})
    return pw, ctx


def esperar_fechar(ctx, mensagem):
    print(mensagem)
    try:
        while ctx.pages:
            time.sleep(1)
    except KeyboardInterrupt:
        pass


def cmd_entrar(_a):
    pw, ctx = abrir_contexto()
    pagina = ctx.pages[0] if ctx.pages else ctx.new_page()
    pagina.goto("https://www.tiktok.com/login", wait_until="domcontentloaded")
    esperar_fechar(ctx, "Faça login na janela com as SUAS mãos (o script não toca na senha).\n"
                        "Quando terminar, feche a janela. A sessão fica salva em " + PERFIL_DIR)
    ctx.close()
    pw.stop()


def cmd_perfil(a):
    usuario = a.usuario.lstrip("@")
    pw, ctx = abrir_contexto()
    pagina = ctx.pages[0] if ctx.pages else ctx.new_page()
    pagina.goto(f"https://www.tiktok.com/@{usuario}", wait_until="domcontentloaded")
    pausa(3, 5)
    dados = {"usuario": usuario}
    # Seletores públicos do site; podem mudar sem aviso.
    for chave, seletor in {"seguidores": '[data-e2e="followers-count"]',
                           "seguindo": '[data-e2e="following-count"]',
                           "curtidas": '[data-e2e="likes-count"]',
                           "bio": '[data-e2e="user-bio"]'}.items():
        el = pagina.query_selector(seletor)
        dados[chave] = el.inner_text().strip() if el else None
    for k, v in dados.items():
        print(f"{k}: {v}")
    if all(dados[k] is None for k in ("seguidores", "seguindo", "curtidas")):
        print("(não achei os números: o layout mudou ou a página pediu verificação)", file=sys.stderr)
    ctx.close()
    pw.stop()


def cmd_preparar_post(a):
    if not os.path.isfile(a.arquivo):
        print(f"arquivo não encontrado: {a.arquivo}", file=sys.stderr)
        sys.exit(1)
    pw, ctx = abrir_contexto()
    pagina = ctx.pages[0] if ctx.pages else ctx.new_page()
    pagina.goto(URL_UPLOAD, wait_until="domcontentloaded")
    pausa(3, 6)
    campo_arquivo = pagina.query_selector('input[type="file"]')
    if not campo_arquivo:
        esperar_fechar(ctx, "Não achei o campo de envio (você está logado?). Envie o arquivo à mão "
                            "e feche a janela ao terminar.")
    else:
        campo_arquivo.set_input_files(os.path.abspath(a.arquivo))
        pausa(6, 10)
        if a.legenda:
            editor = pagina.query_selector('div[contenteditable="true"]')
            if editor:
                editor.click()
                pagina.keyboard.press("Control+A")
                pagina.keyboard.press("Delete")
                pagina.keyboard.type(a.legenda, delay=random.randint(25, 60))
            else:
                print("Não achei o campo de legenda; cole a legenda à mão.", file=sys.stderr)
        esperar_fechar(ctx, "Pronto para revisão. CONFIRA vídeo, legenda e privacidade e clique em "
                            "Publicar (ou Salvar rascunho) VOCÊ MESMO. Depois feche a janela.")
    ctx.close()
    pw.stop()


def cmd_tendencias(a):
    pw, ctx = abrir_contexto()
    pagina = ctx.pages[0] if ctx.pages else ctx.new_page()
    pagina.goto(a.url, wait_until="domcontentloaded")
    pausa(5, 8)
    texto = pagina.inner_text("body")
    with open(a.saida, "w", encoding="utf-8") as f:
        f.write(texto)
    print(f"Texto visível salvo em {a.saida} ({len(texto)} caracteres). Leia e resuma as hashtags.")
    ctx.close()
    pw.stop()


def main(argv=None):
    p = argparse.ArgumentParser(
        prog="navegador_tiktok.py",
        description="Modo navegador (alternativo) do tiktok-total. Roda no computador do usuário, "
                    "janela visível, login manual, nunca clica em Publicar. Pode violar os Termos do "
                    "TikTok: prefira a API oficial.")
    sub = p.add_subparsers(dest="comando", required=True)
    s = sub.add_parser("entrar", help="abre o navegador para o usuário fazer login à mão (uma vez)")
    s.set_defaults(func=cmd_entrar)
    s = sub.add_parser("perfil", help="lê números públicos de um perfil")
    s.add_argument("--usuario", required=True, help="@usuario")
    s.set_defaults(func=cmd_perfil)
    s = sub.add_parser("preparar-post", help="anexa o vídeo e a legenda e PARA para revisão humana")
    s.add_argument("--arquivo", required=True)
    s.add_argument("--legenda", default="")
    s.set_defaults(func=cmd_preparar_post)
    s = sub.add_parser("tendencias", help="abre o Creative Center e salva o texto visível")
    s.add_argument("--url", default=URL_TENDENCIAS)
    s.add_argument("--saida", default="tendencias_tiktok.txt")
    s.set_defaults(func=cmd_tendencias)
    a = p.parse_args(argv)
    a.func(a)


if __name__ == "__main__":
    main()

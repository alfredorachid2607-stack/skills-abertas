---
name: video-em-destaque
description: Coloca um vídeo leve em destaque num site de negócio local - pôster local, muted + playsinline + loop, nenhum byte baixado até ele chegar perto da tela, toca só com 40% visível e pausa ao sair, botões próprios de pausar e ligar som (48px), legenda em .vtt, versão em texto, alternativa parada para movimento reduzido e economia de dados, WebM + MP4 comprimidos e nada de embed ou link para perfil de outro negócio. Use sempre que um site tiver ou precisar de vídeo de fundo, vídeo institucional, tour do espaço, reels no site, vídeo de depoimento ou embed de Instagram/TikTok/YouTube, ou quando o site estiver pesado por causa de vídeo.
license: MIT
---

# Vídeo em destaque (leve e acessível)

Um vídeo curto do lugar, do serviço sendo feito ou de quem atende convence mais que foto, mas é o jeito mais fácil de deixar um site de negócio local pesado (dois MP4 de 18 MB, embeds de redes sociais com cookies de terceiros) e irritante (som do nada, vídeo que não para). Esta skill traz o vídeo com custo quase zero até a pessoa chegar nele.

Exemplo funcionando: `exemplo/index.html` com `exemplo/midia/` (WebM de 60 KB, MP4 de 120 KB, pôster de 7 KB e legendas).

## Regras, e por quê

1. **Nada de vídeo antes da hora.** `<video preload="none" poster="…">` com as fontes em `data-src`. Um `IntersectionObserver` com `rootMargin: "300px"` troca `data-src` por `src` e chama `load()` quando falta pouco para aparecer. Até lá só o pôster (leve, local) é baixado.
2. **Toca sozinho só se puder:** `muted` + `playsinline` (sem isso o iPhone abre em tela cheia), outro observer com `threshold: .4` chama `play()` quando 40% está visível e `pause()` quando sai; `visibilitychange` pausa com a aba em segundo plano. `play()` devolve uma promessa: com `try/catch`, se o navegador bloquear, fica o pôster com o botão.
3. **Sem autoplay** com `prefers-reduced-motion: reduce` ou economia de dados (`navigator.connection.saveData` ou rede 2G): o vídeo nem baixa; aparece o pôster com um botão grande "Assistir (8 segundos)".
4. **Quem pausou manda.** Depois de pausar, rolar para fora e voltar não dá play de novo (`pausadoPelaPessoa`). Vídeo que se move por mais de 5 s precisa de controle de pausa visível (WCAG 2.2.2).
5. **Som só por escolha**, num botão com `aria-pressed` ("Ligar som"); ao ligar, o vídeo recomeça do início. Se o vídeo não tem áudio útil, esconda o botão (`temSom: false`).
6. **Legenda e versão em texto:** `<track kind="captions" srclang="pt-BR" src="legendas.vtt" default>` no servidor, e um `<details>` "O que aparece no vídeo" ligado por `aria-describedby`. Quem não pode ou não quer ver o vídeo recebe a mesma informação.
   - Aberto direto do disco (`file://`), o navegador bloqueia o `.vtt` e gera erro de console; o exemplo cria o `<track>` só em http(s) e, no disco, lê as mesmas legendas de um `<script type="text/vtt">` com `addTextTrack` + `VTTCue`.
7. **Erro de carregamento sem falso alarme:** escute `error` só no **último** `<source>` e só **depois** de pôr o `src` (um `<source>` ainda sem `src` dispara `error` na carga da página; e a primeira fonte pode só não ser suportada).
8. **Arquivo certo:** WebM (VP9 + Opus) primeiro e MP4 (H.264 + AAC, `+faststart`) depois; 720p ou menos, 6–20 s, idealmente abaixo de 2–3 MB no total. Comandos em `referencias/compressao.md`.
9. **Sem embed e sem perfil alheio.** Iframe de Instagram/TikTok/YouTube pesa centenas de KB a vários MB, põe cookies de terceiros e pode quebrar sem aviso. Use o vídeo local com pôster e, se quiser, um link "Mais vídeos no perfil" para o perfil **do próprio cliente** (`perfilVideos` vazio = sem link). Nunca aponte para vídeo ou perfil de outro negócio, nem como exemplo.
10. **Layout estável:** `width`/`height` no `<video>` e `aspect-ratio` no palco (16/9 no computador, 4/5 no celular) para o pôster não empurrar a página (CLS).
11. **Controles no topo do vídeo**, porque a legenda fica embaixo; alvos de 48px; `[hidden]{display:none!important}` para classes com `display:flex` não reexibirem o que está escondido.

## Como aplicar

1. Comprima o vídeo do cliente (WebM + MP4 + pôster) com os comandos da referência.
2. Escreva a legenda `.vtt` e a descrição em texto (mesmo sem falas: descreva o que aparece).
3. Copie o HTML do palco, o CSS e o script do exemplo; troque os caminhos em `data-src` e o `poster`.
4. Ponha um CTA de WhatsApp logo abaixo do vídeo, com mensagem que cita o vídeo ("Vi o vídeo no site e quero conhecer pessoalmente").

## Checagem antes de entregar

- Abrindo a página no topo, nenhuma requisição de `.webm`/`.mp4` (só o pôster).
- Ao chegar no vídeo: carrega, toca mudo, legenda aparece; ao sair, pausa.
- Pausar e voltar não dá play sozinho; o botão de som alterna `aria-pressed`.
- Com movimento reduzido: não baixa nem toca até o clique.
- 390px sem rolagem lateral; sem erro de console; nenhum link para perfil que não seja do cliente.

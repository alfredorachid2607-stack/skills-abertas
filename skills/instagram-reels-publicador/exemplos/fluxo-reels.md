# Exemplo: publicar um Reels com confirmação

**Usuário:** sobe esse reels da reforma (https://cdn.exemplo.com/reforma.mp4) com uma legenda boa

**Claude:**
1. `python3 scripts/instagram_api.py limite` → `quota_usage: 3` nas últimas 24 h.
2. Escreve a legenda e confere:
   ```bash
   python3 scripts/instagram_api.py legenda --texto "Cozinha nova em 5 dias 👀 Arrasta até o fim pra ver o antes. #reforma #cozinhaplanejada #antesedepois"
   ```
3. Prévia:
   ```bash
   python3 scripts/instagram_api.py reels --video-url https://cdn.exemplo.com/reforma.mp4 \
     --legenda "Cozinha nova em 5 dias 👀 Arrasta até o fim pra ver o antes. #reforma #cozinhaplanejada #antesedepois" \
     --capa-ms 2000
   ```
4. Pergunta: "Vai para a aba Reels e para o feed, capa no segundo 2, legenda acima. Posso publicar?"
5. Usuário: "pode". Claude roda com `--confirmar`, espera `FINISHED`, publica e devolve o `permalink`.

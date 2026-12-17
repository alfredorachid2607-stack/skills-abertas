# Exemplo: do pedido à publicação

**Usuário:** posta o video `receita.mp4` no tiktok com uma legenda boa sobre frango assado

**Claude:**
1. Roda `python3 scripts/tiktok_api.py criador` e vê que a conta permite
   `PUBLIC_TO_EVERYONE`, `FOLLOWER_OF_CREATOR` e `SELF_ONLY`, duração máxima de 600 s.
2. Monta a legenda:
   ```bash
   python3 scripts/tiktok_api.py legenda \
     --texto "O segredo do frango assado que fica crocante por fora e suculento por dentro 🍗" \
     --hashtags receita frangoassado cozinhacaseira
   ```
3. Gera a prévia:
   ```bash
   python3 scripts/tiktok_api.py publicar-video --modo direto --arquivo receita.mp4 \
     --legenda "O segredo do frango assado que fica crocante por fora e suculento por dentro 🍗" \
     --hashtags receita frangoassado cozinhacaseira --privacidade PUBLIC_TO_EVERYONE
   ```
4. Responde ao usuário:
   > Prévia pronta: `receita.mp4` (38 MB, uma parte), legenda de 112 caracteres com
   > #receita #frangoassado #cozinhacaseira, visível para todos, comentários/dueto/stitch liberados.
   > Posso publicar?
5. Usuário: "pode".
6. Roda o mesmo comando com `--confirmar`, recebe o `publish_id` e consulta `status` até
   `PUBLISH_COMPLETE`.

# Exemplo: relatório rápido

```bash
python3 scripts/tiktok_api.py videos --quantidade 20
```
Resposta ao usuário (resumo): "Nos últimos 20 vídeos: média de 4,1 mil views; o melhor foi o de
14/12 (22 mil views, engajamento 9,3 %). Vídeos postados entre 18 h e 20 h tiveram o dobro de views
dos postados de manhã."

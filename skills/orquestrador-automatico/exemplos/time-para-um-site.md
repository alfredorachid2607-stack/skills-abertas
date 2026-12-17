# Exemplo: "cria um site para minha confeitaria"

**Inventário (resumo do que a sessão mostrou + `inventario.py`):**
- skills: design de interface, SEO, verificação antes de concluir
- agentes: uso geral, revisor de código
- MCP: nenhum

**Plano mostrado ao usuário (curto):**
1. Planejar (eu): páginas (início, cardápio, encomendas, contato), WhatsApp como canal de pedido,
   critério de pronto = site responsivo, Lighthouse ≥ 90, formulário funcionando.
2. Construir em paralelo:
   - subagente A: layout e componentes com a skill de design de interface (pasta `src/components/`);
   - subagente B: textos e SEO local com a skill de SEO (arquivo `conteudo/` apenas).
3. Integrar (eu): juntar textos nos componentes, rodar o site.
4. Testar: build + testes + abrir no navegador em tamanho de celular.
5. Revisar: agente revisor de código (independente de quem construiu).

**Linha final para o usuário:**
> Time: planejamento (eu), construção (skill de design + skill de SEO em paralelo), testes (eu), revisão (agente revisor).

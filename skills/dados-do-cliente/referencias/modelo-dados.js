/* =====================================================================
   dados.js — TUDO o que é do cliente mora aqui (e só aqui).
   O motor (app.js) lê este objeto; nenhum texto de negócio fica no HTML/JS.

   Convenções:
   - exemplo: true  → o site mostra a faixa "Site de demonstração · dados de exemplo".
                      Só vire para false quando o cliente conferir TUDO.
   - "TROCAR: ..."  → campo de exemplo que o cliente ainda precisa informar.
   - ""             → campo vazio: o motor esconde o bloco (ou mostra "a preencher").
   - NUNCA ponha número falso (5500000000000, 0000, 99999…) nem registro inventado.
   ===================================================================== */
window.DADOS = {
  exemplo: true,

  negocio: {
    nome: "TROCAR: Nome do negócio",
    nicho: "imobiliaria",                   // usado pelas checagens de vazamento/conformidade
    slogan: "TROCAR: frase curta do que o negócio faz",
    cidade: "TROCAR: Cidade/UF",
    razaoSocial: "",                        // para a política de privacidade
    cnpj: "",
  },

  contato: {
    whatsapp: "",                           // só dígitos com DDI e DDD: 55 + DDD + número (ex.: 55 11 9xxxx-xxxx)
    telefone: "",
    email: "",
    instagram: "",                          // só o @, sem a URL
    saudacao: "Olá! Vim pelo site e",       // início de toda mensagem do WhatsApp
  },

  endereco: {
    rua: "", numero: "", bairro: "", cidade: "", uf: "", cep: "",
    mapa: "",                               // link de "como chegar" (opcional)
  },

  horarios: [
    { dias: "seg a sex", abre: "09:00", fecha: "18:00", exemplo: true },
    { dias: "sáb", abre: "09:00", fecha: "13:00", exemplo: true },
  ],

  // Registro no conselho (skill conformidade-por-nicho). Vazio = "CRECI a preencher".
  registro: { sigla: "CRECI", numero: "", responsavel: "" },

  // Regras do conselho do nicho: o motor obedece, sem if de nicho no código.
  regras: { mostrarPreco: true, depoimentos: true, antesDepois: false },

  servicos: [
    {
      id: "venda",
      nome: "TROCAR: Serviço 1",
      resumo: "TROCAR: uma frase sobre o que a pessoa recebe",
      preco: "",                            // "R$ 1.200" | "" (sem preço)
      apartir: false,                       // true = mostra "a partir de"
      foto: "imagens/servico-1.webp",
      mensagem: "quero saber mais sobre o serviço 1",  // vai para o WhatsApp
      exemplo: true,
    },
  ],

  fotos: {
    hero: "imagens/hero.webp",
    heroRetrato: "imagens/hero-m.webp",     // versão retrato para o celular
    og: "imagens/og.jpg",
    ilustrativas: true,                     // true = mostra "Imagens ilustrativas" uma vez
  },

  depoimentos: [],                          // SÓ reais e autorizados. Vazio = seção some.

  rotulos: {                                // todo texto de interface (sem frase de outro nicho)
    ctaPrincipal: "Ver imóveis",
    ctaWhats: "Falar no WhatsApp",
    fimMensagem: "gostaria de mais informações.",
    faixaExemplo: "Site de demonstração · dados de exemplo",
  },
};

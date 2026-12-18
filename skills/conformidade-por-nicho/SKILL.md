---
name: conformidade-por-nicho
description: Regras de publicidade de conselhos profissionais e de anúncios para sites de negócio local - CRECI/COFECI (imobiliária), CRO/CFO (dentista), CRM/CFM (publicidade médica), CRMV (veterinária), CREFITO/COFFITO (fisioterapia), CRP/CFP (psicologia), OAB Provimento 205/2021 (advocacia), CRN/CFN (nutrição), CREF - e LGPD nos formulários. Nunca inventa número de registro (usa "CRECI a preencher"), tira preço, desconto, depoimento ou antes e depois onde o conselho proíbe, e traz um script que faz o pente-fino no site. Use sempre que for criar ou revisar site de clínica, consultório, escritório de advocacia, imobiliária, corretor, psicólogo, nutricionista, pet shop com veterinário, academia, ou quando a pessoa perguntar "pode colocar preço?", "pode antes e depois?", "o que precisa aparecer no site?", "aviso de privacidade", LGPD, política de privacidade, mesmo sem citar o conselho.
license: MIT
---

# conformidade-por-nicho

Em vários nichos, o conselho profissional decide o que o site pode dizer, e isso muda a direção de arte: um site de psicologia não pode usar preço como chamariz, um de advocacia não fala em honorários nem promete resultado, um de imobiliária precisa mostrar o CRECI. Um site lindo que fere essas regras é um problema para o cliente (processo ético, multa) e para quem fez. E um registro profissional **inventado** à mostra ("CRO-MS 00000") é pior que nenhum: parece real e é falso.

> **Importante:** as regras desta skill são um resumo geral para orientar o desenho. Normas mudam. **Antes de publicar, confira a norma vigente no site do conselho federal** e, se houver dúvida, com o profissional responsável ou um advogado. Diga isso ao usuário quando entregar.

## Regras que valem sempre

1. **Nunca invente número de registro.** Sem o número real, mostre "CRECI a preencher" / "CRP a preencher" na demonstração, ou esconda o campo. Padrão no código: ver a skill `dados-do-cliente` (função `provisorio()`).
2. **Nada de prova inventada**: depoimento, nota, número de clientes, "+500 famílias atendidas" só se forem reais e o cliente confirmar.
3. **Imagem ilustrativa marcada** (banco de imagem, IA, perspectiva, conversa de exemplo).
4. **Sem promessa** ("resultado garantido", "100%", "o melhor da cidade", "perca 10 kg"): o Código de Defesa do Consumidor e quase todos os conselhos proíbem.
5. **LGPD em todo formulário**: pedir só o necessário, dizer para que serve junto do botão, link para a política de privacidade, consentimento de marketing opcional e desmarcado, nenhum dado sensível no contato. Detalhes e trecho pronto: `referencias/lgpd-formularios.md`.

## Por nicho (resumo; detalhes em `referencias/conselhos.md`)

- **Imobiliária / corretor (CRECI)**: CRECI de quem anuncia em todo anúncio (pessoa jurídica com "J"); imóvel só com autorização do proprietário; lançamento com número do registro da incorporação; preço pode, com condomínio/IPTU claros; simulador é estimativa.
- **Odontologia (CRO)**: nome + CRO do responsável técnico; em geral sem preço, desconto, gratuidade e condições de pagamento como chamariz; antes e depois só nas condições da norma; sem promessa.
- **Medicina (CRM, Res. CFM 2.336/2023)**: nome, CRM/UF e RQE ao citar especialidade; sem garantia de resultado e sem sensacionalismo; imagens de pacientes e preço só como a norma vigente permitir.
- **Veterinária (CRMV)**: CRMV do responsável técnico pelos serviços veterinários; sem promessa de cura. Pet shop segue as regras de consumo.
- **Fisioterapia (CREFITO)**: nome + CREFITO; sem promessa, sem antes e depois de paciente, sem preço vil/gratuidade como chamariz.
- **Psicologia (CRP)**: nome, CRP e número; não usar preço como propaganda; não prever resultado; sem sensacionalismo; evitar depoimentos; atendimento on-line com o cadastro exigido pelo CFP.
- **Advocacia (OAB, Provimento 205/2021)**: publicidade informativa e sóbria; nome + OAB (ou registro da sociedade); sem honorários, descontos, gratuidade, promessa, casos ganhos como chamariz, ostentação.
- **Nutrição (CRN)**: nome + CRN; sem antes e depois de pacientes, sem promessa de perda de peso, sem vincular a produto/marca.
- **Educação física (CREF)**: CREF do responsável; sem promessa de resultado físico.
- **Estética**: depende do profissional que executa (médico, dentista, biomédico, farmacêutico, enfermeiro, esteticista); pergunte e aplique o conselho dele.
- **Sem conselho** (restaurante, loja, oficina, energia solar): Código de Defesa do Consumidor; preço e taxas claros; economia de energia sempre como estimativa.

## Como o molde se adapta (sem `if` de nicho no código)

As regras moram no `dados.js` (skill `dados-do-cliente`), e o motor só obedece:

```js
// dados.js (psicologia)
const REGRAS = { mostrarPreco: false, depoimentos: false, antesDepois: false, registro: "CRP" };
const SERVICOS = [{ nome: "Psicoterapia individual", preco: "", apartir: "" }];  // sem preço
```

O motor esconde a seção de preços se `!REGRAS.mostrarPreco`, troca a mensagem do WhatsApp por uma versão sem valores e mostra o registro no rodapé e no contato.

## Checagem

```bash
python3 scripts/checar_conformidade.py pasta-do-site --nicho psicologia
python3 scripts/checar_conformidade.py pasta-do-site --nicho imobiliaria --producao --relatorio conformidade.md
python3 scripts/checar_conformidade.py --listar
```

O script lê HTML (texto visível e strings do JS), `.js`, `.json` e `.md` e aponta: registro de exemplo à mostra (zeros, XXXX, 123456, 9999…), registro do conselho ausente, "a preencher" (falha só com `--producao`), preço/desconto/gratuidade/antes e depois/depoimentos conforme o nicho, promessas arriscadas, formulário sem aviso de privacidade, consentimento pré-marcado e campos de dado sensível. É um pente-fino por palavras: aponta onde olhar; a decisão final é de quem leu a norma. Sai com código 1 se houver falha.

## Ao entregar

Diga ao usuário, em poucas linhas: quais regras do nicho foram aplicadas, o que ficou "a preencher" (registro, responsável técnico, CNPJ, política de privacidade) e o lembrete de conferir a norma vigente do conselho antes de publicar.

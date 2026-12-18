# Paletas e trios de fontes por nicho

Ponto de partida, não uniforme: troque os tons pelo que o produto do cliente mostra (a cor do forno, do couro, da fachada). Todas as 14 paletas abaixo passaram no `scripts/checar_tema.py` (AA nos 9 pares padrão). Se mexer num tom, rode o script de novo.

Como ler: `--metal` é o "metal" do nicho mesmo quando não é metal de verdade (pêssego, mel, cobre-brasa). `--acento-texto` é a versão escura do acento que pode ser usada como **texto** sobre o papel; o metal claro nunca passa como texto no claro.

## Como tirar a paleta do produto (para nicho que não está aqui)

1. Separe 3 fotos reais do produto ou do lugar. Pegue o tom mais escuro (vira `--escuro`, nunca #000), o fundo mais claro (vira `--papel`, nunca #fff) e a cor que "brilha" (vira `--metal`).
2. `--texto` é o escuro um pouco mais claro; `--texto-2` é o escuro clareado até ficar perto de 5:1 no papel.
3. `--metal-claro` e `--metal-creme`: o mesmo matiz do metal, com mais luz e menos saturação.
4. `--acento-texto`: escureça o metal (ou use a segunda cor do produto) até passar 4,5:1 no papel.
5. Rode `python3 scripts/checar_tema.py tema.css --matriz` e ajuste o que falhar.

## Trios de fontes (Google Fonts)

Papéis fixos: `--f-display` = H1 fino gigante + corpo e interface; `--f-titulo` = H2/H3; `--f-sotaque` = **uma** palavra por título, a 1.1em, na cor de destaque. Nunca use a fonte de sotaque em parágrafo, botão ou número.

## Perfumaria · chocolate + ouro

Fontes: display **Jost 200** · título **Cormorant Garamond** · sotaque **Pinyon Script**.

```css
--escuro:#1F1611; --papel:#FAF6F0; --texto:#2B201A; --texto-2:#6E5E52;
--metal:#B48C58; --metal-claro:#DCC195; --metal-creme:#F2E6D2;
--sobre-escuro:#F4EDE3; --sobre-escuro-2:#BDAE9F; --acento-texto:#85643A; --sobre-metal:var(--escuro);
```

## Imobiliária · petróleo + bronze

Fontes: display **Outfit 200** · título **Cormorant Garamond** · sotaque **itálico da própria serifa (sem script)**.

```css
--escuro:#102226; --papel:#F7F4EE; --texto:#1C2A2C; --texto-2:#586668;
--metal:#B5875A; --metal-claro:#D9B58A; --metal-creme:#EFE2D0;
--sobre-escuro:#EEF0EC; --sobre-escuro-2:#A9B5B3; --acento-texto:#8A5F36; --sobre-metal:var(--escuro);
```

## Odontologia · azul-noite + prata perolada

Fontes: display **Plus Jakarta Sans 200** · título **Newsreader** · sotaque **Parisienne**.

```css
--escuro:#14212E; --papel:#F6F8F7; --texto:#1A2733; --texto-2:#546372;
--metal:#A4ABB0; --metal-claro:#D3D8DB; --metal-creme:#ECEFF0;
--sobre-escuro:#EEF2F4; --sobre-escuro-2:#A7B4BF; --acento-texto:#4E6A7E; --sobre-metal:var(--escuro);
```

## Barbearia · grafite oliva + latão

Fontes: display **Jost 200** · título **Playfair Display** · sotaque **Yellowtail**.

```css
--escuro:#1C1D1A; --papel:#F4F1EA; --texto:#22231F; --texto-2:#5E5F57;
--metal:#B39350; --metal-claro:#DCC688; --metal-creme:#EFE6CC;
--sobre-escuro:#EFEDE6; --sobre-escuro-2:#AFAFA4; --acento-texto:#7C6530; --sobre-metal:var(--escuro);
```

## Pizzaria · tijolo + borda assada + queijo

Fontes: display **Jost 200** · título **DM Serif Display** · sotaque **Satisfy**.

```css
--escuro:#2A1410; --papel:#FBF5EA; --texto:#2E1A14; --texto-2:#6D5247;
--metal:#C98A3A; --metal-claro:#EBC27A; --metal-creme:#F6E7C8;
--sobre-escuro:#F8EEE4; --sobre-escuro-2:#C9AFA2; --acento-texto:#A23B22; --sobre-metal:var(--escuro);
```

## Hamburgueria · carvão + brasa

Fontes: display **Jost 200** · título **Fraunces** · sotaque **Caveat Brush**.

```css
--escuro:#1D120D; --papel:#F8F1E7; --texto:#24170F; --texto-2:#6A5446;
--metal:#C7733A; --metal-claro:#E9A86B; --metal-creme:#F5DFC6;
--sobre-escuro:#F6ECE2; --sobre-escuro-2:#BFA897; --acento-texto:#9C4F1E; --sobre-metal:var(--escuro);
```

## Restaurante · oliva escuro + latão

Fontes: display **Jost 200** · título **Lora** · sotaque **Kalam**.

```css
--escuro:#1B211A; --papel:#F6F3EC; --texto:#20261F; --texto-2:#5A6256;
--metal:#A88B4E; --metal-claro:#D2BB84; --metal-creme:#ECE3CB;
--sobre-escuro:#EEF0E9; --sobre-escuro-2:#AEB4A8; --acento-texto:#6F5A2C; --sobre-metal:var(--escuro);
```

## Pet shop e veterinária · azul-noite + pêssego (acento frio no texto)

Fontes: display **Nunito 300** · título **Fredoka** · sotaque **Gochi Hand**.

```css
--escuro:#13283A; --papel:#F7F6F2; --texto:#183044; --texto-2:#4F6272;
--metal:#E0956B; --metal-claro:#F2BE9C; --metal-creme:#FBE6D8;
--sobre-escuro:#EDF2F6; --sobre-escuro-2:#A3B4C2; --acento-texto:#2F6F8F; --sobre-metal:var(--escuro);
```

## Psicologia · sálvia + areia

Fontes: display **Jost 200** · título **Newsreader** · sotaque **Caveat**.

```css
--escuro:#1F2A26; --papel:#F5F4EF; --texto:#232D29; --texto-2:#5B6762;
--metal:#B59E7A; --metal-claro:#DACBB0; --metal-creme:#EEE7DA;
--sobre-escuro:#EEF1EE; --sobre-escuro-2:#AAB5AF; --acento-texto:#56705F; --sobre-metal:var(--escuro);
```

## Fisioterapia e nutrição · verde folha + mel

Fontes: display **Manrope 200** · título **Fraunces** · sotaque **Kalam**.

```css
--escuro:#16261E; --papel:#F5F7F2; --texto:#1B2B22; --texto-2:#53635A;
--metal:#C49A45; --metal-claro:#E5C987; --metal-creme:#F3E9CF;
--sobre-escuro:#EDF3EE; --sobre-escuro-2:#A6B8AC; --acento-texto:#3F7050; --sobre-metal:var(--escuro);
```

## Oficina e estética automotiva · grafite + cromo (vermelho só como acento de texto)

Fontes: display **Archivo 300** · título **Oswald** · sotaque **Rock Salt**.

```css
--escuro:#17191C; --papel:#F3F3F1; --texto:#1C1F23; --texto-2:#575C63;
--metal:#A7ADB4; --metal-claro:#D5D9DD; --metal-creme:#ECEEF0;
--sobre-escuro:#EEF0F2; --sobre-escuro-2:#A9AFB6; --acento-texto:#B3261E; --sobre-metal:var(--escuro);
```

## Energia solar · azul profundo + âmbar solar

Fontes: display **Jost 200** · título **Sora** · sotaque **Permanent Marker**.

```css
--escuro:#0F2033; --papel:#F6F7F3; --texto:#13263A; --texto-2:#4E6070;
--metal:#E0A526; --metal-claro:#F4CD6E; --metal-creme:#FBEFC9;
--sobre-escuro:#EEF3F8; --sobre-escuro-2:#A5B5C6; --acento-texto:#8A5A00; --sobre-metal:var(--escuro);
```

## Advocacia · marinho grafite + latão velho (vinho no texto)

Fontes: display **Jost 200** · título **Libre Caslon Text** · sotaque **itálico da própria serifa (sem script)**.

```css
--escuro:#1A1C26; --papel:#F7F5F0; --texto:#1E2130; --texto-2:#575A68;
--metal:#A68A5B; --metal-claro:#CFB98F; --metal-creme:#EDE4D2;
--sobre-escuro:#EFEFF3; --sobre-escuro-2:#ADAFBD; --acento-texto:#7B2E35; --sobre-metal:var(--escuro);
```

## Academia e pilates · grafite azulado + cobre

Fontes: display **Jost 200** · título **Archivo 800** · sotaque **Permanent Marker**.

```css
--escuro:#1B1E24; --papel:#F4F2EC; --texto:#1F232A; --texto-2:#575C66;
--metal:#D9733B; --metal-claro:#F0A774; --metal-creme:#F8DCC8;
--sobre-escuro:#EFF0F3; --sobre-escuro-2:#ADB1BB; --acento-texto:#A64B17; --sobre-metal:var(--escuro);
```

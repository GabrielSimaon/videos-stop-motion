# Guia de Humor Quebradão e Tags ElevenLabs v3 (`@possoexplicarr`)

Use este guia como referência rápida para acertar o **tom falado brasileiro**, aplicar **Audio Tags do ElevenLabs v3** sem poluir o áudio e escolher **memes sonoros** na medida certa para o pipeline `video-stop-motion`.

---

## 1. Catálogo Prático de Audio Tags (ElevenLabs v3)

> Regra de ouro: as tags funcionam melhor **em inglês**, sempre entre colchetes `[ ]`, imediatamente antes do trecho que muda de emoção. Use com moderação (`1` tag a cada `1–2` frases) e combine com pontuação (`...`, `!`, `?`, `CAIXA ALTA`).

| Tag | Efeito na Voz | Quando Usar no Humor Quebradão | Exemplo em PT-BR |
| :--- | :--- | :--- | :--- |
| `[sarcastic]` | Deboche ácido, ironia | Desmascarar desculpa esfarrapada | `[sarcastic] Claro... ele tava medindo a parede pela quinta vez por amor à profissão.` |
| `[deadpan]` | Cara de pau, seco, sério | Absurdo dito com naturalidade total | `[deadpan] O cara some quarenta minutos e volta com um parafuso.` |
| `[playfully]` | Tom malandro, provocador | Gancho ou dica de "esquema" | `[playfully] Regra número um: nunca passe na frente do chefe de mão vazia.` |
| `[whispers]` | Sussurro conspiratório | Segredo de obra/sala/oficina | `[whispers] Finge que tá conferindo o prumo... só não olha pro encarregado.` |
| `[laughs]` | Risada aberta | Depois de uma patifaria evidente | `E o bicho ainda mete um "tô ocupado!"... [laughs] é muita cara de pau!` |
| `[light chuckle]` | Risadinha de canto de boca | Comentário cínico ou cúmplice | `[light chuckle] Confia que cinco minutinhos vira meia hora.` |
| `[excited]` | Energia alta, empolgado | Virada rápida ou entrada de item | `[excited] Agora... quatro e cinquenta e nove da tarde o maluco vira o Flash!` |
| `[rushed]` | Acelerado, sem fôlego | Correria, desespero, final de expediente | `[rushed] Guarda a pá, tira a bota, bate o ponto e sumiu no mundo!` |
| `[frustrated]` | Impaciência, indignação | Perrengue de cliente/chefe/jogo | `[frustrated] Irmão, não dá! Toda vez é a mesma historinha!` |
| `[shouts]` | Grito curto de susto/raiva | Imitação de bronca ou pânico | `[shouts] CADÊ A MASSA DESSE BALDE?!` |
| `[sigh]` | Suspiro pesado | Desistência, cansaço cômico | `[sigh] Segunda-feira nem começou e o joelho já travou.` |
| `[tired]` | Voz arrastada de exaustão | Fingir que trabalhou pesado | `[tired] Chefe... eu virei a laje sozinho hoje...` |
| `[gasps]` | Puxada de ar / choque | Fato inesperado, flagrante | `[gasps] E aí chega o caminhão betoneira!` |
| `[nervous]` | Inseguro, gaguejando leve | Peão pego no flagra ou colando | `[nervous] Então... eu... eu tava só testando o nível aqui.` |
| `[pauses]` / `...` | Pausa seca para timing | Antes da punchline final | `Todo mundo rala na obra... [pauses] menos o especialista.` |

### Dicas de TTS para Português Natural
- **Nunca deixe símbolos ou números secos** no texto do ElevenLabs:
  - Ruim: `R$ 800`, `16h59`, `3x`, `5 min`
  - Bom: `oitocentos conto`, `quatro e cinquenta e nove`, `três vezes`, `cinco minutinhos`
- **Gírias e reduções faladas** que o ElevenLabs lê super bem: `tá`, `tô`, `cê`, `pra`, `né`, `véi`, `mano`, `irmão`. Evite abreviações escritas tipo `vc`, `pq`, `tb`, `blz` — escreva `você`, `porque`, `também`, `beleza`.

---

## 2. Antes × Depois: Transformando Texto de IA em Humor Quebradão

| Momento | ❌ Texto "Cara de IA" (PROIBIDO) | ✅ Humor Quebradão `@possoexplicarr` |
| :--- | :--- | :--- |
| **Gancho** | *"Fala galera! Hoje vamos ver 8 dicas incríveis para não trabalhar muito na obra."* | `[playfully] Quer passar o dia na obra sem sujar a bota? [pauses] Cola no manual do morcegador profissional!` |
| **Item de Lista** | *"Dica 1: Sempre carregue algum objeto para parecer ocupado."* | `[deadpan] Número um: NUNCA ande de mão vazia. Pega um balde azul... [light chuckle] pode tá vazio mesmo, o segredo é andar apressado!` |
| **Desculpa / Fuga** | *"Dica 3: Diga que vai buscar material no depósito para descansar."* | `[whispers] Número três: manda o clássico "vou ali no depósito". [sarcastic] Cinco minutinhos... e só volta depois do almoço.` |
| **Falsa Exaustão** | *"Dica 8: Demonstre cansaço físico no final do expediente."* | `[tired] Oito: cara de quem sofreu. Passa uma água na testa e manda um... [shouts] VIREI A LAJE! [light chuckle] Limpinho.` |
| **Fechamento / CTA** | *"E você, gostou das dicas? Deixe seu like e comente!"* | `[playfully] E aí... [pauses] quem do seu trampo gabaritou esse manual? Manda pra ele antes que o encarregado veja!` |

---

## 3. Banco de Memes Sonoros & SFX Brasileiros (`video-stop-motion`)

Use sempre os nomes exatos abaixo na coluna **SFX / Meme** do Roteiro Técnico (níveis recomendados no mix: SFX em `-18` a `-22 dB`, memes em `-13` a `-15 dB`, voz em `-14 LUFS`, trilha em `-30 dB`):

- **Transições & UI:**
  - `whoosh.wav` — toda transição `whip-slide` (`6f`) entre tópicos.
  - `pop.wav` — entrada de placas (`01_placa_retangular.png`), balões e check verde (`✓`).
- **Memes Curtos BR (buscar em `myinstants.com/pt/index/br/`):**
  - **Rapaz (Xaropinho)** — quando o personagem mete uma cara de pau absurda ou flagra suspeito.
  - **Vixi** — quando o plano dá errado ou o chefe aparece atrás.
  - **Que Absurdo** — quando a desculpa/preço/regra passa de todos os limites.
  - **Vine Boom** — olhada seca (*double-take*) pra câmera após frase `deadpan`.
  - **Cavalo (Rodrigo Faro)** — virada exagerada ou exagero físico repentino.
  - **Tome** — resposta atravessada ou corte seco no oponente.
  - **Susto / Violino agudo** — momento de flagrante (ex.: caminhão chegando no dia de concreto).
  - **Relógio acelerado / Tick-tack** — passagem de tempo falsa ("5 minutinhos" que viram 40).

---

## 4. Mini-Exemplo Conectado (Como Entrega 1 e Entrega 2 Conversam)

### Exemplo — Entrega 1 (ElevenLabs v3)
```text
[playfully] Achou que o encarregado não percebe? [pauses] Oito sinais de que o peão tá morcegando NA CARA DURA! [deadpan] Número um: o balde vazio. O cara passa correndo... [sarcastic] mas não tem UM GRÃO de areia dentro. [shouts] CADÊ A MASSA?!
```

### Exemplo — Entrega 2 (Shotlist Condensada)

| Cena | Fala (faster-whisper) | Placa Topo (`<= 26 chars`) | Balão (`1–4` pal.) + Ícone | Acting Stop Motion (`criar-animacoes`) | Câmera / Transição / SFX |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **HOOK** | *"Achou que o encarregado não percebe? Oito sinais de que o peão tá morcegando na cara dura!"* | `MANUAL DO ENCARREGADO` | `TÔ DE OLHO!` + ❌ | `Mestre` com prancheta em `Head` double-take pra câmera; dedo apontando após antecipação `4f` + overshoot. | Close médio `SAFE_CX=480`; `pop.wav` na placa; `whip-slide` `6f` + `whoosh.wav` na saída. |
| **ITEM 1** | *"Número um: o balde vazio. O cara passa correndo... mas não tem um grão de areia dentro. Cadê a massa?!"* | `1. BALDE VAZIO` | `CADÊ A MASSA?!` | `Pedreiro` cruza rápido segurando `Balde_Azul`; `Mestre` inclina tronco `18°` espiando dentro e joga mãos pro alto. | Plano médio aberto na parede de tijolos; `micro-pop` `4f` no grito; meme `Rapaz` (`-14 dB`) em *"um grão"*. |

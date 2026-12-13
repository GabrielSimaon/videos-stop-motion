---
name: video-stop-motion
description: >-
  Produz videos verticais 9:16 (1080x1920 nativo, 30 fps) em MP4 no estilo stop
  motion 3D massinha/low-poly 100% fosca (sem brilho oleoso) com pipeline rapido
  (~5x mais veloz): malha decimate 0.22, render persistente on-2s (15 poses/s em
  container 30 fps real), UI/whip-slides/legendas fluidos a 30 fps, filtro cartoon
  vetorizado uint8/uint16, bonecos com mangas 3D limpas e acting Cardboard Cinema,
  verificacao multi-frame motion_check e Safe Zone antes do render final, audio
  mixado com memes, 1 rodada de revisao visual cega e copia 720p (< 7 MB) no Drive.
  Use sempre que pedir video stop motion 3D, Short/Reel/TikTok em massinha ou
  chamar video-stop-motion.
---

# Video Stop Motion

Produz videos curtos verticais 9:16 (`1080x1920`) em MP4 no estilo **stop motion 3D artesanal** (massinha 100% fosca com iluminacao cartoon limpa) a **30 fps reais**, combinando Blender (`bpy` 5.0+) em pipeline persistente ultraveloz, composicao vetorizada (`PIL` + `numpy` + `cv2` + `ffmpeg`), sincronia exata por palavra (`faster-whisper`), 1 ciclo de revisao visual cega e entrega validada em 1080p + 720p (`< 7 MB`).

## Quando Usar

- Quando o usuario pedir um video em estilo stop motion 3D (Shorts, Reels ou TikTok).
- Quando houver cenarios 3D em `.blend`, bonecos em `.blend` e narracao em audio (ou roteiro para sincronizar).
- Quando precisar de visual 100% fosco cartoon, animacoes expressivas estilo stop motion real, Safe Zone rigorosa do Reels, memes, mixagem limpa e entrega rapida validada em Full HD + 720p para Drive.

## Biblioteca Padrao de Assets no Google Drive

Busque e baixe automaticamente da pasta **`Kit Stop Motion`** no Google Drive (Folder ID: `11mURV37-RUjMPMLXeRjbJPIWB5CreD7v`):

- **Cenarios 3D (.blend):** pacotes na pasta (ex.: trabalho, oficina, escola, obra) ou ZIPs anexados na conversa.
- **Bonecos 3D e Skins:** `Bonecos_Controles_Suaves.blend` (`1nGgMHV3-FymQnoQsjP_YIn68CX8IngBJ`), catalogos e packs de animacoes. Se passar do limite direto da API, peca link compartilhado ou baixe ZIPs locais/anexos.
- **Fonte e Elementos Graficos:** `Fonte_e_Elementos_Massinha.zip` (`Elementos_PNG`) e `Complementos_Massinha.zip` (`Bases_Brancas`: `01_placa_retangular.png`, `03_balao_fala.png`, `04_balao_pensamento.png`, etc.). Use Poppins ou a fonte solicitada pelo kit.
- **Trilhas e Efeitos Sonoros:** `Efeitos_Sonoros_Pelada.zip`, `run_amok_comedia.mp3`, `upbeat_forever_animada.mp3`, `heartwarming_emocional.mp3`.

## Entradas do Usuario

- **Audio da narracao:** transcreva com `faster-whisper` (`word_timestamps=True`), alinhe o texto corrigido pelo roteiro mantendo **exatamente os timestamps reais da fala** (inclusive para entradas de memes, placas e trocas de cena).
- **Roteiro/tema e referencias:** se o usuario enviar referencias visuais de animacao, analise-as profundamente (cadencia, *holding*, *overshoot*, poses) antes de gerar as `Actions`.

## Fluxo de Producao Otimizado (~5x Mais Rapido, Zero Perda de Qualidade)

### 1. Audio, Timestamps, Memes Brasileiros e Mixagem

- Gere `timestamps.json` com `duration`, `fps=30`, `total_frames`, chunks curtos de legenda (`3–5` palavras), lista de planos (`shots`) e topicos (`topics`).
- Baixe memes curtos pedidos (ex.: `myinstants.com/pt/index/br/` — *Rapaz, Vixi, Que Absurdo*, etc.), confirme duracao/stream com `ffprobe` e sintetize/reaproveite `whoosh.wav` e `pop.wav` curtos.
- Mixe `mixed_audio.m4a` (`aac`, `192k`, `48000 Hz`) com `loudnorm I=-14 LUFS, TP=-1.5 dB` na voz, trilha de humor em **`-30 dB`** (fade in/out suaves), SFX discretos (`-18` a `-22 dB`) e memes nos timestamps de punchline (`-13` a `-15 dB`) sem abafar a fala.

### 2. Auditoria de Cenarios, Elenco e Animacoes Expressivas

- **Auditoria dos cenarios (`.blend`):**
  - Converta **100%** dos materiais para **fosco** (`Roughness = 0.85`, `Specular IOR Level = 0.14`, removendo links de `Normal/Roughness/Metallic` e noise/bump; atualizar tanto `mat.diffuse_color` quanto `BSDF Base Color`).
  - Estenda pisos, eleve paredes para `6.5 m`, feche a lateral direita e teto com luminarias sem criar parede frontal (`-Y`) que bloqueie lentes `29–34 mm`; garanta **> 4 m livres** a frente do objeto principal; em cenarios externos, crie backdrop de ceu azul distante e abaixe extensoes laterais para mostrar o ceu.
  - Em objetos articulaveis do roteiro (ex.: carro com capo aberto/fechado, motor interno, prancheta), nomeie partes controlaveis explicitamente (`Carro_Capo`, `Insert_Prancheta_Folha15/800`) e teste os dois estados antes de renderizar.
  - **Fisica real nos cenarios e props (PROIBIDO simular queda/colisao no olho):**
    - Valide todo `.blend` de cenario com `fazer-cenarios/scripts/verify_scene.py` (origem centralizada, repouso de corpos ativos sem explosao, moveis grandes com `PASSIVE`).
    - **Nunca** desligue o `rigidbody_world` para substituir queda, quique, tombamento ou abertura de portao por formulas arbitrarias em Python (`cap_z = ...`, `max(0.10, ...)`). Para props soltos apoiados, use `physics.snap_to_surface(prop, support_z)` (evita props flutuando ou enterrados). Para props com movimento fisico (capacete voando, prancheta caindo, cadeira empurrada, portao abrindo), pre-simule com **`physics.bake_shot_physics(...)`** + **`collision_audit.create_char_proxies(...)`** (quando bater em bonecos) e reproduza as poses gravadas via `physics.apply_baked_pose(...)` durante o render `frame_step=2`.
- **Elenco, Posicionamento Seguro e Animacoes (`04_build_cast_and_actions.py`):**
  - Aplique **`DECIMATE (ratio=0.22)` antes da armadura** e remova `CORRECTIVE_SMOOTH` (~85k -> ~19k poligonos suaves, acelerando Workbench CPU de `~1.8s` para `~0.50–0.67s/frame` sem perda visual).
  - Amostre a pele da textura `basecolor` em **Linear RGB** (`sRGB -> Linear`), alinhe mangas 3D ao eixo real do osso `UpperArm.L/R`, recue a divisao camisa/pele para `|x| > 0.53` dentro da manga e deixe pernas em pe na identidade `(1,0,0,0)` para pes 100% planos no chao.
  - **Posicionamento e orientacao sem atravessamentos (`scripts/collision_audit.py`):** os rigs tem `2,00–2,25 m` de altura, `0,97 m` de largura nos pes, raio de torso `0,50 m` e olham para **`-Y`** em `rot_z = 0°`. Sempre posicione personagens usando `safe_pair_positions()` / `enforce_min_separation()` (`>= 1,15 m` parados, `>= 1,40–1,75 m` em dialogo/gestos, `>= 0,78–0,88 m` em abraco intencional, `>= 0,55 m` de paredes), oriente dialogos com `face_target_deg(char_xy, target_xy, blend_camera=0.2, cam_xy=...)` (evita sinal invertido) e use `waypoint_path()` em caminhadas para contornar cadeiras e outros bonecos.
  - Crie `Actions` com ritmo stop-motion expressivo (**pose-to-pose, antecipacao curta, impulso com overshoot, *holds*, bounce de quadril, leans de tronco e double-takes de cabeca**), intercalando explicacao firme (`M01`) com acoes e closes.
  - **Sempre zere `arm.animation_data.action = None`** antes de salvar o elenco e dentro de `place_char()`, usando cache direto de FCurves (`apply_action_direct`) — evita que `render()` resete todos os bonecos para o frame 1!

### 3. Pre-Checagem Obrigatoria ANTES do Render Completo (Economiza Horas!)

Antes de disparar o render final, execute **tres validacoes rapidas (~1–2 min no total)**:

1. **Previa das cenas + Safe Zone + UI (`--mode preview` + script de pre-checagem):**
   - Renderize 1 frame representativo de cada plano (`previews/shots_preview/*.jpg`) + aplique sobre eles **exatamente** o filtro cartoon, barra de progresso, placas (`640x108`), baloes (`400x148`), legendas (`SAFE_CX = 480`) e retangulo verde da **Reels Safe Zone** (`x: 70..890, y: 270..1480`).
   - **Nota criticas de UI:**
     - `01_placa_retangular.png` e alto/estreito no kit: redimensione explicitamente para `640x108` (`text_area_w ~ 554`, `fs = 40 -> 22`) em vez de `resize_fit(max_h)`, senao textos como *"MANUAL DO MECANICO"* cortam nas bordas!
     - Use `SAFE_CX = 480` (nunca `W // 2 = 540`) para placas, barras e legendas (wrap `> 630px`, clampado entre `88..872`).
   - Inspecione as pranchas via `read_file` e corrija qualquer corte, prop tampando texto (ex.: caneta sobre `R$ 800`), personagem saindo da linha verde ou interpenetracao **antes** de renderizar os milhares de frames.
2. **Validacao multi-frame de movimento + Auditoria Geometrica BVH (`--mode motion_check` + `scripts/collision_audit.py`):**
   - Renderize 4 instantes (`u = 0.08, 0.36, 0.66, 0.92`) de planos-chave em `audit_motion.png`, confira visualmente e valide `MAE > 1.5` entre quadros consecutivos.
   - **Obrigatorio no `--mode preview` e nos 4 instantes do `--mode motion_check`:** execute `collision_audit.audit_frame_collisions(...)` e so libere o render completo quando **`char_vs_char == 0`**, **`char_vs_floor/scenario == 0`**, **`prop_grounding == OK`** e **`dialogue_facing == OK`**.
3. **Checklist de Encenacao, Colisao, Pega e Sentido (obrigatorio em `previews/shots_preview/*.jpg` e `audit_motion.png` antes do render final):**
   - **Orientacao em conversa:** quando personagens estiverem conversando, cochichando ou dando instrucoes, posicione-os **virados um de frente para o outro** (em tres-quartos voltados entre si, mantendo contato visual), evitando que falem lado a lado olhando reto para a camera ou de costas sem motivo narrativo.
   - **Colisao de objetos com personagens:** confira em todos os planos e nos 4 instantes do `motion_check` que nenhum prop, movel ou parte do cenario (mesa, escada, porta, balde, saco, ferramenta) atravessa tronco, bracos, maos, pernas, joelhos ou cabeca dos bonecos.
   - **Pega correta dos objetos (Grip Check):** verifique visualmente (e em close quando necessario) se cada prop segurado esta realmente encaixado na palma/mao com orientacao natural do cabo/alca/frente (sem flutuar, sem inverter e sem atravessar punho ou antebraco).
   - **Sentido narrativo e visual da cena:** confira plano a plano se a cena faz sentido com a narracao exata daquele trecho (quem fala tem o balao sobre si, objetos citados estao visiveis e usados de forma logica, direcao de olhares/lanternas/gestos bate com a acao e a piada/historia e compreensivel ate no mudo).

### 4. Pipeline de Render Rapido 1080x1920 + Politica de FPS + Composicao Vetorizada

- **Politica de FPS (`30 fps` vs `24 fps` vs `60 fps`):**
  - **Padrao oficial — `30 fps` on-2s (`15` poses 3D/s):** divisor exato de `60 Hz` (elimina *3:2 pulldown judder* no celular), apenas `+25%` frames no Blender em relacao a `24 fps`, mantem nitidez abaixo de `7 MB` no 720p e deixa UI/legendas/camera mais fluidos.
  - **Alternativa mais rapida/classica — `24 fps` on-2s (`12` poses 3D/s):** usar quando o usuario pedir especificamente `24 fps` ou prioridade maxima de velocidade na CPU (`~1.300–1.500` renders unicos em `~15–35 min` para videos de ~110–120s).
  - **PROIBIDO `60 fps` nativo (`on-1s`/`on-2s`) e PROIBIDO interpolacao por fluxo optico (OpenCV DIS):** `60 fps` on-2s (`30` poses/s) multiplica o tempo de render em `~2.5x–5x` (`~82 min` em `~3.479` frames) e reduz bitrate por frame no limite de `7 MB`; fluxo optico DIS distorce linhas retas de portoes/paredes. Se o usuario pedir explicitamente container `60 fps` apenas para UI 2D ultra-fluida, renderize o Blender em **`frame_step = 4`** (`15` poses 3D/s, mesmo tempo de `30 fps` on-2s) e anime apenas 2D/camera a `60 fps`.

- **Configuracao Workbench CPU ultrarrapida & 100% fosca:**
  - `resolution = 1080x1920`, `fps = 30` (ou `24` se solicitado), `JPEG quality = 94`
  - `light = 'STUDIO'`, `color_type = 'TEXTURE'`, `show_shadows = False`
  - `show_cavity = True`, `cavity_type = 'SCREEN'` (`ridge = 0.35`, `valley = 0.60`)
  - **`show_specular_highlight = False`** (0% brilho oleoso)
  - **`render_aa = 'OFF'`** + **`use_persistent_data = True`** + `view_transform = 'Standard'`, `exposure = 0.16`
  - Se rodar via Mesa3D software em Windows sem suporte nativo OpenGL 4.3+, pre-carregue `opengl32.dll` (`GALLIUM_DRIVER=llvmpipe`, `LP_NUM_THREADS=4`). Use **1 processo worker com `LP_NUM_THREADS=4`** (~6,3 GB RAM — evita disputa/OOM em maquinas de 8 GB).
- **Cadencia autentica Stop Motion *em 2s* via `render(animation=True)`:**
  - Para cada cenario e plano, execute **`bpy.ops.render.render(animation=True)`** com **`scene.frame_step = 2`** e `filepath = .../f_#####` (`frame_change_pre` chamando `setup_shot_frame()`), renderizando as **poses pares unicas** (`15` poses 3D/s em `30 fps`, ~1.740 frames em ~18–44 min) com suporte a retomada (pula blocos ja gravados `> 2048 B`).
- **Composicao Vetorizada Full HD a `30 fps` reais (`06_compose_video.py`):**
  - Mantenha saida nativa em **`30 fps` (`r_frame_rate = 30/1`)**: carregue `f_{fi:05d}.jpg` com fallback para `f_{fi-1:05d}.jpg` e **cache `(loaded_fp, cur_filtered)`** para filtrar cada pose unica apenas 1 vez!
  - Execute todas as animacoes de 2D em **30 fps fluidos**: *whip-slide* de 6 frames entre topicos (armazenando `whip_old_frame = prev_filtered.copy()` no inicio do corte!), *micro-pop* de 4 frames em sub-cortes, placas/baloes com `ease_out_back` de 9 frames, barra de progresso continua e legendas PT-BR amarelas (`#FFE234`).
  - Vetorize `apply_cartoon_matte_filter` (`cv2.LUT` para curva `x^0.80` e saturacao `1.24x` + `Sobel CV_16S` + lookup table `EDGE_MUL_Q8` para `28%` nas bordas) e `blend_bgra_centered` em `uint16`.
  - **NUNCA passe `stderr=subprocess.PIPE` ao `ffmpeg`** recebendo frames em `stdin`: grave `stderr` em arquivo (`open('ffmpeg.log', 'wb')`) para evitar deadlock.

### 5. Revisao Visual Cega (1 Ciclo), Validacao Tecnica e Entrega

- **Agente Revisor cego ao codigo (1 ciclo v1 -> v2):** ao gerar a v1 e a folha `3x3` com a guia verde Safe Zone, envie **apenas as imagens** (nunca scripts ou parametros) a um subagente revisor independente para listar 3–5 ajustes visuais objetivos, avaliando obrigatoriamente Safe Zone/enquadramento **e os 4 criterios de encenacao**: (1) personagens em conversa virados frente a frente, (2) zero colisao de objetos com personagens, (3) pega correta dos objetos nas maos e (4) sentido narrativo da cena. Aplique na v2 e confira `audit_v2_safezone_3x3.png`.
- **Validacao obrigatoria:**
  - `ffmpeg -v error -i <1080p.mp4> -f null -` -> **0 erros** (`exit 0`).
  - `ffprobe` -> confirmar `1080x1920`, `30/1` fps, duracao casada com o audio e `aac 48000 Hz`.
- **Copia 720p `< 7 MB` + Google Drive:**
  - Codifique `720x1280` (`-r 30 -c:v libx264 -preset slow -b:v 370k -maxrate 440k -bufsize 880k -pix_fmt yuv420p -c:a aac -b:a 96k -movflags +faststart`), conferindo estritamente `< 7.000.000 bytes` e **0 erros** no `ffmpeg`.
  - Suba (ou atualize in-place com `gdrive mutate update <FILE_ID> <arquivo>`) na pasta **`Kit Stop Motion`** (`11mURV37-RUjMPMLXeRjbJPIWB5CreD7v`). Se houver `403 RATE_LIMIT_EXCEEDED` momentaneo, aguarde alguns segundos e repita.
- Apresente links clicaveis (`file://`) para os MP4s 1080p e 720p, `.blend`, catalogo, folhas de auditoria e URL/ID confirmado no Drive.

## Armadilhas Comuns (Gotchas)

- **Bonecos congelados apesar de animados:** `arm.animation_data.action` atribuido durante `render()` sobrescreve poses manuais com o frame 1; mantenha `action = None` ao usar `apply_action_direct()`.
- **Pipeline lento (~80 min vs ~15 min):** rodar quadro a quadro com `write_still=True`, `85k` poligonos com `CORRECTIVE_SMOOTH`, `FXAA` ligado, `2` workers competindo em `8 GB RAM` ou sem cache *em 2s*. Use `DECIMATE 0.22` + `render_aa='OFF'` + `use_persistent_data=True` + `render(animation=True)` `frame_step=2` + 1 worker `LP_NUM_THREADS=4`.
- **Placa cortando texto ("NUAL DO MECAN") ou UI vazando à direita:** nunca use `max_h` puro em `01_placa_retangular.png` nem centralize em `x=540`; redimensione a placa para `640x108` e centralize tudo em `SAFE_CX = 480`.
- **Deadlock silencioso ao codificar MP4:** nunca abra `ffmpeg` com `stdin=PIPE` e `stderr=PIPE` juntos sem consumir `stderr`; redirecione `stderr` para arquivo `.log`.
- **Frames antigos reaproveitados ao re-renderizar v2/v3:** scripts resumiveis pulam arquivos `> 2048 B`; sempre limpe `frames/f_*.jpg` antes de um novo render completo apos alterar poses ou camera.
- **Nunca rodar `python` generico no Windows ou confundir `tar` com `.rar`:** chame o Python exato do `.venv` / Python 3.11 e leia MP4 de referencia diretamente quando disponivel.
- **Encenacao, colisao, pega ou sentido quebrados:** nunca deixe personagens conversando olhando reto/invertido (use `face_target_deg`), bonecos colados (`< 1,15 m` ou atravessando em caminhada `lerp` sem `waypoint_path`), prop atravessando corpo/mao/joelho ou flutuando/enterrado (`snap_to_surface` + `bake_shot_physics`), ou cena visual desconexa da narracao; valide sempre com `collision_audit.py` antes do render final.
- **Portao/porta explodindo ou objeto pulando no frame 2:** causado por origem deslocada do centro do bbox em colisor primitivo (`BOX`) ou margem `0.003` em `CONVEX_HULL`. Sempre use `fazer-cenarios/scripts/physics.py` atualizado e rode `verify_scene.py` antes de usar o cenario.
- **`60 fps` nativo ou fluxo optico DIS no render 3D:** multiplica o render de ~18–44 min para >80 min (ou deforma linhas retas com DIS); fique no padrao `30 fps` on-2s (`frame_step=2`) ou `24 fps` on-2s.

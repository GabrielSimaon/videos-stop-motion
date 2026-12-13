---
name: criar-animacoes
description: >-
  Cria novas animacoes (Actions) personalizadas no Blender para bonecos 3D estilo
  massinha, pedindo referencias visuais (video, GIF, imagens ou link) antes de animar
  para replicar movimentacao, poses, ritmo em 2s e acting estilo Cardboard Cinema;
  otimiza malhas sem craquelado (DECIMATE 0.22 opcional), alinha mangas 3D pelo eixo
  do osso, evita travamento no frame 1, garante pes 100% planos no chao, ancora
  props com precisao e gera folha de auditoria multi-frame, catalogo e ZIP. Use
  sempre que o usuario pedir novas animacoes, biblioteca de Actions, poses
  sentadas/em pe, copiar movimentos de referencia, vestir personagens ou chamar
  criar-animacoes.
---

# Criar Animacoes

Cria bibliotecas de animacoes (`Actions` no Blender) anatomicamente limpas, expressivas e reutilizaveis para todos os bonecos do rig de massinha, com **animacao guiada por referencias** (ritmo *em 2s*, antecipacao, *overshoot*, *bounce* de quadril e *double-takes*), malha lisa e otimizada para CPU, mangas 3D alinhadas ao eixo do osso, pes firmes no chao, auditoria visual multi-frame obrigatoria e entrega organizada em `.blend`, catalogo e ZIP.

## Quando Usar

- Quando o usuario pedir novas animacoes, poses ou pacotes de `Actions` no Blender para os bonecos 3D (em pe, sentado no banquinho/cadeira/carteira/andaime, segurando props ou interagindo com cenarios).
- Quando o usuario quiser replicar ou adaptar a movimentacao de um video, GIF, imagem ou link de referencia nos bonecos 3D.
- Quando for necessario vestir um personagem (ex.: macacao de mecanico, uniforme, polo, camisa e bone) com mangas 3D sem vazamento de pele ou deformacao nos ombros.
- Quando precisar otimizar a malha dos bonecos para render rapido em CPU (`~85k -> ~19k` poligonos) e gerar catalogo compativel com o kit (`Principal_Vinho`, `Verde`, `Azul`, `Laranja`, `Professor`, `Pedreiro`, `Mestre`).

## Passo 0: Ler Obrigatoriamente a Pasta e os Arquivos de Referencia no Google Drive

Antes de comecar qualquer criacao ou edicao de animacoes em um novo chat, consulte e baixe da pasta **`Kit Stop Motion`** no Google Drive:

- **Pasta no Google Drive:** `Kit Stop Motion` — ID `11mURV37-RUjMPMLXeRjbJPIWB5CreD7v` (`https://drive.google.com/drive/folders/11mURV37-RUjMPMLXeRjbJPIWB5CreD7v`)
- **Arquivo 1 (Modelos e 100 animacoes dos 4 personagens lisos):** `100_Animacoes_4_Personagens_Lisos_Catalogo_e_Previas.zip` — ID `1w3Mjn0ybgcNXZOlLbOqZGhPsNIrz9pYF`
  - Contem `CATALOGO_100_ANIMACOES.txt`, previas dos 4 personagens lisos e `generate_100_animations.py`.
  - Na mesma pasta esta o rig base `Bonecos_Controles_Suaves.blend` (ID `1nGgMHV3-FymQnoQsjP_YIn68CX8IngBJ`).
- **Arquivo 2 (Professor vestido + 36 animacoes):** `Professor_36_Animacoes_Catalogo_e_Previas.zip` — ID `1GYUiFec0P0kPh0RbvQuTOzaZv-TUA7J0`
  - Contem `CATALOGO_ANIMACOES_PROFESSOR.txt`, previas e `generate_professor_pack.py`.

Se algum arquivo exceder o limite de download da API ou nao abrir via CLI, solicite link compartilhado para download direto via `curl`. Ao entregar ZIPs leves no Drive, salve em `parent_id = '11mURV37-RUjMPMLXeRjbJPIWB5CreD7v'`.

## Passo 0.5: Camada de Referencias de Movimento (Pedir e Analisar Antes de Animar)

Sempre que o usuario pedir novas animacoes e **ainda nao tiver enviado referencias**, pergunte antes de programar os keyframes:

1. **Pedir referencias ao usuario:** pergunte objetivamente se ele quer enviar **video curto (MP4/MOV), GIF, prints ou link** e se prefere fidelidade **igual** ou **parecida (adaptada ao estilo massinha)**. Se optar por seguir sem referencia, aplique o estilo *stop motion* expressivo abaixo.
2. **Decomposicao da referencia (quando enviada):**
   - **Cadencia e timing:** meca os deltas entre quadros (`cv2`) para detectar se a referencia opera em *on-2s* (ex.: `15` poses unicas/s em container `30 fps`, ou `12` poses/s em `24 fps`) ou continuo, anotando quadros de antecipacao (`3–5f`), impulso (`6–12f`), *overshoot* e pausas (`hold`).
   - **Inspecione visualmente o MP4/quadros-chave** (`read_file` direto no MP4 ou tira `ffmpeg` em `4–8 fps`) para mapear centro de massa (`Hips.z`), inclinacao/torcao (`Spine`/`Chest`), direcao do olhar (`Head` e *double-takes* para a camera) e silhuetas amplas de bracos.
3. **Principios de acting estilo Cardboard Cinema / Stop Motion expressivo:**
   - **Pose-to-pose marcante:** prefira posicoes bem definidas com antecipacao curta, impulso rapido com leve *overshoot* e *hold* legivel, em vez de movimentos lineares molengas.
   - **Vida no corpo inteiro:** adicione *bounce* sutil de quadril (`Hips.z` entre `-0.045 m` e `+0.018 m`), inclinacao de tronco (`Spine`/`Chest ±10°..±22°`) e acenos/giros rapidos de cabeca (`Head ±14°..±36°`).
   - **Silhuetas limpas e expressivas:** separe bem as duas maos do tronco (evitar bracos colados no corpo ou retos horizontais tipo T-pose; nunca deixar celular encostar no cabelo).

## Passos do Fluxo

### 1. Preparar Malha Lisa, Pele Real, Otimizacao CPU e Mangas 3D

- **Compatibilidade OpenGL em CPU (Windows sem `GL_ARB_shader_draw_parameters`):** se o driver nativo (ex.: Intel HD antiga) falhar nos shaders Workbench, carregue `opengl32.dll` + `libgallium_wgl.dll` do Mesa3D (`GALLIUM_DRIVER=llvmpipe`, `LP_NUM_THREADS=4`) via `ctypes.WinDLL` antes de `import bpy`.
- **Soldagem e normais:** em cada malha (`*_Malha`), entre em `EDIT` mode (`for o in bpy.data.objects: o.select_set(False)`), execute `remove_doubles(threshold=0.0008)` e `normals_make_consistent(inside=False)`. Limpe split normals customizados e ative `use_smooth = True`.
- **Otimizacao de malha para velocidade (~3–5x mais rapido em Workbench CPU):**
  - Remova modificadores `CORRECTIVE_SMOOTH` pesados em tempo real.
  - Adicione e aplique **`DECIMATE` com `ratio = 0.22`** no indice `0` (antes do modificador `ARMATURE`) — reduz de ~85k para ~19k poligonos mantendo UVs, pesos e aparencia lisa identica (reaplique `use_smooth = True` apos aplicar).
- **Shader 100% fosco e tom de pele real (CRITICO):**
  - Suavize a textura `basecolor` com PIL (`MedianFilter(3)` + `GaussianBlur(0.6)`), recarregue com `interpolation = 'Cubic'`, amostre os pixels da bochecha e converta **sRGB -> Linear RGB** para o material de pele dos antebracos.
  - No `Principled BSDF`, desconecte `Normal`, `Roughness` e `Metallic` e force `Roughness = 0.82`, `Specular IOR Level = 0.14`, `Metallic = 0.0`, `Subsurface Weight = 0.06` (`Subsurface Scale = 0.02`).
- **Mangas 3D sem vazamento de pele nem "tambores" flutuantes (CRITICO):**
  - Nunca oriente cones de manga em coordenadas fixas (`±X`) desconectadas do eixo do osso `UpperArm.L/R`, pois em rigs com ombro inclinado (como `Azul` e `Laranja`) a manga gira fora do braco ao dobrar para o peito!
  - Construa cada cone de manga **centrado ao longo do eixo real do osso `UpperArm.{L|R}`** (`axis = bone.tail_local - bone.head_local`, `mid = head + axis * 0.44`, `depth = axis.length * 0.86`, `radius1 = 0.158`, `radius2 = 0.146`), parentado em `BONE` ao `UpperArm.{L|R}`.
  - Combine com `tuck_upper_arm_under_sleeves(mesh)` (afinamento suave centrado na mediana real `(cy, cz)` de cada lado) e mova a fronteira camisa/pele no mesh para dentro da manga (`0.53 < abs(c.x) <= 0.875`), garantindo zero costuras ou pele aparente mesmo com os bracos totalmente erguidos.

### 2. Liberar os Rigs e Evitar o Bug do Render Congelado no Frame 1

- **Limpar constraints:** remova constraints de `IK`, `COPY_ROTATION` e `COPY_TRANSFORMS` nos pose bones ao montar bibliotecas puras de FK/Actions, e defina `rotation_mode = 'QUATERNION'` nos pose bones e `'XYZ'` na armadura (`arm.rotation_mode = 'XYZ'`).
- **REGRA CRITICA contra bonecos congelados ao renderizar com `apply_action_direct()`:**
  - Quando o pipeline avalia multiplas `Actions` independentes por quadro via `fc.evaluate(fr)` (`apply_action_direct`), **NUNCA deixe `arm.animation_data.action` preenchido** (nem antes de salvar o `.blend`, nem em `place_char()`). Caso contrario, o Blender reavalia a `Action` no `scene.frame_current` no momento de `bpy.ops.render.render()` e sobrescreve todas as poses de volta para o frame 1!
  - Se for usar reproducao nativa com NLA/Action unico da timeline (`scene.frame_set`), defina `arm.animation_data.action = act` + `action_slot = act.slots[0]` explicitamente; se for usar `apply_action_direct()`, garanta `arm.animation_data.action = None`.

### 3. Compor Novas Animacoes com Anatomia Segura

- **Pes 100% planos no chao em poses em pe:** dentro do solver `build_pose(..., seated=False)`, quando `leg_L`/`leg_R` nao forem especificados, **deixe `Thigh/Shin/Foot/Toe` na identidade de repouso `(1,0,0,0)`** em vez de aplicar angulos que inclinam as botas.
- **Poses sentadas anatomicas em FK:** nunca apenas abaixe `Hips` com pernas em IK; rotacione `Thigh.L/R` abertas em `~80°–84°` para frente (`(±0.22, -0.96, -0.14)`) e `Shin.L/R` para baixo (`(±0.08, -0.14, -0.98)`), mantendo espaco livre ao redor de bancos/cadeiras sem interpenetrar pernas.
- **Maos proporcionais, ancoragem e pega correta de props:** escale `Hand.L/R` para `0.74`. Para props segurados (`Hand.R`), ancore via `arm.matrix_world @ (pb.matrix @ Vector(local_off))` apos `view_layer.update()` e confira alinhamento natural da pega (contato na palma, eixo correto do cabo/alca/frente, sem objeto flutuando, invertido ou atravessando punho/antebraco). Em todas as poses (em pe, sentado, ajoelhado ou abracando), garanta zero colisao/interpenetracao entre objetos/cenario e tronco, bracos, maos, pernas ou joelhos.
- **Orientacao em dialogo, medidas reais do rig e distancia segura entre personagens (CRITICO):**
  - **Convencao real de frente (`Bonecos_Controles_Suaves.blend`):** o boneco olha para **`-Y`** em `rot_z = 0°` (`fwd = (sin θ, -cos θ, 0)`). Para virar um boneco em `(x, y)` para `(tx, ty)`, use `face_target_deg(char_xy, target_xy, blend_camera=0.2, cam_xy=...)` (`atan2(tx - x, -(ty - y))`): quem esta a esquerda olhando para a direita usa **`rot_z > 0`**, e quem esta a direita olhando para a esquerda usa **`rot_z < 0`**. Inverter esse sinal faz os personagens gritarem/abracarem para fora um do outro!
  - **Medidas reais do rig:** altura `2,00–2,25 m`, largura dos pes `0,97 m` (`±0,485 m`), raio do torso com mangas `~0,50 m`, raio da cabeca `0,46 m`, alcance total do braco `±1,29 m` (`2,59 m` de envergadura).
  - **Separacoes minimas entre raizes (`XY`):**
    - Em pe/idle lado a lado: **`>= 1,15 m`**.
    - Dialogo com gestos/bracos: **`>= 1,40–1,75 m`**.
    - Um atras do outro: **`>= 0,95 m`**.
    - Abraco intencional: **`>= 0,78–0,88 m`** com bracos FK curvados em torno dos ombros — **nunca** fundir cabecas ou peitos (`< 0,72 m`).
    - Distancia minima de paredes/portas: **`>= 0,55 m`**.
  - **Apoio no chao/moveis e desvios de caminho:** em poses sentadas/ajoelhadas/engatinhando, mantenha `min_z >= floor_z - 0,01 m` (joelhos e pes nunca abaixo do piso!), coxas acima do assento e joelhos livres de tampos/escadas. Em deslocamentos (`lerp`), use `waypoint_path()` (`collision_audit.py`) para contornar cadeiras e personagens em vez de atravessa-los em linha reta.
- **Intercalar energia e pausa:** alterne planos de explicacao firme com gestos claros (`M01`), reacoes dramaticas/comicas (ex.: cliente chocado, colega avaliando motor, entrega de comissao) e closes de props/telas.
- **Fake user obrigatorio:** ative `act.use_fake_user = True` e `interp = 'BEZIER'` (ou `'CONSTANT'`) em Blender 5.0+ percorrendo `act.layers -> strips -> channelbags -> fcurves -> keyframe_points`, salvando com `compress=True`.

### 4. Auditoria Visual e Geometrica (BVH) Multi-Frame Obrigatoria

Nunca entregue sem provar que as `Actions` tocam, deformam bem e **nao colidem** em movimento:

- Reabra o `.blend` salvo, teste poses de todos os personagens (frente + close de manga/pele + close de pega de props) em `audit_elenco_props.png`.
- **Teste `--mode motion_check` + `collision_audit.audit_frame_collisions()` antes de qualquer entrega ou render final:** renderize 4 instantes (`u = 0.08, 0.36, 0.66, 0.92`) de cenas representativas, salve a grade `audit_motion.png`, calcule o **MAE entre quadros consecutivos** (`np.mean(np.abs(f2 - f1)) > 1.5`) e rode `collision_audit.py` nos 4 instantes para garantir **`char_vs_char == 0`**, **`char_vs_floor/scenario == 0`**, **`prop_grounding == OK`** e **`dialogue_facing == OK`**.
- **Conferencia visual obrigatoria nas duas folhas (`audit_elenco_props.png` e `audit_motion.png`):** valide (a) pega realista de cada prop na mao, (b) ausencia de colisao/interpenetracao entre props/cenario/personagens, (c) personagens virados frente a frente em cenas de conversa e (d) coerencia visual da acao com o roteiro.
- Oculte personagens/props inativos com `hide_render = True` e `hide_viewport = True` na arvore inteira (nunca movendo para longe).

### 5. Empacotamento e Entrega

- Gere catalogo em texto (`CATALOGO_ANIMACOES_*.txt`) com codigo, categoria, intervalo de frames, interpolacao e descricao da acao.
- Empacote `.blend`, catalogo, folhas de auditoria e script em ZIP e entregue com links verificados (e copia leve `< 7 MB` no Drive `Kit Stop Motion` se solicitado).

## Armadilhas Comuns (Gotchas)

- **Bonecos 100% parados apesar das FCurves existirem:** causado por `arm.animation_data.action` ainda atribuido ao renderizar quadro a quadro com `apply_action_direct()`, fazendo `render()` resetar os ossos para `scene.frame_current`. Zere `arm.animation_data.action = None`.
- **Mangas saindo do ombro como "tambores" ao dobrar o braco:** causado por alinhar o cone em `±X` em vez do eixo do osso `UpperArm.L/R`. Sempre alinhe ao vetor `tail_local - head_local` e leve a divisao de pele no mesh para dentro da manga (`|x| > 0.53`).
- **Botas inclinadas no ar ao copiar Action entre rigs:** deixar pernas em pe na identidade `(1,0,0,0)` elimina qualquer desnivel no chao.
- **Render lento em CPU com 85k poligonos + `CORRECTIVE_SMOOTH`:** aplicar `DECIMATE 0.22` antes da armadura corta poligonos em ~4x mantendo qualidade lisa de massinha.
- **Actions sumindo ao reabrir `.blend`:** sempre setar `act.use_fake_user = True` antes de salvar.
- **Pega falsa, colisao com prop, personagem dentro do outro ou dialogo virado ao contrario:** sempre use `face_target_deg()` (frente em `-Y`, logo esquerda->direita exige `+rot_z` e direita->esquerda `-rot_z`), respeite `>= 1,15–1,40 m` de separacao e valide `audit_frame_collisions()` nos 4 instantes do `motion_check`.

---
name: fazer-cenarios
description: Criar e editar cenários 3D editáveis no Blender no estilo de massinha fosca aprovado, com física real de gravidade e colisão, objetos separados, câmeras 9:16, renders de prévia e ZIP. Usar para qualquer tema (escola, obra, oficina, trabalho, futebol ou roteiro), preservando o mesmo jeito visual e verificando apoios, cadeiras, articulações e física. Não confundir manter o estilo com copiar o tema ou os mesmos objetos.
---

# Fazer cenários

> **Versão Markdown completa para consulta e uso em outra IA.** As instruções e todos os scripts estão incluídos neste arquivo. Os blocos de código devem ser salvos com os nomes indicados antes de executar no Blender. A imagem `assets/referencia-aprovada.png` pertence à skill instalada e não está incorporada neste Markdown: para comparar o visual com precisão, envie também a imagem de referência ao Traiar. O Anexo de padrão visual descreve a aparência, as cores, a iluminação e as proporções.


## Objetivo e regra principal

Criar **novos ambientes de qualquer tema no mesmo estilo visual da referência**, com **física nativa funcionando no arquivo Blender**. A referência aprovada é a imagem `assets/referencia-aprovada.png`. Usá-la para aparência, proporções e composição; não para repetir sempre serralheria, ferramentas ou portões.

Ler esta instrução por inteiro antes de trabalhar. Ler os documentos indicados conforme a etapa. Usar os scripts como ponto de partida e modelar o conteúdo específico do pedido. Não tratar instruções textuais de “ter física” como prova de que a física foi implementada.

## 1. Entender o pedido

- Identificar tema, quantidade, ações do roteiro, personagens, formato e correção solicitada. Cumprir a quantidade explícita. Para um cenário singular, criar um cenário; para pacote sem quantidade, adotar dez quando o contexto indicar os pacotes anteriores, informando a escolha.
- Distinguir manter **o estilo** de reproduzir **uma cena específica**. Para manter o estilo, mudar os objetos/ambientes de acordo com o novo tema. Para repetir uma cena específica, abrir a referência correspondente e preservar suas escolhas visuais.
- Usar roteiros como inspiração quando o pedido for de cenários. Não trocar `.blend` por imagens cena a cena ou vídeo sem uma instrução que altere a entrega.
- Criar personagens/roupas somente quando solicitados. Se houver ambiguidade material, esclarecer sem bloquear tarefas independentes. Não pedir nova aprovação para trabalho já autorizado.
- Em pedidos pontuais como “só inverte o cotovelo”, alterar apenas o necessário e preservar as partes que o usuário não pediu para mudar.

## 2. Conferir a referência e planejar

1. Abrir `assets/referencia-aprovada.png` em um visualizador. Ler [o padrão visual](#anexo-estilo).
2. Se o usuário anexar uma referência mais atual, lê-la e priorizá-la. Materializar arquivos pelo mecanismo de arquivos disponível no ambiente; não usar caminhos ou IDs de conversas antigas. Inspecionar ZIPs, imagens e arquivos relevantes antes de afirmar que os comparou.
3. Descobrir o Blender instalado e conferir a versão. Arquivos de versões mais novas podem não abrir em versões antigas; não fingir que abriu um arquivo incompatível. Usar o software compatível ou explicar a limitação.
4. Listar os ambientes e suas funções visuais. Variar a composição e os objetos relevantes, não apenas recolorir o mesmo cômodo. Para roteiros, mapear ambientes às ações.
5. Classificar cada conjunto como fixo, móvel, articulado ou animado antes de montar colisores; consultar [a física](#anexo-fisica).

## 3. Modelar no mesmo estilo

- Manter massinha 3D cartoon fosca, lisa, com volumes arredondados, geometria simples, cores suaves/claras e luz difusa. Usar a paleta e a configuração de `scripts/clay_world.py` como ponto de partida. Mudar cores/luz quando o usuário pedir.
- Não acrescentar rachaduras, grunge, noise/bump ou aparência de metal fotográfico por padrão. Formas mecânicas podem usar as cores de aço da paleta com acabamento fosco.
- Usar um diorama com base arredondada, frente aberta e paredes recortadas/removíveis. Preservar área central/frontal para os bonecos e a legenda, sem transformar tudo em uma miniatura distante.
- Manter escalas relativas coerentes: portas, móveis, ferramentas, corpo e mãos. Quando o pedido for “maior”, ampliar a área real e a circulação, não só afastar a câmera.
- Separar objetos e conjuntos úteis para mover/animar. Nomear em português; organizar coleções de cenário, móveis, objetos móveis, colisores, câmeras, luzes e personagens quando aplicável.
- Apoiar os objetos de verdade. Fazer pés, suportes, verga sobre vãos e fundo de prateleiras. Não deixar peças suspensas sem motivo na pose inicial entregue.
- Orientar assento e encosto para que a cadeira olhe para sua mesa/monitor; verificar os dois lados de mesas compartilhadas e a cadeira do chefe/professor separadamente.
- Modelar os interiores importantes: baldes, carrinhos e caixas visíveis por dentro não podem ter apenas uma tampa que parece uma abertura. Planejar também o colisor correto para esse vazio.
- Não escrever legendas, textos, marcas ou logos nos renders por padrão. Fazer textos/calendários editáveis e com dados corretos quando pedidos.

## 4. Implementar física obrigatória

Ler [o procedimento de física](#anexo-fisica) **antes** de atribuir corpos rígidos.

- Usar gravidade, Rigid Body World e colisores nativos do Blender. `scripts/physics.py` fornece funções básicas; não é um classificador automático de todos os objetos do projeto.
- Preservar os vínculos com as coleções do Rigid Body World ao reorganizar a cena; ter a propriedade `rigid_body` não basta se o objeto sair da coleção de simulação.
- Fazer piso, paredes, suportes fixos, sofás, balcões, mesas e móveis aparafusados como Passive (não deixar móveis grandes de apoio sem colisor). Fazer objetos soltos como Active, com massa, atrito (`0.72`), restituição baixa (`0.04`) e amortecimento (`linear_damping=0.20`, `angular_damping=0.30`) coerentes. Montar cadeiras/carrinhos/objetos compostos via `p.compound(...)`, preservando peças visuais separadas e proxies ocultos (`WIRE`).
- **Regra crítica para primitivas e dobradiças (`BOX`/`SPHERE`/`CYLINDER`/`CAPSULE`/`CONE`):** o Bullet centraliza colisores primitivos na **origem do objeto** (`origin`). Se uma porta, portão ou capô for modelado com pivô na quina/dobradiça, o colisor fica deslocado e explode na simulação! Sempre centralize a origem no centro da bounding box (`p.center_origin_bounds` / `ORIGIN_GEOMETRY` `center='BOUNDS'`, feito automaticamente por `p.active`/`p.passive`) e passe o pivô da dobradiça apenas no Empty do `p.hinge(..., pivot=...)`.
- **Apoio exato sem salto nem afundamento:** usar `p.snap_to_surface(ob, support_z)` em todo objeto apoiado (e `use_margin=False` em primitivas / `0.001` em `CONVEX_HULL`) para evitar o salto de `+3 mm` no frame 2.
- Usar constraints em portas e mecanismos que precisam de limite ou articulação (`p.hinge(..., axis='X'|'Y'|'Z')`). Não tornar cada tábua/parafuso um corpo livre nem deixar uma porta desmontar da parede.
- Manter o cenário estável no início. Os objetos soltos podem responder à gravidade e ao contato; não precisam começar caindo, empilhados de forma precária ou deslizando.
- Testar simulação avançando os frames em sequência. Conferir queda, colisão, repouso de todos os corpos ativos (`verify_scene.py` agora testa repouso real de todas as raízes `ACTIVE`) e mecanismos pertinentes. Se o ambiente só tiver peças fixas, testar o piso com uma sonda temporária e removê-la da entrega.
- Salvar no frame inicial, com o mundo físico e os vínculos persistidos. Após alterar geometria, massa, escala ou colisores, chamar `p.invalidate_cache()` e testar de novo.

### Auditoria e preparação para vídeo vertical 9:16 (lentes 29–35 mm)

Ao auditar pacotes prontos (ex.: oficina, sala, obra) ou criar cenários para filmagem stop motion 9:16 com câmeras perspectiva `29–35 mm`:

- **Nunca vazar fundo cinza nem bloquear a câmera:** estender o piso frontal, elevar paredes laterais/traseira para **`6,5 m`** e fechar parede lateral direita + teto com luminárias de estúdio para evitar vazamento em ângulos baixos/contra-plongée; **nunca** adicionar parede frontal (`Y < ymin`), mantendo **≥ 4,0 m livres** à frente do ponto principal de atuação para recuo da câmera.
- **Cenários externos (ex.: pátio/fachada):** criar paredão distante de céu fosco (`Ceu_Backdrop_Fundo/Esq/Dir`) e manter extensões laterais da fachada abaixo da altura do horizonte (~`3,9 m`) para o céu azul aparecer limpo sem cortes.
- **Veículos e móveis articuláveis:** quando o roteiro pedir abrir/fechar partes (ex.: capô de carro aberto nas Dicas 1–5 e fechado na entrega da Dica 8), modelar peça separada (`Carro_Capo` com pivô na base do para-brisa), interior detalhado (bloco de motor, bateria, radiador, tampa de óleo) e vareta ocultável (`hide_render`).
- **Aparência 100% fosca consistente (Cycles + Workbench):** limpar links de `Normal`/`Roughness`/`Metallic`/`Bump` em **todos** os materiais existentes, mantendo `Roughness >= 0.85`, `Specular IOR Level <= 0.14` e tanto `mat.diffuse_color` quanto `Principled BSDF Base Color` atualizados para o Workbench `STUDIO`/`TEXTURE` renderizar as cores corretas.
- **Fallback OpenGL em CPU (Windows sem `GL_ARB_shader_draw_parameters`):** se o driver da GPU integrada falhar ao compilar shaders Workbench, carregar `opengl32.dll` + `libgallium_wgl.dll` do Mesa3D (`GALLIUM_DRIVER=llvmpipe`, `LP_NUM_THREADS=4`) via `ctypes.WinDLL` antes de `import bpy`.

## 5. Câmeras, render e validação

1. Para Reels/Shorts, salvar em **1080 × 1920, 9:16, 100%**, com câmera vertical ativa. Oferecer câmera frontal e detalhe quando úteis. Para outro formato explícito, seguir o pedido.
2. Ajustar câmera/escala depois de modelar. Não cortar partes importantes. O mesmo `ortho_scale` não dá a mesma cobertura em orientações diferentes; olhar o render.
3. Usar iluminação de estúdio suave do módulo. Para cenas externas ou sol de fim de manhã solicitados, adaptar a luz mantendo o aspecto de massinha. Não presumir suporte a GPU ou denoising em qualquer Blender.
4. Salvar a configuração final antes de reduzir amostras/porcentagem para prévias. Os PNGs de prévia podem ser 540 × 960; informar essa diferença sem prometer que são 1080 × 1920.
5. Reabrir cada `.blend` e executar `scripts/verify_scene.py`. Examinar o JSON e corrigir erros. O script confere configuração e presença de física; completar com os testes específicos e inspeção visual.
6. Verificar cada prévia. Conferir também frente/lateral quando houver mãos, pega em objeto, cotovelos ou articulações; ler [personagens](#anexo-personagens).
7. Usar renders reais da geometria entregue. Não usar imagens geradas para disfarçar um `.blend` diferente. Não afirmar pixel a pixel idêntico entre versões/máquinas; preservar a direção visual aprovada.

## 6. Entregar

- Empacotar recursos externos necessários e conferir que o arquivo abre sem depender do computador de origem.
- Preparar um `.blend` por ambiente quando isso facilitar edição, PNGs individuais, uma prévia geral e instruções curtas em português. No ZIP, excluir backups `.blend1`, caches e temporários. Separar personagens se o pacote ficar pesado.
- Informar nas instruções: abrir, trocar câmera, trazer personagens via Append, iniciar/reiniciar a simulação, intervalo de frames e quais objetos são móveis/fixos.
- Validar integridade e quantidade do ZIP. Salvar as entregas no mecanismo persistente de arquivos disponível. Em revisões, manter a identidade do item e a versão correta.
- Entregar um link verificado e uma prévia. Se um link local não funcionar, usar um link persistente confirmado, sem inventar URLs.
- Ser preciso sobre o resultado: testes e estrutura válidos não substituem a revisão visual, e um bom render não comprova a simulação. Nunca dizer que uma instalação, física ou upload funcionou sem evidência.

## Uso pelo Traiar ou por outra IA

Ler [a execução passo a passo](#anexo-execucao). Manter a pasta completa da skill, incluindo scripts e referência visual; apenas colar o Markdown não transfere esses arquivos. Os scripts usam caminhos relativos à própria pasta e rodam no Blender, sem depender de uma conta, pasta Windows ou ferramenta exclusiva do ChatGPT. Substituir apenas o acesso aos arquivos e a entrega pelo recurso equivalente do ambiente.


---

<a id="anexo-estilo"></a>

# Anexo: Padrão visual

# Padrão visual aprovado

Usar `../assets/referencia-aprovada.png` como âncora visual. O que deve continuar igual é a linguagem visual; serralheria é apenas o exemplo. Os números e títulos da imagem pertencem ao catálogo, não aos ambientes: não copiá-los para os renders de vídeo.

## Características

- Diorama de base retangular grossa, bordas arredondadas e superfície clara.
- Ambiente aberto na frente e, normalmente, à direita; paredes atrás e à esquerda em interiores.
- Massinha lisa, fosca, cartoon. Cantos arredondados com bevel curto de 3 segmentos, formas simples, volumes legíveis. Sem rachaduras, microtextura, sujeira fotográfica ou reflexos cromados.
- Cores creme/bege na estrutura, azul e verde suaves nos móveis, madeira caramelo, vinho/laranja/amarelo como acentos. Mudar a paleta se a instrução atual pedir outra.
- Luz grande e difusa, sombra macia de contato e fundo claro. Evitar contrastes dramáticos ou neblina cinematográfica por padrão.
- Objetos reconhecíveis com detalhes seletivos, preservando o espaço central para atuação dos bonecos.
- Câmera elevada em três quartos e ortográfica. Para vídeo, usar 9:16; o catálogo horizontal é apenas uma montagem das prévias.

## Parâmetros de partida

| Elemento | Ponto de partida |
|---|---|
| Piso do ambiente | 10 × 8 unidades, ajustável ao conteúdo |
| Base | 10,4 × 8,4 × 0,44; topo próximo do chão |
| Parede | altura 3,8; espessura 0,2 |
| Roughness | 0,86 |
| Bevel | normalmente 0,07; limitar a 40% da menor dimensão |
| Câmera geral | posição (10, -17, 13), alvo (0, 0,4, 1,1) |
| Orthographic scale vertical | 23 para 10 × 8; ajustar após olhar o render |
| Saída final | 1080 × 1920, 100%, 30 fps |
| Prévia | 540 × 960 quando conveniente |

Converter cores sRGB para linear ao configurar Base Color. Usar nomes de tipos de nós, como `BSDF_PRINCIPLED` e `BACKGROUND`, em vez dos nomes traduzidos.

A escala visual continua métrica: um boneco pode ter aproximadamente 2 unidades de altura. Não reduzir tudo sem ajustar gravidade, massas e margens. Para massinha com física, o material continua fosco; física não significa transformar o cenário em fotografia realista.


---

<a id="anexo-fisica"></a>

# Anexo: Física obrigatória

# Física do cenário

## 1. Classificar antes de configurar

| Tipo | Configuração de partida | Exemplo |
|---|---|---|
| Estrutura fixa | Passive | piso, parede, bancada fixa, sofá, balcão, estante |
| Peça livre sólida | Active, massa coerente | bola, caixa, ferramenta |
| Conjunto móvel | `p.compound(...)` com proxies ocultos | cadeira, carrinho |
| Peça articulada | Active (origem centralizada) + constraint `p.hinge` | porta/portão/capô em dobradiça |
| Elemento animado por controle | kinematic/Animated, conforme a cena | objeto carregado ou empurrado por personagem |
| Personagem rigado | manter rig; proxies cinemáticos quando precisos | mãos/corpo em contato com objetos (`collision_audit.py`) |

### Escala de móveis compatível com os bonecos de massinha (`2,00–2,25 m` de altura, `~1,0 m` de largura)

| Elemento | Medida recomendada | Observação |
|---|---|---|
| Assento de cadeira / sofá / banco | altura `0,45–0,48 m`, largura `>= 0,58 m` | Pernas e quadril não atravessam o assento |
| Tampo de mesa / escrivaninha | topo `0,85–0,92 m`, vão livre inferior `>= 0,72 m` | Evita joelhos/coxas atravessarem o tampo |
| Espaçamento entre cadeiras lado a lado | centro-a-centro `>= 1,35 m` | Evita colisão entre personagens sentados |
| Portas e vãos de passagem | largura `>= 1,40 m`, altura `>= 2,50 m` | Passagem limpa de cabeça/chapéu e ombros |

Não adicionar rigid body livre a cada peça de um móvel: pernas e tampo não devem sair voando separadamente. Manter o visual separado e parentear a um corpo/proxy raiz via `p.compound(...)`. Para deixar espaço sob uma mesa, usar colisores de tampo e pés; uma caixa grande ao redor de tudo bloqueia um boneco que passa por baixo. **Nunca** deixar móveis grandes interagíveis (`Sofa`, `Mesa`, `Balcao`, `Muro`) sem colisor `PASSIVE`.

### Receita de conjunto móvel (Compound)

Use `p.compound(root, collider_parts, visual_parts=(), mass=6.0)` (que executa `view_layer.update()`, configura `COMPOUND`, parenteia com `matrix_parent_inverse` correto e oculta os proxies em `WIRE` sem Z-fighting):

```python
root = c.box('Cadeira_Sala', (1.25, 0.05, 0.48), (0.52, 0.50, 0.07), 'verde')
partes = [
    c.box('Cadeira_Col_Assento', (1.25, 0.05, 0.48), (0.50, 0.48, 0.06), 'verde'),
    c.box('Cadeira_Col_Encosto', (1.25, -0.18, 0.76), (0.50, 0.07, 0.50), 'verde'),
    # ... 4 pés com BOX
]
p.compound(root, partes, mass=6.0)
p.snap_to_surface(root, p.surface_top_z(floor))
```

Não reorganizar os objetos removendo-os da coleção física. Simular e testar tanto repouso do conjunto quanto apoio no assento/tampo e empurrão cinemático; só existir um `COMPOUND` não comprova que seus filhos foram incluídos corretamente.

## 2. Configurar o mundo

Preservar a coleção de corpos de `scene.rigidbody_world.collection` e a coleção de constraints de `scene.rigidbody_world.constraints`. Ao organizar objetos, não desvinculá-los dessas coleções: um objeto pode ter `rigid_body` e mesmo assim não participar da simulação se estiver fora da coleção física. Vincular também às coleções visuais desejadas, preservando os vínculos físicos. Conferir isso depois de qualquer reorganização.

Usar unidades métricas, escala `1.0` e gravidade `Z = -9.81`. Trabalhar com substeps escalados para **~240 Hz efetivos** (`substeps_per_frame = max(4, round(240 / fps))`, ou seja, `8` a `30 fps` — padrão — e `10` a `24 fps`) e **`solver_iterations = 25`**. Parâmetros padrão para massinha fosca estável: `friction = 0.72`, `restitution = 0.04`, `linear_damping = 0.20`, `angular_damping = 0.30`. Usar `use_margin = False` em primitivas (`BOX`/`SPHERE`/`CYLINDER`/`CAPSULE`/`CONE`/`COMPOUND`) e `collision_margin = 0.001` (`mesh_source = 'BASE'` se tiver `BEVEL`) em `CONVEX_HULL`/`MESH` para evitar saltos de `+3 mm` no repouso.

Aplicar escala antes de criar o corpo rígido e centralizar a origem (`ORIGIN_GEOMETRY`, `center='BOUNDS'`) antes de criar colisores primitivos (`p.active`/`p.passive` fazem isso automaticamente). Não aplicar transformações de armaduras ou pivôs de mecanismos sem verificar a animação. Sempre chamar `p.invalidate_cache()` após criar/alterar corpos ou keyframes.

## 3. Escolher colisores

- `BOX`: caixas e componentes retangulares (exige origem no centro geométrico da malha!).
- `SPHERE`: objetos realmente esféricos (origem no centro geométrico).
- `CONVEX_HULL`: peças convexas livres, com boa estabilidade (use `p.snap_to_surface` ao apoiar).
- `MESH`: estruturas estáticas côncavas (`PASSIVE`) quando necessário, cuidando do custo.
- `COMPOUND` / proxies (`p.compound`): cadeira, carrinho, balde vazio e outros conjuntos com vazios importantes.

**Um Convex Hull de um balde tampa o interior da colisão**, mesmo que a malha visual tenha abertura. Se o vídeo precisa colocar objetos dentro, modelar paredes e fundo no colisor composto. Não prometer colisão interna apenas por a imagem parecer oca.

Para proxies, `p.compound` mantém os colisores ocultos no render (`hide_render = True`, `display_type = 'WIRE'`), mas dentro da coleção de simulação para que o Bullet os avalie normalmente sem Z-fighting sobre a malha visual.

## 4. Apoio e estabilidade

Apoiar peças usando `p.snap_to_surface(ob, support_z)` sobre a superfície de apoio (`p.surface_top_z(suporte)`), sem interpenetração profunda nem queda inicial não solicitada. Escolher massa relativa: ferramenta leve, caixa média, móvel mais pesado. Manter atrito `~0.72`, restituição `~0.04` e damping (`0.20 / 0.30`) para evitar objetos deslizando ou quicando como borracha.

Ao montar pilhas ou mecanismos, conferir o centro de massa, suportes e limites. Portas e portões construídos com vértices deslocados do pivô **devem** ter a origem centralizada no bbox antes do rigid body, posicionando a dobradiça apenas pelo Empty do `p.hinge(door, support, pivot, min_angle, max_angle, axis='Z'|'X'|'Y')`.

Não ligar Cloth/Soft Body indiscriminadamente por chamar o estilo de “massinha”. O padrão é aparência de massinha com física de corpos rígidos estáveis. Deformação de tecido/massinha só quando a ação exigir e for testada.

## 5. Testar de verdade

1. Salvar uma cópia de trabalho e configurar o intervalo do cache.
2. Avançar frame a frame em sequência (`p.step_to`); apenas saltar para o último frame pode não avaliar o Bullet corretamente.
3. Verificar se **nenhum** corpo `ACTIVE` em repouso deriva ou gira (`dp <= 0.04 m`, `dRot <= 8°`). O `verify_scene.py` agora executa automaticamente essa verificação de repouso e o checador de `origin_offset`, integridade `COMPOUND` e móveis grandes sem colisor.
4. Testar colisões e estabilidade relevantes, incluindo a queda de uma peça no assento/bancada e a abertura de portas. Conferir que peças fixas não se deslocam.
5. Quando houver contato planejado, animar um proxy cinemático/atuador para empurrar a peça e confirmar a resposta; usar `p.bake_shot_physics()` quando o vídeo precisar reproduzir física real quadro a quadro.
6. Se uma área só tiver estruturas fixas, usar uma sonda temporária para testar colisão (`--probe-support`) e removê-la antes da entrega.
7. Voltar ao frame inicial, limpar/inutilizar cache de testes (`p.invalidate_cache()`), salvar e reabrir. Se bakear para entrega, guardar o cache necessário e testar a portabilidade.

O script `test_physics.py` verifica queda, repouso no piso, estabilidade, empurrão por um atuador cinemático, porta articulada com origem na quina, conjunto `COMPOUND` (repouso + apoio no assento + empurrão), `snap_to_surface` sem salto e `bake_shot_physics`. Ampliar os testes de acordo com o cenário.


---

<a id="anexo-personagens"></a>

# Anexo: Personagens e articulações

# Personagens e correções de pose

Criar ou adaptar personagens apenas quando pedidos. Personagens não estão embutidos nesta skill; usar a referência atual fornecida pelo usuário.

Preservar rosto, proporções e identidade. Manter palmas largas, cheias e dedos arredondados quando a referência for assim; não afinar mãos e braços em busca de realismo. Comparar mão aberta com mão aberta e pega fechada com pega fechada. O grupo Hand pode conter vértices do antebraço; inspecionar a malha antes de medir volumes.

Diagnosticar separadamente geometria, pesos, rotação de punho, pole target/pole_angle do IK e pose. Não modelar uma nova mão para corrigir apenas uma rotação. Não manter a rotação horizontal da T-pose quando o braço abaixa. Alinhar o punho ao antebraço e usar pronação/supinação plausível.

Não inverter todos os cotovelos automaticamente: a direção de dobra aprovada pelo usuário prevalece. Em “só inverter o cotovelo”, preservar a matriz do punho, os acessórios e o restante da geometria; comprovar a troca de lado do cotovelo em relação ao eixo ombro-punho.

Suavizar pesos no ombro/cotovelo/punho e conferir volume. Proteger peito, pescoço e roupa ao substituir partes, preservar UVs e fechar transições. Não deixar dedos, mangas ou antebraços flutuantes.

Vincular capacete/lápis à cabeça e prancheta à mão. Conferir o contato real dos dedos com a borda do objeto. Testar os controles depois de salvar e reabrir. A existência de nomes de ações não prova que as animações continuam compatíveis.

Para física, manter o rig de animação. Criar proxies cinemáticos de contato se necessário; não transformar o corpo inteiro em ragdoll sem pedido. Objetos carregados podem alternar entre Animated e simulado em frames planejados, com teste da transição e sem duplicar o controle de movimento.


---

<a id="anexo-execucao"></a>

# Anexo: Execução passo a passo para o Traiar

# Execução para o Traiar ou outra IA

## Arquivos necessários

- `SKILL.md`: regras e sequência completa.
- `assets/referencia-aprovada.png`: âncora visual do estilo.
- `scripts/clay_world.py`: paleta, formas básicas, palco, câmeras, luz e salvamento.
- `scripts/physics.py`: mundo, corpos rígidos, dobradiça e avaliação da simulação.
- `scripts/test_physics.py`: teste real de queda/colisão/estabilidade.
- `scripts/verify_scene.py`: conferência de um arquivo salvo.

Não depender de um caminho desta conversa. Definir `SKILL_DIR` como o diretório que contém este `SKILL.md`. Definir `OUT_DIR` fora da pasta da skill. Descobrir o executável Blender disponível (`blender --version` ou caminho absoluto confirmado). Os módulos `bpy` e `mathutils` são fornecidos pelo Blender; não tentar rodá-los com Python comum.

## Passo a passo

1. Abrir a referência e ler as regras visual/física. Planejar os objetos do novo tema e seus papéis físicos.
2. Criar um script de modelagem temporário. Adicionar `SKILL_DIR/scripts` ao `sys.path`. Importar `clay_world` e `physics`.
3. Reiniciar a cena, criar o mundo físico, montar a base e modelar os objetos temáticos. O módulo não gera ambientes completos sozinho.
4. Atribuir colisores, massas, vínculos e constraints. Fazer os testes físicos exigidos pela ação. Corrigir apoios e interseções.
5. Configurar câmeras/luz, olhar uma primeira prévia, ajustar e só então gerar o lote.
6. Salvar/reabrir, validar, renderizar as prévias finais e empacotar a entrega.

## Exemplo mínimo de integração

```python
import sys
from pathlib import Path
# Trocar pelos caminhos reais do ambiente; manter os scripts juntos.
SKILL_DIR = Path('/caminho/fazer-cenarios')
OUT_DIR = Path('/caminho/entrega')
sys.path.insert(0, str(SKILL_DIR / 'scripts'))
import bpy
import clay_world as c
import physics as p

c.reset('Ambiente temático')
p.world(end=180)
floor = c.stage(width=10, depth=8)
# Exemplo de apoio fixo e peça livre: completar com o tema solicitado.
table = c.box('Bancada fixa', (0, 2, .65), (2.4, 1.2, 1.15), 'madeira')
p.passive(table)
ball = c.sphere('Peça móvel', (0, 2, 1.45), (.15, .15, .15), 'vinho')
p.active(ball, mass=.5, shape='SPHERE')
c.setup_scene()
# Testar a física, depois voltar ao frame inicial para salvar.
p.step_to(90)
assert p.evaluated_position(ball).z > 1.2
bpy.context.scene.frame_set(1)
c.save_and_preview(OUT_DIR/'01_Ambiente.blend', OUT_DIR/'01_Ambiente.png')
```

O exemplo explica a integração; não entregar uma bancada genérica no lugar do ambiente pedido. Para uma mesa aberta por baixo, modelar tampo/pés e os colisores adequados, não o bloco de apoio simplificado do exemplo.

## Comandos

```text
blender -b --disable-autoexec --python-exit-code 1 --python SCRIPT_DE_MODELAGEM.py
blender -b --disable-autoexec --python-exit-code 1 --python SKILL_DIR/scripts/test_physics.py -- --outdir OUT_DIR/teste --render
blender -b --disable-autoexec --python-exit-code 1 --python SKILL_DIR/scripts/verify_scene.py -- OUT_DIR/01_Ambiente.blend --probe-support Piso --report OUT_DIR/verificacao.json
```

Usar `--python-exit-code 1` para que exceções Python também produzam falha no processo. Conferir o relatório recém-gerado, não apenas a existência de um arquivo antigo. Resolver os caminhos dos exemplos antes de executar; não passar literalmente `SKILL_DIR` ao shell. No PowerShell, colocar o caminho do executável entre aspas e usar `&` para executá-lo; passar argumentos em lista, sem construir comandos a partir de texto não confiável.

A sonda procura uma área livre sobre o suporte para não confundir uma cadeira sobre o piso com falha de colisão do piso. Se não houver espaço ou o suporte tiver forma irregular, indicar `--probe-xy X Y` com um ponto desobstruído dentro da superfície. Não interpretar a falha de uma sonda bloqueada por outro objeto como prova de que a física inteira está errada.

## O que comprovar

- arquivo editável com aparência e enquadramento aprovados;
- resolução final salva em 1080 × 1920 a 100%;
- objetos corretamente apoiados e com colisão coerente;
- gravidade/repouso e mecanismos testados na cena pertinente;
- ausência de texturas/fontes externas faltantes;
- prévias correspondentes aos arquivos, com tamanho informado;
- pacote íntegro e link de download confirmado.

O teste pode retornar sucesso na física e falhar no render por uma capacidade ausente do Blender. Corrigir a renderização e testar novamente; não transformar esse sucesso parcial em uma entrega concluída. O módulo deixa denoising desativado para portabilidade; habilitá-lo só se a instalação suportar o recurso. Aumentar amostras na renderização final conforme necessário.


---

# Scripts completos

Criar uma pasta `scripts` e salvar cada bloco no arquivo indicado. Manter os quatro scripts juntos. Executá-los com o Python do Blender, conforme os comandos do anexo de execução. São módulos de apoio: completar a modelagem específica do tema solicitado e verificar a física de cada novo ambiente.

## scripts/clay_world.py

```python
"""Primitivas e configuracao visual portavel; executar dentro do Blender."""
import bpy
from mathutils import Vector
from pathlib import Path
PALETTE={'creme':'F4E6CC','parede':'E9CFA9','azul':'6AACC1','azulescuro':'335E78','verde':'72A58A','amarelo':'F2C759','laranja':'E58C54','vinho':'9C4F66','branco':'FFF5E4','madeira':'C99461','marrom':'795444','preto':'36454A','aco':'647E8C'}
def reset(name):
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.scene.name=name

def material(color):
    h=PALETTE.get(color,color).lstrip('#')
    if len(h)!=6:raise ValueError('Cor deve ser nome da paleta ou RGB hexadecimal de 6 digitos')
    name='Massinha lisa | '+h
    if bpy.data.materials.get(name):return bpy.data.materials[name]
    rgb=[int(h[i:i+2],16)/255 for i in (0,2,4)];rgb=[x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in rgb]
    m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*rgb,1)
    p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value=(*rgb,1)
    p.inputs['Roughness'].default_value=.86
    p.inputs['Metallic'].default_value=0.0
    if 'Specular IOR Level' in p.inputs:p.inputs['Specular IOR Level'].default_value=.14
    return m

def box(name,location,size,color='madeira',bevel=.07):
    if min(size)<=0:raise ValueError('Dimensoes devem ser positivas')
    bpy.ops.mesh.primitive_cube_add(size=1,location=location);o=bpy.context.object;o.name=name;o.dimensions=size
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(material(color))
    if bevel:
        b=o.modifiers.new('Bordas arredondadas','BEVEL');b.width=min(bevel,min(size)*.4);b.segments=3;o.modifiers.new('Normais suaves','WEIGHTED_NORMAL')
    return o

def sphere(name,location,radii,color='vinho'):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=16,radius=1,location=location);o=bpy.context.object;o.name=name;o.scale=radii
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.data.materials.append(material(color))
    for p in o.data.polygons:p.use_smooth=True
    return o

def rod(name,a,b,radius=.04,color='aco'):
    a,b=Vector(a),Vector(b)
    if (b-a).length<1e-6:raise ValueError('Extremos coincidentes')
    bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=radius,depth=(b-a).length,location=(a+b)/2);o=bpy.context.object;o.name=name;o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler();o.data.materials.append(material(color))
    v=o.modifiers.new('Borda suave','BEVEL');v.width=min(radius*.2,.025);v.segments=3;o.modifiers.new('Normais suaves','WEIGHTED_NORMAL');return o

def stage(width=10,depth=8,walls=True):
    from physics import passive
    base=box('Base do diorama',(0,0,-.22),(width+.4,depth+.4,.44),'madeira',.2)
    # O tampo superior e plano: o colisor nao inclui uma borda elevada inexistente.
    floor=box('Piso',(0,0,.025),(width+.15,depth+.15,.1),'creme');passive(floor)
    if walls:
        passive(box('Parede fundo',(0,depth/2,1.9),(width+.2,.2,3.8),'parede'))
        passive(box('Parede lateral',(-width/2,0,1.9),(.2,depth+.1,3.8),'parede'))
    outside=box('Solo externo',(0,0,-.5),(200,200,.1),'creme',0);passive(outside)
    return floor

def setup_scene(width=10,depth=8):
    s=bpy.context.scene;s.world=bpy.data.worlds.new('Ambiente suave');s.world.use_nodes=True
    bg=next(n for n in s.world.node_tree.nodes if n.type=='BACKGROUND');bg.inputs[0].default_value=(.66,.77,.9,1);bg.inputs[1].default_value=.4
    for name,power,size,loc in [('Luz principal',1400,7,(1,-5,10)),('Preenchimento',800,6,(-6,-1,7)),('Recorte',1000,5,(3,6,8))]:
        data=bpy.data.lights.new(name,'AREA');data.energy=power;data.shape='DISK';data.size=size;o=bpy.data.objects.new(name,data);s.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector((0,0,1))-o.location).to_track_quat('-Z','Y').to_euler()
    for name,loc,scale in [('Camera_Vertical',(10,-17,13),max(width,depth)*2.3),('Camera_Frontal',(0,-18,9),max(width,depth)*2.07),('Camera_Detalhe',(7,-12,7),max(width,depth)*1.61)]:
        data=bpy.data.cameras.new(name);data.type='ORTHO';data.ortho_scale=scale;o=bpy.data.objects.new(name,data);s.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector((0,.4,1.1))-o.location).to_track_quat('-Z','Y').to_euler()
    s.camera=bpy.data.objects['Camera_Vertical'];s.render.engine='CYCLES';s.cycles.samples=32;s.cycles.use_denoising=False;s.cycles.max_bounces=4
    s.render.resolution_x=1080;s.render.resolution_y=1920;s.render.resolution_percentage=100;s.render.fps=30;s.view_settings.view_transform='AgX'
    return s

def save_and_preview(blend,preview,percentage=50,samples=8):
    blend,preview=Path(blend).resolve(),Path(preview).resolve()
    if blend.suffix.lower()!='.blend' or preview.suffix.lower()!='.png':raise ValueError('Usar .blend e .png')
    if not 1<=percentage<=100 or samples<1:raise ValueError('Qualidade invalida')
    blend.parent.mkdir(parents=True,exist_ok=True);preview.parent.mkdir(parents=True,exist_ok=True)
    s=bpy.context.scene;s.render.image_settings.file_format='PNG';s.render.filepath=str(preview);bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(blend),compress=True)
    old=(s.render.resolution_percentage,s.cycles.samples)
    try:s.render.resolution_percentage=percentage;s.cycles.samples=samples;bpy.ops.render.render(write_still=True)
    finally:s.render.resolution_percentage,s.cycles.samples=old
```

## scripts/physics.py

```python
"""Fisica nativa do Blender (Bullet). Configurar antes de animar/bakear os objetos."""
import math
import bpy
from mathutils import Quaternion, Vector

_PRIMITIVE_SHAPES = ('BOX', 'SPHERE', 'CYLINDER', 'CAPSULE', 'CONE')


def invalidate_cache():
    """Invalida o cache Bullet para forcar reavaliacao apos edicoes ou keyframes."""
    s = bpy.context.scene
    w = s.rigidbody_world
    if w and w.point_cache:
        fs = w.point_cache.frame_start
        w.point_cache.frame_start = fs + 1
        w.point_cache.frame_start = fs
        try:
            bpy.ops.ptcache.free_bake_all()
        except Exception:
            pass
    s.frame_set(s.frame_start)
    bpy.context.view_layer.update()


def world(end=180, fps=30, substeps=None, solver_iterations=25):
    """Inicializa o Rigid Body World em escala metrica (~240 Hz efetivo)."""
    s = bpy.context.scene
    s.unit_settings.system = 'METRIC'
    s.unit_settings.scale_length = 1.0
    s.gravity = (0.0, 0.0, -9.81)
    s.use_gravity = True
    if fps is not None:
        s.render.fps = int(fps)
        s.render.fps_base = 1.0
    if s.rigidbody_world is None:
        bpy.ops.rigidbody.world_add()
    w = s.rigidbody_world
    w.enabled = True
    w.substeps_per_frame = int(substeps) if substeps is not None else max(4, round(240 / max(1, s.render.fps)))
    w.solver_iterations = int(solver_iterations)
    w.point_cache.frame_start = 1
    w.point_cache.frame_end = int(end)
    s.frame_start = 1
    s.frame_end = int(end)
    invalidate_cache()
    return w


def origin_offset(ob):
    """Distancia entre a origem do objeto e o centro geometrico da bounding box."""
    bpy.context.view_layer.update()
    if not ob.bound_box:
        return 0.0
    center = sum((ob.matrix_world @ Vector(v) for v in ob.bound_box), Vector()) / 8.0
    return (center - ob.matrix_world.translation).length


def center_origin_bounds(ob):
    """Centraliza a origem no centro do bbox (preservando filhos), evitando colisor deslocado."""
    if ob.type != 'MESH':
        return ob
    if bpy.context.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')
    bpy.context.view_layer.objects.active = ob
    child_mats = [(ch, ch.matrix_world.copy()) for ch in ob.children]
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.origin_set(type='ORIGIN_GEOMETRY', center='BOUNDS')
    bpy.context.view_layer.update()
    for ch, wm in child_mats:
        ch.matrix_parent_inverse = ob.matrix_world.inverted()
        ch.matrix_world = wm
    bpy.context.view_layer.update()
    return ob


def _mesh_world_bounds_z(ob):
    """Retorna (min_z, max_z) em coordenadas de mundo incluindo filhos MESH."""
    bpy.context.view_layer.update()
    zs = []
    stack = [ob]
    while stack:
        cur = stack.pop()
        if cur.type == 'MESH' and cur.bound_box:
            for v in cur.bound_box:
                zs.append((cur.matrix_world @ Vector(v)).z)
        stack.extend(cur.children)
    if not zs:
        return ob.matrix_world.translation.z, ob.matrix_world.translation.z
    return min(zs), max(zs)


def surface_top_z(ob):
    """Retorna o topo em Z (em mundo) de uma superficie/suporte."""
    return _mesh_world_bounds_z(ob)[1]


def snap_to_surface(ob, support_z, gap=0.0005):
    """Apoia exatamente o objeto (e seus filhos) sobre support_z sem interpenetrar."""
    min_z, _ = _mesh_world_bounds_z(ob)
    dz = (float(support_z) + float(gap)) - min_z
    ob.location.z += dz
    bpy.context.view_layer.update()
    return ob


def _ensure_in_rb_collection(ob):
    w = bpy.context.scene.rigidbody_world
    if w and w.collection and ob.name not in w.collection.objects:
        w.collection.objects.link(ob)


def _body(
    ob,
    kind,
    shape,
    friction=0.72,
    restitution=0.04,
    linear_damping=0.20,
    angular_damping=0.30,
    margin=None,
    auto_center_origin=True,
):
    if ob.type != 'MESH':
        raise ValueError('Rigid body exige malha')
    if bpy.context.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if auto_center_origin and shape in _PRIMITIVE_SHAPES and origin_offset(ob) > 1e-4:
        center_origin_bounds(ob)
    if bpy.context.scene.rigidbody_world is None:
        world()
    if ob.rigid_body is None:
        bpy.ops.rigidbody.object_add()
    _ensure_in_rb_collection(ob)
    r = ob.rigid_body
    r.type = kind
    r.collision_shape = shape
    r.friction = float(friction)
    r.restitution = float(restitution)
    r.linear_damping = float(linear_damping)
    r.angular_damping = float(angular_damping)
    if margin is not None:
        r.use_margin = True
        r.collision_margin = float(margin)
    elif shape in ('CONVEX_HULL', 'MESH'):
        r.use_margin = True
        r.collision_margin = 0.001
    else:
        r.use_margin = False
        r.collision_margin = 0.0
    if shape in ('CONVEX_HULL', 'MESH'):
        has_bevel = any(m.type == 'BEVEL' for m in ob.modifiers)
        r.mesh_source = 'BASE' if has_bevel else 'FINAL'
    ob['papel_fisico'] = 'fixo' if kind == 'PASSIVE' else 'solto'
    return r


def passive(ob, shape='BOX', kinematic=False, **kw):
    """Configura corpo rigido PASSIVE (ou kinematic=True quando animado)."""
    r = _body(ob, 'PASSIVE', shape, **kw)
    r.kinematic = bool(kinematic)
    if kinematic:
        ob['papel_fisico'] = 'cinematico'
    return r


def active(ob, mass=1.0, shape='CONVEX_HULL', **kw):
    """Configura corpo rigido ACTIVE com parametros estaveis para massinha fosca."""
    if mass <= 0:
        raise ValueError('Massa deve ser positiva')
    r = _body(ob, 'ACTIVE', shape, **kw)
    r.mass = float(mass)
    r.use_deactivation = True
    r.deactivate_linear_velocity = 0.15
    r.deactivate_angular_velocity = 0.20
    r.use_start_deactivated = False
    return r


def compound(root, collider_parts, visual_parts=(), mass=6.0, hide_proxies=True, child_shape='BOX', **kw):
    """Monta conjunto movel COMPOUND com proxies de colisao ocultos e visual separado."""
    bpy.context.view_layer.update()
    active(root, mass=mass, shape='COMPOUND', auto_center_origin=False, **kw)
    part_mass = max(0.1, float(mass) / max(1, len(collider_parts)))
    for item in collider_parts:
        if isinstance(item, tuple):
            part, sh = item
        else:
            part, sh = item, child_shape
        active(part, mass=part_mass, shape=sh, **kw)
        bpy.context.view_layer.update()
        wm = part.matrix_world.copy()
        part.parent = root
        part.matrix_parent_inverse = root.matrix_world.inverted()
        part.matrix_world = wm
        if hide_proxies:
            part.hide_render = True
            part.display_type = 'WIRE'
            part.hide_viewport = False
    for vis in visual_parts:
        if vis.rigid_body is not None:
            bpy.ops.object.select_all(action='DESELECT')
            vis.select_set(True)
            bpy.context.view_layer.objects.active = vis
            bpy.ops.rigidbody.object_remove()
        bpy.context.view_layer.update()
        wm = vis.matrix_world.copy()
        vis.parent = root
        vis.matrix_parent_inverse = root.matrix_world.inverted()
        vis.matrix_world = wm
    invalidate_cache()
    return root


def hinge(door, support, pivot, min_angle=0, max_angle=100, axis='Z', disable_collisions=True):
    """Cria dobradica HINGE no eixo escolhido ('X', 'Y' ou 'Z') com limites em graus."""
    if door.rigid_body is None:
        raise ValueError('Porta precisa de rigid body ativo')
    if support.rigid_body is None:
        raise ValueError('Suporte precisa de rigid body')
    if door.rigid_body.type != 'ACTIVE':
        raise ValueError('Porta deve ser ativa')
    if bpy.context.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')
    rot_map = {
        'Z': (0.0, 0.0, 0.0),
        'X': (0.0, math.pi / 2.0, 0.0),
        'Y': (-math.pi / 2.0, 0.0, 0.0),
    }
    ax_key = str(axis).upper()
    if ax_key not in rot_map:
        raise ValueError("Eixo da dobradica deve ser 'X', 'Y' ou 'Z'")
    bpy.ops.object.empty_add(type='PLAIN_AXES', location=pivot, rotation=rot_map[ax_key])
    o = bpy.context.object
    o.name = 'Dobradiça | ' + door.name
    bpy.ops.rigidbody.constraint_add()
    w = bpy.context.scene.rigidbody_world
    if w and w.constraints and o.name not in w.constraints.objects:
        w.constraints.objects.link(o)
    c = o.rigid_body_constraint
    c.type = 'HINGE'
    c.object1 = door
    c.object2 = support
    c.disable_collisions = bool(disable_collisions)
    c.use_limit_ang_z = True
    c.limit_ang_z_lower = math.radians(min_angle)
    c.limit_ang_z_upper = math.radians(max_angle)
    invalidate_cache()
    return o


def evaluated_position(ob):
    """Retorna a posicao mundial avaliada pelo depsgraph no frame atual."""
    return ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).matrix_world.translation.copy()


def evaluated_transform(ob):
    """Retorna (location, quaternion) avaliados pelo depsgraph no frame atual."""
    mw = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).matrix_world
    return mw.translation.copy(), mw.to_quaternion().copy()


def step_to(frame):
    """Avanca a simulacao quadro a quadro em sequencia ate o frame alvo."""
    s = bpy.context.scene
    if frame < s.frame_current:
        s.frame_set(s.frame_start)
    for f in range(s.frame_current + 1, frame + 1):
        s.frame_set(f)
    bpy.context.view_layer.update()


def bake_shot_physics(active_objects, frame_start, frame_end, kinematic_updater=None):
    """Simula Bullet para o intervalo [frame_start, frame_end] e grava loc/quat por frame."""
    s = bpy.context.scene
    if s.rigidbody_world is None:
        world(end=frame_end)
    w = s.rigidbody_world
    w.enabled = True
    w.point_cache.frame_start = int(frame_start)
    w.point_cache.frame_end = int(frame_end)
    s.frame_start = int(frame_start)
    s.frame_end = int(frame_end)
    invalidate_cache()

    trajectories = {ob.name: {} for ob in active_objects}
    for f in range(int(frame_start), int(frame_end) + 1):
        if kinematic_updater is not None:
            kinematic_updater(f)
        s.frame_set(f)
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        for ob in active_objects:
            mw = ob.evaluated_get(dg).matrix_world
            trajectories[ob.name][str(f)] = {
                'loc': list(mw.translation),
                'quat': list(mw.to_quaternion()),
            }
    s.frame_set(int(frame_start))
    bpy.context.view_layer.update()
    return trajectories


def apply_baked_pose(ob, traj_for_ob, frame):
    """Aplica a pose gravada (loc + quaternion) de um objeto para o frame desejado."""
    if not traj_for_ob:
        return
    key = str(int(round(frame)))
    if key not in traj_for_ob:
        keys = sorted(int(k) for k in traj_for_ob.keys())
        if not keys:
            return
        nearest = min(keys, key=lambda k: abs(k - frame))
        key = str(nearest)
    pose = traj_for_ob[key]
    ob.location = Vector(pose['loc'])
    ob.rotation_mode = 'QUATERNION'
    ob.rotation_quaternion = Quaternion(pose['quat'])
```

## scripts/test_physics.py

```python
"""Smoke test real: queda, piso, dobradica de quina, composto, snap e bake."""
import argparse
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy
import bmesh
from mathutils import Vector
import clay_world as c
import physics as p

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
parser = argparse.ArgumentParser()
parser.add_argument('--outdir', type=Path, required=True)
parser.add_argument('--render', action='store_true')
a = parser.parse_args(args)
a.outdir.mkdir(parents=True, exist_ok=True)

# 1) Mundo, piso, bola, porta com origem na quina e atuadores
c.reset('Teste real de fisica')
p.world(end=180)
floor = c.stage()
c.setup_scene()
floor_top = p.surface_top_z(floor)

ball = c.sphere('Bola de teste', (-1.5, 0.0, 2.0), (0.2, 0.2, 0.2))
p.active(ball, mass=0.8, shape='SPHERE')
ball['queda_intencional'] = True

column = c.box('Suporte da porta', (2.4, 2.0, floor_top + 1.0), (0.2, 0.3, 2.0), 'madeira')
p.passive(column)

# Porta construida com pivo na borda (padrao Portao_Folha): p.active centraliza a origem!
gate_mesh = bpy.data.meshes.new('Porta_Quina_Mesh')
bm = bmesh.new()
ret = bmesh.ops.create_cube(bm, size=1.0)
bmesh.ops.scale(bm, vec=(1.2, 0.1, 1.8), verts=ret['verts'])
bmesh.ops.translate(bm, vec=(-0.6, 0.0, 0.9), verts=ret['verts'])
bm.to_mesh(gate_mesh)
bm.free()
gate = bpy.data.objects.new('Porta de teste', gate_mesh)
gate.location = Vector((2.28, 2.0, floor_top + 0.02))
bpy.context.scene.collection.objects.link(gate)
gate.data.materials.append(c.material('verde'))
p.active(gate, mass=10.0, shape='BOX')
constraint = p.hinge(gate, column, (2.28, 2.0, floor_top + 0.92), min_angle=-5, max_angle=100)

# Cone convexo apoiado exatamente no piso via snap_to_surface (sem salto +3mm)
cone_mesh = bpy.data.meshes.new('Cone_Teste_Mesh')
bm = bmesh.new()
bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=20, radius1=0.2, radius2=0.06, depth=0.5)
bm.to_mesh(cone_mesh)
bm.free()
cone = bpy.data.objects.new('Cone apoiado', cone_mesh)
cone.location = Vector((-2.8, 0.8, 0.5))
bpy.context.scene.collection.objects.link(cone)
cone.data.materials.append(c.material('laranja'))
p.active(cone, mass=1.5, shape='CONVEX_HULL')
p.snap_to_surface(cone, floor_top)

# Cadeira composta via p.compound (visual separado + proxies WIRE ocultos)
chair_root = c.box('Cadeira composta', (0.2, -0.8, 0.48), (0.50, 0.48, 0.07), 'azul')
chair_parts = [
    c.box('Cadeira_Col_Assento', (0.2, -0.8, 0.48), (0.48, 0.46, 0.06), 'azul'),
    c.box('Cadeira_Col_Encosto', (0.2, -1.01, 0.76), (0.48, 0.07, 0.50), 'azul'),
    c.box('Cadeira_Col_Pe_FL', (0.0, -0.60, 0.25), (0.07, 0.07, 0.40), 'madeira'),
    c.box('Cadeira_Col_Pe_FR', (0.4, -0.60, 0.25), (0.07, 0.07, 0.40), 'madeira'),
    c.box('Cadeira_Col_Pe_BL', (0.0, -0.99, 0.25), (0.07, 0.07, 0.40), 'madeira'),
    c.box('Cadeira_Col_Pe_BR', (0.4, -0.99, 0.25), (0.07, 0.07, 0.40), 'madeira'),
]
p.compound(chair_root, chair_parts, mass=6.0)
p.snap_to_surface(chair_root, floor_top)
seat_top = p.surface_top_z(chair_parts[0])

# Bloco que cai no assento da cadeira para comprovar que nao atravessa
seat_box = c.box('Bloco no assento', (0.2, -0.8, seat_top + 0.5), (0.18, 0.18, 0.18), 'amarelo')
p.active(seat_box, mass=0.3, shape='BOX')
seat_box['queda_intencional'] = True

# Atuadores cinematicos (empurram a bola e abrem a porta apos frame 120)
pusher = c.box('Atuador de teste', (-2.4, 0.0, floor_top + 0.15), (0.25, 0.5, 0.3), 'azul')
p.passive(pusher, kinematic=True)
pusher.keyframe_insert(data_path='location', frame=1)
pusher.keyframe_insert(data_path='location', frame=120)
pusher.location.x = -0.3
pusher.keyframe_insert(data_path='location', frame=160)
pusher.location.x = -2.4

gate_pusher = c.box('Atuador porta', (1.65, 2.55, floor_top + 0.8), (0.25, 0.25, 0.4), 'aco')
p.passive(gate_pusher, kinematic=True)
gate_pusher.keyframe_insert(data_path='location', frame=1)
gate_pusher.keyframe_insert(data_path='location', frame=120)
gate_pusher.location.y = 1.35
gate_pusher.keyframe_insert(data_path='location', frame=165)

p.invalidate_cache()
ball_0 = p.evaluated_position(ball)
gate_0, gate_q0 = p.evaluated_transform(gate)
cone_0 = p.evaluated_position(cone)
chair_0, chair_q0 = p.evaluated_transform(chair_root)

p.step_to(90)
ball_90 = p.evaluated_position(ball)
gate_90, gate_q90 = p.evaluated_transform(gate)
cone_90 = p.evaluated_position(cone)
chair_90, chair_q90 = p.evaluated_transform(chair_root)
seat_box_90 = p.evaluated_position(seat_box)

assert ball_0.z - ball_90.z > 1.0, 'Gravidade nao moveu a bola'
assert abs(ball_90.z - (floor_top + 0.20)) < 0.025, ('Bola nao apoiou no piso', list(ball_90))
gate_rest_dp = (gate_90 - gate_0).length
gate_rest_drot = math.degrees(gate_q0.rotation_difference(gate_q90).angle)
assert gate_rest_dp < 0.02 and gate_rest_drot < 2.0, ('Porta de quina instavel em repouso', gate_rest_dp, gate_rest_drot)
cone_drift = abs(cone_90.z - cone_0.z)
assert cone_drift < 0.003, ('Cone snapado saltou/afundou', cone_drift)
chair_rest_dp = (chair_90 - chair_0).length
assert chair_rest_dp < 0.005, ('Cadeira composta derivou em repouso', chair_rest_dp)
assert abs(seat_box_90.z - (seat_top + 0.09)) < 0.015, ('Bloco atravessou assento da cadeira', seat_box_90.z, seat_top)
assert p.evaluated_position(floor).z == floor.location.z

p.step_to(120)
ball_120 = p.evaluated_position(ball)
assert (ball_120 - ball_90).length < 0.015, 'Objeto instavel em repouso'

p.step_to(180)
ball_pushed = p.evaluated_position(ball)
_, gate_q180 = p.evaluated_transform(gate)
gate_swing_deg = math.degrees(gate_q0.rotation_difference(gate_q180).angle)
assert ball_pushed.x - ball_120.x > 0.4, ('Colisao do empurrao nao moveu a bola', list(ball_pushed))
assert gate_swing_deg > 15.0, ('Dobradica nao abriu com o empurrao', gate_swing_deg)

# Salva o arquivo limpo no frame 1 (sem objetos temporarios extras) para validacao pelo verify_scene.py
p.invalidate_cache()
if a.render:
    c.save_and_preview(a.outdir / 'teste_fisica.blend', a.outdir / 'teste_fisica.png', percentage=20, samples=4)
else:
    bpy.ops.wm.save_as_mainfile(filepath=str((a.outdir / 'teste_fisica.blend').resolve()), compress=True)

# 2) Teste isolado de empurrao da cadeira composta + bake_shot_physics
c.reset('Teste composto e bake')
p.world(end=90)
fl2 = c.stage()
fl2_top = p.surface_top_z(fl2)
ch2 = c.box('Cadeira_Push', (0.0, 0.0, 0.48), (0.50, 0.48, 0.07), 'azul')
ch2_parts = [
    c.box('Ch2_Assento', (0.0, 0.0, 0.48), (0.48, 0.46, 0.06), 'azul'),
    c.box('Ch2_Encosto', (0.0, -0.21, 0.76), (0.48, 0.07, 0.50), 'azul'),
    c.box('Ch2_PeFL', (-0.20, 0.20, 0.25), (0.07, 0.07, 0.40), 'madeira'),
    c.box('Ch2_PeFR', (0.20, 0.20, 0.25), (0.07, 0.07, 0.40), 'madeira'),
    c.box('Ch2_PeBL', (-0.20, -0.19, 0.25), (0.07, 0.07, 0.40), 'madeira'),
    c.box('Ch2_PeBR', (0.20, -0.19, 0.25), (0.07, 0.07, 0.40), 'madeira'),
]
p.compound(ch2, ch2_parts, mass=6.0)
p.snap_to_surface(ch2, fl2_top)

ch_pusher = c.box('Empurrador_Cadeira', (-0.65, 0.0, fl2_top + 0.42), (0.25, 0.45, 0.45), 'vinho')
p.passive(ch_pusher, kinematic=True)
ch_pusher.keyframe_insert('location', frame=1)
ch_pusher.location.x = 0.45
ch_pusher.keyframe_insert('location', frame=50)

drop_box = c.box('Caixa_Bake', (1.5, 0.0, fl2_top + 1.2), (0.30, 0.30, 0.30), 'amarelo')
p.active(drop_box, mass=1.0, shape='BOX')

traj = p.bake_shot_physics([ch2, drop_box], 1, 60)
ch2_end = Vector(traj['Cadeira_Push']['60']['loc'])
box_end = Vector(traj['Caixa_Bake']['60']['loc'])
assert ch2_end.x > 0.35, ('Cadeira composta nao deslizou ao ser empurrada', list(ch2_end))
assert abs(box_end.z - (fl2_top + 0.15)) < 0.015, ('Caixa bakeada nao pousou no piso', list(box_end))

report = {
    'gravity': True,
    'floor_collision': True,
    'stable': True,
    'push_collision': True,
    'hinge': True,
    'hinge_rest_dp': round(gate_rest_dp, 4),
    'hinge_rest_drot_deg': round(gate_rest_drot, 2),
    'hinge_swing_deg': round(gate_swing_deg, 2),
    'snap_convex_rest': True,
    'snap_convex_drift': round(cone_drift, 5),
    'compound_rest': True,
    'compound_ball_support': True,
    'compound_push': True,
    'compound_push_dx': round(ch2_end.x, 3),
    'baked_drop': True,
    'baked_drop_z': round(box_end.z, 4),
    'saved_resolution': [1080, 1920],
}
(a.outdir / 'physics_report.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
print(json.dumps(report), flush=True)
```

## scripts/verify_scene.py

```python
"""Reabrir e conferir uma entrega. Usar Blender --python ... -- arquivo.blend."""
import argparse
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy
from mathutils import Vector
import clay_world as c
import physics as p

_PRIMITIVE_SHAPES = ('BOX', 'SPHERE', 'CYLINDER', 'CAPSULE', 'CONE')
_IGNORE_COLLIDER_KEYWORDS = (
    'backdrop', 'ceu', 'nuvem', 'tapete', 'rodape', 'luminaria', 'quadro',
    'folha', 'planta', 'faixa', 'junta', 'cortina', 'tijolo', 'base', 'solo',
    'teto', 'moldura', 'vidro', 'tela', 'feixe', 'fumaca', 'sombra', 'col_',
)


def _has_rb_ancestor(ob):
    cur = ob.parent
    while cur is not None:
        if cur.rigid_body is not None:
            return True
        cur = cur.parent
    return False


def _is_ignored_decor(name):
    low = name.lower()
    return any(kw in low for kw in _IGNORE_COLLIDER_KEYWORDS)


def verify(path, probe_support=None, allow_text=False, probe_xy=None, check_rest=True):
    path = Path(path).resolve()
    if not path.is_file() or path.suffix.lower() != '.blend':
        raise ValueError('Arquivo .blend inexistente')
    bpy.ops.wm.open_mainfile(filepath=str(path))
    s = bpy.context.scene
    errors = []
    warnings = []

    if not s.camera or s.camera.name not in s.objects:
        errors.append('Camera ativa ausente')
    if (s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage) != (1080, 1920, 100):
        errors.append('Saida nao esta em 1080x1920 a 100%')
    if not any(o.type == 'MESH' and not o.hide_render and len(o.data.polygons) for o in s.objects):
        errors.append('Sem geometria renderizavel')
    if not allow_text and any(o.type == 'FONT' and not o.hide_render for o in s.objects):
        errors.append('Texto renderizavel encontrado; conferir pedido ou usar --allow-text')
    if not s.rigidbody_world:
        errors.append('Rigid Body World ausente')
    elif not s.rigidbody_world.enabled:
        errors.append('Rigid Body World desativado')
    if not s.use_gravity or s.gravity.z >= 0:
        errors.append('Gravidade desativada ou apontando para cima')
    if abs(s.unit_settings.scale_length - 1) > 0.0001:
        errors.append('Escala metrica diferente do padrao 1; revisar parametrizacao')

    bodies = [o for o in s.objects if o.rigid_body]
    fixed = [o for o in bodies if o.rigid_body.type == 'PASSIVE']
    moving = [o for o in bodies if o.rigid_body.type == 'ACTIVE']
    if not fixed:
        errors.append('Sem superficies de colisao fixas')

    if s.rigidbody_world:
        w = s.rigidbody_world
        if w.substeps_per_frame * max(1, s.render.fps) < 120:
            warnings.append(f'Substeps baixos ({w.substeps_per_frame} @ {s.render.fps}fps < 120 Hz)')
        collection = w.collection
        if not collection:
            errors.append('Colecao de corpos do mundo fisico ausente')
        else:
            for ob in bodies:
                if ob.name not in collection.all_objects:
                    errors.append('Corpo fora da colecao de simulacao: ' + ob.name)
        constraints = w.constraints
        for ob in s.objects:
            if ob.rigid_body_constraint and (not constraints or ob.name not in constraints.all_objects):
                errors.append('Constraint fora da colecao de simulacao: ' + ob.name)

    for ob in bodies:
        r = ob.rigid_body
        if any(abs(v - 1) > 0.0001 for v in ob.scale):
            errors.append('Escala nao aplicada no corpo rigido: ' + ob.name)
        if r.type == 'ACTIVE' and r.mass <= 0:
            errors.append('Massa invalida: ' + ob.name)
        if r.use_margin and min(ob.dimensions) > 0 and r.collision_margin > min(ob.dimensions) / 2:
            errors.append('Margem excessiva: ' + ob.name)
        if r.collision_shape in _PRIMITIVE_SHAPES:
            off = p.origin_offset(ob)
            if off > 0.015:
                errors.append(
                    f'Origem deslocada do centro do bbox (causa colisor deslocado/explosao no Bullet): {ob.name} ({off:.3f}m)'
                )
        if r.collision_shape == 'COMPOUND':
            rb_children = [ch for ch in ob.children if ch.rigid_body is not None]
            if not rb_children:
                errors.append('COMPOUND sem filhos rigid_body: ' + ob.name)
            else:
                for ch in rb_children:
                    if s.rigidbody_world and s.rigidbody_world.collection and ch.name not in s.rigidbody_world.collection.all_objects:
                        errors.append('Filho COMPOUND fora da colecao fisica: ' + ch.name)
                    if not ch.hide_render and (ch.matrix_world.translation - ob.matrix_world.translation).length < 0.02:
                        warnings.append('Proxy COMPOUND visivel sobrepondo raiz (Z-fighting): ' + ch.name)

    for ob in s.objects:
        if ob.rigid_body_constraint:
            r = ob.rigid_body_constraint
            if not r.object1 or not r.object2 or not r.object1.rigid_body or not r.object2.rigid_body:
                errors.append('Constraint sem corpos validos: ' + ob.name)
        for mod in ob.modifiers:
            if mod.type == 'ARMATURE' and (not mod.object or mod.object.type != 'ARMATURE'):
                errors.append('Armadura ausente: ' + ob.name)
        if ob.type == 'MESH' and not ob.hide_render and ob.rigid_body is None and not _has_rb_ancestor(ob):
            if max(ob.dimensions) >= 0.70 and not _is_ignored_decor(ob.name):
                bb = [ob.matrix_world @ Vector(v) for v in ob.bound_box]
                if bb and min(v.z for v in bb) < 2.2:
                    warnings.append('Movel/estrutura grande sem colisor rigid_body: ' + ob.name)

    for image in bpy.data.images:
        if image.users and image.source == 'FILE' and not image.packed_file and not Path(bpy.path.abspath(image.filepath)).is_file():
            errors.append('Imagem ausente: ' + image.name)
    for mat in bpy.data.materials:
        if mat.users and mat.use_nodes and any(n.type in ('BUMP', 'TEX_NOISE') for n in mat.node_tree.nodes):
            errors.append('Material com ruido/bump: ' + mat.name)

    rest_report = []
    if check_rest and s.rigidbody_world and s.rigidbody_world.enabled and moving:
        active_roots = [
            o for o in moving
            if not (o.parent and o.parent.rigid_body and o.parent.rigid_body.collision_shape == 'COMPOUND')
            and not o.get('queda_intencional', False)
        ]
        if active_roots:
            p.invalidate_cache()
            f0 = s.frame_start
            f1 = min(f0 + 89, s.rigidbody_world.point_cache.frame_end)
            init_pose = {o.name: p.evaluated_transform(o) for o in active_roots}
            p.step_to(f1)
            for o in active_roots:
                p0, q0 = init_pose[o.name]
                p_end, q_end = p.evaluated_transform(o)
                dp = (p_end - p0).length
                drot = math.degrees(q0.rotation_difference(q_end).angle)
                rest_report.append({'object': o.name, 'dp': round(dp, 4), 'drot_deg': round(drot, 2)})
                if dp > 0.04 or drot > 8.0:
                    errors.append(f'Corpo ativo instavel em repouso: {o.name} (dp={dp:.3f}m, dRot={drot:.1f}deg)')
            p.invalidate_cache()

    probe = None
    if probe_support and not errors:
        support = s.objects.get(probe_support)
        if not support or not support.rigid_body or support.rigid_body.type != 'PASSIVE':
            errors.append('Suporte da sonda precisa ser corpo Passive')
        else:
            p.invalidate_cache()
            coords = [support.matrix_world @ Vector(v) for v in support.bound_box]
            top = max(v.z for v in coords)
            center = sum(coords, Vector()) / 8
            bounds = [(min(v[i] for v in coords), max(v[i] for v in coords)) for i in range(2)]
            candidates = (
                [tuple(probe_xy)] if probe_xy
                else [(center.x, center.y)] + [
                    (bounds[0][0] + fx * (bounds[0][1] - bounds[0][0]), bounds[1][0] + fy * (bounds[1][1] - bounds[1][0]))
                    for fx in (0.2, 0.8, 0.35, 0.65) for fy in (0.2, 0.8, 0.35, 0.65)
                ]
            )

            def blocked(x, y):
                for other in bodies:
                    if other == support:
                        continue
                    bb = [other.matrix_world @ Vector(v) for v in other.bound_box]
                    if max(v.z for v in bb) < top + 0.012 or min(v.z for v in bb) > top + 1.1:
                        continue
                    if min(v.x for v in bb) - 0.09 < x < max(v.x for v in bb) + 0.09 and min(v.y for v in bb) - 0.09 < y < max(v.y for v in bb) + 0.09:
                        return True
                return False

            free = next(((x, y) for x, y in candidates if not blocked(x, y)), None)
            if free is None:
                raise ValueError('Sem coluna livre para a sonda; escolher --probe-xy X Y em area desobstruida')
            ball = c.sphere('Sonda temporaria de verificacao', (free[0], free[1], top + 1), (0.08, 0.08, 0.08), 'vinho')
            p.active(ball, mass=0.2, shape='SPHERE')
            p.invalidate_cache()
            initial = p.evaluated_position(ball)
            p.step_to(min(90, s.rigidbody_world.point_cache.frame_end))
            final = p.evaluated_position(ball)
            success = initial.z - final.z > 0.5 and abs(final.z - (top + 0.08)) < 0.035
            probe = {'support': support.name, 'start': list(initial), 'rest': list(final), 'passed': success}
            if not success:
                errors.append('Sonda de queda/colisao falhou')

    return {
        'file': str(path),
        'valid': not errors,
        'errors': errors,
        'warnings': warnings,
        'fixed_bodies': len(fixed),
        'active_bodies': len(moving),
        'rest_check': rest_report,
        'motion_test_performed': probe is not None,
        'probe': probe,
        'review_required': [
            'Inspecao visual',
            'Colisoes concavas e mecanismos especificos',
            'Contato com personagens quando aplicavel',
        ],
    }


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('file')
    parser.add_argument('--report', type=Path, required=True)
    parser.add_argument('--probe-support')
    parser.add_argument('--allow-text', action='store_true')
    parser.add_argument('--probe-xy', nargs=2, type=float, metavar=('X', 'Y'))
    parser.add_argument('--no-rest-check', action='store_true')
    a = parser.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [])
    r = verify(a.file, a.probe_support, a.allow_text, a.probe_xy, check_rest=not a.no_rest_check)
    a.report.parent.mkdir(parents=True, exist_ok=True)
    a.report.write_text(json.dumps(r, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(r, ensure_ascii=False), flush=True)
    if not r['valid']:
        raise RuntimeError('; '.join(r['errors']))
```

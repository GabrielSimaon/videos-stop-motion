# Vídeos Stop Motion

Repositório dedicado à produção de vídeos verticais (9:16) em estilo stop motion 3D de massinha fosca, incluindo o plugin **Stop Motion Massinha 3D** para o Antigravity.

## Estrutura do repositório

- `plugins/stop-motion-massinha/` — Plugin **Stop Motion Massinha 3D** (`v2.2.0`), contendo as 4 skills da suíte:
  - `criar-roteiros`: criação de roteiros virais curtos com humor quebradão e texto formatado para narração (ElevenLabs v3).
  - `fazer-cenarios`: criação e validação de cenários 3D no Blender com física real (repouso, compostos e dobradiças).
  - `criar-animacoes`: geração de animações FK/pose-to-pose e ações personalizadas para os personagens de massinha.
  - `video-stop-motion`: pipeline de produção de vídeos verticais `1080x1920` (30 fps on-2s), auditoria BVH de colisões, áudio e legendas.

## Como instalar o plugin no Antigravity

Copie a pasta `plugins/stop-motion-massinha` para o diretório de plugins do Antigravity:

- **Windows:** `%USERPROFILE%\.gemini\config\plugins\stop-motion-massinha`
- **macOS / Linux:** `~/.gemini/config/plugins/stop-motion-massinha`

No PowerShell (Windows):

```powershell
Copy-Item -Path ".\plugins\stop-motion-massinha" -Destination "$HOME\.gemini\config\plugins\" -Recurse -Force
```

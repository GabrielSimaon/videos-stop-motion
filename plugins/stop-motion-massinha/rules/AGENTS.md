# Repositório Oficial de Stop Motion

As informações abaixo identificam o repositório oficial deste projeto para uso automático sempre que o usuário pedir para enviar, salvar ou atualizar arquivos no seu repositório de stop motion.

- **Repositório GitHub (público):** https://github.com/GabrielSimaon/videos-stop-motion
- **Remote Git:** `https://github.com/GabrielSimaon/videos-stop-motion.git` (branch principal: `main`)
- **Clone local padrão:** `C:\Users\Desktop\.gemini\antigravity\scratch\videos-stop-motion`
- **Pasta do plugin no repositório:** `plugins/stop-motion-massinha/` (espelho de `C:\Users\Desktop\.gemini\config\plugins\stop-motion-massinha`)

## Regras ao atualizar ou enviar arquivos

1. Sempre que o usuário pedir para enviar, salvar ou atualizar algo no "meu repositório de stop motion" (ou similar), use este repositório diretamente sem precisar perguntar a URL novamente.
2. Quando houver alterações no plugin instalado em `C:\Users\Desktop\.gemini\config\plugins\stop-motion-massinha` e o usuário pedir para atualizar no GitHub, sincronize os arquivos para `plugins/stop-motion-massinha/` no clone local, faça commit e envie com `git push origin main`.
3. Respeite o `.gitignore` e evite subir arquivos pesados de mídia/render (`.mp4`, `.mov`, `.wav`, `.mp3`, `.zip`, etc.) ou credenciais/dados sensíveis, já que o repositório é público.

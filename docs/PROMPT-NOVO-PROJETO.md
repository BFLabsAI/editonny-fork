# Prompt to start a new video project

Open Claude Code in the video project folder (created by `scripts/new_video_project.sh`) and paste, filling the brackets:

```
Quero editar um vídeo com o repo editonny-fork (está em <caminho do clone>).
Leia o FORK.md e o roteador no topo de skills/editonny/SKILL.md e siga o processo inteiro.

Empresa / marca: <nome>
Site: <url ou "sem site">
Brutos: 00-brutos-<cliente>/ (<o que tem: fala principal, takes, clipes só com áudio/script>)
Logos: <arquivos ou onde estão>
Formato: 9:16 · destino: <Instagram Reels / TikTok / …> · duração alvo: <45–60 s>
Brief: <o que o vídeo precisa dizer/mostrar; tom; o que NÃO pode aparecer>
Música: <estilo, ou "sem música"> · CTA: <qual ou "sem CTA">

Se a marca ainda não tem MOTION.md e video-design-system.yaml, comece pelo brand-setup (se houver site)
e pelo brand-intake: faça as perguntas do primeiro bloco e espere minhas respostas.
Depois me mostre o card de configurações e espere meu ok antes de cortar qualquer coisa.
Mostre os quadros do motion antes de renderizar e a prévia leve antes de exportar.
Entregue em 03-final-output/<dd>:<mm>-<título>/.
```

What happens, in order: brand questions → brand files written → settings card (you answer) → transcription and cut → motion plan → **stills (you approve)** → render → **light preview (you approve)** → quality gate → export → publish.

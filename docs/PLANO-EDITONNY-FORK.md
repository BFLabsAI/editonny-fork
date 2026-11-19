# Plano — fork otimizado do editonny

Meta: **editar em ≤ 50% do tempo atual** sem perder qualidade nem as garantias do editonny (cortes medidos na fala, legenda fiel, nada automático na imagem).
Máquina-alvo: MacBook M1, 8 GB. Entrega principal: Instagram 1080p.

Números já medidos (vídeo sintético):
- Encode 4K 10-bit: libx265 80,8 s vs VideoToolbox 7,2 s (10 s de vídeo) → **11×**
- Transcrição 2,8 min: Whisper local 63,8 s vs Groq direto 1,0–1,7 s → **40–60×**, 360/360 palavras iguais, início ±25 ms
- Cópia 1080p via VideoToolbox: 8,8 s por 10 s de vídeo, −65% tamanho, frames 6× mais rápidos de extrair

## Status de execução (2026-11-18)
| Fase | Status |
|---|---|
| 0 Base | ✅ repo local `editonny-fork` (branch `fast`, `upstream`); skills do projeto apontam (symlink) para o fork. Falta fork no GitHub. |
| 1 Cronômetro | ✅ `EDITONNY_TIMING=<arquivo>.jsonl` (common.py) |
| 2 Preparar 1080p | ⏭️ desnecessário: brutos já são 1080p HEVC 8 Mbps |
| 3 Encode hardware | ✅ VideoToolbox padrão no macOS; VMAF: x264 CRF18 = 97,96 · VT q72 ≈ 97,7 · 6× mais rápido; fallback `EDITONNY_ENCODER=software` |
| 4 Groq | ✅ `groq_transcribe.py`; clipe real 2:09 → 3,7 s (local 140 s); bordas ±20 ms; fallback local |
| 5 Checagens | ⏸️ medir no 1º vídeo real com o cronômetro antes de mexer |
| 6 HyperFrames | ⏸️ RAM 8 GB já força 1 worker; `--gpu` a medir no 1º render |
| 7 Turnos | ✅ regras no topo do SKILL.md (preflight 1×, update 1×/dia, revisão pelo agente, sem perguntas após o card) |
| 8 Roteador/presets | ✅ router no SKILL.md, `presets/README.md`, `presets/supergeeks-anuncio.md`, `src_in` em inserts, `publish_final.py` → `03-final-output/<dd>:<mm>-<título>` |
| 8b Setup de marca | ✅ skills instaladas; design system SuperGeeks é gerado no 1º vídeo (entrevista brand-intake) |
| 9 Validação | testes upstream + 1º vídeo real |

---

## Fase 0 — Base do fork
Status: repo local criado em `BF-Assets/editonny-fork` (branch `fast`, remote `upstream`). Falta o fork no GitHub (`origin`).
1. ~~Criar a pasta do repo~~, fazer o fork no GitHub e adicionar como `origin`; `upstream` = soumatheusgomes/editonny.
2. Branch `fast` para as mudanças; `main` acompanha o upstream.
3. Manter testes do upstream rodando (`.github/workflows/verify.yml`, `scripts/smoke_engine.py`).
4. Mover a cópia de `supergeeks-videos/.claude/skills/editonny` para apontar para o fork (link ou reinstalação via `install.py`).
5. `.env` fora do git (`.gitignore` do upstream já cobre). Chave Groq atual mantida por decisão do usuário.

## Fase 1 — Medir antes de mexer (baseline)
1. Instrumentar o engine: variável `EDITONNY_TIMING=1` grava `edit/timing.jsonl` com etapa, duração, tamanho de arquivo.
2. Contar também turnos/tool calls do agente por edição (exportar o transcript da sessão).
3. Rodar **1 vídeo real** (1–3 min, típico do canal) no editonny original → tabela baseline por etapa.
4. Guardar o vídeo final baseline para comparar qualidade depois.

**Pronto quando:** existe uma tabela "etapa → minutos" de uma edição real.

## Fase 2 — Etapa "preparar" (cópia de trabalho 1080p)
1. Novo helper `helpers/prepare.py`: original → cópia 1080p HEVC VideoToolbox, bitrate alto (~16–20 Mbps), mesmo fps racional, mesmas tags de cor/HDR, áudio copiado sem re-encode.
2. Medir VMAF da cópia vs original (ideia do halfsize); bloquear se abaixo do limite (ex.: 95).
3. Juntar vários takes num lote; rodar em paralelo limitado (8 GB de RAM).
4. A cópia vira a "fonte" no `inspect`/`source_manifest`; o original fica intocado e registrado como origem.
5. Opção para pular (entrega 4K) — aí usa o original como hoje.

## Fase 3 — Encode por hardware
1. `media_policy.encoder_args`: rota VideoToolbox (`h264_videotoolbox` / `hevc_videotoolbox` main10) com qualidade/bitrate definidos; libx264/x265 continua como fallback.
2. Aplicar em `render_cut.py`, blur/bake do `build.py`, composição FFmpeg.
3. Validar com os checks de fidelidade existentes (`fidelity.py`, delta E) + VMAF vs saída baseline.
4. Encode final único sempre que possível (evitar re-encode em cascata).

## Fase 4 — Transcrição Groq (opcional, com fallback local)
1. `transcribe.py`: backend `groq` (`whisper-large-v3-turbo`, `verbose_json`, `timestamp_granularities[]=word`), chave lida do `.env`.
2. Manter todo o pós-processamento atual: encurtar silêncios antes de enviar, filtro de alucinação, ajuste das bordas das palavras pela onda sonora, cache por assinatura.
3. Enviar só áudio 16 kHz mono (≈ 5 MB por 3 min); vídeo nunca sai da máquina.
4. Falhou / sem rede / sem chave → Whisper local automaticamente.
5. Validar com voz real: comparar cortes e legendas Groq vs local.

## Fase 5 — Checagens mais leves (mesmas garantias)
1. OCR do quality gate só nos intervalos com legenda/texto, 1 fps.
2. `workspace export` reaproveita o resultado do gate quando o hash do candidato é o mesmo (hoje roda tudo 2×).
3. Cache de SHA-256 por (caminho, tamanho, mtime, inode) em `verify_sources` e `render_dependencies`.
4. Loudnorm: medir uma vez, aplicar uma vez.

## Fase 6 — Render HyperFrames
1. Testar `--video-frame-format jpeg` vs `png` (velocidade e qualidade).
2. Limitar workers do Chrome para caber em 8 GB (medir swap).
3. Render só da camada gráfica quando possível + composição no FFmpeg com encode por hardware.

## Fase 7 — Menos turnos do agente
1. Preflight leve: `doctor` rápido; checagem de update no GitHub no máximo 1×/dia.
2. **Perfil salvo** (`video-design-system.yaml` do brand-intake): formato, legenda, loudness, destino. O card vira curto — só o que difere do perfil + avisos.
3. Revisão de amostra opcional (padrão: só no 1º vídeo de um perfil novo).
4. SKILL.md enxuto: instruções essenciais no topo; referências só quando a etapa precisa.
5. Comandos compostos ("preparar + transcrever + cortar" num passo) para reduzir idas e vindas.

## Fase 8 — Skill mestre roteadora + estilos
1. `SKILL.md` roteador: lê o pedido, escolhe perfil/preset e carrega só os arquivos necessários.
2. `presets/` curtos adaptados do video-editing-skills (Reels, Talking Head, Explainer, Tutorial, Commercial, Velocity, Kinetic Typography, Documentary…): ritmo de corte, estrutura, posição de texto, cenas do catálogo editonny que combinam.
3. Remover/adaptar o que conflita com o padrão editonny: grade automática, corte por tempo fixo ignorando fala, `x265 veryslow`/CRF 14, música/SFX sem pedido.
4. Correção de cor **só sob pedido**, com antes/depois para aprovar (usa `helpers/grade.py` existente).
5. Módulos opcionais novos: beat sync + rampa de velocidade, letreiro à mão (`handtext.py`), estabilização — carregados só quando o preset ou o pedido exige.
6. Créditos MIT dos repos de origem em `THIRD_PARTY_NOTICES.md`.

## Fase 8b — Setup de marca (skills instaladas, sem commit)
Em `editonny-fork/skills/` e copiadas para `supergeeks-videos/.claude/skills/`:
1. `brand-setup` (opcional, só com site): CSS real → `design/brand-design-system.md`. Removidos o motion brief de 16 momentos e o passo do starter.
2. `brand-intake` (sempre): entrevista em 2 blocos + `examples/` → `brand.md`, `MOTION.md`, `video-design-system.yaml`, regra de leitura no `CLAUDE.md` e `AGENTS.md`. Ampliada para legendas, safe areas, proporções, ritmo, áudio, b-roll, cor e transições. Precedência: digitado > CSS > frames.
3. `visual-style-direction` (opcional, modo profundo): mescla direção, tokens, câmera, continuidade e testes de aceitação no mesmo YAML; prosa em `design/visual-direction.md`. EVAL.md (gabarito) não incluído.
4. Schema do contrato: `skills/brand-intake/references/video-design-system.schema.yaml`. O YAML descreve o visual, nunca autoriza música/SFX/grade/cenas; grade sempre `on_request`.
5. Pendente: editonny ler `video-design-system.yaml` como perfil (substitui `perfis/supergeeks.json` da Fase 7) e o roteador da Fase 8 encaminhar para o setup quando o YAML não existir.

## Fase 9 — Validação final
Mesmo vídeo real da Fase 1, original vs fork:
- Tempo total ≤ 50% da baseline (meta interna: ≤ 30%).
- VMAF ≥ 95 vs saída baseline; delta E dentro dos limites do `fidelity.py`.
- Mesmos cortes (±1 frame) e mesmas palavras nas legendas.
- Loudness −14 LUFS, pico ≤ −1 dBTP.
- Rodar mais 2 vídeos de tipos diferentes antes de virar padrão.

## Fase 10 — Manutenção
- Merge periódico do upstream na `main`, rebase da `fast`.
- Mudanças isoladas em módulos/flags para minimizar conflitos.
- Tabela de tempos atualizada a cada versão.

---

## Ordem e dependências
| Ordem | Fase | Depende de | Ganho esperado |
|---|---|---|---|
| 1 | 0 Base do fork | pasta do repo | — |
| 2 | 1 Baseline | vídeo real | mede o real |
| 3 | 2 Preparar 1080p | 1 | grande |
| 4 | 3 Encode hardware | 1 | **maior** |
| 5 | 4 Groq | 1 | 1–3 min/vídeo |
| 6 | 5 Checagens | 1 | 3–8 min |
| 7 | 6 HyperFrames | 1 | a medir |
| 8 | 7 Turnos | 1 | 10–25 min |
| 9 | 8 Roteador + estilos | 7 | qualidade/variedade |
| 10 | 9 Validação | 2–8 | prova |

Fases 2–6 são independentes entre si (arquivos diferentes) e podem andar em paralelo.

## O que preciso de você
1. Local da pasta do repo e o fork criado no GitHub (ou autorização para eu criar com `gh`).
2. Um vídeo real de 1–3 min para baseline.
3. Seus padrões para o perfil: formato, estilo de legenda, onde salvar, se costuma usar música/cenas.
4. ~~Trocar a chave Groq~~ (mantida).

# Graph Report - NeuroFoco  (2026-12-14)

## Corpus Check
- 7 files · ~3,719 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 3 file(s) not represented in the graph (top: .css 2, (none) 1)

## Summary
- 45 nodes · 45 edges · 9 communities (2 shown, 7 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `141c7d76`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- NeuroFoco · Roteiros de Reels/TikTok (histórias)
- app.js
- gerar-pdfs.sh
- README.md
- subprocess
- edge_tts
- desenha

## God Nodes (most connected - your core abstractions)
1. `NeuroFoco · Roteiros de Reels/TikTok (histórias)` - 8 edges
2. `fmt()` - 2 edges
3. `desenha()` - 2 edges
4. `sh()` - 2 edges
5. `dur()` - 2 edges
6. `falar()` - 2 edges
7. `Gera imagem via Hugging Face Space (Qwen-Image-Fast). Uso: python…` - 1 edges
8. `barra` - 1 edges
9. `vis` - 1 edges
10. `timer` - 1 edges

## Surprising Connections (you probably didn't know these)
- None detected - all connections are within the same source files.

## Import Cycles
- None detected.

## Communities (9 total, 7 thin omitted)

### Community 0 - "NeuroFoco · Roteiros de Reels/TikTok (histórias)"
Cohesion: 0.22
Nodes (8): 1. "O Lucas não era preguiçoso" (TDAH, 9 anos), 2. "A Sofia odiava mudança" (autismo, 7 anos), 3. "Eu descobri meu TDAH aos 32" (adulto), 4. "A lição que virava briga" (TDAH, 11 anos, foco nos pais), 5. "O Davi tirou 10 em Ciências" (autismo, 10 anos, voz da criança), Bio sugerida, Ideias rápidas de conteúdo de valor (entre as histórias), NeuroFoco · Roteiros de Reels/TikTok (histórias)

### Community 1 - "app.js"
Cohesion: 0.18
Nodes (8): barra, caixas, io, play, reset, tempo, timer, vis

## Knowledge Gaps
- **7 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Not enough signal to generate questions. This usually means the corpus has no AMBIGUOUS edges, no bridge nodes, no INFERRED relationships, and all communities are tightly cohesive. Add more files or run with --mode deep to extract richer edges._
# Graph Report - NeuroFoco  (2026-12-10)

## Corpus Check
- 4 files · ~3,092 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 3 file(s) not represented in the graph (top: .css 2, (none) 1)

## Summary
- 23 nodes · 20 edges · 4 communities (2 shown, 2 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `1c499e13`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- NeuroFoco · Roteiros de Reels/TikTok (histórias)
- app.js
- gerar-pdfs.sh
- README.md

## God Nodes (most connected - your core abstractions)
1. `NeuroFoco · Roteiros de Reels/TikTok (histórias)` - 8 edges
2. `fmt()` - 2 edges
3. `desenha()` - 2 edges
4. `timer` - 1 edges
5. `tempo` - 1 edges
6. `play` - 1 edges
7. `reset` - 1 edges
8. `caixas` - 1 edges
9. `1. "O Lucas não era preguiçoso" (TDAH, 9 anos)` - 1 edges
10. `2. "A Sofia odiava mudança" (autismo, 7 anos)` - 1 edges

## Surprising Connections (you probably didn't know these)
- None detected - all connections are within the same source files.

## Import Cycles
- None detected.

## Communities (4 total, 2 thin omitted)

### Community 0 - "NeuroFoco · Roteiros de Reels/TikTok (histórias)"
Cohesion: 0.22
Nodes (8): 1. "O Lucas não era preguiçoso" (TDAH, 9 anos), 2. "A Sofia odiava mudança" (autismo, 7 anos), 3. "Eu descobri meu TDAH aos 32" (adulto), 4. "A lição que virava briga" (TDAH, 11 anos, foco nos pais), 5. "O Davi tirou 10 em Ciências" (autismo, 10 anos, voz da criança), Bio sugerida, Ideias rápidas de conteúdo de valor (entre as histórias), NeuroFoco · Roteiros de Reels/TikTok (histórias)

### Community 1 - "app.js"
Cohesion: 0.22
Nodes (7): caixas, desenha(), fmt(), play, reset, tempo, timer

## Knowledge Gaps
- **2 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Not enough signal to generate questions. This usually means the corpus has no AMBIGUOUS edges, no bridge nodes, no INFERRED relationships, and all communities are tightly cohesive. Add more files or run with --mode deep to extract richer edges._
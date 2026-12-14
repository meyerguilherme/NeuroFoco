# Graph Report - NeuroFoco  (2026-12-14)

## Corpus Check
- 9 files · ~5,675 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 4 file(s) not represented in the graph (top: .css 3, (none) 1)

## Summary
- 54 nodes · 53 edges · 7 communities (4 shown, 3 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `e2baa326`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- NeuroFoco · Roteiros de Reels/TikTok (histórias)
- app.js
- gerar-pdfs.sh
- README.md
- montar.py
- NeuroFoco · Roteiros animados (estilo Pixar, 9:16, 35–50 s)

## God Nodes (most connected - your core abstractions)
1. `NeuroFoco · Roteiros de Reels/TikTok (histórias)` - 8 edges
2. `NeuroFoco · Roteiros animados (estilo Pixar, 9:16, 35–50 s)` - 6 edges
3. `fmt()` - 2 edges
4. `desenha()` - 2 edges
5. `dur()` - 2 edges
6. `sh()` - 2 edges
7. `falar()` - 2 edges
8. `barra` - 1 edges
9. `papel` - 1 edges
10. `timer` - 1 edges

## Surprising Connections (you probably didn't know these)
- None detected - all connections are within the same source files.

## Import Cycles
- None detected.

## Communities (7 total, 3 thin omitted)

### Community 0 - "NeuroFoco · Roteiros de Reels/TikTok (histórias)"
Cohesion: 0.22
Nodes (8): 1. "O Lucas não era preguiçoso" (TDAH, 9 anos), 2. "A Sofia odiava mudança" (autismo, 7 anos), 3. "Eu descobri meu TDAH aos 32" (adulto), 4. "A lição que virava briga" (TDAH, 11 anos, foco nos pais), 5. "O Davi tirou 10 em Ciências" (autismo, 10 anos, voz da criança), Bio sugerida, Ideias rápidas de conteúdo de valor (entre as histórias), NeuroFoco · Roteiros de Reels/TikTok (histórias)

### Community 1 - "app.js"
Cohesion: 0.17
Nodes (9): barra, caixas, desenha(), fmt(), papel, play, reset, tempo (+1 more)

### Community 4 - "montar.py"
Cohesion: 0.21
Nodes (3): dur(), falar(), sh()

### Community 6 - "NeuroFoco · Roteiros animados (estilo Pixar, 9:16, 35–50 s)"
Cohesion: 0.29
Nodes (6): Como gerar (do Claude Code), NeuroFoco · Roteiros animados (estilo Pixar, 9:16, 35–50 s), V1 · "A professora me chamou na escola" (Lucas, TDAH), V2 · "Ela gritava toda vez que a rotina mudava" (Sofia, autismo), V3 · "Tirei 3 em Ciências e ninguém sabia por quê" (Davi, autismo), V4 · "Repeti de ano e me chamaram de burra" (Bia, 15, TDAH + dislexia)

## Knowledge Gaps
- **3 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Not enough signal to generate questions. This usually means the corpus has no AMBIGUOUS edges, no bridge nodes, no INFERRED relationships, and all communities are tightly cohesive. Add more files or run with --mode deep to extract richer edges._
---
tags: [opengate, search, related]
---

# Related

`related` é a linha de sugestões depois dos hits: próxima `opengate search`, não são URLs e não são dump 256k.

Ordem: notas irmãs (mesma tag ou tokens distintos), `tag:…`, headings curtos (2–48 chars), tokens distintivos (≥4 letras, sem stopwords). Teto 8 itens.

Irmãs: até 3 outros `.md` da library que partilham tag ou um token distintivo dos hits. O agente deve search nesses termos, não abrir a library inteira.

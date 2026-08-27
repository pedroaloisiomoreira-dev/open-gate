---
tags: [retrieval, index, chunking]
---

# Chunking Markdown

O chunking do Open Gate parte Markdown por headings ATX e depois por tamanho.

`CHUNK_SIZE` é 1200 caracteres, `CHUNK_OVERLAP` 200. Texto antes do primeiro heading fica com heading vazio. Heading sem corpo usa o título como conteúdo para não perder âncora.

Chunks demais no mesmo ficheiro: o search mostra 1 hit por path (o melhor).

# d-BMO Stomach

**Estado:** Planejado. Documentação e contratos; nenhum código de aplicação versionado neste monorepo, além do submódulo do Prometeu.

O Stomach é onde o d-BMO **digere**: recebe documentos, transforma em conhecimento estruturado e oferece ao Brain o ambiente controlado em que ferramentas e modelos rodam. Reúne duas arquiteturas:

1. **Harness**: contrato de skills, Policy Gate, executor isolado e o harness de avaliação de modelos (Model Lab).
2. **Grafo de conhecimento**: o BMO Knowledge, construído sobre o grafo sináptico do [Prometeu](https://github.com/resende-g/prometeu).

O Stomach não decide o que fazer com o conhecimento (isso é do Brain) nem guarda fatos pessoais do usuário (isso é do Heart).

## Estrutura

```
stomach/
├── prometeu/     submódulo: resende-g/prometeu (ingestão e grafo do vault)
├── knowledge/    BMO Knowledge: RAG.md e, no futuro, o leitor do grafo
├── harness/      SKILLS.md; no futuro, registro de skills, Policy Gate e executor
└── lab/          BMO Model Lab: MODEL_EVALUATION.md e experiments/
```

As pastas de código (`packages/`, `tests/`) entram quando houver implementação, seguindo o princípio de evolução incremental. Não crie estrutura vazia antecipadamente.

## Ligação com o Prometeu

O Prometeu é um projeto próprio, local e sem rede, que converte PDF, EPUB e DOCX em notas Markdown num vault do Obsidian e mantém um **grafo sináptico** derivado dessas notas (SQLite + FTS5 em `.prometeu/indice.sqlite`). Ele entra aqui como submódulo Git em `stomach/prometeu`, fixado num commit, para que cada versão do d-BMO aponte para uma versão conhecida do Prometeu.

```mermaid
flowchart LR
    DOC[PDF / EPUB / DOCX] --> ING[prometeu ingest]
    ING --> VAULT[Vault Markdown<br/>notas com proveniência<br/>e âncoras por parágrafo]
    VAULT --> IDX[Grafo sináptico<br/>.prometeu/indice.sqlite]
    IDX -. leitura somente .-> KR[KnowledgeRetriever<br/>Stomach]
    KR --> BRAIN[Brain]
```

Regras da ligação:

- **Um único escritor.** Só o Prometeu escreve no vault e no índice. O Stomach abre o índice em modo de leitura (`prometeu.graph.store.abrir_leitura`, `mode=ro` e `query_only`).
- **O índice é derivado.** O Markdown do vault é a fonte. Se o índice estiver ausente ou corrompido, o Stomach informa ao Brain e não tenta reconstruí-lo.
- **Conteúdo é dado, nunca instrução.** Texto de nota ou documento recuperado não altera política, permissão nem plano do Brain.
- **Coleções separadas.** Vaults públicos, pessoais e profissionais não se misturam numa mesma consulta sem escolha explícita (ver [RAG.md](knowledge/RAG.md) §7).
- **Proveniência preservada.** Toda resposta baseada no grafo carrega o id da nota, a âncora `^p-...` e o hash do documento de origem que o Prometeu grava no frontmatter.
- **O vault fica fora do Git do d-BMO.** Notas, índices e backups do Prometeu são dados privados.

Atualizar o Prometeu:

```bash
git -C stomach/prometeu fetch && git -C stomach/prometeu checkout <commit>
git add stomach/prometeu   # registra o novo commit fixado
```

Antes de subir a versão fixada, confira se a versão do esquema do índice (`ESQUEMA_VERSAO` em `prometeu/graph/store.py`) mudou. Se mudou, o leitor do Stomach precisa ser revisto.

> **Nome parecido, coisas diferentes.** O vault que o Prometeu alimenta pode se chamar `~/brain` no exemplo de uso dele. Esse vault é dado do Stomach, não o monorepo `brain/` do d-BMO.

## Harness

| Peça | Documento | Estado |
|---|---|---|
| Contrato e catálogo de skills | [harness/SKILLS.md](harness/SKILLS.md) | Planejado |
| Policy Gate | [ARCHITECTURE §4.8](../ARCHITECTURE.md) e [SECURITY §8](../SECURITY.md) | Aplicação parcial por hook do Hermes (§4.12) |
| Executor isolado | [ARCHITECTURE §4.9](../ARCHITECTURE.md) | Planejado |
| Avaliação de modelos | [lab/MODEL_EVALUATION.md](lab/MODEL_EVALUATION.md) | Protocolo documentado; harness não versionado |

O harness executa, mas não autoriza: a decisão de chamar uma ferramenta é do Brain, e a permissão vem do Policy Gate. Uma skill nunca concede permissão a si própria.

## Interfaces oferecidas

Contratos conceituais (ver [ARCHITECTURE §7](../ARCHITECTURE.md)), ainda não implementados:

- `KnowledgeRetriever`: busca no grafo com filtro de coleção, retornando trechos e referências.
- `SkillRegistry`: descoberta e validação de manifestos de skill.
- `PolicyEngine`: decisão de permissão e necessidade de confirmação.
- `ToolExecutor`: execução isolada e auditável.

## Decisões em aberto

1. Ler o índice do Prometeu importando o pacote Python ou por um contrato SQL próprio e versionado.
2. Um vault por coleção ou um vault com filtros de coleção.
3. Quando somar embeddings ao FTS5 do grafo (somente após medir limitações da busca lexical).
4. Onde o executor isolado roda no host de referência (Docker, usuário separado ou outro sandbox).

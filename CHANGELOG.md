# Changelog

Mudanças relevantes do projeto e da documentação. Este arquivo não substitui o histórico Git.

## [2026-12-24] — Remoção do render gerado por IA

### Removido
- `docs/brand/assets/dbmo-body-render-v1.jpg`: render do corpo gerado por IA, que já não aparecia no README. A ilustração do aparelho é a desenhada por código (`docs/brand/gerar_svgs_readme.py`). `CHARACTER_SPECIFICATION.md` §9 registra a remoção.

## [2026-12-15] — README com identidade desenhada por código

### Alterado
- `README.md`: o render gerado por IA saiu do topo. No lugar, uma capa em SVG com o aparelho em vista frontal, o logotipo em blocos e o rosto animado com os quadros do firmware (`IDLE`, `THINKING`, `CURIOUS`, `SCANNING`, `ANALYZING`, `SUCCESS`, `HAPPY`), parado no `IDLE` com `prefers-reduced-motion`; mapa visual dos quatro monorepos; links de navegação; aviso de estado em destaque; "Identidade e autoria" movida para perto da licença.

### Adicionado
- `docs/brand/gerar_svgs_readme.py`: gera `docs/brand/assets/readme-hero.svg` e `readme-monorepos.svg` só com a biblioteca padrão, a partir de `body/firmware/rosto/rosto_faces.h` e dos design tokens.

## [2026-12-15] — Repositório geral com quatro monorepos

### Alterado
- O d-BMO passa a ser o repositório geral de quatro monorepos: **Stomach** (`stomach/`: harness e grafo de conhecimento), **Heart** (`heart/`: personalidade e memória pessoal), **Brain** (`brain/`: orquestração e sentidos) e **Body** (`body/`).
- `RAG.md` → `stomach/knowledge/RAG.md`; `SKILLS.md` → `stomach/harness/SKILLS.md`; `MODEL_EVALUATION.md` e `experiments/` → `stomach/lab/`.
- `integrations/hermes/` → `brain/integrations/hermes/`; `SOUL.md` → `heart/persona/SOUL.md`. Comandos de instalação, `skills.external_dirs` do `config.dbmo.yaml`, o uso do `gerar_tema_desktop.py` e a skill `dbmo-projeto` seguem os caminhos novos. **Um perfil `dbmo` já instalado precisa refazer os symlinks de `SOUL.md` e da skin.**

### Adicionado
- Submódulo `stomach/prometeu` ([resende-g/prometeu](https://github.com/resende-g/prometeu), `7cab23e`): ligação direta do grafo de conhecimento com a ingestão e o grafo sináptico do Prometeu, lido somente em leitura.
- Submódulo `body` ([resende-g/d-BMO-body](https://github.com/resende-g/d-BMO-body), `c64e756`).
- READMEs de cada monorepo com escopo, estrutura, regras, interfaces e decisões em aberto; `ARCHITECTURE.md` §2.1 com a organização em monorepos.
- `.gitignore`: `heart/data/`, `heart/private/` e `heart/**/exports/`.

## [2026-12-04] — Arquitetura adotada no host Ubuntu

### Adicionado
- `ARCHITECTURE.md` §4.12: roteamento de tarefa por custo em quatro níveis (determinístico → Ollama local → NVIDIA NIM na nuvem → Claude Code), com hook determinístico de comandos destrutivos no Hermes e pre-commit global contra segredos.
- `STATUS.md` §3.3: medições reais do Ollama na GTX 1050 Ti (`qwen2.5:3b` ~29 tok/s e correto em código; `qwen3:1.7b` ~45 tok/s mas cortado por raciocínio) e verificação do NVIDIA NIM.

### Alterado
- Hermes passa a v0.23.6 no Ubuntu, como orquestrador de perfil único. O perfil `dbmo` e o `llama-server` de `integrations/hermes/` ficam registrados como instalação anterior no macOS.
- Hardware de referência revalidado: kernel 7.0.0-44, 22 GiB RAM, GPU `sm_61`.
- Ollama: de "testado historicamente" para "medido"; mantido como alternativa, não como mecanismo principal.
- NVIDIA NIM explicitado como **nuvem**: nível 2 do roteamento, sem dado sigiloso.

### Descontinuado
- LMDeploy/TurboMind e vLLM neste hardware: exigem `sm_70+`.

## [2026-11-05] — Perfil d-BMO no Hermes Agent

### Adicionado
- `integrations/hermes/`: `SOUL.md` do d-BMO, `config.dbmo.yaml` (modelo local, aprovação manual, bloqueios de comando, escrita restrita ao perfil) e a skill `dbmo-projeto`. O d-BMO passa a rodar como perfil `dbmo` do Hermes v0.22.7 (`b200f5bc`).
- Modelo local escolhido por medição: Qwen3.5-9B Q4_K_M num `llama-server` (llama.cpp, Metal, 64K de contexto). Granite 4.0 H Tiny e Colibri foram descartados. As medições estão no README da integração.
- `llama-server` como agente do launchd, com sono por ociosidade (7,3 GB → 50 MB após 10 min sem uso).
- Telegram pelo gateway do Hermes, com allowlist e `unauthorized_dm_behavior: decline`.
- Google Agenda (em andamento): a skill `google-workspace` fica restrita ao escopo de agenda.
- Skin `dbmo` (`integrations/hermes/skins/dbmo.yaml`, 2026-11-06): paleta dos design tokens, rostos dos estados do personagem no spinner, logo d-BMO e o rosto IDLE do firmware do d-BMO-body no banner do CLI.
- Tema do app desktop (`integrations/hermes/desktop-theme.dbmo.json`, 2026-11-06): fundo prata espelhado, botões de vidro, texto todo em preto `#090A0C`, vermelho sinal nos destaques (texto pequeno em `#A51B27` para contraste) e o rosto do d-BMO no pé da barra lateral, trocando de reação num ciclo de 33,5 s com os quadros do firmware. Sem animação com `prefers-reduced-motion`. Gerado por `gerar_tema_desktop.py`.
- Avatar do bot `dbmo` (`integrations/hermes/avatar-dbmo.png`, 2026-11-06): o rosto IDLE do firmware no lugar do rosto azul da aba Bots, gerado pelo mesmo script.

### Alterado
- Adaptador Hermes: de "Em avaliação" para "Em uso experimental" no `README.md` e na seção 4.3 da `ARCHITECTURE.md`.

## [2026-11-02] — Nome do projeto e consistência documental

### Alterado
- Nome do projeto unificado como **d-BMO** (por extenso: BE MORE DARK), substituindo "Beemon (BMO)". A camada de interface passa a ser **d-BMO Interface**; módulos internos mantêm o prefixo BMO (Brain, Heart, Knowledge, Model Lab).
- Estado do BMO Model Lab alinhado entre `README.md`, `ARCHITECTURE.md` e `STATUS.md`.
- `STATUS.md` deixa de apontar para branch de trabalho já mergeada.

### Alterado (repositórios)
- Repositórios renomeados no GitHub: `resende-g/BMO` → `resende-g/d-BMO` e `resende-g/dark-BMO` → `resende-g/d-BMO-body`. Links e nomes atualizados.
- Licença do hardware alinhada: `d-BMO-body` passa a usar Apache-2.0 (com AGPL-3.0 no firmware derivado do Bruce e CERN-OHL-P-2.0 para arquivos de projeto de hardware).

### Adicionado
- Ligação com o hardware em [resende-g/d-BMO-body](https://github.com/resende-g/d-BMO-body): componente "d-BMO-body (corpo físico)" no README e no `STATUS.md`, seção 4.11 da `ARCHITECTURE.md` (cliente da API local, sem acesso ao Heart, ferramentas de RF/NFC/IR fora das skills) e referência na spec do personagem.
- `.gitignore` cobrindo segredos, dados pessoais e de treino, modelos, adapters, índices, embeddings, backups e logs, conforme `SECURITY.md`.
- `LICENSE` Apache-2.0 para código e documentação. Nome, logotipo e personagem ficam fora da licença (§6).
- Personagem redesenhado como videogame portátil de emulação, sem membros, com dois analógicos (`CHARACTER_SPECIFICATION.md` v2.0) e referência conceitual em `docs/brand/assets/`.

## [2026-11-02] — Identidade visual do d-BMO

### Adicionado
- Documentação de marca em `docs/brand/`: diretrizes, design tokens, especificação do personagem e diretrizes de interface (PR #1).

## [2026-11-02] — Registro do smoke test QLoRA e avaliação A/B

### Adicionado
- Registro do experimento QLoRA Qwen3-1.7B com revisão, hashes, dataset, adapter, configuração e métricas reportadas.
- Registro das oito perguntas A/B, observações qualitativas e limitações.
- Documentação explícita da diferença de tokenizer/chat template entre A_base e B_adapter.
- Requisito de tokenizer e chat template idênticos em comparações base-versus-adapter.
- Ressalva de que Qwen3-1.7B é modelo experimental, não seleção definitiva do BMO.

### Não realizado
- Nenhum código de treinamento ou avaliação incorporado ao repositório.
- Nenhum dataset, adapter, JSON de respostas, log ou dado pessoal publicado.
- Nenhum novo teste executado durante esta atualização documental.
- Nenhuma alteração no ambiente local do mantenedor.

## [2026-11-02] — Documentação arquitetural publicada

### Adicionado
- Consolidação da arquitetura modular do Beemon/BMO.
- Definição de responsabilidades para d-BMO, BMO Brain, BMO Heart, BMO Knowledge e BMO Model Lab.
- Registro do Hermes como infraestrutura de agente opcional integrada por adaptador.
- Registro de Ollama, Docker, NetBird, SQLite/FTS5, embeddings locais, Python e Git como tecnologias candidatas ou de suporte, não decisões irreversíveis.
- Formalização de política de segurança, isolamento de coleções, permissões e auditoria.
- Definição de protocolo de avaliação de modelos, RAG, skills e roadmap incremental.
- Preservação dos resultados históricos como registros não reexecutados, sem convertê-los em evidência de implementação atual.

### Não realizado
- Nenhum código de produção implementado.
- Nenhuma dependência instalada.
- Nenhuma configuração do sistema operacional alterada.

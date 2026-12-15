# STATUS — Estado verificável do d-BMO

- **Data desta revisão:** 2026-12-04
- **Repositório:** `resende-g/d-BMO`
- **Branch:** `main` (atualização via branch `docs/arquitetura-ubuntu-20261204`)
- **Estado geral:** documentação arquitetural publicada; código de aplicação e scripts do protótipo continuam fora da árvore Git consultada.
- **Modelo-base definitivo:** ainda não selecionado.
- **Limite da inspeção:** esta atualização registra resultados fornecidos pelo mantenedor e inspeciona arquivos da branch remota. Não inspeciona o clone local, arquivos não rastreados, logs locais ou integridade dos artefatos locais.

## 1. Estado do repositório

O repositório contém documentação de arquitetura, segurança, RAG, avaliação, roadmap, skills e identidade visual. Não há implementação de aplicação versionada na árvore remota consultada. Os scripts de treinamento e avaliação mencionados neste documento permanecem no ambiente local do mantenedor e não foram adicionados ao Git.

Desde 2026-12-15 o repositório está organizado em quatro monorepos (`stomach/`, `heart/`, `brain/` e o submódulo `body/`; ver `README.md`). O submódulo `stomach/prometeu` traz o código do Prometeu, que é versionado e testado no repositório dele; a integração do d-BMO com esse grafo ainda não está implementada.

As funcionalidades descritas nos documentos arquiteturais são propostas ou protótipos externos, salvo quando explicitamente identificadas como implementadas e verificadas.

## 2. Estado por componente

| Componente/capacidade | Estado | Evidência e limite |
|---|---|---|
| Documentação arquitetural | Publicada | Documentos Markdown na branch principal |
| d-BMO Interface | Planejado | Nenhuma implementação de interface versionada |
| BMO Brain | Planejado | Nenhuma implementação de orquestração versionada |
| BMO Heart | Planejado | Nenhuma implementação versionada; dados pessoais não devem ser publicados |
| BMO Knowledge | Protótipo externo relatado; integração versionada planejada | Scripts externos não estão no repositório; RAG ainda precisa de avaliação reproduzível |
| BMO Model Lab | Protocolo documentado; experimento local concluído | Registro do smoke test e A/B em `stomach/lab/experiments/2026-11-02-qwen3-1.7b-qlora-smoke.md`; harness não versionado |
| Hermes Agent | Em uso experimental | v0.23.6 como orquestrador do host Ubuntu desde 2026-12-04 (roteamento por custo, `ARCHITECTURE.md` §4.12); hook de comandos destrutivos testado 13/13 bloqueados e 11/11 liberados, mas só dispara após `hermes --accept-hooks` (pendente); perfil `dbmo` do macOS registrado em `brain/integrations/hermes/` |
| Ollama | Medido em 2026-12-04 | Ollama 0.15.6, `127.0.0.1:11434`, modelos 100% na GPU (§3.3); alternativa, não mecanismo principal |
| Docker | Planejado | Nenhuma configuração encontrada |
| NetBird | Configurado historicamente | Conectividade atual não revalidada |
| d-BMO-body (corpo físico) | Hardware em montagem; integração planejada | Repositório próprio ([resende-g/d-BMO-body](https://github.com/resende-g/d-BMO-body)); modo agente não implementado |
| Skills | Planejado | Nenhum executor versionado |
| Licença | Definida | Apache-2.0 para código e documentação; nome, logotipo e personagem excluídos (§6) |

## 3. Experimentos de modelos

### 3.1 Registros históricos anteriores

Os resultados abaixo foram registrados em documentação anterior e não foram reexecutados nesta revisão. Não são benchmarks comparáveis.

| Área | Resultado histórico | Limitação |
|---|---|---|
| `qwen2.5:3b` | Uma resposta em 3,384 s | Uma pergunta isolada |
| `qwen3:1.7b` | Uma resposta em 2,347 s | Uma pergunta isolada sob condições não demonstradas como idênticas |
| Consulta ao Manifesto | Uma consulta local revisada | Foram identificados erro factual e afirmações sem suporte suficiente |
| Isolamento de coleções | Validador relatou separação e canário sintético | Embeddings simulados; não valida versão implantada com embeddings reais |
| LoRA anterior | 2 passos, loss 4,6103 e pico de VRAM 2,13 GiB | Smoke test, não demonstra ganho de qualidade |

### 3.3 Inferência no host de referência — 2026-12-04

Medição local com modelos já presentes no Ollama 0.15.6, duas tarefas de programação, `temperature 0`, `seed 42`, carga a frio, limite de 512 tokens. JSON bruto mantido localmente, fora do Git.

| Modelo | Tarefa | TTFT | tok/s | Na GPU | VRAM residente | Qualidade |
|---|---|---|---|---|---|---|
| `qwen3:1.7b` | código | 1,64 s | 44,6 | 100% | 1.892 MB | cortado: gastou o orçamento em raciocínio |
| `qwen3:1.7b` | shell | 1,03 s | 44,8 | 100% | 1.892 MB | ok |
| `qwen2.5:3b` | código | 1,81 s | 28,3 | 100% | 2.390 MB | ok |
| `qwen2.5:3b` | shell | 1,45 s | 30,5 | 100% | 2.390 MB | ok |

Leitura: `qwen2.5:3b` é o melhor modelo local disponível para código neste hardware. Carga a frio de 0,9–1,7 s dispensa manter modelo residente.

NVIDIA NIM (nuvem, build.nvidia.com), chamada de verificação no mesmo dia: `nemotron-3-ultra-550b-a55b` 9,4 s e `nemotron-3.5-lightning-30b-a3b` 3,8 s de ponta a ponta. Uma pergunta só; não é benchmark.

Descartados por incompatibilidade com `sm_61`: LMDeploy/TurboMind e vLLM.

### 3.2 QLoRA smoke test e avaliação A/B — 2026-11-02

Foi concluído um teste técnico de QLoRA no Qwen3-1.7B e uma avaliação exploratória de oito perguntas no modelo-base e no modelo com adapter.

- Base experimental: `Qwen/Qwen3-1.7B`, revisão `70d244cc86ccca08cf5af4e1e306ecf908b1ad5e`.
- Adapter: `qwen3-1.7b-manifesto-smoke-v3`; SHA-256 `2c707c951ef31ff8d3d31107ca581cfd61bacdc34afb85668af8a291cdbcb040`.
- Dataset de treinamento: 8 exemplos; SHA-256 `6264401aa997c90daed7062aff53305d1e3d055f44fd60902694d44fd3e6bbdb`.
- Método: QLoRA NF4 4-bit; 2 passos; 8.716.288 parâmetros treináveis (aprox. 0,504%); loss final 4,376685; pico de VRAM reportado 2,13 GiB.
- Avaliação: 8 prompts em cada condição (16 gerações); todas concluíram sem erro.
- Resultado qualitativo: não foi observada melhora consistente do adapter. Persistiram erros de fidelidade textual, interpretação e extrapolação. Os dois modelos se abstiveram adequadamente em duas perguntas sem evidência.

**Ressalva metodológica:** a avaliação A/B utilizou tokenizer/template diferentes entre condições: o tokenizer do modelo-base em A_base e o tokenizer salvo no diretório do adapter em B_adapter. Como o adapter contém um template personalizado para treinamento, a comparação está confundida e não permite atribuir diferenças ao LoRA. Além disso, respostas foram truncadas pelo limite de 220 tokens. A avaliação deve ser repetida com tokenizer/template idênticos e limite de geração maior.

O Qwen3-1.7B foi utilizado apenas como base experimental para validar o pipeline. **Não é o modelo-base definitivo do d-BMO.** O JSON integral, o dataset e o adapter permanecem locais; não foram publicados no repositório.

Detalhes: [registro do experimento](stomach/lab/experiments/2026-11-02-qwen3-1.7b-qlora-smoke.md).

## 4. Riscos e pendências prioritárias

1. **Isolamento documental:** houve relato de mistura anterior entre coleção pessoal e consulta pública. Revalidar com embeddings reais e na versão implantada antes de inserir conteúdo pessoal.
2. **Logs:** um script antigo teria gravado respostas em log JSON. Revisar localmente antes de publicar ou compartilhar.
3. **Reprodutibilidade:** código, dependências, fixtures públicas/sintéticas e harness ainda não estão versionados.
4. **Avaliação de RAG:** o conjunto de 12 perguntas (8 respondíveis e 4 sem resposta) e critérios de Hit@4/abstenção ainda precisam de execução reproduzível.
5. **Avaliação de fine-tuning:** repetir A/B com tokenizer/template idênticos, limite de geração maior e rubrica explícita.
6. **Seleção de modelo:** comparar candidatos adequados ao hardware; Qwen3-1.7B não foi selecionado como base definitiva.
7. **Backup:** há registro histórico de cópia para disco externo, mas restauração não demonstrada.
8. **Acesso remoto:** NetBird/SSH foi configurado historicamente; conectividade deve ser revalidada.
9. **Ambiente:** hardware e versões auditados em 2026-12-04; disco do sistema em 82%, o que limita download de modelos maiores.
10. **Licença e propriedade intelectual:** projeto sob Apache-2.0; compatibilidade de dependências ainda deve ser verificada por versão. Desde 2026-11-02, o d-BMO adota personagem e identidade visual próprios, especificados em `docs/brand/CHARACTER_SPECIFICATION.md`; o visual anterior, inspirado no personagem BMO de *Adventure Time* (Cartoon Network / Warner Bros. Discovery), foi abandonado e suas imagens removidas da árvore atual. O projeto não é afiliado, patrocinado nem endossado pela franquia ou seus titulares. Pendências: verificar o risco associado à semelhança do nome "BMO" (projeto e módulos internos) e manter registro de autoria e de direitos de cada ativo visual em `docs/brand/assets/`.

## 5. Próximas ações

- [ ] Conferir clone local, branch, `git status`, arquivos rastreados e diferenças não publicadas.
- [ ] Revisar logs e artefatos locais sem copiar dados privados para o Git.
- [ ] Corrigir tokenizer/template da avaliação A/B e repetir o teste.
- [ ] Avaliar candidatos alternativos de modelo separadamente.
- [ ] Revalidar isolamento de coleções com dados sintéticos e embeddings reais.
- [ ] Versionar somente código e fixtures autorizados.
- [ ] Executar avaliação RAG controlada e documentar resultados.
- [ ] Testar restauração de backup.
- [ ] Ativar o hook de comandos destrutivos do Hermes (`hermes --accept-hooks`) e confirmar com `hermes hooks doctor`.
- [ ] Alinhar `model.default` do Hermes com o provider NVIDIA (hoje o default aponta para outro provider e dá 404 sem `--model`).
- [ ] Opcional: comparar `qwen2.5-coder:3b` e avaliar `qwen3-embedding:0.6b` para busca semântica local.
- [x] Selecionar licença (Apache-2.0).
- [ ] Revisar licenças das dependências antes de publicação.
- [ ] Manter documentadas a autoria independente e a proveniência dos ativos originais do d-BMO.

## 6. Proveniência

Revisão de 2026-12-04: hardware, versões e medições de inferência (§3.3) foram executados no host de referência na mesma data. Os demais itens seguem como na revisão de 2026-11-02.


Os resultados de QLoRA e A/B foram transcritos das saídas e do JSON fornecidos pelo mantenedor em 2026-11-02. Não foram reexecutados durante a atualização documental. Nenhum teste de aplicação, inferência, RAG, rede, backup ou sandbox foi executado nesta revisão. Nenhum dado local foi inspecionado. A atualização não altera o código nem os artefatos de treinamento no computador do mantenedor.

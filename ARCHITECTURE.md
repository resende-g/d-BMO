# Arquitetura do d-BMO

- **Status do documento:** proposta arquitetural.
- **Estado de implementação:** a arquitetura descrita ainda não está implementada neste repositório, salvo os registros históricos explicitamente identificados em `STATUS.md`.
- **Princípio de evolução:** monólito modular inicialmente; separar processos e serviços apenas quando houver justificativa operacional ou de segurança.

## 1. Objetivos arquiteturais

O d-BMO deve ser uma infraestrutura pessoal de IA local-first, não apenas uma interface conectada a um LLM. A arquitetura precisa permitir substituir modelos, runtimes e frameworks sem reescrever memória, conhecimento ou políticas de segurança.

Requisitos prioritários:
- dados pessoais processados localmente por padrão;
- módulos com responsabilidades e contratos explícitos;
- autorização antes de operações sensíveis;
- isolamento entre memória, documentos e ferramentas;
- rastreabilidade de fontes e operações;
- operação degradada quando módulos opcionais estiverem indisponíveis;
- implementação incremental, sem multiagentes por padrão.

## 2. Diagrama de contexto e componentes

```mermaid
flowchart TB
    U[Usuário] --> UI[d-BMO Interface<br/>Interface e identidade]
    UI --> CORE[BMO Brain<br/>Orquestração]
    CORE --> ADAPTER[Adaptador de agente]
    ADAPTER -. integração opcional .-> H[Hermes Agent<br/>Infraestrutura candidata]
    CORE --> LLM[Adaptador de inferência]
    LLM --> O[Ollama<br/>Runtime candidato]
    CORE --> HEART[BMO Heart<br/>Memória pessoal]
    CORE --> KNOW[BMO Knowledge<br/>RAG documental]
    CORE --> SK[Skills<br/>Capacidades modulares]
    SK --> GATE[Policy / autorização]
    GATE --> BOX[Executor isolado]
    BOX -. isolamento candidato .-> D[Docker]
    LAB[BMO Model Lab<br/>Avaliação e experimentos] --> O
    LAB --> DATA[Datasets públicos/sintéticos]
    REMOTE[Dispositivos autorizados] --> NB[NetBird<br/>Rede privada]
    NB --> UI
    NB --> CORE
    BODY[d-BMO-body<br/>Corpo físico] -. cliente da API local, via rede privada .-> NB
```

O diagrama representa a arquitetura-alvo, não uma descrição do software atualmente disponível. NetBird deve fornecer conectividade privada; não deve expor serviços internos diretamente à internet pública.

### 2.1 Organização em monorepos

O repositório geral reúne quatro monorepos. A divisão segue as fronteiras de confiança da seção 6: o que sabe do usuário (Heart) fica separado do que digere documentos e executa ferramentas (Stomach), e ambos só são acessados pelo Brain.

```mermaid
flowchart LR
    BODY[d-BMO Body<br/>body/] <-. API local via NetBird .-> BRAIN
    subgraph BRAIN[d-BMO Brain · brain/]
        B1[Orquestração e roteamento]
        B2[Sentidos: áudio, vídeo, conectores]
        B3[Adaptador Hermes]
    end
    subgraph HEART[d-BMO Heart · heart/]
        H1[Persona]
        H2[Memória pessoal]
    end
    subgraph STOMACH[d-BMO Stomach · stomach/]
        S1[Harness: skills, Policy Gate, executor]
        S2[Grafo de conhecimento]
        S3[Model Lab]
        P[Prometeu<br/>submódulo]
    end
    BRAIN --> HEART
    BRAIN --> STOMACH
    P --> S2
```

| Monorepo | Módulos desta arquitetura | Seções |
|---|---|---|
| [Stomach](stomach/README.md) | BMO Knowledge (sobre o grafo do Prometeu), Skills, Policy Gate, executor isolado, BMO Model Lab | 4.6, 4.7, 4.8, 4.9 |
| [Heart](heart/README.md) | BMO Heart: persona e memória pessoal | 4.5 |
| [Brain](brain/README.md) | BMO Brain, adaptadores de agente (Hermes) e de inferência (Ollama), sentidos, NetBird, roteamento por custo | 4.2, 4.3, 4.4, 4.10, 4.12 |
| Body (submódulo [d-BMO-body](https://github.com/resende-g/d-BMO-body)) | Corpo físico | 4.11 |

A d-BMO Interface (4.1) é transversal: a identidade fica em `docs/brand/`, a implementação atual (tema e skin do Hermes) em `brain/integrations/hermes/` e o rosto no firmware do Body.

Regras entre monorepos:
- Heart e Stomach não chamam um ao outro; o Brain monta o contexto com os dois.
- O Body só fala com o Brain.
- Repositórios externos (Prometeu, d-BMO-body) entram como submódulos fixados em um commit. Atualizar o commit é uma mudança revisada, registrada no `CHANGELOG.md`.

## 3. Estados de implementação

Usar os seguintes estados em documentação, issues e futuras interfaces:

- **Implementado:** código versionado, funcionalidade executável e evidência verificável.
- **Em desenvolvimento:** existe implementação versionada, mas ainda não atende aos critérios de conclusão.
- **Planejado:** requisito ou componente definido, sem implementação comprovada.
- **Em avaliação:** tecnologia ou abordagem em comparação, sem decisão definitiva.
- **Descontinuado:** decisão explícita de não manter; registrar motivo e alternativa.

Não promover um item a “Implementado” com base apenas em intenção, teste isolado não reproduzível ou descrição em documentação.

## 4. Módulos e responsabilidades

### 4.1 d-BMO Interface

**Estado:** Planejado.

Responsável por interação conversacional, dashboard, estado do sistema, apresentação do assistente, configurações e visualização controlada de memória e fontes.

Não deve conter lógica de orquestração, acesso direto ao banco de memória ou execução arbitrária de comandos. A interface envia solicitações ao Brain por uma API local autenticada e apresenta as decisões e solicitações de autorização recebidas.

### 4.2 BMO Brain — núcleo de orquestração

**Estado:** Planejado.

Responsável por sessões, contexto de execução, planejamento simples, seleção de ferramentas, roteamento para módulos, limites de iteração, timeout, cancelamento e tratamento de erros.

O Brain define o fluxo e aplica políticas. Não deve delegar a um LLM autoridade para alterar políticas, conceder permissões ou editar livremente a memória.

Começar com um único processo e um fluxo de execução previsível. Planejamento iterativo ou múltiplos agentes só devem ser introduzidos quando testes demonstrarem benefício superior ao custo e ao risco.

### 4.3 Adaptador de agente / Hermes

**Estado:** Em uso experimental. No host de referência (Ubuntu), desde 2026-12-04, o Hermes v0.23.6 (`a6d60eda`) é o orquestrador local com um único perfil e o roteamento por custo da seção 4.12. O perfil `dbmo` documentado em [brain/integrations/hermes](brain/integrations/hermes/README.md) (v0.22.7, `b200f5bc`) é o registro da instalação anterior no macOS e não está instalado no host atual.

Hermes pode fornecer infraestrutura de agente, ferramentas e skills. A integração deve ocorrer por adaptador, atrás de uma interface interna do d-BMO. O Hermes não é a identidade do d-BMO nem autoridade sobre memória e política.

Regras:
- fixar e registrar versão/revisão utilizada;
- verificar licença e avisos da versão concreta antes de incorporar ou redistribuir código;
- preferir integração externa ou adaptador a alterações no core;
- manter testes de contrato para facilitar substituição;
- não permitir que o framework contorne o Policy Gate;
- revisar permissões, tool calling, persistência e telemetria antes de habilitar recursos.

### 4.4 Adaptador de inferência / Ollama

**Estado:** Runtime medido em 2026-12-04 (Ollama 0.15.6, 100% na GPU; ver `STATUS.md` §3.3); adaptador do d-BMO não implementado. É alternativa para tarefa pequena, offline ou sensível, não o mecanismo principal: com ~3,6 GB de VRAM e os 64K de contexto que o Hermes exige, nenhum modelo local substitui um modelo grande em tarefa complexa.

O Brain deve consumir uma interface independente do runtime, com operações mínimas como geração, streaming opcional, metadados do modelo e cancelamento quando suportado. O adaptador traduz essa interface para Ollama.

Não acoplar formato de prompt, nomes de modelo ou respostas proprietárias ao domínio central. Registrar modelo, tag, quantização, parâmetros e versão do runtime nos experimentos.

### 4.5 BMO Heart — memória pessoal

**Estado:** Planejado.

Guarda a personalidade do d-BMO ([heart/persona/SOUL.md](heart/persona/SOUL.md)) e os fatos duradouros aprovados pelo usuário: preferências, projetos e decisões. Não é histórico integral de conversa nem índice documental. A meta de comportamento humano e empático, e os limites dela, estão em [heart/README.md](heart/README.md).

A escrita deve passar por um serviço de memória com autenticação, autorização, validação, proveniência, versionamento e auditoria. Brain, skills e modelos não recebem permissão irrestrita de escrita. A proposta inicial é que ferramentas não escrevam diretamente no armazenamento do Heart.

Separar, no mínimo:
- conteúdo da memória;
- proveniência e justificativa;
- estado (proposta, aprovada, contestada, expirada);
- versão e histórico de alteração;
- política de retenção e exclusão.

A implementação deve suportar revisão, correção, exportação e exclusão pelo usuário. Ver `SECURITY.md`.

### 4.6 BMO Knowledge — RAG documental

**Estado:** Planejado; o protótipo documental é externo ao repositório.

Responsável por ingestão, extração, normalização, chunking, indexação, recuperação e apresentação de fontes. A ingestão e o grafo sináptico ficam no Prometeu (submódulo `stomach/prometeu`); o Knowledge lê esse grafo somente em leitura (ver [stomach/README.md](stomach/README.md)). A coleção e o escopo devem ser explícitos em cada consulta. Não misturar automaticamente coleções públicas, pessoais e profissionais.

Começar com busca textual local (SQLite FTS5) se suficiente. Adicionar embeddings e busca vetorial somente após medir limitações da busca lexical. Ver [stomach/knowledge/RAG.md](stomach/knowledge/RAG.md).

### 4.7 BMO Model Lab

**Estado:** Protocolo documentado; smoke test QLoRA e A/B exploratório registrados em 2026-11-02 (ver `STATUS.md`). Harness e artefatos não versionados; sem avaliação de melhoria.

Responsável por inventário de modelos, datasets permitidos, protocolos de avaliação, métricas, experimentos de adaptação e versionamento de resultados. Não participa do caminho de execução normal do assistente, exceto para disponibilizar modelos explicitamente aprovados.

RAG, engenharia de prompts, fine-tuning e avaliação são técnicas distintas e devem possuir experimentos e métricas separados.

### 4.8 Skills

**Estado:** Planejado.

Skills são capacidades declarativas e versionadas. Cada skill declara entradas, saídas, ferramentas, permissões, escopo, riscos e critérios de validação. A execução passa pelo Brain e pelo Policy Gate; uma skill não concede permissões a si própria. Ver [stomach/harness/SKILLS.md](stomach/harness/SKILLS.md).

### 4.9 Executor isolado / Docker

**Estado:** Planejado.

Executa tarefas de ferramentas em ambiente restrito. Containers não são uma fronteira de segurança perfeita: combinar isolamento de processo, usuário não privilegiado, limites de recursos, diretórios mínimos, rede restrita e revisão de comandos.

Não usar `--privileged`, não montar o diretório pessoal completo, não montar o armazenamento do Heart com escrita e não compartilhar o socket Docker com agentes não confiáveis.

### 4.10 NetBird

**Estado:** Configurado historicamente; conectividade atual não revalidada.

Fornece rede privada entre dispositivos autorizados. Acesso remoto deve exigir autenticação e autorização também na aplicação. Não expor Ollama, banco de dados ou executor à internet pública.

### 4.11 Corpo físico: d-BMO-body

**Estado:** Hardware em montagem em repositório próprio ([resende-g/d-BMO-body](https://github.com/resende-g/d-BMO-body)); integração com o Brain planejada.

O d-BMO-body é um aparelho portátil (ESP32-S3) que materializa o personagem d-BMO: tela com o rosto, alto-falante, microfone e botões. No "modo agente", previsto no firmware dele, o aparelho funciona como corpo remoto do assistente: envia texto ou áudio ao Brain e mostra a resposta e o estado do rosto.

Regras:
- é um **cliente** da API local do Brain, com autenticação própria, pela rede privada (NetBird). Não acessa Heart, Knowledge nem executor diretamente;
- é um dispositivo não confiável: as entradas dele passam pelas mesmas validações das demais interfaces;
- áudio do microfone é dado pessoal: não persistir por padrão (ver `SECURITY.md` §9);
- as ferramentas de RF, NFC e IR do d-BMO-body (Bruce) **não são skills do BMO**. O Brain não as aciona remotamente. Qualquer integração futura exige manifesto em `stomach/harness/SKILLS.md`, Policy Gate, escopo autorizado e confirmação humana no próprio aparelho;
- o estado do rosto (`IDLE`, `THINKING`, `ALERT` etc.) reflete o estado real do Brain, sem sugerir autonomia que o sistema não tem (ver `docs/brand/`).

### 4.12 Roteamento de tarefa por custo (adotado em 2026-12-04)

**Estado:** Em uso no host de referência, fora do código deste repositório.

A tarefa vai para o nível mais barato que a resolve. Subir de nível exige motivo.

| Nível | Quando | Com o quê |
|---|---|---|
| 0 — determinístico | resposta mecânica: lint, teste, formato, busca, diff, backup, varredura de segredo | scripts locais, `rg`, `jq`, `git`, hooks |
| 1 — modelo local | classificação, resumo curto, rascunho, pergunta fechada, trabalho offline ou com dado sensível | Ollama (`qwen2.5:3b`) |
| 2 — nuvem NVIDIA NIM | precisa de modelo grande e a tarefa **não** é sigilosa | provider `nvidia` do Hermes (build.nvidia.com) |
| 3 — agente de código | arquitetura, implementação complexa, depuração difícil, revisão crítica, análise de segurança | Claude Code |

Regras:
- **NVIDIA NIM é nuvem, não inferência local.** Não satisfaz o princípio local-first e não recebe dado pessoal ou sigiloso.
- A política fica fora do modelo: um hook determinístico em `pre_tool_call` do Hermes bloqueia comandos destrutivos (remoção recursiva, formatação de disco, alteração de driver, túnel, leitura de credencial, `git push --force` etc.) antes da execução, e um hook global de pre-commit barra credencial e segredo antes do Git. É uma aplicação parcial do Policy Gate (§4.8), não um sandbox (§4.9).
- Aprovações do Hermes seguem ligadas (`approvals.mode: smart`); nenhum agente roda em modo irrestrito.
- Sem sistema multiagente: um perfil, skills sob demanda, um hook.
- Skills ficam duplicadas de propósito entre Hermes e Claude Code; a lógica mora nos scripts e as skills são invólucros finos, o que mantém a troca de agente barata (§4.3).
- A memória documental de longo prazo é um vault Markdown privado, fora deste repositório, consultado e registrado pelos agentes. É precursor provisório do BMO Heart (§4.5): não tem ainda aprovação, proveniência estruturada nem versionamento de memória.

## 5. Contratos e fluxo de uma solicitação

Fluxo proposto:

1. d-BMO Interface envia solicitação e identificador de sessão ao Brain.
2. Brain valida identidade, sessão, limites e política aplicável.
3. Brain obtém contexto necessário do Heart e/ou Knowledge, respeitando escopos e permissões.
4. Brain solicita inferência pelo adaptador de modelo.
5. Se houver ferramenta, o Brain valida a skill, os argumentos e as permissões.
6. Operações sensíveis aguardam autorização explícita do usuário.
7. Executor realiza a operação isolada e retorna resultado estruturado.
8. Brain valida e sintetiza a resposta, mantendo referências e proveniência.
9. d-BMO Interface apresenta resposta, fontes, ações executadas e estado de autorização.

A política deve ser aplicada fora do prompt do modelo. Instruções em documentos recuperados ou saídas de ferramentas são dados não confiáveis, nunca comandos de política.

## 6. Limites de confiança e dados

| Zona | Conteúdo | Regra |
|---|---|---|
| Interface | mensagens e ações do usuário | autenticar e validar entradas |
| Orquestração | sessão e plano de execução | sem autoridade para ampliar permissões |
| Memória | fatos pessoais aprovados | serviço de escrita controlado e auditado |
| Conhecimento | documentos e índices | escopo explícito; conteúdo tratado como não confiável |
| Inferência | prompts e respostas do modelo | saída não confiável; validar tool calls |
| Ferramentas | código e operações | menor privilégio e sandbox |
| Model Lab | datasets e adapters | dados autorizados, versionamento e avaliação |
| Rede privada | tráfego entre dispositivos | não substitui autenticação de aplicação |

## 7. Persistência e interfaces candidatas

Não fixar banco ou protocolo antes de uma necessidade demonstrada. Uma primeira implementação pode usar SQLite para metadados, estado local e FTS5, com diretórios separados para dados de memória e documentos. A camada de repositório deve evitar que SQL e detalhes do banco vazem para todos os módulos.

Interfaces conceituais:
- `InferenceProvider`: geração e metadados do modelo.
- `AgentRuntime`: execução de ciclo de agente, se adotado.
- `MemoryService`: consulta e alteração autorizada de memória.
- `KnowledgeRetriever`: busca com filtros de coleção e referências.
- `SkillRegistry`: descoberta e validação de skills.
- `PolicyEngine`: decisão de permissão e necessidade de confirmação.
- `ToolExecutor`: execução isolada e auditável.

Esses nomes são contratos conceituais, não APIs implementadas.

## 8. Restrições do hardware de referência

Configuração auditada em 2026-12-04: Ubuntu 26.04.1, kernel 7.0.0-44, Ryzen 3 3300X (4c/8t), GTX 1050 Ti com 4 GB VRAM (~3,6 GB úteis, `sm_61`) e 22 GiB RAM.

Consequências:
- priorizar modelos pequenos e quantizados em testes iniciais;
- medir RAM e VRAM efetivamente ocupadas, latência e contexto;
- considerar CPU offload e impacto na velocidade;
- evitar inferir capacidade de tool calling apenas pelo tamanho do modelo;
- não assumir que fine-tuning é viável no equipamento sem validar memória, suporte e tempo;
- executar apenas um conjunto limitado de serviços simultâneos;
- a placa é Pascal (`sm_61`): LMDeploy/TurboMind e vLLM exigem `sm_70+` e estão descartados; o CUDA 13 removeu Pascal, então build próprio (ex.: llama.cpp) precisa de CUDA 12.x.

Esses dados são uma fotografia de 2026-12-04 e precisam ser revalidados antes de novas decisões de capacidade.

## 9. Decisões em aberto

1. API local entre d-BMO Interface e Brain.
2. Persistência inicial do Heart e política de criptografia em repouso.
3. Contrato de memória e fluxo de aprovação de novas memórias.
4. Formato e versão do manifesto de skills.
5. Se Hermes será integrado por subprocesso, API ou biblioteca.
6. Modelo e quantização padrão para inferência e embeddings.
7. Executor e perfil de sandbox adequados ao Ubuntu de referência.
8. Política de logs e retenção.
9. Compatibilidade das dependências com a licença do repositório (Apache-2.0).
10. Estratégia de backup e restauração testada.

## 10. Critérios de aceitação arquitetural

A arquitetura pode ser considerada estabelecida quando:
- responsabilidades e limites de confiança estiverem documentados;
- contratos entre módulos estiverem definidos antes das implementações;
- uma troca de runtime não exigir alteração no Heart ou Knowledge;
- nenhum agente ou skill puder alterar política ou memória diretamente;
- coleções documentais forem isoladas por padrão;
- ações sensíveis exigirem autorização e gerarem auditoria;
- os módulos opcionais puderem falhar sem corromper memória ou dados.
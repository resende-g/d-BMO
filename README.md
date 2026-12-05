# d-BMO

<p align="center">
  <img src="docs/brand/assets/dbmo-body-render-v1.jpg" alt="Render do d-BMO: videogame portátil vertical prata com tela 4:3 e rosto em pixels vermelhos, D-pad e botões grafite, dois analógicos, cartucho no topo e antena SMA" width="320">
  <br>
  <sub>O personagem original do projeto d-BMO no corpo físico (<a href="https://github.com/resende-g/d-BMO-body">d-BMO-body</a>). Render gerado por IA; não é arte final.</sub>
</p>

**d-BMO (BE MORE DARK)** é um projeto pessoal de assistente de inteligência artificial local-first. Seu objetivo é evoluir de um protótipo de consulta documental para uma infraestrutura pessoal modular, auditável e controlada pelo usuário, capaz de integrar modelos locais, memória persistente, conhecimento documental e ferramentas com permissões explícitas.

**Identidade e autoria:** o d-BMO é um projeto independente, com conceito, personagem e identidade visual próprios, desenvolvidos especificamente para esta iniciativa. Não é derivado, adaptação, reprodução, fan project ou extensão do personagem BMO da série *Adventure Time*. A semelhança parcial do nome não implica vínculo, licença, colaboração ou associação com a franquia ou seus titulares.

**d-BMO** é o nome padrão do projeto; **BE MORE DARK** é a forma por extenso. A camada de interface e identidade visual é a **d-BMO Interface**. Os módulos internos usam o prefixo BMO: **BMO Brain** (orquestração), **BMO Heart** (memória pessoal), **BMO Knowledge** (RAG) e **BMO Model Lab** (avaliação).

> **Estado atual do repositório:** documentação inicial. Não há código de aplicação versionado nesta branch. Os scripts do protótipo mencionados em `STATUS.md` permanecem externos ao repositório. Portanto, clonar este projeto ainda não instala nem executa um assistente d-BMO.

## Princípios

- **Local-first:** inferência e processamento de dados pessoais devem ocorrer localmente.
- **Privacidade por padrão:** nenhum dado pessoal ou confidencial é enviado a serviços externos automaticamente.
- **Modularidade:** componentes independentes, com contratos explícitos e substituíveis.
- **Portabilidade:** o d-BMO não depende estruturalmente de um modelo, runtime ou framework de agentes.
- **Segurança:** menor privilégio, isolamento de execução, autorização humana e auditoria.
- **Transparência:** origem, estado e alterações relevantes devem ser rastreáveis.
- **Evolução incremental:** implementar o menor componente que resolva uma necessidade demonstrada.
- **Reprodutibilidade:** registrar versões, configurações, datasets e resultados.
- **Controle humano:** ações sensíveis não são executadas sem autorização explícita.

## Arquitetura em desenvolvimento

A arquitetura proposta separa responsabilidades:

| Componente | Responsabilidade | Estado |
|---|---|---|
| d-BMO Interface | Interface, identidade visual e dashboard | Planejado |
| BMO Brain | Orquestração, sessões, contexto e fluxo de ferramentas | Planejado |
| BMO Heart | Memória pessoal persistente, revisável e auditável | Planejado |
| BMO Knowledge | Ingestão, indexação e recuperação documental (RAG) | Planejado |
| BMO Model Lab | Avaliação e experimentação de modelos | Protocolo documentado; smoke test QLoRA registrado, harness não versionado |
| Adaptador Hermes | Integração opcional com infraestrutura de agente | Em uso experimental: orquestrador do host Ubuntu desde 2026-12-04, com roteamento por custo ([ARCHITECTURE §4.12](ARCHITECTURE.md)); perfil `dbmo` do macOS em [integrations/hermes](integrations/hermes/README.md) |
| Ollama | Primeiro runtime candidato para inferência local | Medido em 2026-12-04 (100% na GPU; ver `STATUS.md` §3.3); alternativa, não mecanismo principal; adaptador não implementado |
| Docker | Isolamento de ferramentas e tarefas | Planejado |
| NetBird | Conectividade privada para acesso remoto | Configurado historicamente; estado atual não revalidado |
| d-BMO-body | Corpo físico: aparelho portátil próprio (ESP32-S3) com o personagem, tela, áudio e microfone | Hardware em montagem em [resende-g/d-BMO-body](https://github.com/resende-g/d-BMO-body); integração com o Brain planejada |

A arquitetura detalhada, os limites de confiança e as relações entre módulos estão em [ARCHITECTURE.md](ARCHITECTURE.md).

## MVP documental atual

O escopo original do protótipo é uma ferramenta local de consulta ao *Manifesto do Partido Comunista*, usando Ollama e recuperação de trechos, com exibição de fontes. A coleção pessoal deve ser separada e habilitada apenas por seleção explícita.

O MVP não deve ser considerado concluído até que:
1. o código esteja versionado e a execução seja reproduzível;
2. a coleção padrão contenha somente o documento público definido para avaliação;
3. as respostas exibam trechos e referências verificáveis;
4. o sistema se abstenha quando não houver evidência suficiente;
5. a avaliação documentada seja executada e revisada;
6. a separação entre coleções seja validada com embeddings reais;
7. perguntas e respostas não sejam persistidas em logs sem decisão explícita e controles próprios.

Os critérios e resultados históricos estão descritos em [STATUS.md](STATUS.md). As etapas futuras estão em [ROADMAP.md](ROADMAP.md).

## Documentação

- [ARCHITECTURE.md](ARCHITECTURE.md): arquitetura lógica, módulos, interfaces e fluxos.
- [ROADMAP.md](ROADMAP.md): etapas, prioridades e critérios de conclusão.
- [SECURITY.md](SECURITY.md): privacidade, segurança, permissões e governança.
- [MODEL_EVALUATION.md](MODEL_EVALUATION.md): protocolo de avaliação de modelos.
- [RAG.md](RAG.md): pipeline documental e recuperação.
- [SKILLS.md](SKILLS.md): contrato e catálogo inicial de habilidades.
- [STATUS.md](STATUS.md): evidências históricas, limitações e pendências do protótipo.
- [CHANGELOG.md](CHANGELOG.md): mudanças relevantes na documentação e no projeto.
- [docs/brand/README.md](docs/brand/README.md): documentação da identidade visual do d-BMO, tokens, personagem e interface.
- [resende-g/d-BMO-body](https://github.com/resende-g/d-BMO-body): hardware do d-BMO (corpo físico, firmware, BOM, carcaça). Repositório separado.

## Ambiente conhecido

Configuração de referência auditada em 2026-12-04 (não são requisitos universais):

- Ubuntu 26.04.1; kernel 7.0.0-44.
- AMD Ryzen 3 3300X (4 núcleos / 8 threads).
- NVIDIA GTX 1050 Ti (4 GB VRAM, ~3,6 GB úteis; `sm_61`); driver 580, CUDA do driver 13.0.
- 22 GiB RAM utilizáveis.
- Ollama 0.15.6 como runtime local; Hermes Agent v0.23.6 como orquestrador.

A seleção de modelos deve considerar VRAM, RAM, contexto, latência e qualidade de uso de ferramentas. Não há modelo final selecionado.

## Início

Ainda não existem instruções de instalação ou execução válidas. Não execute comandos presumidos de instalação. A documentação de instalação será adicionada quando o código, as dependências e os testes estiverem versionados e forem reproduzíveis.

## Segurança e dados

O repositório público deve conter somente código, documentação e dados públicos ou sintéticos autorizados. Memórias pessoais, documentos privados, dados profissionais, históricos de conversa, índices, embeddings privados, modelos locais, adapters, logs e backups devem permanecer fora do Git.

Consulte [SECURITY.md](SECURITY.md) antes de adicionar dados, integrações ou ferramentas.

## Licença

Copyright 2026 Gabriel Almeida Resende. O código e a documentação deste repositório são distribuídos sob a [Apache License 2.0](LICENSE). O hardware em [resende-g/d-BMO-body](https://github.com/resende-g/d-BMO-body) segue a mesma licença, com exceções próprias (firmware derivado do Bruce em AGPL-3.0 e arquivos de projeto de hardware em CERN-OHL-P-2.0).

A licença não concede direitos sobre o nome **d-BMO**, a forma por extenso **BE MORE DARK**, o logotipo ou o personagem (Apache-2.0, §6). A identidade visual descrita em `docs/brand/` e as imagens de `docs/brand/assets/` (referências geradas por IA) não estão licenciadas: todos os direitos reservados. A integração de componentes de terceiros exige verificação das licenças e avisos aplicáveis às versões efetivamente utilizadas.

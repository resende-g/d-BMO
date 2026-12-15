# d-BMO Brain

**Estado:** Planejado como código próprio. Hoje a orquestração roda no Hermes Agent (em uso experimental, ver [integrations/hermes](integrations/hermes/README.md) e [ARCHITECTURE §4.12](../ARCHITECTURE.md)).

O Brain é o **sistema nervoso** do d-BMO. Ele:

1. **Orquestra os agentes:** sessões, contexto, planejamento simples, escolha de ferramenta, roteamento por custo, limites de iteração, timeout, cancelamento e erros.
2. **Interliga as partes:** pede contexto ao Heart e ao Stomach, envia tarefas ao harness do Stomach e devolve respostas à interface e ao Body.
3. **Controla os sentidos:** entrada e saída de áudio, vídeo, a conexão com o d-BMO Body e os conectores externos.

O Brain aplica a política, mas não a altera: nenhum modelo recebe dele autoridade para mudar permissões ou escrever livremente na memória.

## Estrutura

```
brain/
├── integrations/
│   └── hermes/   perfil, skins, tema e skills do d-BMO no Hermes Agent
└── senses/       (planejado) áudio, vídeo, body e conectores
```

As pastas de código entram quando houver implementação. Não crie estrutura vazia antecipadamente.

## Como o Brain liga os monorepos

```mermaid
flowchart TB
    subgraph BRAIN[Brain]
        ORQ[Orquestração<br/>sessão, plano, roteamento]
        SEN[Sentidos<br/>áudio, vídeo, conectores]
        BL[BodyLink]
    end
    HEART[Heart<br/>persona e memória]
    STOM[Stomach<br/>grafo e harness]
    BODY[Body<br/>d-BMO-body]
    U[Usuário] --> SEN
    SEN --> ORQ
    ORQ -- persona, memória aprovada --> HEART
    ORQ -- busca no grafo, execução de skill --> STOM
    ORQ <--> BL
    BL <-. API local via NetBird .-> BODY
```

## Sentidos

| Sentido | Papel | Estado |
|---|---|---|
| Áudio | fala para texto (STT) e texto para fala (TTS), locais por padrão | Planejado |
| Vídeo | câmera e visão, sob demanda e com indicação visível de captura | Planejado |
| Body | ligação com o [d-BMO Body](../body): recebe texto e áudio, devolve resposta e estado do rosto | Planejado; firmware em montagem |
| Conectores | Telegram e Google Agenda hoje pelo Hermes; outros no futuro | Em uso experimental (Hermes) |

Regras dos sentidos:

- **Captura é dado pessoal.** Áudio, imagem e transcrição não são persistidos por padrão ([SECURITY.md](../SECURITY.md) §9).
- **Local primeiro.** STT, TTS e visão rodam localmente; serviço de nuvem só para dado não sigiloso e com decisão explícita (mesma regra do nível 2 do roteamento por custo).
- **Entrada de sentido é não confiável.** O que chega por microfone, câmera, Body ou conector passa pelas mesmas validações de qualquer interface.
- **O Body é cliente.** Ele fala com o Brain por API local autenticada na rede privada e não acessa Heart, Stomach nem o executor ([ARCHITECTURE §4.11](../ARCHITECTURE.md)).
- **O rosto reflete o estado real** do Brain (`IDLE`, `THINKING`, `ALERT` etc.), sem sugerir autonomia que o sistema não tem.
- **Conector novo exige manifesto** de skill no Stomach, escopo mínimo e revisão de permissões antes de habilitar.

## Interfaces

Consome, dos outros monorepos: `PersonaProvider` e `MemoryService` (Heart); `KnowledgeRetriever`, `SkillRegistry`, `PolicyEngine` e `ToolExecutor` (Stomach).

Oferece ou usa internamente (conceituais, não implementadas):

- `InferenceProvider` e `AgentRuntime` ([ARCHITECTURE §7](../ARCHITECTURE.md));
- `Sense`: fluxo de entrada e saída de um sentido (áudio, vídeo, conector), com consentimento e retenção declarados;
- `BodyLink`: sessão autenticada com o Body, com mensagens de texto, áudio e estado do rosto.

## Decisões em aberto

1. API local entre Interface, Body e Brain.
2. Se o Hermes continua como runtime ou vira só um adaptador atrás do `AgentRuntime`.
3. Motores locais de STT e TTS que caibam no hardware de referência junto com o modelo.
4. Formato das mensagens do `BodyLink` e como o firmware do Body confirma ações sensíveis.

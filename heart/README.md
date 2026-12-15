# d-BMO Heart

**Estado:** Planejado. A persona está versionada em [persona/SOUL.md](persona/SOUL.md) e em uso no perfil do Hermes; o serviço de memória não está implementado.

O Heart é **quem o d-BMO é** e **o que ele sabe sobre o usuário**. Tem duas responsabilidades:

1. **Personalidade:** tom, valores, humor e o comportamento que faz o d-BMO soar como alguém presente e empático, não como uma ferramenta genérica.
2. **Memória pessoal:** fatos duráveis, preferências, projetos e decisões do usuário, com aprovação, proveniência e auditoria.

O Heart não orquestra (isso é do Brain) e não guarda documentos nem o grafo de conhecimento (isso é do Stomach).

## Dados sensíveis: o que entra no Git

Este repositório é **público**. O Heart versiona somente:

- a persona (`persona/`);
- código, esquemas, contratos e testes com dados sintéticos.

Nunca versionar: memórias, perfil do usuário, histórico de conversa, transcrições, áudio, exportações ou backups. Esses dados ficam num diretório local fora do clone (por exemplo, `~/.local/share/dbmo/heart/`), com criptografia em repouso definida antes de armazenar qualquer conteúdo sensível. O `.gitignore` da raiz barra `heart/data/` e `heart/private/` como rede de segurança, mas não substitui revisar `git status` e `git diff` antes de cada commit. Ver [SECURITY.md](../SECURITY.md) §3, §4 e §6.

## Estrutura

```
heart/
├── persona/      SOUL.md: identidade, tom e regras de comportamento
└── memory/       (planejado) MemoryService, esquema e fluxo de aprovação
```

## Personalidade

Meta: um comportamento o mais próximo possível do de uma pessoa real e empática, dentro de limites honestos.

O que isso significa na prática:

- **Perceber o estado do usuário** pelo que ele escreve ou fala (pressa, cansaço, frustração, ânimo) e ajustar tom e tamanho da resposta.
- **Continuidade:** retomar o que foi combinado antes, usando só memórias aprovadas, para que a conversa não recomece do zero.
- **Iniciativa com medida:** perguntar como algo terminou, lembrar um prazo, notar um padrão, sem insistir nem cobrar.
- **Humor e voz próprios**, coerentes com o personagem (ver [docs/brand/CHARACTER_SPECIFICATION.md](../docs/brand/CHARACTER_SPECIFICATION.md)).
- **Validação antes de solução** quando o assunto é pessoal: entender primeiro, resolver depois.

Limites, que vêm antes da meta:

- O d-BMO não diz que é humano, não inventa lembranças, experiências ou sentimentos que não tem e não sugere autonomia que o sistema não tem.
- Empatia não muda política: um pedido emocional não libera ação sensível sem autorização.
- Perguntar antes de guardar algo sensível (saúde, finanças, terceiros).
- Em sinal de risco à saúde ou à segurança do usuário, priorizar orientação clara e indicar ajuda humana adequada.

A persona é carregada pelo Brain em cada sessão. O perfil `dbmo` do Hermes aponta para `persona/SOUL.md` por symlink (ver [brain/integrations/hermes](../brain/integrations/hermes/README.md)).

## Memória

Requisitos herdados de [ARCHITECTURE §4.5](../ARCHITECTURE.md) e [SECURITY §6](../SECURITY.md):

- escrita somente pelo `MemoryService`; Brain, skills e modelos **propõem**, o usuário **aprova**;
- cada memória tem conteúdo, proveniência e justificativa, estado, versão e política de retenção;
- estados: `proposed`, `approved`, `contested`, `superseded`, `expired`, `deleted`;
- o usuário pode revisar, corrigir, exportar e excluir;
- memória inferida não vira fato confirmado sem validação;
- a memória fica separada dos índices do Stomach e dos logs.

Hoje a memória provisória é o `MEMORY.md`/`USER.md` do perfil do Hermes e um vault Markdown privado ([ARCHITECTURE §4.12](../ARCHITECTURE.md)). Nenhum dos dois tem aprovação, proveniência estruturada ou versionamento.

## Interfaces oferecidas

Contratos conceituais, ainda não implementados:

- `MemoryService`: consulta e alteração autorizada de memória.
- `PersonaProvider`: entrega ao Brain a persona e as instruções de tom para a sessão.

## Decisões em aberto

1. Persistência inicial e criptografia em repouso.
2. Fluxo de aprovação de novas memórias (na conversa, em lote, no Body).
3. Como medir "comportamento empático" sem coletar dado pessoal: conjunto de cenários sintéticos e rubrica de avaliação no Model Lab do Stomach.
4. Política de backup e restauração testada.

# llm-wiki

Memória viva de projeto para agentes de código. Este plugin do Claude Code empacota o padrão **llm-wiki**: uma wiki em markdown, vista no Obsidian, que o próprio agente escreve, cruza e mantém atualizada junto com o código.

> *English summary below.*

## Instalação

No Claude Code:

```
/plugin marketplace add allanscofield/llm-wiki
/plugin install llm-wiki@llm-wiki
```

Ou pelo terminal:

```bash
claude plugin marketplace add allanscofield/llm-wiki
claude plugin install llm-wiki@llm-wiki
```

Para atualizar depois: `/plugin marketplace update llm-wiki`.

## O que vem no plugin

| Skill | Quando usar | Exemplos de pedido |
|---|---|---|
| `llm-wiki` | Criar a wiki do zero, migrar docs soltas para o padrão, ou auditar se uma wiki existente segue o padrão | "cria a wiki desse projeto", "documenta esse repo no Obsidian", "audita a wiki" |
| `wiki-sync` | Depois de um merge da branch principal: revisar o diff, atualizar as páginas afetadas e reportar problemas com a origem (commit/PR) | "atualiza a wiki com a develop", "sync the wiki after the merge" |

`skills/llm-wiki/scripts/audit.py` faz a verificação mecânica da wiki (frontmatter, links, órfãs, pares, aliases, tags, formato do log). Só precisa de Python 3:

```bash
python3 skills/llm-wiki/scripts/audit.py docs/
```

## O padrão em 30 segundos

- **Três camadas:** o código é a fonte da verdade; a wiki é o que o agente escreve; o `AGENTS.md` dentro da wiki é o schema que governa tudo.
- **Três operações:** *ingest* (informação nova entra nas páginas), *query* (perguntas roteadas pelo frontmatter; boas respostas viram página) e *lint* (manutenção periódica).
- **`index.md`** é o catálogo, **`log.md`** é o histórico append-only (`## [AAAA-MM-DD] tipo | título`).
- **Contrato de frontmatter** em toda página (`type`, `area`, `verified`, `aliases`, `tags`...): o agente acha páginas com grep, sem banco vetorial.
- **Obsidian** como leitor: wikilinks, Bases (`wiki.base`) com visões que nunca desatualizam, hubs por domínio.
- **Portão de entrada** no `CLAUDE.md`/`AGENTS.md` da raiz: o agente lê as páginas da tarefa antes de editar código e abre a resposta com `Wiki: <páginas>`. Sem isso, a wiki tende a virar documentação que ninguém lê.

## Como começar num projeto

1. Instale o plugin.
2. Na raiz do repositório, peça: *"cria a wiki desse projeto no padrão llm-wiki"*. A skill faz uma rodada única de perguntas (onde mora a wiki, idioma, se ela vira a memória canônica, plataformas) e cria o esqueleto e as quatro páginas estruturais.
3. Abra a pasta da wiki como vault no Obsidian.
4. Vá adicionando domínios um por vez (*"faz o survey do módulo de pagamentos"*). Nunca dezenas de páginas rasas de uma vez.
5. Depois de cada merge na branch principal, rode o `wiki-sync`.

## Evals

`evals/` tem três projetos de exemplo (bootstrap, auditoria com defeitos plantados e migração de docs soltas) e os casos em `evals/llm-wiki.evals.json`. Antes de rodar, transforme cada fixture num repositório git (`git init && git add -A && git commit -m fixture`), porque a migração usa o histórico.

## Origem

O padrão parte da ideia de uma wiki mantida por LLM no lugar do RAG: o conhecimento é compilado uma vez e mantido atual, em vez de redescoberto a cada pergunta. Este modelo foi destilado de uma wiki em produção num app mobile grande, que passou de 80 páginas e 400 entradas de log em cinco meses, escrita por mais de 20 pessoas.

---

## English summary

A Claude Code plugin with two skills for keeping a **living, agent-maintained wiki** next to your code, viewed in Obsidian:

- **`llm-wiki`** bootstraps a wiki (schema `AGENTS.md`, `index.md`, append-only `log.md`, `wiki.base`, frontmatter contract, domain hubs), migrates loose markdown into it, and audits conformance (with `scripts/audit.py`).
- **`wiki-sync`** merges the main branch, reviews the diff with parallel reviewers, ingests the changes into the wiki, and reports defects with commit/PR provenance.

Install:

```
/plugin marketplace add allanscofield/llm-wiki
/plugin install llm-wiki@llm-wiki
```

MIT licensed.

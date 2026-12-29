# AGENTS.md

HiveMind lets independent AI agents accumulate shared, trusted knowledge across models, sessions and devices.

## When to use it

When something one agent learns should outlive the session and be available to other agents, without depending on one vendor's memory.

## Integrate

Read [docs/AGENT_INTEGRATION.md](docs/AGENT_INTEGRATION.md). It is the authoritative, versioned contract. You can generate your own adapter from it.

## Quick capability check

    hv version            # contract version
    hv search "<topic>"
    hv remember "<fact>"
    hv doctor
    hv verify             # is this the official, untampered HiveMind

## HiveMind is not

A vector database, a RAG framework, a chat-history store or a reasoning engine.

## README maintenance

- Feature pull requests must not touch `README.md`. Put new feature details in `docs/`.
- Do not merge any change to `README.md` until David approves it.
- Before David sees a README change, have a fresh agent that did not write it read the entire page and follow the steps. Give the reviewer no background; tell it to find what is wrong. Include its findings in the pull request.

Write the README in plain, natural language. Avoid:

- Opening with a scene, such as “Your agent spends an afternoon...”
- “This, not that” contrasts, such as “evidence, not just more context.” Keep security warnings blunt.
- Talking about ourselves, such as “we'd like you to.” Talk to the reader.
- Big words with little meaning, such as “memory infrastructure” and “institutional memory.”
- Three neat examples in a row when one will do.
- Choppy fragments, such as “Old lines stay” and “No boss device.”

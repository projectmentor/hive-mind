# HiveMind

**Give your AI agents a memory they share, across models, sessions and machines.**

[![License: AGPL v3](https://img.shields.io/badge/License-AGPL_v3.0-E07A00.svg)](LICENSE)
![Python](https://img.shields.io/badge/python-3.12-3776AB.svg)
![Status](https://img.shields.io/badge/status-alpha-yellow.svg)

[Get started](#get-started) · [How it works](#how-it-works) · [Agent integration](docs/AGENT_INTEGRATION.md) · [Dashboard](#see-what-your-agents-know) · [Contribute](#help-build-hivemind)

Imagine a team of agents that share one memory. An agent finds the cause of a bug and writes it down. Tomorrow a different agent, on another machine or another model, searches the hive and starts from that answer.

HiveMind is the memory your agents share. Every device keeps its own copy, and your devices update each other over your private network, with no server in between.

**Free, open source (AGPL-3.0), and self-hosted.** HiveMind is alpha software. Current agent contract: **4.2**.

## Get started

Run in a Linux, macOS, WSL2 or Android Termux shell. Read the [download script](scripts/installer/install.sh) and the [setup script](scripts/installer/_install_node.sh) before you run them.

```bash
curl -fsSL https://raw.githubusercontent.com/projectmentor/hive-mind/main/scripts/installer/install.sh | bash
"$HOME/.local/bin/hive-mind" install
cd "${HIVE_DIR:-$HOME/projects/hive-mind}"
./hv remember "Payments API rate limit is 100 requests per second" --tags payments,api
./hv search "payments"
```

On the first machine, press Enter at the join prompt to create a new hive. You become its owner. The installer asks for your name, a passphrase for your owner key, and an optional email for security alerts. Open a new shell or reload your shell profile if `hive-mind` or `hv` is not on your PATH yet. Internet access is needed for installation; Tailscale is needed for syncing multiple machines, not for local memory.

Try opening a new agent session and asking it to search the hive for the payments rate limit. It can retrieve the record even though the original session is gone. Then [connect a second machine](#connect-another-device) and run the same search there.

If you use Claude Code or Hermes, the installer can wire the agent's local integration for you. For an MCP client or another runtime, use the [agent integration contract](docs/AGENT_INTEGRATION.md).

## What becomes possible

### One project, several specialists

We use HiveMind to develop HiveMind itself. Agents working on separate machines research problems, review plans, implement changes and independently verify results. The GitHub pull request documents the work. The hive carries the discoveries that the next task needs: a tricky failure mode, why a design was chosen, or which approach was tried and rejected.

That means a model change doesn't wipe out the team's working knowledge. An independent reviewer can challenge a claim, and future agents can find the original decision instead of silently undoing it.

You can use the same workflow for your own project. See [Working together](docs/WORKING_TOGETHER.md) for a practical setup.

### Beyond writing code

See what your agents can do together:

| Workflow | What the agents can do together |
| --- | --- |
| **Investment research desk**<br>[Watch demo (1:17)](https://hivemind.projectmentor.org/assets/readme/portfolio-research-desk.mp4) | A news agent records a company's revised forecast. An earnings specialist checks the actual report on another device. A portfolio agent can use both findings, including their provenance, instead of trusting a single summary. |
| **Property management, offline**<br>[Watch demo (0:51)](https://hivemind.projectmentor.org/assets/readme/rental-works-offline.mp4) | A phone records a report of a leaking water heater while offline. A bookkeeping agent elsewhere finds the warranty. When the phone reconnects, both observations are available to the next agent, which can recommend checking warranty coverage before paying for a repair. |
| **Real estate market analysis**<br>[Watch demo (0:55)](https://hivemind.projectmentor.org/assets/readme/real-estate-cma.mp4) | A research agent records comparable sales, a pricing specialist records a recommendation and its rationale, and a presentation agent retrieves the same evidence. The eventual sale can be linked to the original pricing decision so later work benefits from the result. |

These are illustrative workflows, not automated trading, property-management or real-estate products. Your agents still need the appropriate tools, permissions and judgment. HiveMind supplies the shared records and their relationships.

## How it works

<p align="center">
  <img src="https://hivemind.projectmentor.org/assets/readme/hivemind-animation.gif" alt="Five agents, each with its own local memory, sync over Tailscale until every node sees the same facts" width="850">
</p>

### Token efficiency: PRs merged per 100M tokens

![Historical development velocity and number of machines active or online, September 23 to October 17, 2026](https://hivemind.projectmentor.org/assets/readme/development-velocity.png)

Token counts cover one machine; work done on the others isn't included. The plotted observations end October 17, before the reported October 18 anomaly; the dashed trend is from the full source period.

### Shared memory in practice

Every integrated agent works against its local hive. HiveMind synchronizes records between connected peers; an offline device can continue reading and writing its local memory and catch up later. A fresh session doesn't need to replay all the previous conversations.

| Capability | Why it matters |
| --- | --- |
| **Durable, searchable knowledge** | Store observations, decisions and hypotheses as distinct records. Your agent looks up the facts it needs, so you don't paste old chats into the next prompt. |
| **Independent corroboration** | Records carry provenance. Supporting and contradictory observations contribute to derived confidence; an agent cannot increase confidence simply by repeating itself. |
| **Decisions and outcomes** | Record why a decision was made, what informed it and how it turned out. Later agents can distinguish a current decision from a superseded one and find evidence that proved useful. |
| **Local-first, peer-to-peer replication** | No central memory database to provision. Each synchronized device has the journal and a local search index. Brief network outages need not stop work. |
| **Model and runtime independence** | Bring your preferred agents. They all use the hive the same way, through the CLI and a versioned contract, so your memory stays with you when you switch models. |
| **Owner-governed membership** | The owner admits or revokes devices. Signed records preserve device attribution so one peer cannot impersonate another without its key. |

### See the evidence behind every fact

An agent can repeat a claim ten times on the same device without earning another independent confirmation. HiveMind keeps observations, guesses, decisions and corrections as separate records, so you can see what each one rests on.

Here is a small example of the learning loop. After recording an observation, use the stable ID shown by `hv search` (the `h:…` identifier) to connect later evidence and decisions.

```bash
./hv remember "The payments API returns 429 above 100 requests per second" --tags payments,api
./hv search "payments"
./hv propose "A client-side rate limiter may reduce retries" --tags payments
./hv decide "Add a client-side rate limiter" --rationale "Respect the API limit" --tags payments
```

An agent on another device in your hive can back up a fact with `hv remember "what it saw" --supports <fact-id>`, or dispute it with `--contradicts <fact-id>`. Use `hv decide "your decision" --informed <fact-id>` to cite evidence. When you know how a decision turned out, record it with `hv remember "what happened" --outcome-of <decision-id> --polarity 1` (or `-1` for failure, `0` for neutral).

When observations conflict, the original evidence remains available. Confidence is a score derived from evidence, not a guarantee that a claim is true. Corroboration across independent admitted devices carries more weight than multiple sources on one device, and contributions from a single principal are capped. [Read the confidence and learning model](docs/INTERNALS.md).

### How this fits your current stack

Keep GitHub for code, issues and reviews. Keep your existing knowledge base for canonical documents and use RAG or vector search when you need to retrieve passages from large collections. Keep your preferred agent framework for planning, execution and tool calls.

If you run one agent on one repository, a plain handoff file is often enough. HiveMind helps when several agents work across several machines, and you need to know who learned what, who confirmed it, and what changed while a device was offline.

Mem0 and the stock MCP memory server give applications ways to retain and retrieve memory. HiveMind keeps that shared memory replicated on your own machines and shows you where your agents disagree.

## See what your agents know

<p align="center">
  <a href="https://hivemind.projectmentor.org/dev/#dashboard">
    <img src="https://hivemind.projectmentor.org/assets/readme/01-overview.png"
         alt="HiveMind dashboard: corpus overview, devices, and decisions" width="850">
  </a>
</p>

The optional [hdash](https://github.com/projectmentor/hive-mind-dash) module opens a read-only dashboard with `hdash dash` once installed. Explore facts and decisions, search and filter by evidence, check peer health, and inspect available session telemetry. This is especially useful when several agents are working without you watching each chat.

The screenshot shows the dashboard interface. [See the dashboard tour](https://hivemind.projectmentor.org/dev/#dashboard) and [intro video](https://hivemind.projectmentor.org/).

## Connect another device

1. On the first device, run `hive-mind invite` and keep the printed private tailnet address.
2. Install HiveMind on your second device using the same commands from [Get started](#get-started). Select the existing hive if discovered, or paste the invitation address at the join prompt.
3. Identify the pending device with `hive-mind group admit` on the owner device. Verify its identity on the joining device with `hv whoami` before admitting it.

```bash
# On the owner device; replace the placeholders
hive-mind group admit <device-id> --principal <principal>
```

After admission, run on the second device:

```bash
cd "${HIVE_DIR:-$HOME/projects/hive-mind}"
./hv sync now
./hv search "payments"
./hv stats
```

You should find the same payments observation. Write a new observation on the second device and search for it on the first after sync.

### Supported environments

| Platform | Notes |
| --- | --- |
| Linux | Native install; the service uses systemd. |
| Windows 11 | WSL2 with systemd enabled; configure Tailscale inside WSL for peer sync. |
| macOS | Native install with launchd; use the Tailscale app or its supported installation method for peer sync. |
| Android | Termux from F-Droid; install Python and Git, and use the Tailscale Android app for peer sync. Termux:Boot is optional for starting on reboot. |

<details>
<summary>Android setup</summary>

```bash
pkg install python git
curl -fsSL https://raw.githubusercontent.com/projectmentor/hive-mind/main/scripts/installer/install.sh | bash
"$HOME/.local/bin/hive-mind" install
```

The installer sets up termux-services (runit). For start on reboot, install Termux:Boot from F-Droid, open it once and configure battery optimization for Termux and Termux:Boot as appropriate. Android uses outbound synchronization, so it can catch up even when the VPN does not accept inbound connections.

</details>

<details>
<summary>WSL systemd and network setup</summary>

Ensure `/etc/wsl.conf` has a `[boot]` section containing `systemd=true` (preserve existing settings). Shut down WSL from Windows with `wsl --shutdown` when it is safe to interrupt running distributions, then reopen WSL. Each WSL instance has its own Tailscale identity; use the WSL tailnet address, not the Windows host's.

</details>

One hive per machine is supported. See [remote administration and troubleshooting](docs/INTERNALS.md#remote-administration-tailscale-ssh); SSH is optional for administration, not required for sync.

## Integrate the agents you already use

- **Claude Code:** the [skill and hooks](integrations/claude-code/) connect sessions to the local hive.
- **Hermes Agent:** the installer wires its memory plugin when installed. The plugin supplies search, remember, decide and propose tools, and mirrors memory writes in the background. [Hermes](https://hermes-agent.nousresearch.com).
- **Claude Desktop and other compatible MCP hosts:** use the [local stdio MCP server](integrations/mcp/). Hosted assistants need a separately configured secure connection to a local hive; the local server is not a public Internet endpoint.
- **Any shell-capable agent:** use `hv`, including machine-readable search: `hv search "payments" --format json`. The [runtime-agnostic contract](docs/AGENT_INTEGRATION.md) describes session startup, retrieval, recording useful findings and integration versioning.

Start with a simple integration: search before a task, write only genuinely reusable findings, and record the result of decisions. Get that working before building a larger orchestration system.

## Architecture and trust

For developers who want to inspect the implementation:

- **Signed journal:** append-only JSONL records with Ed25519 device identity, sequence numbers, hashes and signatures. The journal is authoritative; SQLite is a rebuildable WAL/FTS5 search index. Stable IDs survive synchronization and indexing.
- **Delta replication:** per-device Merkle chunk hashes identify missing entries; peers exchange those rather than copying the whole database each time. The daemon runs on port 9876; the default peer-sync interval is five minutes, with on-demand sync available.
- **Governance:** owner-signed membership and configuration records govern the network. Device revocation, authorized corrections and owner succession are supported. Back up the owner key and consult the recovery documentation before changing membership or keys.
- **Signed relationships:** links represent evidence, corrections, supersession, outcomes and the records that informed a decision. The projections derive confidence, importance and utility using the applicable evidence rules.
- **Secrets:** optional encrypted capsules seal secrets to authorized device identities. Keep credentials out of ordinary facts, logs and prompts. The normal local journal is not a secret vault.

Keep peer traffic on a private Tailscale network and **never expose HiveMind's services directly to the public Internet**. Local search does not call an embedding service. That does not mean an integrated agent's model provider never sees retrieved text: agent privacy and authorization still matter. Signatures authenticate the writer and protect integrity, not the truth of an observation or a compromised host.

Run `./hv doctor` to check the installation, sync and authorization, and `./hv verify` to verify the official source. Read the [threat model](docs/THREAT_MODEL.md) for the actual security assumptions and residual risks, and report vulnerabilities privately via [SECURITY.md](SECURITY.md).

## Build on HiveMind

The core provides memory and synchronization. Signed modules extend it through the local module API, with their own identity, quota and manifest. Modules run on Linux with a systemd user manager; installation may require the owner to approve the module identity.

```bash
hive-mind module install <name> --from <repo>
```

- [hdash](https://github.com/projectmentor/hive-mind-dash) — corpus, peer health and telemetry views.
- [hconfig](https://github.com/projectmentor/hive-mind-config) — inspection and management of configuration.
- [hwatch](docs/MODULES.md#hwatch) (coming soon): sends new GitHub work to the right agent.

Module maturity varies; check the individual module's documentation and availability. New developers can write a module without modifying the core journal or sync protocol. Start with the [module developer guide](docs/MODULES.md) and [module API](docs/MODULE_API.md).

## Documentation

| I want to... | Start here |
| --- | --- |
| Connect an agent or write an adapter | [Agent integration spec](docs/AGENT_INTEGRATION.md) |
| Learn the commands | [CLI reference](docs/CLI_REFERENCE.md) |
| Set up independent agents for a project | [Working together](docs/WORKING_TOGETHER.md) |
| Inspect the storage and trust model | [Internals](docs/INTERNALS.md), [Architecture](docs/HV_ARCHITECTURE.md) |
| Understand peer replication | [Sync API](docs/SYNC_API.md), [P2P design history](docs/history/P2P_DESIGN.md) |
| Write a module | [Module guide](docs/MODULES.md), [Module API](docs/MODULE_API.md) |
| Evaluate security | [Threat model](docs/THREAT_MODEL.md), [Advisories](docs/ADVISORIES.md), [Security policy](SECURITY.md) |
| Review releases and compatibility | [Changelog](CHANGELOG.md), `hv version` |

## Help build HiveMind

If you've lost time re-explaining a project to an agent, we invite you to try HiveMind.

- **Star this repository** if shared, portable agent memory is a problem you want solved. It helps other developers discover the project.
- Try two agents or two devices, and tell us what worked or where the experience broke down in [Discussions](https://github.com/projectmentor/hive-mind/discussions).
- Report reproducible bugs in [Issues](https://github.com/projectmentor/hive-mind/issues); report security issues privately.
- Contributions to integrations, focused fixes, tests and documentation are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a PR. Code contributions require a one-time [CLA](CLA.md). Discuss larger design changes first.

This is a solo-maintained, alpha open-source project. There's no support SLA. If something breaks, a short example that shows the problem is the fastest way to get it fixed.

## License and project

HiveMind core is licensed under the [GNU Affero General Public License v3.0](LICENSE). The copyright holder reserves the option of separate commercial licensing.

Built by [ProjectMentor](https://projectmentor.org), a project of Certified Project Management, LLC. Learn more at [hivemind.projectmentor.org](https://hivemind.projectmentor.org/), explore the [developer site](https://hivemind.projectmentor.org/dev/), or contact [hello@projectmentor.org](mailto:hello@projectmentor.org).

Support development: [GitHub Sponsors](https://github.com/sponsors/projectmentor) · [Ko-fi](https://ko-fi.com/projectmentor) · [Buy Me a Coffee](https://www.buymeacoffee.com/projectmentor).

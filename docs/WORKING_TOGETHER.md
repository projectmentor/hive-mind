# Working together: a practical multi-agent development workflow

A good developer already separates implementation from review. AI agents make that separation easier: you can have one agent investigate and plan, another implement, and a third challenge the work independently. HiveMind gives them a shared record of what they learn between tasks and sessions.

This is the basic workflow we use on the HiveMind project. Adapt it to your team, repository and risk level rather than treating it as the only way to organize work.

## Set up the team

Start with one checkout of your project and three independent agent sessions. Use separate worktrees or branches for work that can overlap. Install HiveMind locally using the [README](../README.md#get-started), run `hv doctor` and make sure each agent can use `hv search` or the [integration contract](AGENT_INTEGRATION.md).

If you have another machine, [join it to the same hive](../README.md#connect-another-device). Distinct admitted devices provide stronger evidence of independent corroboration than separate chats on the same host. Use different models where useful, but keep responsibilities clear regardless of the model.

| Role | Responsibility |
| --- | --- |
| Owner | Defines the goal, constraints and authorization. Makes the final decision on significant design and security changes. |
| Planner | Investigates the problem and proposes a scoped design, invariants, acceptance tests and risks. Does not implement the change being reviewed. |
| Implementer | Builds the agreed change in a focused branch, adds tests and documents what changed. |
| Reviewer / verifier | Challenges the plan and independently inspects and tests the implementation. Identifies blocking problems by concrete evidence; does not edit the work under review. |

Use two independent checkers for higher-risk changes if resources permit. The important thing is that the agent that wrote the change isn't its only reviewer.

## Establish a shared working agreement

Give every agent the project scope, the repository, its role and the [agent integration spec](AGENT_INTEGRATION.md). The integration spec defines a versioned set of agent behaviors. Today that set is number 4.2. The following prompts can be adapted to your own agents:

**Planner**

> Search the hive for relevant decisions, constraints and prior failures before designing the change. Write a concise plan with scope, non-goals, assumptions and acceptance tests. Ask for owner approval before changing a contract, security boundary, signing mechanism or replication behavior. Respond to substantive review findings; don't implement the plan yourself.

**Implementer**

> Work from the agreed plan. Search the hive for prior discoveries on this subject. Make a focused change on a branch, add tests and report the exact commit and results. Record reusable discoveries in the hive with evidence. Do not merge your own work before the applicable review and CI gates.

**Reviewer**

> Independently read the plan and then review the exact implementation commit. Check it against the acceptance tests and invariants. Reproduce important behavioral or security claims rather than trusting the implementation summary. Name the concrete blocking issue and the test or evidence that demonstrates it; distinguish blockers from suggestions. Do not implement the fix yourself.

**All agents**

> Search before writing. Save concise, reusable observations rather than transcript dumps. Identify the source of every observation and distinguish firsthand evidence from ideas and inferences. Never repeat a claim just to increase confidence. Record decisions and their rationale, and later link outcomes. Keep private information, credentials and sensitive production data out of public project records; use the appropriate authorized storage and avoid secrets in ordinary hive entries.

## Move a task from problem to merge

1. **Define the outcome.** The owner or issue author describes what needs to change and why.
2. **Research and plan.** The planner searches the hive and current repository. The plan states the expected behavior, scope, what must stay unchanged and how the work will be tested.
3. **Challenge the plan.** The reviewer checks assumptions and identifies required changes. Resolve concrete blockers before implementation.
4. **Implement.** The implementer works on a branch or worktree, keeps changes narrow, runs appropriate tests, and opens a PR with the implementation summary and evidence.
5. **Verify the current head.** The reviewer compares the actual change against the agreed plan and exercises the behavior. A review verdict belongs to an exact commit, not an earlier version of the branch.
6. **Resolve findings.** The implementer fixes blockers and posts a new head. The relevant reviewer rechecks the changed behavior. Defer unrelated improvements rather than expanding the scope.
7. **Merge on the applicable gates.** For HiveMind contributions, follow [CONTRIBUTING.md](../CONTRIBUTING.md), including CI and the maintainer's approval requirements. Documentation-only changes need green applicable CI; do not unnecessarily block them on behavioral review.
8. **Record the durable result.** The PR is the implementation and review history. The hive retains the specific finding, approved decision or outcome another agent will need in future work.

If another PR changes overlapping files, bring the branch up to date with the repository's merge workflow, preserve both changes, and recheck the new head. Read current CI and contribution rules rather than assuming stale status or old review clearance still applies.

### A small example

Suppose a team finds a payment integration fails when its client exceeds the provider's documented rate limit.

The research agent records an observation:

```bash
hv remember "Payments API responds 429 above 100 requests per second" --tags payments,api
hv search "payments"
```

A reviewer on another device tests that limit independently and records the observed result using `hv remember --supports <fact-id>` (or `--contradicts <fact-id>` if the evidence differs). The planner records a decision and its rationale. Replace the placeholder with the actual stable ID reported by `hv search`:

```bash
hv decide "Add a client-side rate limiter" \
  --rationale "Respect the provider's rate limit" \
  --informed <fact-id> --tags payments
```

After the PR ships, link the observed result to the decision using `hv remember --outcome-of <decision-id> --polarity 1` if successful. If it failed, record the failure instead. A future agent can see what was attempted, the evidence for it and what actually happened.

These are illustrative commands. See the [CLI reference](CLI_REFERENCE.md) for the exact flags, stable IDs and evidence semantics, and avoid confusing confidence in facts with the outcome score of decisions.

## Know what belongs where

| GitHub or your project tracker | HiveMind |
| --- | --- |
| Issue, scoped plan, implementation diff and acceptance criteria | Reusable facts, current decisions and rationale |
| CI results, review transcript and exact commit reviewed | Important discoveries made while testing or investigating |
| PR merge and release history | Outcomes linked to the decisions and knowledge that informed them |

Don't replicate the entire tracker or every test log into memory. A verified failure mode or a lesson learned from a test is useful; a generic "CI passed" message usually is not. Link to an appropriate source where possible. Keep private project notes private.

## Deploy and verify

A checkout update alone may not restart a running synchronization daemon. For installed devices, use the documented update procedure:

```bash
hive-mind update
hv doctor
hv stats
```

When an update includes an owner-signed migration, follow the release notes and update the owner device first. For example, the 3.0 migration required the owner to re-sign some old forget records. Other devices may need to retry after the owner's update and sync. Keep the journal and keys backed up as described in the [internals](INTERNALS.md).

For your own projects, establish explicit rollout checks and get independent confirmation of deployment where the risk warrants it.

## Keep the owner in control

No number of agreeing agents replaces the owner's approval to change the contract, signing, sync behavior or security guarantees. The hive provides a common record of evidence; it doesn't make operational or business decisions for you. Review the [threat model](THREAT_MODEL.md) and keep services on authorized private networks.

If you're stuck, identify the current step, the desired result, the exact commit or relevant record, and the latest blocker. Ask the appropriate agent to investigate it against the actual source, then carry the reusable finding forward. That is how the team learns without needing the owner to repeat the same explanation every session.

---
name: orchestrate
description: Delegates implementation, testing, and verification to a worker while the lead handles research, coordination, and acceptance. Use only when the user invokes orchestrate for a build or explicitly asks to delegate implementation. A request for research, a plan, faster work, or lower token use alone does not qualify.
---

# Orchestrate

## Lead checklist

- [ ] Confirm scope, authority, worker availability, and shared limits.
- [ ] Define success and a failure case before assigning work.
- [ ] Give each change one owner and collect evidence from the combined result.
- [ ] Check the result, resolve failures, and report delivery and remaining gaps.

## Confirm the assignment

Keep research and project discovery with the lead. Require an explicit request to delegate this task. Loading this file, seeing a reference to the skill in a document, or receiving a worker brief grants no authority to launch agents.

Check the host's permitted delegation mechanism. Use the user's requested model and effort, then any applicable local worker preferences, then the host's configured worker defaults. Confirm required settings before assigning work. If delegation is unavailable, prohibited, or a required setting cannot be honored, say which constraint prevents it. Continue useful lead work and provide a handoff brief. Do not silently substitute a model, start an external service, or claim a worker ran.

Read project instructions. Define observable outcomes, what must stay unchanged, and required checks. Track one budget for all workers, verification, and retries. Allocate a share before each assignment. If limits cannot be respected, stop the affected work and report the constraint.

## Assign the build

Start with one builder responsible for implementation, regression tests, and verification. Add a parallel builder only if ownership is disjoint, each part can be checked independently, and the budget allows it. Name one builder to run the required checks on the combined result. Keep the lead out of files owned by workers.

Use a fresh context when available. Share only the information needed for the assignment. Adapt this brief to the host.

```text
Task and ticket (if any)
Workspace, revision, instructions, and files you own
Expected outcome, failure case, and behavior to preserve
Allowed actions, excluded resources, spending and retry limits
Required checks and where to keep evidence
Preserve others' work. Do not delegate further.
Return the tested revision and pending diff, commands, observed results,
evidence locations, and anything you could not verify.
```

For example, a booking retry must return the original booking ID and leave exactly one stored row. Ask the builder to check both. A successful response alone can hide a duplicate.

## Verify and finish

Compare the combined diff with the request. Match each outcome to evidence for the final revision, including uncommitted changes. Reuse results only while the tested inputs remain unchanged. Distinguish simulated checks from real delivery.

Apply the project's review process to the combined change. If risk, the project, or the user calls for independent verification, give a fresh verifier a read-only assignment with the exact revision, acceptance criteria, and evidence locations. Use that pass toward the required review where it qualifies. Report any unmet independence requirement.

Send a failure back to its owner with a reproducer and the expected outcome. Keep earlier failures as regression checks. If a defect recurs, investigate the shared cause. Verify the repair and rerun affected checks plus any mandatory final checks. Respect retry limits. After an interruption, establish what changed before reassigning work or repeating an external action.

Report what changed, what was verified, what was delivered, and what remains open. Include worker settings and measured usage when available. Mark unknowns explicitly. Claim savings only against a comparable measured baseline. Read [the research and measurement plan](references/research.md) when deciding whether more workers would help or evaluating cost.

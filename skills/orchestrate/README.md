# orchestrate

Ask your coding agent to lead a change while a worker implements and tests it. The lead researches the problem, defines what a successful result looks like, and checks the evidence before reporting back.

## Install the skill

Follow [Install a skill](../../README.md#install-a-skill) and select `orchestrate`.

The skill uses the [Agent Skills format](https://agentskills.io/specification). It needs no scripts, extra packages, or credentials of its own. Your agent needs permission to start workers and collect their results. Workers need access to the project and its test tools.

| What your agent supports | What happens |
| --- | --- |
| Delegation and model selection | You can specify a worker model and reasoning effort in your request or local instructions. |
| Delegation with a fixed worker | The lead uses the configured worker if it meets your requirements. |
| No delegation, or a required setting is unavailable | The lead explains the limitation and prepares a brief you can give to a worker. No worker starts. |

## Use the skill

Ask in plain language or use your agent's skill picker.

> Use orchestrate to fix duplicate bookings on retry. Have one worker reproduce the problem, fix it, and run the tests. Keep the existing API and don't deploy.

The lead checks that a retry returns the original booking ID and leaves one stored row. If the tests pass but a second row exists, the lead sends the failure back to the builder. The final report distinguishes a verified local fix from a deployment.

To split independent work, describe the boundaries and the total budget.

> Delegate the CSV importer and the export screen to separate workers. They share a limit of four test runs, including the combined check. Leave the file format unchanged.

A request such as “Can you explain why retries create duplicates?” stays with the lead. Asking to save tokens alone also leaves delegation off.

## Evaluate the result

Extra workers can increase total usage. Compare the time, cost, and correctness of similar completed changes. The [research notes](references/research.md) explain the tradeoffs and give a measurement plan.

To check a new harness, try the [example requests](evals/evals.json) in a disposable project. For each case, compare the assignments, checks, and final outcome with the expectations. Inspect actual worker activity before counting a delegation as successful.

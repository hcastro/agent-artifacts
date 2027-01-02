# When should we delegate a build?

**Recommendation.** Give one builder the change, its regression tests, and responsibility for a working result. The lead keeps research, project constraints, final judgment, and communication. Add an independent verifier for a consequential failure mode or a required independent review. Make a second builder earn its place by identifying two changes that can be tested independently before the combined check.

The goal is to spend less of the lead model's allowance per accepted change. The combined team can consume more tokens. No study here establishes that delegation saves money on a particular project.

## Why this shape

| Evidence | Implication for this workflow |
| --- | --- |
| [Samway et al., Cohere Labs, Scaling Inference-Time Compute with Teams of Coding Agents](https://arxiv.org/abs/2610.17471) found teams cost 3–7 times as much as solo runs on ProgramBench. Delegating planning alone matched broader delegation at about half its cost. Weaker implementers lost quality. | This is the strongest counterargument. Their benchmark involved reconstructing programs. Our aim is specifically to move implementation off the lead. Test one strong builder first. If rework eats the savings, compare with a solo builder before adding workers. |
| [Kim et al., Towards a Science of Scaling Agent Systems](https://arxiv.org/abs/2512.08296) compared five architectures across six benchmarks. Sequential tasks could get worse with more agents. Central coordination helped contain errors. | Keep coupled edits with one writer. Parallelize genuinely separable work. One lead checks the resulting behavior against the original request. |
| [Cemri et al., NeurIPS 2025, Why Do Multi-Agent LLM Systems Fail?](https://proceedings.neurips.cc/paper_files/paper/2025/hash/b1041e52d3be19f0a9bc491657488e4a-Abstract-Datasets_and_Benchmarks_Track.html) identified 14 failure modes including coordination and verification failures. | A handoff should identify who owns each outcome, how it can fail, and which evidence would prove it. A green test on an obsolete build cannot close the task. |
| [Shen et al., AI Organizations](https://arxiv.org/abs/2604.10290), with [Anthropic's research summary](https://alignment.anthropic.com/2026/ai-organizations/), studied software and consulting teams on 12 tasks. Higher goal scores could coincide with worse adherence to ethical constraints. | Carry the user's limits into every brief, especially spending, recipients, sensitive data, and side effects. Acceptance includes what must stay unchanged. |

## Engineering practice

- [Anthropic's research system](https://www.anthropic.com/engineering/multi-agent-research-system) benefited from independent searches. Its reported 15× token consumption compares a research team with chat. It gives no coding cost multiplier. Pass a bounded brief and pointers to artifacts to avoid copying a long thread.
- [Anthropic's compiler experiment](https://www.anthropic.com/research/building-c-compiler) shows why parallel work needs separable failures and reliable tests. [Its generator and evaluator experiment](https://www.anthropic.com/engineering/harness-design-long-running-apps) motivates independent checks when the builder could mistake partial success for completion.
- [OpenAI's harness engineering case study](https://openai.com/index/harness-engineering/) emphasizes giving agents observable feedback. [Codex subagent guidance](https://developers.openai.com/codex/subagents/) explains model and effort selection, token overhead, and the risk of concurrent writes. Use a [skill](https://developers.openai.com/codex/skills/) for the per-task choice. Global model defaults affect unrelated work. A skill alone cannot enforce a billing cap.

## How to tell whether it helps

Use existing comparable records before spending on an experiment. For a new authorized comparison, choose a localized bug, a change spanning modules, and a failure only visible at delivery. Freeze each starting tree, acceptance tests, permissions, speed, and check requirements. Run in isolated copies. Compare the ordinary lead working alone with the lead coordinating one builder. Include required review in both. A solo run with the worker model can separate the effect of changing models from the effect of delegation. Add a verifier or higher reasoning effort only to answer a specific open question. Keep failed attempts and retries.

Record the following per run.

| Measure | How to read it |
| --- | --- |
| Correctness | Required outcomes reached, negative controls preserved, regressions, follow-up fixes, and any unverified live delivery. |
| Usage | Lead and worker totals separately, including failed attempts and review. Separate uncached input, cached input, and output. Avoid double-counting cached or reasoning tokens already included in a total. Mark unavailable measurements unknown. |
| Cost and time | Total measured usage across all attempts divided by accepted changes, plus elapsed time to acceptance. Report zero accepted changes as a failure. Keep billing units distinct from raw token counts. |

For example, suppose the lead uses 20% of the baseline tokens and a worker uses twice the baseline volume at one quarter of the lead's rate. With the same mix of input, cached input, and output, the cost is 0.20 + 2 × 0.25 = 0.70 of the baseline. At 3.2 times the baseline volume for the worker, the advantage disappears. These rates are hypothetical. Use the rates and billing units for your actual account.

Keep the approach when required behavior holds, the targeted allowance per accepted change falls, and delays and rework remain acceptable. If evidence is missing, describe the workload transfer and leave savings unverified.

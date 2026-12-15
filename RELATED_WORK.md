# Related work and reuse candidates

This is a starting attribution/reference list derived from the design conversations, not a comprehensive novelty or license audit. Confirm current version, API, license and practical fit before adopting code. Do not claim GRP compatibility without conformance testing or copy proprietary implementations. No dependency has been selected yet.

| Work | Concepts informing design | Potential reuse / distinction |
|---|---|---|
| [Group Resolution Protocol](https://grp.dev/specification) | rooms, members, mandates, conversations, actions, artifacts, revisions, decisions, mechanisms, receipts, events | reference organizational model; possible interoperability; FC scientific layer uses versioned assessments, inference and experimentation |
| [GRP open-source terms](https://grp.dev/open-source) | licensing and attribution | check exact reused component and license notices before copying |
| [AutoGen](https://microsoft.github.io/autogen/stable/) | agent runtimes, typed messages, topics, subscriptions, group chat | architectural reference; evaluate runtime fit |
| [Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/) | workflows, executors, checkpointing, orchestration | possible runtime/workflow adapter |
| [OpenAI Agents SDK](https://openai.github.io/openai-agents-python/) | runners, sessions, tools, handoffs, guardrails, traces | possible execution adapter |
| [Claude Agent SDK](https://code.claude.com/docs/en/agent-sdk/overview) | agentic execution, skills, subagents, tools | possible research/engineering agent adapter; distinct from Claude reviewing Codex |
| [MALLM](https://github.com/Multi-Agent-LLMs/mallm) | personas, discussion paradigms, decision protocols | deliberation strategy baselines |
| [CAMEL](https://github.com/camel-ai/camel), [AgentScope](https://github.com/agentscope-ai/agentscope) | agent societies, workforce, message hubs | alternatives to custom runtime plumbing |
| [RRD](https://arxiv.org/abs/2602.05125) | recursive rubric decomposition using target content examples | algorithmic reference; independently implement composable primitives first, verify paper before claiming reproduction |
| [GEPA](https://github.com/gepa-ai/gepa) | reflective optimization of prompts/programs | optional candidate optimization using frozen evaluator |
| [MCP](https://modelcontextprotocol.io/), [A2A](https://a2a-protocol.org/) | tool/resource access and agent-service interoperability | optional transport/tool integration after local contracts stabilize |

Preserve original design history and explicitly document influences and reused code. FC's prospective research contribution is the empirical optimization of evaluators and collective decision/control policies under uncertainty, not the invention of rooms or message passing. Validate novelty through a focused literature review before publication.

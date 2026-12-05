---
type: reference
version: 1.0
---

# Why it works this way

> The reasoning and public sources behind this process. Read this when you're about to change a rule, so you
> know what it was protecting.

## The short version

| Practice | Problem it solves | Sources |
|---|---|---|
| **Lane specs + phase gates** | Agents skip from vague idea to code. Specs move discipline upstream; gates keep a human deciding | Spec-driven development papers; GitHub Spec Kit; BMAD |
| **Constitution** | Some rules have no exceptions; they belong in one short, always-read place | Constitutional spec-driven development; Spec Kit's constitution |
| **Fresh chat per lane** | Context rot; and a chat that wrote code is a biased reviewer of it | Chroma *Context Rot*; Claude Code best practices (separate writer and reviewer) |
| **Slicing + specs at HEAD** | One PR absorbing ~14 rounds and specs growing to ~1 MB; review quality collapses on big diffs | SmartBear/Cisco; Google *Small CLs*; LLM-review-size study; METR time horizons; *Lost in the Middle* |
| **Cross-slice contracts** | Split work makes conflicting implicit decisions | Cognition *Don't Build Multi-Agents* |
| **Triage + bug reproduction test** | Plausible patches that agree with themselves; the reporter's cause isn't the real one | Bug-reproduction-test research; Verraes on hypotheses and timeboxes |
| **Run requests** | Agent reads put secrets and personal data into context and committed files | Defense in depth; least privilege |
| **Hooks and deny rules** | Prose rules are advisory; things that must always happen belong in the harness | Claude Code best practices ("make it a hook") |
| **"Never go green by cheating"** | Frontier models modify tests or graders to pass | METR on reward hacking |
| **Coaching** | Comprehension debt: code accumulates faster than understanding, worst on debugging skill | Anthropic skills RCT; PNAS guardrails study; learning-science sources below |
| **Behavior delta (ADDED / MODIFIED / REMOVED)** | Brownfield specs that re-document the whole system | OpenSpec |
| **Retrospectives + re-tested thresholds** | Process numbers calibrated once go stale as models improve | Anthropic harness-design posts |

## Lessons that shaped the rules

These are generic restatements of things that went wrong in practice:

- A single PR absorbed scope for weeks: ~14 developer rounds, 6+ reviews, +2,000 lines, a 40,000-character
  description, a commit no lane reviewed. → Slicing, the scope-growth gate, PR bodies at HEAD.
- Spec folders grew to nearly 1 MB because every round appended. → Specs at HEAD, Handoff sections,
  History.md.
- Three AI review passes called a PR ready; a human found a race. → Human LGTM and teammate approval stay in
  the chain; Peer Review names "human eyes" items.
- Lane chats ended without a record; coaching flags never reached the profile. → Scribe offered at every
  sign-off, `Scribe: pending` marker.
- An agent-run "read" against production carried no guard at all. → Three-tier live reads, run requests, and
  a fail-closed hook.

## Bibliography (public sources)

### Spec-driven and agentic development
- Piskala — *Spec-Driven Development* (2026). https://arxiv.org/abs/2602.00180
- *SDAD: Spec-Driven Agentic Development* (2026). https://arxiv.org/pdf/2608.20341v1
- *Constitutional Spec-Driven Development* (2026). https://arxiv.org/abs/2602.02584
- *ALMAS: Multi-Agent SE Framework* (2025). https://arxiv.org/abs/2510.03463
- GitHub Spec Kit. https://github.github.com/spec-kit/ · tasks template:
  https://github.com/github/spec-kit/blob/main/templates/tasks-template.md
- BMAD Method — workflow map. https://docs.bmad-method.org/reference/workflow-map/
- OpenSpec — existing projects (behavior deltas). https://openspec.dev/docs/existing-projects
- Osmani — *Good Spec*. https://addyosmani.com/blog/good-spec/
- Augment — *What Is Spec-Driven Development?* https://www.augmentcode.com/guides/what-is-spec-driven-development
- Mad Devs — constitution.md workflow. https://maddevs.io/writeups/practical-security-layer-for-spec-driven-development/

### Code review
- Google eng-practices — the reviewer's standard. https://google.github.io/eng-practices/review/reviewer/standard.md
- Google — *Small CLs*. https://google.github.io/eng-practices/review/developer/small-cls.html
- SmartBear/Cisco — peer code review best practices. https://smartbear.com/learn/code-review/best-practices-for-peer-code-review/
- Sadowski et al. — *Modern Code Review: A Case Study at Google* (ICSE-SEIP 2018). https://sback.it/publications/icse2018seip.pdf
- Kumar et al. — *Bigger Isn't Always Better* (LLM review vs diff size, 2026). https://arxiv.org/abs/2606.15689
- BitsAI-CR (ByteDance, 2025). https://arxiv.org/abs/2501.15134
- Bosu, Greiler & Bird — *Characteristics of Useful Code Reviews* (MSR 2015). https://www.microsoft.com/en-us/research/?p=168510

### Context and task sizing
- Chroma — *Context Rot* (2025). https://research.trychroma.com/context-rot
- Liu et al. — *Lost in the Middle* (TACL 2024). https://arxiv.org/abs/2307.03172
- Jaroslawicz et al. — *How Many Instructions Can LLMs Follow at Once?* (2025). https://arxiv.org/abs/2507.11538
- Anthropic — *Effective context engineering for AI agents*. https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents
- Anthropic — *Effective harnesses for long-running agents*. https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents
- Anthropic — *Harness design for long-running apps*. https://www.anthropic.com/engineering/harness-design-long-running-apps
- Claude Code best practices. https://code.claude.com/docs/en/best-practices
- METR — time horizons. https://metr.org/time-horizons/
- METR — *Recent Frontier Models Are Reward Hacking* (2025). https://metr.org/blog/2025-06-05-recent-reward-hacking
- Cognition — *Don't Build Multi-Agents* (2025). https://cognition.com/blog/dont-build-multi-agents

### Bug fixing
- *Dynamic Cogeneration of Bug Reproduction Tests in Agentic Program Repair* (2026). https://arxiv.org/pdf/2601.19066
- Verraes — *How to Fix a Bug: Tests, Hypotheses, Timeboxes* (2024). https://verraes.net/2024/03/how-to-fix-a-bug-tests-hypotheses-timeboxes/
- *Adaptive Multi-Agent Scaffolding for Issue Resolution* (2026). https://arxiv.org/pdf/2606.25514
- *AgentTrace* — causal tracing for failure diagnosis (2026). https://arxiv.org/html/2603.14688v1

### Learning and coaching
- Shen & Tamkin — *How AI assistance impacts the formation of coding skills* (Anthropic, 2026).
  https://www.anthropic.com/research/AI-assistance-coding-skills
- Bastani et al. — *Generative AI without guardrails can harm learning* (PNAS 2025). https://www.pnas.org/doi/10.1073/pnas.2422633122
- Kestin et al. — *AI tutoring outperforms in-class active learning* (Sci. Reports 2025). https://www.nature.com/articles/s41598-025-97652-6
- Google DeepMind — *LearnLM* (2024). https://arxiv.org/html/2412.16429v1
- Eastwood et al. — *Guardrails or Roadblocks?* (2026). https://arxiv.org/html/2609.29995v1
- Lee et al. — *The Impact of Generative AI on Critical Thinking* (CHI 2025).
  https://www.microsoft.com/en-us/research/wp-content/uploads/2025/01/lee_2025_ai_critical_thinking_survey.pdf
- Osmani — *Comprehension Debt*. https://addyosmani.com/blog/comprehension-debt/
- Naur — *Programming as Theory Building* (1985). https://gwern.net/doc/cs/algorithm/1985-naur.pdf
- Dunlosky et al. — *Improving Students' Learning With Effective Learning Techniques* (2013). https://pubmed.ncbi.nlm.nih.gov/26173288/
- Roediger & Karpicke — *The Power of Testing Memory* (2006).
- Chi & Wylie — *The ICAP framework* (2014).
- Kalyuga — expertise reversal effect. https://en.wikipedia.org/wiki/Expertise_reversal_effect
- Sentance, Waite & Kallia — *Teaching programming with PRIMM* (2019). https://www.tandfonline.com/doi/full/10.1080/08993408.2019.1608781
- Sweller — guidance fading / completion problems.
- ILDBug — interactive debugging demonstrations (FIE 2025). https://doi.org/10.1109/fie63693.2025.11328621
- Teach-back systematic review (PLOS ONE 2020). https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7156054/
- Claude Code output styles (Explanatory / Learning). https://code.claude.com/docs/en/output-styles

Add sources here as you find them, with the date and the rule they support.

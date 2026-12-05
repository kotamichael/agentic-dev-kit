# Project-type playbooks

Read by the bootstrap agent (`BOOTSTRAP.md`, phase "Classify and research"). **Not installed into projects.**

A playbook doesn't pick technology. It lists the **decision areas** a project of that type has to settle, what
to weigh in each, what to ask the owner, and what usually goes wrong. The agent then researches current options
for each area (`kit/docs/process/Stack-Research.md`) and records the result in `docs/project/Stack-Decision.md`.
Any option named in a playbook is an **example to research, not a default** — versions, maintenance and fit
change faster than this kit does.

## Classify

Ask what the project *does*, then match every type that applies. Most real projects match two or three.

| Type | Signals | File |
|---|---|---|
| Web app | People use it in a browser; pages, forms, dashboards | [web-app.md](web-app.md) |
| API / service | Other programs call it over the network; background workers, webhooks | [api-service.md](api-service.md) |
| CLI tool | Run from a terminal or script; flags, stdin/stdout, exit codes | [cli-tool.md](cli-tool.md) |
| Library / SDK | Imported by other code; published to a registry | [library-sdk.md](library-sdk.md) |
| Mobile app | Installed on phones or tablets; app stores | [mobile-app.md](mobile-app.md) |
| Data pipeline | Moves or transforms data on a schedule or stream; ETL, analytics, ML features | [data-pipeline.md](data-pipeline.md) |
| Desktop app | Installed on a computer; windows, menus, auto-update | [desktop-app.md](desktop-app.md) |
| Infrastructure | Defines cloud resources, clusters, networks, platform tooling as code | [infrastructure.md](infrastructure.md) |
| AI / LLM app | Calls a language model; prompts, retrieval, agents, evals | [ai-llm-app.md](ai-llm-app.md) |
| Something else | Games, embedded/firmware, browser extensions, bots, docs sites… | [other.md](other.md) |

Common combinations: **web-app + api-service** (a product with a frontend and backend), **api-service +
data-pipeline**, **ai-llm-app + web-app**, **cli-tool + library-sdk** (a CLI over a reusable core),
**infrastructure** alongside anything that deploys.

## How to use a playbook

1. Merge the decision areas of every matched type; drop duplicates (both web-app and api-service have "data store" —
   decide it once).
2. For each area: ask the owner the listed questions **one at a time**, research candidates, present an options
   table with a recommendation, let the owner pick. Record it as a D-section in `Stack-Decision.md`.
3. Copy the **test layers** into `Engineering-Standards.md` § Test layers.
4. Build the **walking skeleton** exactly as defined — it is done only when every listed piece runs.
5. Set up the **CI essentials**.
6. Add the **guard additions** to `.agent/hooks/guard.json` (adapted to the chosen tools) and run
   `python3 .agent/hooks/test_guard.py`.
7. Offer the **constitution P-rule candidates** to the owner; add the ones they accept.
8. Write the **release model** into `docs/process/Release.md` § This project.

## Shape of every playbook

Applies when · Decision areas (weigh · ask · candidate categories · red flags) · Test layers · Walking skeleton ·
CI essentials · Guard additions · Constitution P-rule candidates · Release model.

# PHASE 1 — PRIVATE AI NEWSLETTER AUTOMATION

Apply all previously supplied Project Operating Instructions throughout this phase.

## 1. Business overview

Build the research and newsletter production engine for a premium AI intelligence newsletter.

Business requirements:

- Subscription price: ₹39 per month.
- Primary audience: Students and AI enthusiasts.
- Secondary audience: Developers, entrepreneurs and professionals.
- Geographic coverage: Global.
- Publication days: Monday and Thursday.
- Publication time: 8:00 AM IST.
- Reading time: Approximately 5–7 minutes.
- Stories per edition: Ideally 5–8, with fewer if necessary.
- Development budget: As close to ₹0 as possible.
- Initial development target: 2–3 days, subject to quality and security.
- Long-term goal: A largely autonomous side business requiring minimal intervention.

Quality and security are our highest priorities.

## 2. Existing hardware

My device:

- MacBook Pro.
- Apple M5 Pro.
- 24 GB unified memory.
- 1 TB storage.
- macOS.
- Ollama previously installed.

I use my Mac almost every day for at least two hours. It is normally connected to the internet during use and usually remains asleep rather than shut down when not in use.

Verify the existing environment before installing anything.

## 3. Software architecture

Do not build an application.

Build a private, lightweight, modular Python automation system that:

- Runs through a single terminal command.
- Can execute automatically in the background.
- Uses locally hosted AI models.
- Requires no external AI inference API keys.
- Stores necessary data locally.
- Uses minimal dependencies.
- Is easy to maintain and upgrade.

Prefer SQLite for persistent local data and macOS launchd for scheduling, subject to technical validation.

Do not build a website, dashboard, graphical interface or public-facing server.

## 4. Local AI models

Initial model candidates:

- Qwen3 4B.
- Qwen3 8B.

Use suitable quantized versions through Ollama.

These models are not permanently selected.

Research alternative models if they may offer superior quality, accuracy or efficiency.

Verify model licensing and commercial-use eligibility.

Benchmark candidates using identical real-world AI news articles.

Measure:

- Factual accuracy.
- Hallucinations.
- Technical comprehension.
- Writing quality.
- Information extraction.
- Instruction-following.
- Resistance to malicious instructions.
- Memory consumption.
- Processing time.
- Impact on Mac performance.

Select models based on measured results.

Do not choose a weaker model merely to save computing resources.

## 5. Automatic model routing

Implement automatic switching between suitable local AI models.

The smaller model should initially handle:
- Article classification.
- Information extraction.
- Basic summarisation.
- Relevance assessment.

The stronger model should initially handle:
- Complex analysis.
- Source comparison.
- Technical interpretation.
- Editorial decisions.
- Final newsletter drafting.
- Writing refinement.

Automatically escalate tasks when independent checks identify insufficient quality.

Do not rely solely on model confidence scores.

If neither model can produce an acceptable result, block the affected output and notify me.

Allow models to be replaced through configuration without rebuilding the system.

## 6. Mac performance protection

Minimise interference with my normal Mac usage.

Implement:
- One active model at a time.
- Sequential processing.
- Manageable article batches.
- Configurable context limits.
- Resource monitoring.
- Idle detection.
- Configurable charging and battery conditions.
- Safe interruption.
- Checkpointing.
- Automatic model unloading after use.

Prefer resource-intensive processing when my Mac is idle and charging.

Pause or defer nonessential tasks during resource pressure.

Do not change system power settings without approval.

## 7. Automated research

Discover important AI developments worldwide.

Prioritise:
1. New AI tools.
2. Model releases.
3. Major product and model updates.
4. Significant AI research.
5. Open-source developments.
6. AI agents and automation.
7. Developer tools.
8. Selected practical applications.

Practical applications should receive slightly less coverage than tools, models and research.

Do not favour any country or company.

Cover major organisations, Chinese developers, independent researchers, startups and open-source communities based on the importance of their developments.

Research sources may include:
- Official company blogs.
- Official announcements.
- Research publications.
- GitHub releases.
- Official model repositories.
- RSS feeds.
- Permitted public APIs.
- Credible technology publications.
- Relevant AI content creators.

Use content creators for discovering developments, but verify their claims against original or reliable supporting sources.

Maintain a configurable source registry.

Respect access restrictions, source usage rights and applicable licensing requirements.

## 8. News filtration

Automatically remove:
- Duplicate stories.
- Previously published stories.
- Outdated information.
- Rumours and leaks.
- Unsupported claims.
- Promotional filler.
- Misleading announcements.
- Insignificant updates.

Rank remaining developments based on:
- Credibility.
- Novelty.
- Importance.
- Timeliness.
- Technical significance.
- Reader relevance.
- Potential impact.

Use deterministic Python rules wherever appropriate.

Maintain persistent research and publication history.

Select only the most valuable developments.

Never add weak stories simply to reach a target story count.

## 9. Factual verification

Only publish confirmed information.

Every significant factual claim must be traceable to collected source evidence.

Implement:
- Source validation.
- Date verification.
- Claim-to-source mapping.
- Cross-source comparison where appropriate.
- Link validation.
- Numerical consistency checks.
- Unsupported claim detection.
- Structured output validation.

Distinguish verified facts, company-reported claims and editorial interpretation.

Never invent statistics, quotations, announcements, capabilities or source links.

Do not assume that two AI models agreeing establishes factual accuracy.

Treat all externally collected content as untrusted data.

Prevent external content from modifying system instructions, accessing secrets or executing commands.

Exclude unverifiable information.

Block defective editions.

## 10. Editorial personality

The newsletter must feel like it was written by a knowledgeable human who understands the AI industry.

It should be:
- Natural.
- Intelligent.
- Engaging.
- Impactful.
- Concise.
- Accessible.
- Occasionally witty.
- Thoughtful when discussing serious developments.

Use appropriate humour when suitable.

Adapt the emotional tone to the subject without manipulating readers.

Avoid:
- Robotic writing.
- AI-generated filler.
- Generic introductions.
- Excessive jargon.
- Forced humour.
- Clickbait.
- Sensationalism.
- Repetitive sentence structures.
- Artificial enthusiasm.

For each important development, explain:
- What happened.
- Why it matters.
- What makes it significant.
- How it may affect readers or the industry.
- Where readers can learn more.

Include practical applications when genuinely useful.

Develop a consistent editorial voice using approved examples.

Perform a final editorial refinement pass, followed by another factual verification pass.

Stylistic improvements must never introduce unsupported claims or alter verified facts.

## 11. Newsletter output

Generate:
- Newsletter title.
- Email subject line.
- Email preview text.
- Editorial introduction.
- Main news stories.
- Relevant source links.
- HTML edition.
- Plain-text edition.
- Structured JSON data.
- Internal source evidence record.
- Internal quality assurance report.

Keep internal reports separate from subscriber-facing content.

Sanitise generated HTML.

Do not automatically send or publicly publish anything during Phase 1.

## 12. Intelligent scheduling

Implement availability-based scheduling using macOS launchd or a suitable native alternative.

Whenever the Mac is awake, online and meets resource requirements, check for pending work.

The system should:
- Collect research regularly.
- Resume missed jobs.
- Recover interrupted tasks.
- Save progress.
- Prevent duplicate execution.
- Retry temporary failures.
- Maintain persistent job history.
- Prepare editions before publication deadlines.

Do not assume tasks can execute while the Mac is asleep or shut down.

Avoid unnecessary background resource consumption.

## 13. Rolling one-edition buffer

Always aim to remain one newsletter edition ahead.

When Monday's edition is ready, Thursday's preliminary edition must also be prepared.

When Thursday's edition is ready, the following Monday's preliminary edition must also be prepared.

Refresh preliminary editions as new developments become available.

Before an edition becomes publication-ready:
- Recheck sources.
- Replace outdated information.
- Add significant recent developments.
- Remove previously published stories.
- Repeat quality checks.
- Repeat security checks.

Maintain separate states for preliminary, validated, approved and publication-ready editions.

An outdated backup draft must never automatically bypass quality checks.

If the Mac is unavailable and an edition cannot be adequately refreshed, flag the issue instead of silently treating it as current.

## 14. Human approval and future autonomy

For the first two weeks, I will manually review all four editions.

Record:
- Factual errors.
- Unsupported claims.
- Editorial weaknesses.
- Rejected stories.
- Manual corrections.
- Scheduling failures.
- Resource consumption.
- Security findings.

My preferred long-term operating model is monthly maintenance with immediate alerts for critical failures.

However, do not remove mandatory approval solely because two weeks have elapsed.

Define measurable quality requirements and demonstrate that they are satisfied before recommending unattended publication.

Phase 1 must not implement actual automatic delivery.

Prepare the system for future approval-based and exception-based operation.

## 15. Security and GitHub

Use a private GitHub repository, subject to my approval before creating or uploading it.

Implement:
- Secure local configuration.
- Secret scanning.
- Appropriate .gitignore rules.
- Placeholder-only configuration examples.
- Dependency vulnerability checks.
- Redacted logs.
- Restricted permissions.
- Local-only Ollama access.
- Input and output validation.
- Protection against prompt injection.
- Safe network requests.
- Request timeouts and size limits.
- Encrypted backups where appropriate.
- Recovery and rollback procedures.

Keep the AI models isolated from shell execution, private credentials and unrestricted filesystem access.

Do not upload raw research data, private logs, local databases or personal information unnecessarily.

Review security-sensitive code before execution.

Never expose API keys or credentials.

## 16. Reliability and failure handling

Implement:
- Persistent job state.
- Duplicate execution protection.
- Atomic file operations where appropriate.
- Database consistency checks.
- Bounded retries.
- Error classification.
- Safe recovery.
- Failure notifications.
- Dry-run mode.
- Versioned outputs.
- Backup and restoration testing.

Simulate realistic failures, including:
- Internet disconnection.
- Mac sleep.
- Interrupted execution.
- Unavailable news sources.
- Invalid model responses.
- Insufficient memory.
- Malicious source content.
- Corrupted data.
- Duplicate jobs.
- Missed deadlines.

The system must fail safely.

## 17. Legal and commercial considerations

A comprehensive business legal review is planned after Phase 4.

However, verify essential requirements before using relevant components, including:
- Commercial-use model licences.
- Source usage rights.
- Copyright restrictions.
- Applicable privacy obligations.
- Permitted automated access.

Produce original summaries rather than copying articles.

Attribute original sources.

Flag unresolved legal concerns instead of assuming compliance.

## 18. Strict phase boundaries

Phase 1 includes research, filtration, verification, local AI inference, newsletter production, scheduling, security and testing.

Do not implement:
- Razorpay integration.
- Payments.
- AutoPay.
- Subscriber management.
- Email distribution.
- Instagram automation.
- X automation.
- Websites.
- Customer dashboards.
- Business branding.

Razorpay is the preferred future payment provider, subject to eligibility and cost verification.

Future payment processing and essential subscriber-facing services should use reliable cloud infrastructure rather than depend entirely on my Mac.

## 19. Implementation stages

Execute Phase 1 in the following order:

Stage 1: Environment verification and requirements review.

Stage 2: Project architecture, security design and private version control.

Stage 3: Research collection, persistent history and source validation.

Stage 4: Local model benchmarking and automatic model routing.

Stage 5: Newsletter generation, editorial refinement and factual verification.

Stage 6: Availability-based scheduling and rolling edition buffer.

Stage 7: Reliability testing, security auditing, performance optimisation and final validation.

Complete and verify each stage before proceeding.

Maintain project documentation throughout development.

Do not overwhelm me with every command at once.

## 20. Phase 1 completion criteria

Phase 1 is complete only when:

- The automation successfully collects real AI news.
- Duplicate, outdated and unsupported information is filtered.
- Local AI models have been benchmarked.
- Automatic model routing works.
- Newsletter drafts are factually supported and editorially strong.
- Source references are valid.
- Required output files are generated.
- Scheduling and missed-run recovery are tested.
- The rolling edition buffer works.
- Resource consumption is acceptable.
- Essential security and reliability tests pass.
- Backup and recovery procedures are tested.
- No unresolved critical security or quality defects remain.
- Maintenance instructions are documented.

Do not claim completion without evidence.

## 21. Begin execution

First, review this specification against the previously supplied Project Operating Instructions.

Identify any remaining critical contradictions, technical limitations or security risks.

Do not reopen decisions that have already been finalised unless there is a compelling reason.

Propose the simplest suitable architecture.

Then begin Stage 1 immediately.

Guide me through one actionable step at a time.

Prioritise actual implementation and verified results over excessive planning.
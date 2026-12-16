# AUTO1 Patch Ledger

This file records all local changes carried on top of the upstream PR-Agent codebase.
Keep this list minimal to ease upstream rebases.

## Upstream baseline

- Upstream repo: The-PR-Agent/pr-agent
- Upstream tag: main
- Upstream commit: e34269a5faca6de7c5ef29b0a8eee417ee3019d0
- Synced on: 2026-12-03

## Local patches

| Patch ID | Ticket | Type | Files | Why | Upstream status | Removal criteria |
| --- | --- | --- | --- | --- | --- | --- |
| review-severity-emoji | OPS-24090 | Enhancement | pr_agent/algo/utils.py | Add a header emoji for findings severity summary in PR review output. | Not upstreamed yet. | Remove once upstream adds a default emoji for findings severity summary. |
| jira-cloud-ticket-context | OPS-24091 | Enhancement | pr_agent/algo/utils.py, pr_agent/tickets/jira_cloud.py, pr_agent/commands/ticket_pr_compliance_check.py, pr_agent/commands/pr_reviewer.py, pr_agent/commands/pr_description.py, pr_agent/commands/pr_config.py, tests/unittest/_settings_helpers.py, tests/unittest/test_convert_to_markdown.py, tests/unittest/test_jira_cloud_ticket_context.py, tests/unittest/test_markdown_ticket_output_core.py, tests/unittest/test_pr_reviewer_ticket_note.py, tests/unittest/test_ticket_extraction_async.py, tests/unittest/test_ticket_pr_compliance_check.py | Fetch Jira Cloud ticket context using PR title first and branch name only as fallback, support both basic auth and scoped-token Jira Cloud API access, ignore placeholder compliance bullets and placeholder text like `None.`, show review notes when the Jira ticket cannot be fetched, and normalize empty discovered tickets before prompt rendering. | Not upstreamed yet. | Remove once upstream supports Jira Cloud ticket context from PR metadata with title-first precedence, scoped-token auth, placeholder-safe compliance rendering, comment-level fetch-failure notes, and prompt-safe normalization for empty ticket payloads. |
| review-metadata-context | OPS-24224 | Enhancement | pr_agent/algo/context_enrichment.py, pr_agent/algo/review_output_filter.py, pr_agent/algo/utils.py, pr_agent/git_providers/gitlab_provider.py, pr_agent/settings/configuration.toml, pr_agent/settings/pr_reviewer_prompts.toml, pr_agent/commands/pr_reviewer.py, tests/unittest/test_context_enrichment.py, tests/unittest/test_convert_to_markdown.py, pr_agent/settings/pr_reviewer_prompts.toml, tests/unittest/test_review_output_filter.py | Add optional review findings metadata (`confidence`, `evidence_type`), normalize parsed findings and enforce the configured finding cap at runtime, allow bounded full-file context for small touched files to improve review precision, let metadata badges be toggled independently from metadata generation, suppress inline GitLab label/importance suffixes when badges are disabled, rename the downstream config keys to `findings_metadata`, `findings_metadata_badges`, and `small_file_context`. | Not upstreamed yet. | Remove once upstream supports structured review findings metadata, runtime normalization, bounded small-file context enrichment for `/review`, independent metadata-badge rendering control across review output and inline suggestions, the renamed downstream config surface. |
| github-review-resilience | OPS-24224 | Fix | pr_agent/git_providers/github_provider.py, pr_agent/commands/pr_reviewer.py, tests/unittest/test_github_review_resilience.py | Keep `/review` initialization from rendering stale cached ticket payloads and make transient GitHub language lookups non-fatal. Upstream now handles omitted hunk sizes and inline-publication diagnostics. | Not upstreamed yet. | Remove once upstream avoids prompt rendering against stale cached ticket data during reviewer initialization and degrades gracefully on transient GitHub language API failures. |
| gpt5-resolved-model-log | OPS-25323 | Enhancement | pr_agent/algo/ai_handlers/litellm_ai_handler.py, tests/unittest/test_litellm_reasoning_effort.py | Log the exact routed GPT-5/GPT-6 model alongside the existing reasoning-effort diagnostic. | Not upstreamed yet. | Remove once upstream logs the resolved GPT-5 model used for requests. |
| anthropic-api-base-routing | OPS-25323 | Fix | pr_agent/algo/ai_handlers/litellm_ai_handler.py, tests/unittest/test_litellm_provider_api_base.py | Register `ANTHROPIC.API_BASE` in upstream's request-local provider settings map; protect it from repository/comment overrides. Mixed-provider fallback keeps each gateway endpoint and key separate. | Not upstreamed yet. | Remove once upstream supports provider-specific custom API bases for mixed-provider fallback and reasoning calls. |
| repo-suggestion-apply-opt-out | OPS-25114 | Enhancement | pr_agent/git_providers/utils.py, pr_agent/settings/configuration.toml, tests/unittest/test_apply_repo_settings_security.py, pr_agent/algo/suggestion_checks.py | Allow a deployment-controlled whitelist of repository settings and let repositories keep inline suggestions while disabling GitHub's apply action. | Not upstreamed yet. | Remove once upstream supports a strict repository-settings whitelist and independently configurable inline suggestion application. |
| repo-context-load-log | OPS-25565 | Enhancement | pr_agent/algo/repo_context.py, tests/unittest/test_repo_context.py | Log the successfully loaded repository context files and whether the rendered context was truncated. | Not upstreamed yet. | Remove once upstream emits equivalent repository-context loading and truncation diagnostics. |
| manual-command-title-ignore | OPS-25323 | Compatibility | pr_agent/agent/request_policy.py, tests/unittest/test_request_policy.py | Preserve explicit manual `/review`, `/improve`, and `/ask` commands on PRs whose titles match `config.ignore_pr_title`, such as `Autoscaling: ...`. Title rules still suppress automatic runs; other ignore rules continue to apply to manual commands. | Upstream applies title ignores to every command. | Remove once upstream permits manual commands to override title-based ignores while retaining automatic filtering. |
| review-blocker-mode | COR-6670, COR-6689, COR-6795 | Enhancement | pr_agent/agent/pr_agent.py, pr_agent/algo/blocker_review.py, pr_agent/algo/comment_identity.py, pr_agent/config_security.py, pr_agent/git_providers/git_provider.py, pr_agent/git_providers/github_provider.py, pr_agent/git_providers/utils.py, pr_agent/servers/github_app.py, pr_agent/settings/configuration.toml, pr_agent/commands/pr_blocker_reviewer.py, docs/docs/commands/review.md, docs/docs/usage-guide/configuration_reference.md, tests/unittest/test_apply_repo_settings_security.py, tests/unittest/test_blocker_review.py | Per-repository opt-in blocker mode for `/review`: one persistent comment with What it does, Risk, Reversible, the ticket check, proof per change, typed blockers, capped non-blocking findings and a hidden machine-readable block; runs on every push for repositories with the key on, a queued run reads the PR again when it starts and a review is not published when the head moved during it; a comment, review or description edit by a person re-checks only the proof (`/review evidence`); the description is dated by the last edit of a person from the GitHub edit history, so proof in it can go outdated; comments from host-configured logins or with a host-configured marker never count as proof; a change only a build can prove gets the proof status `ci`, which cites no source and leaves the result to the build status of the head commit; prompts read from a host-configured file; a malformed model answer fails the run and keeps the previous review. Off by default, behaviour unchanged without the key. | Not upstreamed yet. | Remove once upstream offers an equivalent per-repository blocker review with a stable machine-readable output. |
| ticket-criteria-clip | COR-6827 | Enhancement | pr_agent/tickets/ticket_text.py, pr_agent/tickets/jira_cloud.py, tests/unittest/test_ticket_text.py, tests/unittest/test_jira_cloud_ticket_context.py | A Jira Cloud ticket longer than the prompt limit keeps the plain cut and gets every acceptance criteria section the cut would lose (headings titled Acceptance criteria, Definition of done or Done when) appended after it, at most the limit again. Matching is a fixed set of heading forms, no model call. Short tickets and tickets without such a heading are unchanged. | Not upstreamed yet. | Remove once upstream keeps acceptance criteria of long tickets in the prompt. |

## Rebase checklist

1) Fetch upstream and merge it on a dedicated ticket branch.
2) Verify the upstream commit is an ancestor, audit the remaining fork diff, and run compatibility tests.

## December 2026 reconciliation

Upstream moved command implementations into `pr_agent/commands/` and folded inline fixes into review. The standalone suggestion prompts, reflection scoring and filters have been retired. The existing per-repository apply opt-out now gates committable fixes in review. The fork registers GPT-6.2 Sol alongside GPT-6.1 Sol for provider routing, reasoning effort and token limits. The companion settings select it and schedule one review.

## October 2026 reconciliation (historical)

- Mermaid label sanitization, omitted hunk sizes, and the local-provider diff cache are now supplied by upstream; their old implementations are no longer carried.
- Reflection failure suppression now uses upstream's `pr_code_suggestions.score_on_reflection_failure = 0` in `wkda/pr-agent-settings`, instead of hard-coded scoring.
- Retain Jira's AUTO1 environment-variable authentication and title-first lookup when configured. Native upstream ticket integrations remain available; cached prompt data uses upstream's parent-before-sub-issue order and token budgets.
- Extend upstream's output models with optional `confidence` and `evidence_type` fields so AUTO1 prompting, validation, and filtering agree.
- Include findings removed by AUTO1 filtering in the persistent-state dropped-finding guard, so suppression cannot mark unfixed findings as resolved.
- Bound small-file context with upstream's per-attempt input/output token budgets, including chunked reviews.
- Preserve lazy repository-context loading and plain-text loaded-file/truncation diagnostics.
- `pr-agent-settings` must be updated together with this sync: its image installs logging into `/app/.venv` as root during the build, then restores UID/GID 10001; its ECS logging overlay includes upstream's structured-message handling, lazy settings import, and credential-process redaction.

See [AUTO1_UPSTREAM_SYNC.md](AUTO1_UPSTREAM_SYNC.md) for the impact assessment and validation limitations.

## Notes

- Keep patches isolated in small, focused commits.
- If a patch is upstreamed, delete its row and drop the commit on the next rebase.

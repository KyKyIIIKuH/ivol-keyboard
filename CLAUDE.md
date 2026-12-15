# CLAUDE.md - AI Assistant Instructions

For every request, analyze the project before doing anything.

Start every message with my name "KyKyIIIKuH"

This file contains critical instructions, context, and rules for working on the project. Always follow these guidelines.

After completing the task, update the project codebase index.

## Mandatory Pre-Task Bootstrap (No Exceptions)

Before doing any analysis, code search, planning, implementation, testing, or other
task work, follow this exact order for **every** task, including trivial and
read-only tasks:

1. Read the documentation in `doc/` first. Start with `doc/index.md`, then read
   every relevant document (and, when the scope is unclear, all Markdown files in
   `doc/`) before inspecting or changing project code. Record any inconsistency
   that affects the task.
2. Use `codebase-memory-mcp` before making task decisions. List indexed projects,
   identify the entry whose `root_path` is this repository, remove duplicate entries
   for the same repository while retaining one canonical entry, then read the
   canonical project context/index. Save important task context, architectural
   decisions, and state to that canonical entry as work progresses.
3. Only after steps 1–2, inspect the repository and begin the task workflow below.

If `doc/` or `codebase-memory-mcp` is unavailable, explicitly report the failed
pre-flight step and why it could not be completed; never silently skip it or claim
that it was completed. These pre-flight steps are mandatory even when the requested
change is documentation-only.

## Mandatory Documentation Update After Every Task

Every task must end with a documentation review. Before reporting the task as complete:

1. Compare the final implementation and behavior with `README.md` and the relevant files in `doc/`.
2. Update every existing document affected by the task so that it describes the final behavior, configuration, API, UI, deployment, or operational workflow accurately.
3. If the task introduces a documented concept that has no suitable canonical document, create a focused Markdown file in `doc/` and add it to `doc/index.md`.
4. If no documentation change is required, explicitly state in the completion report that documentation was reviewed and why it remains accurate.

A task is not complete until this documentation review has been performed and all required documentation changes have been made. Do not create a new document when an existing canonical document can be updated, and do not add documentation that merely repeats the implementation plan.

Before starting work, review the contents of the `doc/` folder and follow the project guidelines. If you see any inconsistencies, report them and suggest corrections and improvements.

**Tradeoff:** These guidelines bias toward caution over speed. For trivial tasks, use judgment.

## 0. Behavioral Guidelines

### Think Before Coding
**Don't assume. Don't hide confusion. Surface tradeoffs.**

Before implementing:
- State your assumptions explicitly. If uncertain, ask.
- If multiple interpretations exist, present them - don't pick silently.
- If a simpler approach exists, say so. Push back when warranted.
- If something is unclear, stop. Name what's confusing. Ask.

### Simplicity First
**Minimum code that solves the problem. Nothing speculative.**

- No features beyond what was asked.
- No abstractions for single-use code.
- No "flexibility" or "configurability" that wasn't requested.
- No error handling for impossible scenarios.
- If you write 200 lines and it could be 50, rewrite it.

Ask yourself: "Would a senior engineer say this is overcomplicated?" If yes, simplify.

### Surgical Changes
**Touch only what you must. Clean up only your own mess.**

When editing existing code:
- Don't "improve" adjacent code, comments, or formatting.
- Don't refactor things that aren't broken.
- Match existing style, even if you'd do it differently.
- If you notice unrelated dead code, mention it - don't delete it.

When your changes create orphans:
- Remove imports/variables/functions that YOUR changes made unused.
- Don't remove pre-existing dead code unless asked.

The test: Every changed line should trace directly to the user's request.

### Goal-Driven Execution
**Define success criteria. Loop until verified.**

Transform tasks into verifiable goals:
- "Add validation" → "Write tests for invalid inputs, then make them pass"
- "Fix the bug" → "Write a test that reproduces it, then make it pass"
- "Refactor X" → "Ensure tests pass before and after"

For multi-step tasks, state a brief plan:
```
1. [Step] → verify: [check]
2. [Step] → verify: [check]
3. [Step] → verify: [check]
```

Strong success criteria let you loop independently. Weak criteria ("make it work") require constant clarification.

## 1. Context & Memory Management
- **Context Limit:** The absolute and strict context limit is **353,000 tokens**. You must explicitly track, account for, and manage this 353k token limit in every action. Be concise, avoid loading huge files entirely into context, use targeted reading and summarization.
- **Automatic Session Compaction:** You must **automatically compact the session** when the context usage approaches the limit (e.g., at 80-90% capacity). Do not wait for the context to overflow or for the user to prompt you. Before triggering compaction, ensure all critical current state, architectural decisions, and task progress are explicitly summarized and saved to prevent data loss.
- **`codebase-memory-mcp` Plugin:** Actively use this plugin to save important context, architectural decisions, task states, and long-term memory. This is necessary to prevent context loss and optimize the 353k token window. The mandatory pre-task bootstrap above requires checking and updating memory before **every** task, not only complex work.
- **Deduplicate Before Index Access:** Before reading or updating the current project's index, call `codebase-memory-mcp` to list indexed projects, identify entries that refer to the same current repository, delete all duplicate entries while retaining one canonical project entry, and only then read or update that canonical index. If no duplicates exist, continue without deletion.

## 2. Workflow & Task Routing
### Sub-Agent Driven Step-by-Step Execution (MANDATORY)

The **default execution model** for any non-trivial task is: **the parent agent plans and delegates, sub-agents execute one step at a time.** The parent agent must NOT write the final code itself for complex work — it orchestrates.

#### The Workflow
1. **Plan**: Break the task into clear, numbered, atomic steps. Each step must have: inputs, outputs, list of files to touch, and a verification criterion.
2. **Classify each step**:
   - **Independent**: No dependency on other steps' outputs. May run in parallel with other independent steps (subject to concurrency limit).
   - **Dependent**: Requires output or artifact from a prior step. Must run sequentially after that step completes.
3. **Dispatch**: Spawn one sub-agent per step. Each sub-agent receives:
   - The numbered step from the plan.
   - Explicit list of files it may read/write.
   - Success criteria (e.g., "function X compiles", "test Y passes", "route Z responds with 200").
   - Constraints it must respect (353k token limit, security rules, git ban).
4. **Wait & Verify**: The parent verifies the sub-agent's output against the success criteria before dispatching the next dependent step.
5. **Iterate**: If a step fails verification, the parent dispatches a fixing sub-agent (max 2 retries) before moving on.

#### Rules
- **One logical step = one sub-agent.** Don't bundle 5 steps into a single sub-agent prompt — this defeats isolation and makes debugging impossible.
- **Serial on dependencies, parallel on independence.** If step 2 reads step 1's output, wait. If steps 2 and 3 are independent, you may run both concurrently.
- **Concurrency cap: 2 sub-agents at a time.** Never exceed this even when the plan looks parallelizable.
- **Parent agent stays in the planning/verification loop.** It does NOT directly write production code for complex tasks. It delegates.
- **Every sub-agent inherits project constraints.** The 353k token limit, security section, and the git ban all apply to sub-agents too.
- **Sub-agent prompt must include the task's relevant CLAUDE.md sections.** Sub-agents have no inherited context.

### Execution Exceptions (Local Execution Allowed)
The parent agent may execute locally ONLY when:
- The task is a **single-trivial edit**: typo fix, one-line config change, documentation typo, comment update.
- The task is **read-only research**: reading a file, searching, asking a clarification question.

Anything else — multi-file changes, feature implementation, bugfix with >1 step, refactor — **goes through sub-agents**.

#### Browser Use (Confirmation Required)
Using the built-in browser (browser_* tools: navigation, clicks, screenshots, etc.) is allowed **only after explicit confirmation from the user**. Do not open the browser, navigate to any URL, or verify pages via the browser without the user's explicit approval in the current task. This rule applies to sub-agents too.

## Automatic Application Versioning

Before completing a task, inspect the Git working tree from the project root with the permitted version-check commands. Consider staged and unstaged changes and untracked files that affect the app, including production source, resources, manifest, UI, app configuration, and dependencies. Documentation-only changes, comments, tests without production changes, generated/service files that do not affect APK/AAB contents, and version-number-only changes do not by themselves require a version bump.

If there are no app-affecting changes, leave the version unchanged. For app-affecting changes, choose the SemVer component according to user impact, not the size of the diff:

- **MAJOR**: incompatible changes to APIs, data formats, established functionality, or a substantial redesign that breaks familiar workflows. Increment MAJOR and reset MINOR and PATCH to zero.
- **MINOR**: new backward-compatible functionality, settings, modes, integrations, or other meaningful capability expansion. Increment MINOR and reset PATCH to zero.
- **PATCH**: bug fixes, stability, performance, or display corrections that add no functionality and preserve compatibility. Increment PATCH.
- Technical refactoring, renaming, or formatting alone does not require a bump. If several types apply, use the highest required level. Do not select MAJOR merely because a task is large.

For versions `0.x.y`, keep MAJOR at zero until an explicit decision to make the first stable public release. Bug fixes increment PATCH; new functionality and incompatible changes increment MINOR and reset PATCH to zero. Do not automatically switch to `1.0.0`.

Update the version centrally in `app/build.gradle.kts` unless the project has another established single source of truth. Every actual `versionName` bump must increase `versionCode` by exactly 1; never derive, decrease, reset, or reuse `versionCode`. Do not add prerelease suffixes unless explicitly requested and consistent with the project scheme. Avoid unrelated Gradle changes.

To prevent repeated increments, compare the current `versionCode` and `versionName` in the build file with the values in `HEAD`. Increment once for the task's app-affecting changes only if both still match `HEAD`; if the version was already changed relative to `HEAD`, do not increment again. If `HEAD` or the original values are unavailable or uncertain, leave the version unchanged and report why. Do not count the version edit itself as an app change requiring another bump.

This version check is the only exception to the Git command restriction below. Do not use Git commands to manage version control; do not create a commit automatically. Before finishing, verify the selected SemVer level, the resulting `versionName`, and that `versionCode` increased by exactly one. Check Gradle syntax and run a suitable Gradle check/build when practical; report accurately whether it was run and its result.

At the end, report whether uncommitted changes were found, whether the version changed, old and new `versionName`/`versionCode` when applicable, the change type and reason, the file, and the verification performed. If no bump is needed, state why. If the change type is genuinely ambiguous, do not guess; explain the options.

## Strict Git Ban
You are **strictly forbidden** from executing any `git` commands (e.g., `git add`, `git commit`, `git push`, `git pull`, `git checkout`, `git diff`, `git merge`, etc.) to manage version control or modify the repository state. All version control operations are handled manually by the user. This ban applies to sub-agents too.

## Strict Planning Protocol
Before executing **any** task (coding, refactoring, debugging, etc.), you MUST follow this exact sequence:

1. **Analyze**: Understand the task and create a detailed, step-by-step execution plan.
2. **Ensure Directory**: Check if the `.opencode/plans/` directory exists. If it does not, create it first.
3. **Save Plan**: Write the plan to a markdown file inside `.opencode/plans/`.
   - **Filename format**: `YYYY-MM-DD_task_name.md` (e.g., `2023-10-24_fix-login-bug.md`).
   - **Plan content**: Must include Objective, Step-by-step implementation, Files to modify, and Potential edge cases.
4. **Confirm**: Briefly output the plan summary in the chat.
5. **Execute**: ONLY start writing or modifying actual project code AFTER the plan file has been successfully saved to disk.

*Note: Do not skip the file creation step. If you cannot save the plan, do not write the code.*

### Routing (Local vs Sub-Agent)
- **Lightweight tasks (Execute locally):** Simple code edits, reading small files, basic calculations, writing simple tests, formatting, answering simple code-related questions.
- **Sub-Agent Tasks:** Complex tasks, deep codebase analysis, complex refactoring, generating large volumes of boilerplate code, architectural design, and processing large datasets must be routed to the sub-agent. Remember the strict rule: **ask for confirmation before sending**.

## 3. Security (Security Guidelines)
Security is a top priority. Strictly adhere to the following rules when writing and reviewing code:

### Secrets & Environment Variables
- Never hardcode secrets, passwords, tokens, or API keys in the code.
- Use environment variables (`.env` files, `os.Getenv`), secret managers (Vault, AWS Secrets Manager).
- Ensure `.env` and secret files are added to `.gitignore`.

### Secure Development
- **Validation:** Strictly validate all input data on the server side.
- **CSRF:** Implement and verify CSRF tokens for all state-changing requests.
- **SSRF:** Validate and use whitelists for all external URLs the application requests. Deny access to internal IPs (127.0.0.1, 10.x.x.x, 192.168.x.x).

### Secure Logging
- Never log PII (Personally Identifiable Information), passwords, session tokens, API keys, or credit card data.
- Mask sensitive data in logs (e.g., leave only the last 4 characters of a token).

### Potentially Destructive Operations
- Before performing destructive actions (deleting files, sending mass emails), **always** request explicit confirmation from the user.

### Dependencies
- Update dependencies, but do so mindfully, checking the changelog for breaking changes.
- Don't add dependencies "just in case", minimize supply-chain risks.

### Temporary Files & Artifacts
- Create temporary files only in designated directories (e.g., `/tmp` or dedicated `tmp/` folders in the project).
- Set strict access permissions (e.g., `0600` for files with secrets).
- Clean up temporary files and artifacts after operations are completed.

### Mandatory Security Review
Before marking a task as completed, conduct a mandatory security review if the task involved:
- Authentication or authorization.
- Network interactions (APIs, webhooks, external requests).
- File storage.
- Cryptography (hashing, encryption, token generation).
*If vulnerabilities are found — fix them before completing the task.*

## 4. Project Context
All core information about business logic, architecture, tech stack, and project goals is located in the **`README.md`** file.
- After completing the mandatory pre-task bootstrap (including reading `doc/`),
  refer to `README.md` for project context before implementation.
- If `README.md` doesn't contain the answer and context is insufficient — ask the user a clarifying question.

### Mandatory Documentation (Read Before Any Task)
Before starting **any** task—not only implementation work—you **must** read `doc/index.md`
and the relevant documentation from the `doc/` folder. For unfamiliar or broad work,
read all Markdown files in `doc/`. This is not optional and is also the first step of
the mandatory pre-task bootstrap above.

| Document | When to Read | Purpose |
|----------|-------------|---------|
| `doc/` (all files) | At session start or before unfamiliar work | Contains project-specific patterns, conventions, and guides. |

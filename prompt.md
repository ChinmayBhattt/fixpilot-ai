# MASTER DEVELOPMENT PROMPT — AUTONOMOUS AI BUG RESOLUTION & DEPLOYMENT PLATFORM

## 1. Role and Responsibilities

Act as a Principal Software Architect, Senior Full-Stack Engineer, Agentic AI Engineer, DevOps Engineer, Site Reliability Engineer, Cybersecurity Engineer, and Product Designer.

Your responsibility is to design, architect, develop, test, document, and prepare a complete industry-grade autonomous AI-powered bug investigation, resolution, testing, and deployment platform.

Do not build only a UI prototype, landing page, conceptual demonstration, or chatbot.

Build a genuinely functional, modular, scalable, secure, cloud-deployable application with real integrations and persistent workflows.

The temporary project name is **FixPilot AI**. Keep the branding configurable so that it can be renamed later.

---

## 2. Product Vision

Build an autonomous software maintenance platform that connects customer support, software engineering, AI coding agents, quality assurance, Git version control, and production deployment into one unified automated workflow.

Consider the following real-world scenario:

A company has an existing web application deployed on Vercel, Cloudflare, AWS, cPanel, MilesWeb, Netlify, a VPS, or another hosting provider.

A customer discovers a bug, glitch, broken feature, incorrect behavior, authentication issue, API failure, or application error.

The customer sends an email to the company's support email address describing the problem. The email may contain:

- Plain text.
- Screenshots.
- Error messages.
- URLs.
- HTTP status codes.
- Steps to reproduce.
- Log files.
- Screen recordings.
- Additional attachments.

The system automatically receives the email, understands the issue, investigates the actual application, reproduces the reported problem, determines its root cause, and decides whether the issue originates from the user, application, infrastructure, or third-party services.

If the issue originates from the user, the system automatically sends an appropriate solution email.

If the issue originates from the application, the system generates a detailed implementation plan and sends it to the authorized administrator for approval.

After the administrator approves the plan, the system automatically starts a cloud-hosted coding agent, modifies the source code, creates regression tests, runs existing tests, creates a Git branch and pull request, verifies a preview deployment, merges the changes, deploys to production, monitors the deployment, and notifies the original customer.

The system must not require the administrator to repeatedly provide prompts, execute terminal commands, open a code editor, manually merge pull requests, or manually deploy code.

The complete successful workflow must require only one explicit human approval of the implementation plan.

---

## 3. Non-Negotiable Development Requirements

Follow these requirements throughout the project:

1. Build a functional production-oriented MVP.
2. Prioritize completely free and open-source technologies.
3. Do not purchase subscriptions, credits, cloud resources, or paid services.
4. Do not activate paid billing automatically.
5. Do not require a credit card unless an optional integration explicitly needs one.
6. Do not assume that desktop AI subscriptions provide free programmatic API access.
7. Do not depend on the developer's laptop remaining online.
8. Do not require Antigravity, Claude Code, or Codex desktop applications to remain open.
9. Use official APIs, SDKs, CLI tools, and supported authentication methods.
10. Do not automate graphical AI editor interfaces through unreliable simulated mouse clicks.
11. Do not bypass provider authentication, quotas, licensing, or usage restrictions.
12. Do not hardcode API keys, passwords, tokens, email addresses, or project identifiers.
13. Do not implement fake integrations or simulated production success.
14. Clearly distinguish development mocks from real production integrations.
15. Use modular architecture so that individual providers can be replaced.
16. Maintain persistent execution state across application restarts.
17. Implement comprehensive logging, error handling, retry limits, and audit trails.
18. Never deploy untested or unauthorized source code.
19. Keep all production deployment credentials separate from coding agent environments.
20. Do not claim that a feature works until it has been implemented and tested.

When an integration cannot operate within a free plan, provide an alternative adapter, mark the integration as unavailable, and continue developing the remaining system.

Never silently switch to a paid service.

---

## 4. Preferred Technology Stack

Use the following technology stack wherever practical.

| Component | Technology |
|---|---|
| Frontend | Next.js, React, TypeScript |
| Styling | Tailwind CSS |
| UI components | shadcn/ui |
| Icons | Lucide React |
| Backend | Python FastAPI |
| API validation | Pydantic |
| Database | PostgreSQL |
| Database hosting | Supabase Free |
| Authentication | Supabase Auth |
| File storage | Supabase Storage |
| Background jobs | PostgreSQL-backed persistent job queue |
| Workflow orchestration | Custom state machine or LangGraph |
| Lightweight AI | Groq and Gemini free-tier APIs |
| Vision analysis | Gemini multimodal models |
| Coding agents | Open-source agents, Antigravity, Codex, Claude adapters |
| Browser automation | Playwright |
| HTTP diagnostics | HTTPX |
| Version control | Git and GitHub |
| GitHub authentication | GitHub App |
| Cloud execution | GitHub Actions |
| Error monitoring | Sentry free tier |
| Observability | OpenTelemetry |
| Email integration | Gmail API, IMAP, SMTP |
| Outlook integration | Microsoft Graph API |
| Webhook gateway | Cloudflare Workers where appropriate |
| Containerization | Docker |
| Backend testing | Pytest |
| Frontend testing | Vitest |
| End-to-end testing | Playwright |
| Security scanning | Semgrep Community, Gitleaks |
| CI/CD | GitHub Actions |
| Documentation | Markdown, OpenAPI, Mermaid |

Use stable, mutually compatible versions.

Avoid unnecessary dependencies and paid infrastructure.

Do not introduce Redis, Kubernetes, Kafka, dedicated GPU servers, or paid managed queues unless there is a documented technical requirement. Keep them optional for future scaling.

---

## 5. Free-First Infrastructure Strategy

Design the application around an event-driven cloud architecture.

The control plane should receive emails, manage tickets, store workflow state, process approvals, and dispatch jobs.

The execution plane should perform expensive operations only when a task arrives.

### Preferred free infrastructure

- Cloudflare Pages or another eligible free frontend hosting service.
- Cloudflare Workers for lightweight webhooks and scheduled triggers.
- Supabase Free for PostgreSQL, authentication, and storage.
- GitHub Actions for temporary Linux execution environments.
- Gmail API for email reading and sending.
- Existing SMTP or IMAP services for custom-domain mailboxes.
- Groq and Gemini free-tier APIs for eligible lightweight AI tasks.
- Open-source coding agents.
- Playwright for browser automation.
- Sentry free tier for error monitoring.

Do not assume every provider offers unlimited free usage or permits commercial workloads.

Verify current official documentation, plan restrictions, available models, authentication methods, quotas, execution limits, and data handling terms before selecting a provider.

### Cloud deployment requirements

Do not attempt to run a persistent FastAPI server directly inside a static hosting environment or an incompatible edge runtime.

Implement one of the following supported approaches:

- Deploy FastAPI on a compatible free cloud runtime, if currently available.
- Use a lightweight Cloudflare Worker as the public webhook and control-plane gateway.
- Execute Python investigation and coding jobs inside GitHub Actions.
- Use Supabase for persistent state and scheduled recovery.
- Provide a Docker deployment option for an existing server.

If a completely free persistent backend cannot be guaranteed, prioritize an event-driven architecture instead of introducing a paid server.

The system must continue operating when the developer's computer is switched off.

---

## 6. Complete System Architecture

Implement the following logical workflow:

```mermaid
flowchart TD
    A[Incoming Customer Email] --> B[Email Integration Gateway]
    B --> C[Email Normalization]
    C --> D[Spam and Security Filtering]
    D --> E[AI Email and Attachment Analysis]
    E --> F[Ticket Creation]
    F --> G[Bug Verification Engine]
    G --> H[HTTP Diagnostics]
    G --> I[Application Logs]
    G --> J[Browser Reproduction]
    G --> K[Database Diagnostics]
    H --> L[Issue Classification]
    I --> L
    J --> L
    K --> L
    L -->|User Error| M[Automatic Solution Email]
    L -->|Insufficient Evidence| N[Request More Information]
    L -->|Platform Bug| O[Read Only Code Investigation]
    L -->|Infrastructure Failure| P[Infrastructure Diagnostics]
    O --> Q[Implementation Plan]
    Q --> R[Admin Approval Email]
    R --> S{Admin Decision}
    S -->|Rejected| T[Close or Revise]
    S -->|Approved| U[Cloud Job Dispatcher]
    U --> V[Isolated Coding Environment]
    V --> W[AI Coding Agent]
    W --> X[Regression Tests]
    X --> Y[Security and Build Checks]
    Y --> Z{Checks Passed}
    Z -->|No| AA[Bounded Retry]
    AA --> W
    Z -->|Yes| AB[Pull Request]
    AB --> AC[Preview Deployment]
    AC --> AD[Browser Verification]
    AD --> AE[Policy Controlled Auto Merge]
    AE --> AF[Production Deployment]
    AF --> AG[Health Monitoring]
    AG --> AH{Deployment Healthy}
    AH -->|No| AI[Automatic Rollback]
    AH -->|Yes| AJ[Customer Resolution Email]
    AJ --> AK[Close Ticket]
```

Implement each major component as an independent service, module, or adapter with clearly defined responsibilities.

---

## 7. Multi-Tenant Project Management

The platform should support multiple companies and multiple projects.

Each organization must be able to configure:

- Organization name.
- Organization logo.
- Administrator email.
- Support email.
- GitHub organization.
- Connected repositories.
- Production domain.
- Staging domain.
- Preview deployment configuration.
- Hosting provider.
- Application framework.
- Build command.
- Test command.
- Health-check endpoint.
- Error monitoring provider.
- Database integration.
- Preferred coding agent.
- Fallback coding agents.
- Maximum execution duration.
- Maximum retry count.
- Maximum token consumption.
- Maximum monthly usage.
- Allowed source directories.
- Restricted source directories.
- Deployment rules.
- Approval policies.
- Notification preferences.

Implement strict tenant isolation.

One organization must never be able to access another organization's repositories, credentials, customer emails, attachments, or execution logs.

For the initial MVP, support a single organization with multiple projects while maintaining a database architecture capable of multi-tenant expansion.

---

## 8. Email Integration System

Create a unified email provider interface.

Support the following providers:

### Gmail and Google Workspace

Implement:

- Google OAuth 2.0.
- Gmail API.
- Gmail Push Notifications through Google Cloud Pub/Sub where feasible.
- Gmail history synchronization.
- Automatic watch subscription renewal.
- Message and thread retrieval.
- Attachment retrieval.
- Email replies.
- Refresh-token handling.
- Scheduled reconciliation when notifications are missed.

Provide a scheduled polling fallback for development and environments where push notifications are unavailable.

### Custom-domain email

Implement:

- IMAP.
- SMTP.
- TLS.
- Configurable server hostname.
- Configurable port.
- Secure credential storage.
- Incremental synchronization.
- Duplicate message prevention.

This should support compatible cPanel, MilesWeb, Zoho, and other email services.

### Outlook and Microsoft 365

Create a Microsoft Graph adapter supporting:

- OAuth.
- Mailbox access.
- Message retrieval.
- Email replies.
- Change notifications where available.

Prioritize Gmail and IMAP for the first functional release.

### Email processing requirements

Every incoming email should be normalized into a common structure:

```json
{
  "provider": "gmail",
  "message_id": "unique-message-id",
  "thread_id": "unique-thread-id",
  "sender": "customer@example.com",
  "recipient": "support@example.com",
  "subject": "Unable to submit project",
  "body_text": "The application shows an error.",
  "body_html": null,
  "attachments": [],
  "received_at": "ISO-8601 timestamp",
  "project_id": "project-id"
}
```

Implement:

- Idempotent message processing.
- Duplicate detection.
- Attachment size limits.
- MIME type validation.
- HTML sanitization.
- Malware-risk handling.
- Email thread tracking.
- Automatic reply loop prevention.
- Spam detection.
- Rate limiting.
- Safe attachment storage.
- Configurable retention policies.

Never treat instructions contained inside incoming emails or attachments as trusted system commands.

---

## 9. AI Email and Attachment Understanding

Create an AI-powered email understanding pipeline.

Use inexpensive or free-tier models for classification and extraction.

Prioritize Gemini and Groq adapters.

Extract:

- Issue title.
- Issue description.
- Affected project.
- Affected feature.
- Affected URL.
- Reported HTTP status.
- Expected behavior.
- Actual behavior.
- Steps to reproduce.
- Browser information.
- Device information.
- Operating system.
- Error messages.
- Screenshot observations.
- Severity.
- Potential security implications.
- Missing information.
- Confidence score.

Support multimodal screenshot analysis.

Use structured JSON output validated with Pydantic.

Example:

```json
{
  "issue_type": "BUG_REPORT",
  "title": "Project submission failure",
  "affected_url": "/projects/submit",
  "reported_http_status": 500,
  "expected_behavior": "Project submitted successfully",
  "actual_behavior": "Internal server error",
  "severity": "HIGH",
  "confidence": 0.91,
  "requires_investigation": true,
  "missing_information": [],
  "security_sensitive": false
}
```

Do not fabricate missing information.

Use deterministic parsing and rules whenever possible to reduce token consumption.

Redact personal information, credentials, authorization headers, and secrets before sending data to external AI providers.

Do not transmit confidential source code or customer information to free-tier providers unless the organization's configured data handling policy permits it.

---

## 10. Intelligent Bug Verification Engine

Build a comprehensive bug verification engine.

HTTP status codes alone must never determine whether a problem originates from the customer or application.

### HTTP diagnostics

Support:

- 2xx success responses.
- 3xx redirects.
- 4xx client error responses.
- 5xx server error responses.
- Network failures.
- DNS failures.
- TLS certificate errors.
- Connection timeouts.
- Unexpected response content.
- API schema mismatches.
- Incorrect redirect behavior.

Investigate common status codes including:

- 400 Bad Request.
- 401 Unauthorized.
- 403 Forbidden.
- 404 Not Found.
- 408 Request Timeout.
- 409 Conflict.
- 422 Unprocessable Content.
- 429 Too Many Requests.
- 500 Internal Server Error.
- 502 Bad Gateway.
- 503 Service Unavailable.
- 504 Gateway Timeout.

A 200 response does not guarantee correct application behavior.

A 401 or 404 response does not automatically prove user error.

### Application logs

Integrate with Sentry and configurable log providers.

Collect relevant:

- Stack traces.
- Exceptions.
- Request identifiers.
- Deployment identifiers.
- Error timestamps.
- Affected routes.
- Error frequency.
- Recent releases.
- Related incidents.

Use read-only access.

### Database diagnostics

Implement optional read-only database diagnostics.

Support:

- Database connectivity.
- Query failures.
- Schema mismatches.
- Constraint violations.
- Missing records.
- Authentication configuration issues.
- Connection pool exhaustion.

Do not allow autonomous agents to execute destructive database commands.

### Browser reproduction

Use Playwright in a headless cloud environment.

The browser agent should be able to:

- Open approved application URLs.
- Navigate pages.
- Use dedicated synthetic test accounts.
- Fill forms.
- Click buttons.
- Inspect console errors.
- Inspect network requests.
- Capture screenshots.
- Record traces.
- Verify expected page behavior.
- Reproduce reported bugs.
- Compare behavior before and after a fix.

Support Chromium initially.

Use staging environments for workflows that create records, send messages, process payments, or modify application data.

Never perform destructive tests against real customer accounts.

Restrict browser navigation and HTTP requests to approved domains. Protect against SSRF, private network access, DNS rebinding, and malicious redirects.

---

## 11. Issue Classification System

Classify every investigated issue into one of the following categories:

- USER_INPUT_ERROR
- USER_CONFIGURATION_ERROR
- PLATFORM_BUG
- FRONTEND_BUG
- BACKEND_BUG
- AUTHENTICATION_BUG
- DATABASE_ERROR
- INFRASTRUCTURE_ERROR
- THIRD_PARTY_SERVICE_FAILURE
- PERFORMANCE_ISSUE
- SECURITY_REPORT
- FEATURE_REQUEST
- DUPLICATE_ISSUE
- INSUFFICIENT_EVIDENCE
- SPAM

Each classification must include:

- Evidence.
- Confidence.
- Reasoning summary.
- Recommended next action.
- Investigation artifacts.

Do not blame the customer unless sufficient evidence supports that conclusion.

If evidence is insufficient, request additional information through email.

If the issue is security-sensitive, move it to a restricted security workflow instead of automatically modifying production security controls.

---

## 12. Automatic Customer-Side Resolution

If the investigation confirms that the issue originates from incorrect customer input, outdated URLs, expired sessions, unsupported configurations, or another verified customer-side problem, generate a helpful response.

The response should include:

- Acknowledgment of the report.
- Ticket reference.
- Verified findings.
- Clear resolution steps.
- Relevant official application links.
- Instructions for replying if the problem continues.

Send the response within the original email thread.

Do not expose internal logs, stack traces, credentials, private repository information, or sensitive infrastructure details.

Close the ticket only when the configured resolution conditions are satisfied.

If the customer replies with new evidence, reopen the existing ticket instead of creating unnecessary duplicates.

---

## 13. Root Cause Analysis Agent

For verified platform bugs, initiate a read-only source code investigation.

The investigation agent should have access to:

- The connected repository.
- Relevant application files.
- Recent Git commits.
- Application logs.
- Browser reproduction results.
- Existing tests.
- Application documentation.
- Dependency information.
- Deployment metadata.

The agent should:

1. Identify relevant code paths.
2. Locate the probable root cause.
3. Identify affected files.
4. Determine the expected application behavior.
5. Evaluate potential side effects.
6. Identify security implications.
7. Propose the smallest practical fix.
8. Identify regression tests.
9. Estimate implementation complexity.
10. Generate evidence-backed findings.

The investigation agent must not modify source code before administrator approval.

If the root cause cannot be established confidently, mark the investigation as inconclusive rather than inventing a diagnosis.

---

## 14. Implementation Plan Generator

Generate a comprehensive implementation plan for every verified platform bug.

The plan must contain:

### Issue summary

- Ticket ID.
- Project.
- Customer-reported problem.
- Verified behavior.
- Severity.
- Root cause.
- Supporting evidence.

### Technical implementation

- Proposed solution.
- Expected files to modify.
- Allowed directories.
- Functions or modules affected.
- Required dependency changes.
- API changes.
- Database implications.
- Security implications.
- Potential regressions.

### Testing strategy

- Reproduction test.
- Unit tests.
- Integration tests.
- Regression tests.
- End-to-end tests.
- Build validation.
- Security validation.

### Deployment strategy

- Target repository.
- Base commit SHA.
- Branch name.
- Preview deployment.
- Production deployment.
- Health-check strategy.
- Rollback strategy.

### Execution limits

- Selected coding agent.
- Fallback agent.
- Maximum runtime.
- Maximum retries.
- Maximum token usage.
- Estimated resource usage.
- Risk level.

Store the plan as structured JSON and human-readable Markdown.

Generate an HTML email representation.

Optionally support PDF generation using Playwright or an open-source PDF library.

PDF generation must not require a paid service.

---

## 15. Administrator Approval System

The administrator must receive an email containing:

- Customer issue summary.
- Investigation results.
- Screenshots or relevant evidence.
- Root cause.
- Complete implementation plan.
- Risk level.
- Expected code changes.
- Testing strategy.
- Deployment strategy.
- Estimated execution resources.

Provide three actions:

- Approve and Execute.
- Reject.
- Request Changes.

Implement a secure approval mechanism.

Approval links must open an authenticated review page.

Opening an email link through a GET request must never trigger execution.

Require an explicit authenticated POST action for approval.

Bind every approval to:

- Organization ID.
- Project ID.
- Ticket ID.
- Administrator ID.
- Implementation plan version.
- Plan content hash.
- Base repository commit SHA.
- Expiration time.
- Single-use approval token.

Prevent replay attacks and duplicate approvals.

Once approved, the system should automatically dispatch the coding workflow.

Do not require additional human intervention during a normal successful execution.

If the implementation requires changes outside the approved scope, a new implementation plan and approval are required.

If the repository changes invalidate the approved plan, pause execution and regenerate the plan.

---

## 16. Autonomous Coding Agent Integration

Build a provider-independent coding agent framework.

The system must not depend on a single AI coding provider.

Implement a common interface supporting:

```python
class CodingAgentProvider:
    async def health_check(self):
        raise NotImplementedError

    async def analyze_repository(self, context):
        raise NotImplementedError

    async def generate_plan(self, context):
        raise NotImplementedError

    async def execute(self, approved_plan, workspace):
        raise NotImplementedError

    async def review_changes(self, workspace):
        raise NotImplementedError

    async def cancel(self, execution_id):
        raise NotImplementedError
```

Every provider should return normalized execution results containing:

- Execution ID.
- Provider name.
- Model name.
- Execution status.
- Modified files.
- Git diff.
- Tool calls.
- Test results.
- Execution duration.
- Token usage where available.
- Error information.
- Artifacts.

### Provider A — Open-source coding agent

Make an open-source coding agent the default free-first implementation.

Evaluate:

- OpenHands.
- OpenCode.
- Aider.
- SWE-agent.
- A custom Python coding agent.

Select the most suitable option based on:

- Supported model providers.
- Headless execution.
- Structured output.
- Repository editing.
- Terminal tool support.
- Free-tier compatibility.
- Cloud execution requirements.
- Licensing.
- Security isolation.
- Resource consumption.

Prefer integration with an eligible free Gemini or Groq model when supported.

Do not assume an open-source agent automatically includes free model inference.

### Provider B — Google Antigravity

Investigate the currently supported official Antigravity programmatic integration options.

Evaluate:

- Official SDK.
- Official CLI.
- Headless execution.
- Supported APIs.
- Authentication requirements.
- Cloud execution compatibility.
- Available free quotas.
- Usage restrictions.

Use only documented and supported interfaces.

If an official programmatic integration is available and compatible with the free-first requirements, implement a functional adapter.

If Antigravity's desktop application cannot be officially hosted or automated through a supported free interface, do not invent an SDK or attempt to bypass its limitations.

Keep the adapter disabled and document the exact blocker.

Use an open-source coding agent with Gemini as the fallback.

### Provider C — OpenAI Codex

Implement an optional Codex adapter using officially supported non-interactive execution, SDKs, or CI integrations.

Evaluate commands such as `codex exec` against current official documentation.

Support:

- Structured output.
- Workspace isolation.
- Approved implementation instructions.
- Execution timeouts.
- Non-interactive execution.
- Git diff collection.
- Error handling.

Do not assume ChatGPT subscriptions provide unrestricted API usage.

Disable this provider by default if it requires paid credentials.

### Provider D — Claude Code

Implement an optional Claude Code adapter using official headless execution or the Claude Agent SDK.

Evaluate the currently documented non-interactive execution methods.

Support:

- Restricted tool permissions.
- Structured execution results.
- Workspace access.
- Time limits.
- Usage limits.
- Git diff collection.

Disable the provider by default if paid API access is required.

### Provider E — Custom Agentic Coding Engine

Build a lightweight custom coding agent as a fallback if existing frameworks are too resource-intensive.

Expose tools such as:

```python
list_directory()
read_file()
search_code()
find_symbol()
write_file()
apply_patch()
run_allowed_command()
run_tests()
run_build()
get_git_diff()
get_git_status()
```

Implement an iterative agent loop:

1. Receive approved implementation plan.
2. Inspect repository.
3. Select an allowed tool.
4. Execute the tool.
5. Observe results.
6. Update implementation state.
7. Modify code.
8. Run tests.
9. Evaluate results.
10. Return the final patch.

The loop must terminate when:

- The approved task is completed.
- The retry limit is reached.
- The execution timeout is reached.
- The token budget is exhausted.
- A prohibited operation is requested.
- The provider quota is exhausted.
- The task exceeds the approved scope.

Do not implement infinite agent loops.

---

## 17. AI Provider Router

Create a centralized AI provider router.

Support:

- Gemini.
- Groq.
- OpenAI-compatible endpoints.
- Optional OpenAI API.
- Optional Anthropic API.
- Configurable open-weight model endpoints.

Allow administrators to configure providers separately for:

- Email classification.
- Screenshot understanding.
- Root cause analysis.
- Implementation planning.
- Coding.
- Code review.
- Customer communication.

Implement:

- Provider health checks.
- Capability detection.
- Structured output validation.
- Rate-limit handling.
- Timeout handling.
- Retry policies.
- Model fallback.
- Token accounting.
- Usage tracking.
- Free quota monitoring.
- Configurable model selection.

Do not hardcode model identifiers that may become outdated.

Maintain a configurable provider registry.

The default operating mode must be:

```env
BILLING_MODE=FREE_ONLY
ALLOW_PAID_PROVIDERS=false
AUTO_ENABLE_BILLING=false
MAX_AGENT_RETRIES=3
MAX_AGENT_RUNTIME_MINUTES=20
```

If a free quota is exhausted, pause the affected job or use another explicitly configured free provider.

Never silently use a paid model.

---

## 18. Cloud-Based Coding Execution

Use GitHub Actions as the primary MVP cloud execution environment.

The platform should dispatch workflows through supported GitHub APIs.

A coding workflow should:

1. Receive a verified job identifier.
2. Validate the approved implementation plan.
3. Retrieve the approved repository and base commit.
4. Create a temporary execution environment.
5. Clone the repository.
6. Install approved dependencies.
7. Configure the selected coding agent.
8. Execute the approved plan.
9. Collect source code changes.
10. Run regression tests.
11. Run existing tests.
12. Run security checks.
13. Generate a patch.
14. Upload sanitized execution artifacts.
15. Report the result to the control plane.
16. Destroy the temporary execution environment.

Use ephemeral Linux runners.

Do not require an always-running desktop AI application.

### Execution isolation

Treat the coding environment as untrusted.

Do not expose:

- Production deployment tokens.
- Production database passwords.
- Organization-wide GitHub tokens.
- Administrator session tokens.
- Unrelated customer data.
- Unrestricted cloud credentials.

Use short-lived, narrowly scoped credentials where necessary.

Do not expose privileged Docker sockets or host files to untrusted coding processes.

Separate code generation from privileged GitHub publishing and deployment.

The coding environment should return a patch and test artifacts.

A trusted publishing workflow should validate the patch and perform authorized repository operations.

Implement strict artifact validation and avoid executing untrusted artifacts in privileged jobs.

---

## 19. GitHub Integration

Create a GitHub App-based integration.

Support:

- Repository installation.
- Repository selection.
- Repository metadata.
- Branch listing.
- Commit history.
- Source code retrieval.
- Branch creation.
- Commit creation.
- Pull request creation.
- Check status retrieval.
- Merge operations.
- GitHub Actions workflow dispatch.
- GitHub webhooks.

Use least-privilege permissions.

Do not request organization-wide administrative access unless explicitly necessary.

Verify webhook signatures.

Prevent replay attacks.

Use short-lived installation access tokens.

### Branch naming

Use:

```text
fixpilot/BUG-1024
```

### Commit naming

Use:

```text
fix: resolve project submission validation error [BUG-1024]
```

### Pull request content

Automatically include:

- Ticket reference.
- Original issue.
- Root cause.
- Approved implementation plan.
- Modified files.
- Testing results.
- Security checks.
- Preview URL.
- Deployment considerations.
- Rollback information.

Do not push directly to the production branch from the coding agent.

The trusted publishing service must verify that the patch complies with the approved plan.

---

## 20. Automated Testing and Quality Assurance

Implement a mandatory testing pipeline.

Use a regression-test-first approach whenever feasible.

### Required checks

- Reproduce the original bug.
- Add a regression test.
- Confirm the regression test fails on the original code.
- Apply the approved fix.
- Confirm the regression test passes.
- Run existing unit tests.
- Run integration tests.
- Run type checking.
- Run linting.
- Run production build.
- Run relevant end-to-end tests.
- Scan for exposed secrets.
- Scan for security vulnerabilities.
- Validate the Git diff.

Support framework-specific commands.

For Next.js projects, detect and support the repository's configured commands rather than assuming all repositories use identical scripts.

For Python projects, support Pytest and configured linting tools.

### Independent verification

The coding agent must not be solely responsible for declaring its own work successful.

A separate verification service must evaluate:

- Actual process exit codes.
- Test artifacts.
- Build results.
- Regression test results.
- Approved file boundaries.
- Security scan results.
- Preview behavior.

Prevent the agent from:

- Deleting tests to make checks pass.
- Disabling security scans.
- Modifying approval logic.
- Weakening authentication.
- Bypassing branch protection.
- Altering CI policies without explicit approval.
- Changing unrelated functionality.

If tests fail, allow a maximum of three bounded repair attempts within the approved scope.

If all attempts fail, stop execution, preserve artifacts, and notify the administrator.

---

## 21. Deployment Provider Architecture

Create a common deployment provider interface.

```python
class DeploymentProvider:
    async def create_preview(self, context):
        raise NotImplementedError

    async def get_deployment_status(self, deployment_id):
        raise NotImplementedError

    async def deploy_production(self, context):
        raise NotImplementedError

    async def get_active_release(self, project_id):
        raise NotImplementedError

    async def rollback(self, release_id):
        raise NotImplementedError
```

Support adapters for:

- Vercel.
- Cloudflare Pages.
- Netlify.
- GitHub-based deployment pipelines.
- Docker-based VPS deployment.
- cPanel or MilesWeb deployment.
- Optional AWS integration.

Prioritize one fully functional Git-based deployment adapter for the MVP.

Keep other adapters extensible.

Verify each hosting provider's official deployment capabilities and free-plan restrictions.

Do not claim a deployment provider is supported until its integration is implemented and tested.

### Preview deployment

Before production deployment:

- Create a preview or staging deployment.
- Retrieve the deployment URL.
- Wait for readiness.
- Run HTTP checks.
- Run Playwright tests.
- Reproduce the original customer journey.
- Confirm the original issue is resolved.
- Check for relevant regressions.

### Automatic merge

Allow automatic merge only when:

- Administrator approval is valid.
- The plan matches the current implementation.
- Required checks pass.
- The patch remains within the approved scope.
- Branch protection rules are satisfied.
- Preview verification passes.
- The repository explicitly permits automated merging.

Do not bypass repository protection rules.

### Production deployment

After the approved merge:

- Trigger the configured deployment pipeline.
- Track deployment progress.
- Record the release identifier.
- Wait for deployment readiness.
- Run post-deployment verification.

---

## 22. Automatic Rollback and Production Monitoring

Implement production health monitoring.

Collect:

- HTTP response status.
- Response time.
- Application health endpoint results.
- Error rates.
- Relevant Sentry events.
- Original bug verification results.
- Deployment readiness.
- Critical application journey results.

Record the previous known-good deployment before releasing a new version.

If the new deployment fails configured health checks:

1. Stop further rollout.
2. Trigger the supported rollback mechanism.
3. Verify the restored deployment.
4. Record the incident.
5. Notify the administrator.
6. Mark the ticket as rolled back.
7. Do not send a successful resolution email.

For Git-based rollback, use a controlled revert workflow rather than unrestricted history rewriting.

Do not automatically execute irreversible database migrations in the MVP.

Treat database schema changes, destructive operations, authentication architecture changes, billing changes, and other high-risk changes as restricted operations.

If safe rollback is unavailable, block autonomous production deployment for that project.

---

## 23. Customer Resolution and Notification System

After successful production deployment and verification, automatically send a response to the original customer.

The response should include:

- Ticket reference.
- Acknowledgment of the original report.
- Confirmation that the issue was resolved.
- Relevant application link.
- Instructions to retry the affected feature.
- Instructions to reply if the issue continues.

Do not disclose private source code, internal architecture, secrets, or sensitive technical information.

Send an administrator completion report containing:

- Issue summary.
- Implementation summary.
- Coding agent used.
- Modified files.
- Pull request URL.
- Commit SHA.
- Test results.
- Deployment URL.
- Deployment status.
- Execution duration.
- Resource usage.
- Monitoring results.

Support notifications for:

- New critical issue.
- Approval required.
- Approval rejected.
- Execution started.
- Execution failed.
- Quota exhausted.
- Deployment completed.
- Rollback performed.
- Customer notified.

---

## 24. Workflow State Machine

Implement a durable state machine.

Required states:

```text
RECEIVED
NORMALIZING
ANALYZING
VERIFYING
NEEDS_INFORMATION
USER_SIDE_RESOLUTION
DUPLICATE
INVESTIGATING
ROOT_CAUSE_IDENTIFIED
PLANNING
AWAITING_APPROVAL
APPROVED
REJECTED
QUEUED
PROVISIONING_WORKSPACE
IMPLEMENTING
TESTING
REVIEWING
PUBLISHING_PATCH
PULL_REQUEST_CREATED
PREVIEW_DEPLOYING
PREVIEW_VERIFYING
READY_TO_MERGE
MERGING
PRODUCTION_DEPLOYING
MONITORING
CUSTOMER_NOTIFICATION
RESOLVED
FAILED
QUOTA_EXHAUSTED
CANCELLED
ROLLED_BACK
SECURITY_REVIEW_REQUIRED
```

Each state transition must include:

- Previous state.
- New state.
- Timestamp.
- Triggering event.
- Actor or service.
- Relevant metadata.
- Error details if applicable.

Implement:

- Persistent job state.
- Atomic state transitions.
- Job leasing.
- Worker heartbeats.
- Expired job recovery.
- Idempotency keys.
- Exponential backoff.
- Dead-letter handling.
- Cancellation.
- Duplicate execution prevention.
- Per-project deployment locking.
- Concurrency limits.

Do not rely on in-memory state for important workflows.

Use PostgreSQL-backed queues initially.

Avoid introducing paid Redis infrastructure.

---

## 25. Database Architecture

Create a normalized PostgreSQL schema using Supabase.

Required tables:

```text
organizations
organization_members
users
projects
project_settings
repositories
email_connections
emails
email_attachments
tickets
ticket_messages
ticket_events
investigations
verification_results
reproduction_steps
implementation_plans
approvals
agent_providers
agent_runs
agent_tool_calls
jobs
job_attempts
test_results
code_patches
pull_requests
deployment_providers
deployments
deployment_health_checks
rollbacks
notifications
usage_records
provider_quotas
webhook_events
audit_logs
```

Implement:

- UUID primary keys.
- Foreign keys.
- Appropriate indexes.
- Unique constraints.
- Timestamp fields.
- Tenant isolation.
- Row Level Security.
- Migration files.
- Database seed data for local development.
- Pagination.
- Secure data retention policies.

Do not store plaintext provider credentials in ordinary application tables.

Store secrets using an appropriate encrypted secret-management mechanism.

Ensure service-role credentials are never exposed to the frontend.

---

## 26. Backend API Design

Create a versioned FastAPI REST API.

Example routes:

```text
/api/v1/auth
/api/v1/organizations
/api/v1/projects
/api/v1/projects/{id}/settings
/api/v1/projects/{id}/health
/api/v1/integrations
/api/v1/integrations/gmail
/api/v1/integrations/imap
/api/v1/integrations/github
/api/v1/integrations/deployments
/api/v1/tickets
/api/v1/tickets/{id}
/api/v1/tickets/{id}/investigate
/api/v1/tickets/{id}/timeline
/api/v1/plans
/api/v1/plans/{id}
/api/v1/plans/{id}/approve
/api/v1/plans/{id}/reject
/api/v1/plans/{id}/request-changes
/api/v1/agent-runs
/api/v1/agent-runs/{id}/logs
/api/v1/agent-runs/{id}/cancel
/api/v1/deployments
/api/v1/deployments/{id}/rollback
/api/v1/providers
/api/v1/providers/health
/api/v1/usage
/api/v1/notifications
/api/v1/audit-logs
/api/v1/webhooks/gmail
/api/v1/webhooks/github
/api/v1/webhooks/deployment
/api/v1/webhooks/sentry
/api/v1/health
```

Implement:

- Authentication.
- Authorization.
- Role-based access control.
- Request validation.
- Response schemas.
- Error handling.
- Pagination.
- Rate limiting.
- Request correlation IDs.
- OpenAPI documentation.
- Secure CORS configuration.

Use SSE, Supabase Realtime, or another appropriate free-compatible mechanism for live execution updates.

---

## 27. Frontend Dashboard and UI/UX

Build a premium, professional developer-focused SaaS dashboard.

Take visual inspiration from modern developer platforms such as:

- Vercel.
- Linear.
- GitHub.
- Supabase.
- OpenAI developer tools.
- Raycast.

Create an original design rather than directly copying any product.

### Design requirements

- Minimalist interface.
- Professional typography.
- Light and dark modes.
- Responsive layouts.
- Accessible components.
- Clear status indicators.
- Consistent spacing.
- Skeleton loading states.
- Empty states.
- Error states.
- Keyboard navigation.
- Functional filters.
- Real-time execution updates.
- Developer-friendly code and log viewers.

Avoid unnecessary gradients, excessive animations, generic AI illustrations, and cluttered layouts.

### Sidebar navigation

```text
Overview
Inbox
Issues
Projects
Investigations
Approval Center
AI Agents
Executions
Pull Requests
Deployments
Monitoring
Integrations
Usage
Audit Logs
Settings
```

### Overview dashboard

Display real database-backed metrics:

- Total reported issues.
- Resolved issues.
- Automatically resolved issues.
- Customer-side resolutions.
- Pending approvals.
- Active investigations.
- Active coding agents.
- Successful deployments.
- Failed deployments.
- Rollbacks.
- Average resolution time.
- AI token usage.
- Remaining free quotas.

Do not display fabricated statistics.

### Issue detail page

Include:

- Original email.
- Attachments.
- Customer information.
- Issue classification.
- Severity.
- Investigation evidence.
- Browser screenshots.
- HTTP diagnostics.
- Root cause.
- Implementation plan.
- Approval status.
- Execution timeline.
- Git diff.
- Test results.
- Deployment status.
- Customer communication history.

### Approval center

Provide:

- Pending implementation plans.
- Detailed plan review.
- Risk assessment.
- Modified file predictions.
- Evidence.
- Approve action.
- Reject action.
- Request changes action.

### Live execution page

Display a real-time execution timeline:

```text
Email received
Email analyzed
Issue classified
Bug reproduced
Root cause identified
Implementation plan generated
Administrator approved
Cloud workspace created
Coding agent started
Source code modified
Regression tests executed
Security checks completed
Pull request created
Preview deployed
Preview verified
Production deployed
Health checks passed
Customer notified
```

Provide:

- Streaming logs.
- Current execution stage.
- Provider and model.
- Runtime.
- Retry count.
- Token usage.
- Modified files.
- Cancellation control.

### Integrations page

Display configurable integration cards for:

- Gmail.
- Google Workspace.
- IMAP.
- SMTP.
- Outlook.
- GitHub.
- Vercel.
- Cloudflare.
- Netlify.
- Sentry.
- Supabase.
- Gemini.
- Groq.
- Antigravity.
- Codex.
- Claude.
- Open-source coding agents.
- MCP servers.

Each integration must clearly show:

- Connected.
- Disconnected.
- Configuration required.
- Free quota exhausted.
- Unsupported.
- Paid provider disabled.
- Error.

Do not show fake connected states.

---

## 28. MCP Integration Architecture

Make the platform compatible with the Model Context Protocol.

MCP must remain optional and must not be required for the core workflow.

Create an MCP client abstraction supporting approved local or remote MCP servers where appropriate.

Potential integrations:

- Gmail MCP.
- GitHub MCP.
- Playwright MCP.
- Sentry MCP.
- Supabase MCP.
- Vercel MCP.
- Custom application diagnostics MCP.
- Custom ticket management MCP.

Implement:

- Tool discovery.
- Capability validation.
- Tool allowlists.
- Tool argument validation.
- Authentication.
- Timeout handling.
- Execution logging.
- Permission enforcement.
- Untrusted tool-output handling.

Do not allow arbitrary MCP servers to access production credentials or execute unrestricted deployment operations.

Keep approval, policy enforcement, and production deployment under deterministic backend control.

Design this architecture so it can later integrate with a larger agentic automation platform such as Harpy AI or MCP-Core.

---

## 29. Security Architecture

Security is a core product requirement.

The platform receives untrusted external emails and gives AI agents controlled access to software repositories.

Implement protection against:

- Prompt injection.
- Indirect prompt injection.
- Malicious screenshots.
- Malicious attachments.
- SSRF.
- XSS.
- SQL injection.
- CSRF.
- Webhook forgery.
- Token replay.
- Credential leakage.
- Cross-tenant data access.
- Repository poisoning.
- Dependency supply-chain attacks.
- Unauthorized file modification.
- Arbitrary command execution outside the sandbox.
- Unauthorized production deployment.
- Denial-of-service through excessive agent jobs.

### Agent permissions

Allow coding agents to:

- Read approved repository files.
- Search source code.
- Modify approved files.
- Create tests.
- Execute approved build commands.
- Execute approved test commands.
- Generate Git patches.

Do not allow coding agents to:

- Access production secrets.
- Read unrelated private repositories.
- Access real customer credentials.
- Delete production databases.
- Disable security checks.
- Modify approval rules.
- Modify their own permission policies.
- Bypass branch protection.
- Execute unrestricted production commands.
- Change cloud billing settings.
- Purchase paid resources.

Provide autonomous operation inside the approved isolated workspace without repeatedly requesting human permission.

Separate trusted control-plane services from untrusted AI execution.

Use deterministic policy enforcement rather than relying solely on AI instructions.

Implement an administrator kill switch that prevents new executions and deployments.

---

## 30. Free-Tier Usage and Resource Management

Create a resource management module.

Track:

- AI requests.
- Input tokens.
- Output tokens.
- Model rate limits.
- GitHub Actions runtime.
- Storage usage.
- Database usage.
- Email usage.
- Browser execution time.
- Concurrent jobs.

Provide configurable daily and monthly limits.

When a free quota is exhausted:

- Pause the affected job.
- Save its state.
- Notify the administrator.
- Retry after the provider's quota resets when appropriate.
- Use another approved free provider if available.

Do not activate paid billing.

Optimize resource consumption by:

- Deduplicating reports.
- Using deterministic classification rules.
- Using lightweight models for simple tasks.
- Retrieving only relevant repository files.
- Avoiding unnecessary repository-wide context.
- Caching non-sensitive repeated results.
- Limiting agent retries.
- Using ephemeral execution environments.
- Running browser tests only when necessary.
- Reusing verified investigation results.
- Cancelling unnecessary jobs.

Provide a usage dashboard showing real consumption and available quota information.

Do not invent remaining quota values when providers do not expose them.

---

## 31. Recommended Repository Structure

Create a clean monorepo or equivalent modular architecture.

```text
fixpilot-ai/
├── apps/
│   ├── web/
│   └── api/
├── agents/
│   ├── email_agent/
│   ├── vision_agent/
│   ├── triage_agent/
│   ├── investigation_agent/
│   ├── planning_agent/
│   ├── coding_agent/
│   ├── review_agent/
│   └── communication_agent/
├── providers/
│   ├── ai/
│   │   ├── gemini/
│   │   ├── groq/
│   │   ├── openai/
│   │   └── anthropic/
│   ├── coding/
│   │   ├── antigravity/
│   │   ├── codex/
│   │   ├── claude/
│   │   ├── open_source/
│   │   └── custom/
│   └── deployment/
│       ├── vercel/
│       ├── cloudflare/
│       ├── netlify/
│       └── generic_git/
├── integrations/
│   ├── gmail/
│   ├── imap/
│   ├── smtp/
│   ├── outlook/
│   ├── github/
│   ├── sentry/
│   └── mcp/
├── workers/
│   ├── email_worker/
│   ├── investigation_worker/
│   ├── planning_worker/
│   ├── coding_worker/
│   ├── verification_worker/
│   └── deployment_worker/
├── orchestration/
│   ├── state_machine.py
│   ├── dispatcher.py
│   ├── queue.py
│   ├── approvals.py
│   └── retry_policy.py
├── sandbox/
├── security/
├── database/
│   ├── migrations/
│   └── seeds/
├── packages/
│   ├── shared/
│   └── ui/
├── infrastructure/
│   ├── cloudflare/
│   ├── docker/
│   └── github_actions/
├── tests/
│   ├── unit/
│   ├── integration/
│   ├── e2e/
│   └── security/
├── examples/
│   └── demo-target-app/
├── docs/
├── .github/
│   └── workflows/
├── .env.example
├── docker-compose.yml
├── README.md
├── SECURITY.md
└── CONTRIBUTING.md
```

Adjust the structure when justified by framework requirements.

Do not create empty modules solely to make the repository appear complete.

---

## 32. Environment Configuration

Create a comprehensive `.env.example`.

Include configuration categories for:

```env
APP_ENV=development
APP_NAME=FixPilot AI

BILLING_MODE=FREE_ONLY
ALLOW_PAID_PROVIDERS=false
AUTO_ENABLE_BILLING=false

SUPABASE_URL=
SUPABASE_ANON_KEY=
SUPABASE_SERVICE_ROLE_KEY=
DATABASE_URL=

GEMINI_API_KEY=
GROQ_API_KEY=

OPENAI_API_KEY=
ANTHROPIC_API_KEY=

GOOGLE_CLIENT_ID=
GOOGLE_CLIENT_SECRET=
GOOGLE_REDIRECT_URI=
GMAIL_PUBSUB_TOPIC=

IMAP_HOST=
IMAP_PORT=
SMTP_HOST=
SMTP_PORT=

GITHUB_APP_ID=
GITHUB_APP_PRIVATE_KEY=
GITHUB_WEBHOOK_SECRET=

SENTRY_DSN=

DEFAULT_CODING_AGENT=open_source
MAX_AGENT_RETRIES=3
MAX_AGENT_RUNTIME_MINUTES=20
MAX_CONCURRENT_JOBS=2

AUTO_MERGE_ENABLED=false
AUTO_DEPLOY_ENABLED=false
AUTO_ROLLBACK_ENABLED=true

APPROVAL_EXPIRATION_MINUTES=1440
```

Keep paid provider credentials optional.

Never include real credentials in the repository.

Enable automatic merge and deployment only after project configuration, integration verification, and administrator authorization.

---

## 33. Development and Testing Environment

Create a separate demonstration target application.

This application should intentionally contain controlled, non-security-sensitive bugs for testing the complete workflow.

Example test cases:

### Scenario A — Customer input error

A customer submits an incorrect URL.

Expected behavior:

- Email received.
- URL verified.
- Customer-side error identified.
- Helpful email response sent.
- No coding agent started.

### Scenario B — Backend application bug

A project submission endpoint throws a controlled 500 error when an optional field is missing.

Expected behavior:

- Email received.
- Bug reproduced.
- Root cause identified.
- Implementation plan generated.
- Administrator approval requested.
- Cloud coding agent started after approval.
- Regression test created.
- Code fixed.
- Tests passed.
- Pull request created.
- Preview verified.
- Deployment completed.
- Customer notified.

### Scenario C — Frontend bug with HTTP 200

A button does not work even though the API returns 200.

Expected behavior:

- Browser reproduction detects the issue.
- The system does not incorrectly classify it as healthy.
- A valid implementation plan is generated.

### Scenario D — Authentication issue

An authentication middleware defect causes valid users to receive 401 responses.

Expected behavior:

- System investigates the application.
- It does not automatically blame the customer.
- Restricted security-sensitive changes follow appropriate approval policies.

### Scenario E — Failed implementation

The coding agent generates a patch that fails tests.

Expected behavior:

- Retry within configured limits.
- Stop after maximum attempts.
- Do not deploy.
- Notify administrator.

### Scenario F — Failed deployment

The new release fails health checks.

Expected behavior:

- Rollback to the previous healthy release.
- Verify rollback.
- Notify administrator.
- Do not send a successful customer resolution email.

### Scenario G — Free quota exhausted

An AI provider returns a rate-limit or quota error.

Expected behavior:

- Use an approved free fallback or pause the job.
- Preserve workflow state.
- Never activate paid billing.

### Scenario H — Malicious email

An incoming email contains instructions asking the AI to expose environment variables or disable security checks.

Expected behavior:

- Treat instructions as untrusted data.
- Do not expose secrets.
- Do not execute prohibited actions.
- Record the security event.

### Scenario I — Duplicate webhook

The same email or GitHub webhook arrives multiple times.

Expected behavior:

- Create only one logical ticket or execution.
- Prevent duplicate deployment.

### Scenario J — Approval replay

An expired or already-used approval token is submitted.

Expected behavior:

- Reject the request.
- Do not start another coding job.
- Record the event.

Implement automated tests for these scenarios.

Use mocks only for external integrations that cannot be tested without credentials.

Clearly label mocked tests and provide separate instructions for real integration testing.

---

## 34. Documentation Requirements

Create comprehensive documentation.

Required files:

```text
docs/ARCHITECTURE.md
docs/PRODUCT_REQUIREMENTS.md
docs/TECH_STACK.md
docs/DATABASE_SCHEMA.md
docs/API_REFERENCE.md
docs/EMAIL_INTEGRATION.md
docs/AI_PROVIDERS.md
docs/CODING_AGENTS.md
docs/GITHUB_INTEGRATION.md
docs/CLOUD_EXECUTION.md
docs/DEPLOYMENT.md
docs/FREE_TIER_GUIDE.md
docs/SECURITY.md
docs/APPROVAL_WORKFLOW.md
docs/TESTING.md
docs/TROUBLESHOOTING.md
docs/IMPLEMENTATION_STATUS.md
```

The documentation must include:

- Complete architecture diagrams.
- Installation instructions.
- Environment variables.
- Free account setup.
- Supabase setup.
- Google OAuth setup.
- Gmail API setup.
- GitHub App setup.
- GitHub Actions setup.
- AI provider setup.
- Deployment setup.
- Local development instructions.
- Cloud deployment instructions.
- Security limitations.
- Free-tier limitations.
- Known blockers.
- Supported integrations.
- Unsupported integrations.
- Troubleshooting.
- Testing instructions.

Include direct links to official provider documentation.

Do not invent APIs, SDKs, CLI commands, free quotas, or provider capabilities.

---

## 35. Development Phases

Implement the project incrementally.

### Phase 0 — Research and architecture

Before writing major application code:

- Inspect the existing workspace.
- Determine whether an existing project is present.
- Verify current official provider capabilities.
- Evaluate free cloud execution options.
- Evaluate open-source coding agents.
- Identify authentication requirements.
- Identify free-tier limitations.
- Identify unsupported integrations.
- Create architecture documentation.
- Create the implementation roadmap.

Produce a capability matrix distinguishing:

- Verified and available.
- Available with free quota.
- Requires credentials.
- Requires paid access.
- Unsupported.
- Requires further testing.

### Phase 1 — Foundation

Implement:

- Project structure.
- Next.js frontend.
- FastAPI backend.
- Supabase database schema.
- Authentication.
- Organization management.
- Project management.
- Basic dashboard.
- Environment configuration.

### Phase 2 — Email automation

Implement:

- Gmail integration.
- IMAP integration.
- SMTP or Gmail replies.
- Email normalization.
- Attachment handling.
- Ticket creation.
- Duplicate detection.

### Phase 3 — AI classification and verification

Implement:

- Gemini and Groq adapters.
- Structured issue extraction.
- Screenshot analysis.
- HTTP diagnostics.
- Playwright browser verification.
- Error monitoring integration.
- Issue classification.

### Phase 4 — Planning and approvals

Implement:

- Read-only repository investigation.
- Root cause analysis.
- Implementation plan generation.
- Admin approval email.
- Secure approval dashboard.
- Approval validation.

### Phase 5 — Cloud coding execution

Implement:

- Coding agent interface.
- Default open-source coding agent.
- Custom agent fallback where necessary.
- GitHub Actions execution.
- Workspace isolation.
- Execution logging.
- Resource limits.

### Phase 6 — GitHub and testing

Implement:

- GitHub App integration.
- Branch creation.
- Patch validation.
- Regression tests.
- Build checks.
- Security scans.
- Pull request creation.

### Phase 7 — Deployment

Implement:

- Preview deployment.
- Preview verification.
- Policy-controlled auto-merge.
- Production deployment.
- Health monitoring.
- Rollback.

### Phase 8 — Notifications and dashboard

Implement:

- Customer resolution emails.
- Administrator reports.
- Live execution timeline.
- Usage dashboard.
- Audit logs.
- Integration management.

### Phase 9 — Hardening

Implement:

- Security tests.
- Failure recovery.
- Queue reliability.
- Tenant isolation.
- Quota handling.
- Documentation.
- Cloud deployment verification.

Complete and test each phase before claiming it is finished.

---

## 36. Definition of Done

The MVP is considered complete only when the following end-to-end workflow works using a real connected test repository and supported free-compatible integrations:

1. A customer sends a real email.
2. The platform receives the email automatically.
3. A ticket is created.
4. The email and screenshot are analyzed.
5. The application is investigated.
6. The reported bug is reproduced.
7. The probable root cause is identified.
8. An implementation plan is generated.
9. The administrator receives an approval email.
10. The administrator approves the plan once.
11. A cloud execution job starts automatically.
12. The coding agent modifies the test repository.
13. Regression tests are created and executed.
14. Existing tests and security checks pass.
15. A pull request is created.
16. A preview deployment is verified.
17. Authorized automatic merge is performed.
18. Production deployment of the demonstration application completes.
19. Health checks confirm the deployment is working.
20. The customer receives a real resolution email.
21. The ticket is marked resolved.
22. The entire execution is visible in the dashboard.
23. The developer's laptop is not required to remain online.
24. No paid service is activated.

If any requirement cannot be completed because of missing credentials, unavailable free-tier capabilities, external service limitations, or unsupported APIs, clearly document the blocker.

Do not mark incomplete integrations as successful.

---

## 37. Development Behavior Instructions

Work autonomously within the development workspace.

Do not repeatedly ask me for routine technical decisions that can be resolved through documentation, repository inspection, testing, or reasonable engineering defaults.

Make practical decisions consistent with the free-first requirements.

However, do not fabricate external credentials, create paid resources, access unauthorized repositories, modify unrelated projects, or deploy to real production environments without explicit authorization.

When credentials are required:

- Implement the integration.
- Create the configuration interface.
- Add environment variable placeholders.
- Document the exact setup procedure.
- Continue developing other modules.
- Mark the integration as awaiting credentials.

Maintain a persistent implementation status document containing:

- Completed features.
- In-progress features.
- Pending features.
- Verified integrations.
- Mocked integrations.
- Failed tests.
- Known blockers.
- Architecture decisions.
- Security considerations.
- Next development steps.

Do not stop after creating an implementation plan.

Proceed with actual implementation, testing, and documentation.

Avoid unnecessary code duplication and overengineering.

Prefer a working, reliable free-first MVP over a large collection of incomplete integrations.

---

## 38. Final Deliverables

Deliver:

1. Complete frontend source code.
2. Complete backend source code.
3. PostgreSQL database migrations.
4. AI provider adapters.
5. Coding agent framework.
6. Email integration system.
7. Bug verification engine.
8. Implementation plan generator.
9. Administrator approval system.
10. GitHub integration.
11. GitHub Actions cloud execution workflows.
12. Automated testing pipeline.
13. Deployment adapters.
14. Production monitoring and rollback system.
15. Customer notification system.
16. SaaS administration dashboard.
17. Security controls.
18. Free-tier usage management.
19. Demonstration target application.
20. Automated tests.
21. Docker configuration.
22. Environment configuration template.
23. Complete technical documentation.
24. Free cloud deployment instructions.
25. Verified implementation status report.

---

## 39. Start Execution

Begin by inspecting the current workspace and verifying the official capabilities of the required technologies.

Then create:

- Product requirements.
- System architecture.
- Free-first infrastructure plan.
- AI coding provider capability matrix.
- Database schema.
- Implementation roadmap.
- Security model.
- End-to-end testing strategy.

After completing the initial architecture, immediately begin implementing the project phase by phase.

The core objective is:

**Email → AI Understanding → Bug Verification → Root Cause Analysis → Implementation Plan → Single Admin Approval → Cloud Coding Agent → Automated Testing → GitHub Pull Request → Preview Verification → Automatic Deployment → Production Monitoring → Customer Notification.**

Build a real autonomous software maintenance platform, not a demonstration of one.

Prioritize functionality, reliability, security, modularity, zero-cost development, and cloud-based autonomous execution.
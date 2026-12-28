-- FixPilot AI — Development Seed Data (Supabase PostgreSQL)
-- Uses deterministic UUIDs so repeated runs are safe.

INSERT INTO organizations (id, name, slug, admin_email, support_email, billing_mode)
VALUES (
    '11111111-1111-1111-1111-111111111111',
    'Hackers Unity (Demo Org)',
    'hackers-unity-demo',
    'admin@example.com',
    'support@example.com',
    'FREE_ONLY'
)
ON CONFLICT (slug) DO NOTHING;

INSERT INTO projects (id, organization_id, name, slug, production_domain, staging_domain, hosting_provider, framework, build_command, test_command, health_check_url)
VALUES (
    '22222222-2222-2222-2222-222222222222',
    '11111111-1111-1111-1111-111111111111',
    'Hackers Unity Portal',
    'hackers-unity-portal',
    'http://localhost:8081',
    'http://localhost:8081',
    'generic_git',
    'fastapi',
    'python -m py_compile main.py',
    'pytest',
    'http://localhost:8081/health'
)
ON CONFLICT (organization_id, slug) DO NOTHING;

INSERT INTO project_settings (project_id, preferred_coding_agent, allowed_directories, restricted_directories, auto_merge_enabled, auto_deploy_enabled, auto_rollback_enabled)
VALUES (
    '22222222-2222-2222-2222-222222222222',
    'custom',
    '["examples/demo-target-app", "src", "app", "tests"]'::jsonb,
    '[".git", ".env", "secrets"]'::jsonb,
    FALSE,
    FALSE,
    TRUE
)
ON CONFLICT (project_id) DO NOTHING;

INSERT INTO agent_providers (name, kind, is_free_tier, status, capabilities)
VALUES
    ('gemini', 'ai', TRUE, 'AWAITING_CREDENTIALS', '{"classification": true, "vision": true}'::jsonb),
    ('groq', 'ai', TRUE, 'AWAITING_CREDENTIALS', '{"classification": true, "vision": false}'::jsonb),
    ('openai', 'ai', FALSE, 'PAID_PROVIDER_DISABLED', '{"classification": true, "vision": true}'::jsonb),
    ('anthropic', 'ai', FALSE, 'PAID_PROVIDER_DISABLED', '{"classification": true, "vision": true}'::jsonb),
    ('custom', 'coding', TRUE, 'READY', '{"workspace_tools": true, "headless": true}'::jsonb),
    ('open_source', 'coding', TRUE, 'READY', '{"headless": true}'::jsonb),
    ('antigravity', 'coding', TRUE, 'AWAITING_CREDENTIALS', '{"sdk": "google-antigravity"}'::jsonb),
    ('codex', 'coding', FALSE, 'PAID_PROVIDER_DISABLED', '{"cli": "codex exec"}'::jsonb),
    ('claude', 'coding', FALSE, 'PAID_PROVIDER_DISABLED', '{"cli": "claude -p"}'::jsonb)
ON CONFLICT (name) DO NOTHING;

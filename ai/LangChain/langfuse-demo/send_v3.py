"""Send CoT sample traces to Langfuse v3 SDK."""
import time
from langfuse import Langfuse

lf = Langfuse(
    public_key="pk-lf-demo-key-001",
    secret_key="sk-lf-demo-key-001",
    host="http://localhost:3000",
)

# === Trace 1: Code Debugging Agent (4 turns) ===
print("Sending Trace 1: Code Debugging Agent...")
with lf.start_as_current_observation(
    name="Code Debugging: NPE in OrderService", as_type="span",
    metadata={"user_id": "user-dangqian", "session_id": "session-debug-001", "tags": ["debugging", "java", "P1"], "severity": "P1", "service": "order-service"},
) as root:
    # Turn 1: Plan
    with lf.start_as_current_observation(
        name="turn1: LLM Plan strategy", as_type="generation"
    ) as gen:
        gen.update(
            model="claude-sonnet-4-20250514",
            input="User reports: NullPointerException at OrderService.java:142 when processing bulk orders. Started after deploying v2.3.1.",
            output="Let me analyze systematically.\n\n**Step 1**: NPE at line 142 = null reference. Since v2.3.1, check what changed.\n**Step 2**: Read source around line 142.\n**Step 3**: Check deployment logs.\n\nStarting with source file.",
            usage_details={"input": 245, "output": 180},
            metadata={
                "turn": 1, "phase": "plan",
                "cot_steps": [
                    {"id": "s1", "type": "decompose", "content": "NPE at line 142 -> null reference after v2.3.1"},
                    {"id": "s2", "type": "hypothesis", "content": "Recent deployment introduced the bug"},
                    {"id": "s3", "type": "plan", "content": "Read source -> Check logs -> Reproduce", "depends_on": ["s1", "s2"]},
                ],
            },
        )
        time.sleep(2)

    # Turn 2: Read source + analyze
    with lf.start_as_current_observation(
        name="turn2: tool.read_file", as_type="tool"
    ) as tool:
        tool.update(
            input={"file": "OrderService.java", "lines": "130-160"},
            output="double discount = profile.getDiscountRate();  // NPE: profile is null when customer was deleted from cache",
            metadata={"tool": "read_file", "status": "success"},
        )
        time.sleep(0.8)

    with lf.start_as_current_observation(
        name="turn2: LLM Analyze source", as_type="generation"
    ) as gen:
        gen.update(
            model="claude-sonnet-4-20250514",
            input="Source shows profile.getDiscountRate() where profile = customerCache.get(...)",
            output="Found it. profile can be null when customer was deleted from cache. No null check.\n\nv2.3.1 likely changed cache eviction policy.",
            usage_details={"input": 520, "output": 150},
            metadata={
                "turn": 2, "phase": "analyze",
                "cot_steps": [
                    {"id": "s4", "type": "evidence", "content": "profile = customerCache.get() can return null", "depends_on": ["s1"]},
                    {"id": "s5", "type": "root_cause", "content": "No null check before profile.getDiscountRate()", "depends_on": ["s4"]},
                    {"id": "s6", "type": "hypothesis", "content": "v2.3.1 changed cache eviction -> deleted customers still have orders", "depends_on": ["s2", "s5"]},
                ],
            },
        )
        time.sleep(2)

    # Turn 3: Search code + correlate
    with lf.start_as_current_observation(
        name="turn3: tool.search_code", as_type="tool"
    ) as tool:
        tool.update(
            input={"query": "customerCache eviction policy", "since": "v2.3.0"},
            output="Commit abc1234: Optimize cache memory - add TTL-based eviction. Removed null-safe wrapper in get().",
            metadata={"tool": "search_code", "matches": 1},
        )
        time.sleep(1)

    with lf.start_as_current_observation(
        name="turn3: LLM Correlate change", as_type="generation"
    ) as gen:
        gen.update(
            model="claude-sonnet-4-20250514",
            input="Git log: v2.3.1 changed CustomerCache to TTL-based eviction, removed null-safe wrapper.",
            output="**Confirmed**: Commit abc1234 introduced:\n1. 24h TTL (customers get evicted)\n2. get() returns null instead of Optional\n\nDirect cause: removing Optional return type.\n\n**Fix**: Add null check + restore Optional.",
            usage_details={"input": 380, "output": 200},
            metadata={
                "turn": 3, "phase": "confirm",
                "cot_steps": [
                    {"id": "s7", "type": "evidence", "content": "v2.3.1: removed null-safe wrapper + added TTL eviction", "depends_on": ["s2"]},
                    {"id": "s8", "type": "verification", "content": "Root cause confirmed: s5 + s7 -> NPE when cache evicts", "depends_on": ["s5", "s7"]},
                ],
            },
        )
        time.sleep(1.8)

    # Turn 4: Final answer
    with lf.start_as_current_observation(
        name="turn4: LLM Synthesize fix", as_type="generation"
    ) as gen:
        gen.update(
            model="claude-sonnet-4-20250514",
            input="Analysis complete. Provide fix.",
            output="## Root Cause\nNPE at OrderService.java:142 caused by v2.3.1 (commit abc1234):\n1. CustomerCache 24h TTL\n2. get() returns null instead of Optional\n\n## Fix\n```java\nif (profile == null) {\n    profile = customerService.reloadProfile(order.getCustomerId());\n    customerCache.put(order.getCustomerId(), profile);\n}\n```\n\n## Long-term\nRestore Optional<CustomerProfile> return type.",
            usage_details={"input": 650, "output": 420},
            metadata={
                "turn": 4, "phase": "answer",
                "cot_steps": [
                    {"id": "s9", "type": "synthesis", "content": "Two-factor root cause: TTL eviction + null-return API", "depends_on": ["s6", "s8"]},
                    {"id": "s10", "type": "solution", "content": "Short: null check + reload. Long: restore Optional", "depends_on": ["s9"]},
                ],
            },
        )
        time.sleep(2)

print("  Trace 1 sent OK")

# === Trace 2: Research Agent (3 turns) ===
print("Sending Trace 2: Research Agent...")
with lf.start_as_current_observation(
    name="Research: Compare Vite vs Turbopack", as_type="span",
    metadata={"user_id": "user-dangqian", "session_id": "session-research-002", "tags": ["research", "frontend", "build-tools"], "task_type": "technical_comparison"},
) as root:
    with lf.start_as_current_observation(
        name="turn1: tool.web_search (Vite)", as_type="tool"
    ) as tool:
        tool.update(
            input={"query": "vite monorepo performance benchmark 2025"},
            output="Vite 6.x: Rolldown-based. Monorepo: manual config for cross-package HMR. Build: ~45s cold, ~8s warm.",
            metadata={"tool": "web_search", "results": 5},
        )
        time.sleep(1)

    with lf.start_as_current_observation(
        name="turn1: LLM Process Vite results", as_type="generation"
    ) as gen:
        gen.update(
            model="claude-sonnet-4-20250514",
            input="Vite search results for monorepo",
            output="Vite promising for DX but monorepo story still maturing. Cross-package dependency resolution requires manual config.",
            usage_details={"input": 310, "output": 95},
            metadata={
                "turn": 1,
                "cot_steps": [
                    {"id": "r1", "type": "gather", "content": "Vite: fast dev, but monorepo config is manual"},
                    {"id": "r2", "type": "question", "content": "How does Turbopack compare?", "depends_on": ["r1"]},
                ],
            },
        )
        time.sleep(1)

    with lf.start_as_current_observation(
        name="turn2: tool.web_search (Turbopack)", as_type="tool"
    ) as tool:
        tool.update(
            input={"query": "turbopack monorepo next.js performance 2025"},
            output="Turbopack: Rust-based incremental bundler. Native Turborepo integration. Build: ~12s cold, ~2s warm. Next.js only.",
            metadata={"tool": "web_search", "results": 4},
        )
        time.sleep(1)

    with lf.start_as_current_observation(
        name="turn2: LLM Process Turbo results", as_type="generation"
    ) as gen:
        gen.update(
            model="claude-sonnet-4-20250514",
            input="Turbopack search results",
            output="Turbopack significantly faster (12s vs 45s cold) but tightly coupled to Next.js. Our stack includes Vue.\n\n**Trade-off**: Speed vs flexibility.",
            usage_details={"input": 280, "output": 110},
            metadata={
                "turn": 2,
                "cot_steps": [
                    {"id": "r3", "type": "gather", "content": "Turbopack: blazing fast, native monorepo, but Next.js-coupled"},
                    {"id": "r4", "type": "conflict", "content": "Vite=flexible but slower; Turbopack=fast but rigid", "depends_on": ["r1", "r3"]},
                ],
            },
        )
        time.sleep(1.5)

    with lf.start_as_current_observation(
        name="turn3: LLM Final comparison", as_type="generation"
    ) as gen:
        gen.update(
            model="claude-sonnet-4-20250514",
            input="Compare Vite and Turbopack for monorepo migration",
            output="## Recommendation: Hybrid approach\n\n| Criterion | Vite | Turbopack | Winner |\n|---|---|---|---|\n| Dev speed | 8s warm | 2s warm | Turbopack |\n| Monorepo | Manual | Native | Turbopack |\n| Frameworks | Vue/React/Svelte | Next.js only | Vite |\n| Plugins | 800+ | Limited | Vite |\n\n**Decision**: Turbopack for Next.js (60%), Vite for Vue/Svelte. Incremental migration.",
            usage_details={"input": 580, "output": 350},
            metadata={
                "turn": 3, "phase": "conclude",
                "cot_steps": [
                    {"id": "r5", "type": "resolution", "content": "Hybrid: Turbopack for Next.js (60%), Vite for Vue/Svelte", "depends_on": ["r4"]},
                    {"id": "r6", "type": "plan", "content": "Incremental migration, no big-bang", "depends_on": ["r5"]},
                ],
            },
        )
        time.sleep(2.5)

print("  Trace 2 sent OK")

lf.flush()
print("\nAll traces flushed!")
print("Open http://localhost:3000")
print("Login: demo@local.dev / demo1234")

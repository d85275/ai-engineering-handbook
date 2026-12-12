# Lesson 4 draft material — Control and safety

Raw text moved out of Lesson 1 (version 1.0.2, commit `df4478b`) on 12 December 2026. Not published and not yet reviewed. Reuse it under the Lesson 4 contract in [CURRICULUM.md](../CURRICULUM.md), check its sources again, then delete this file. Headings and cross-references are unchanged.

## 7. Capabilities and controls

| Mechanism | Role | Example |
|---|---|---|
| Instructions | Guidance interpreted by the model | Follow the repository's layering conventions |
| Tools | Actions available to the model | Read, edit or run a command |
| Skills | Reusable task knowledge or procedures | Review a database migration |
| MCP | Interface for connecting to external capabilities | Retrieve an issue tracker ticket |
| Permissions | Declarative tool authorisation policy | Request approval for a remote push |
| Hooks | Handlers triggered by runtime events | Validate a requested commit |
| Sandbox | Enforced execution boundaries | Restrict filesystem or network access |
| Tests | Evidence that behaviour matches expectations | Verify a regression fix |

Sources: [Agent Skills](https://www.anthropic.com/research/equipping-agents-for-the-real-world-with-agent-skills), [MCP specification](https://modelcontextprotocol.io/specification), [permissions](https://code.claude.com/docs/en/permissions), [hooks](https://code.claude.com/docs/en/hooks), [sandboxing](https://code.claude.com/docs/en/sandboxing). Tool-specific details belong in later lessons.

## 8. Hooks versus permissions

When the runtime processes a valid tool request, it invokes applicable hooks for supported events. The model does not have to remember to call a hook. Requests rejected during validation may never reach PreToolUse. Think of a hook as an interceptor or lifecycle callback. Permissions answer whether a tool operation is authorised; hooks can inspect runtime state, automate work or influence the permission decision.

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash",
        "hooks": [
          {
            "type": "command",
            "command": "python3 guard.py"
          }
        ]
      }
    ]
  }
}
```

In this Claude Code settings example, a valid Bash request reaching PreToolUse triggers the registered handler before the command runs. Command hooks receive JSON event data on standard input. The handler can inspect tool arguments and return a supported decision (for example, ask or deny), or return no decision and leave the normal authorisation flow to continue. The matcher identifies which tool requests are relevant. See [PreToolUse](https://code.claude.com/docs/en/hooks#pretooluse). The example assumes guard.py exists; it is not a runnable security policy.

**Conceptual tool authorisation and execution**

```mermaid
flowchart TD
 A[Model requests Bash tool] --> V{Valid tool request?}
 V -->|No| N[Return rejection]
 V -->|Yes| B[Run matching PreToolUse handlers]
 B --> C{Resolve hook decisions and permission policy}
 C -->|Approval required| Q{User approves?}
 Q -->|Yes| D[Execute authorised tool]
 Q -->|No| N
 C -->|Denied| N
 C -->|Authorised| D
 D --> F{Tool execution outcome}
 F -->|Success| P[Applicable PostToolUse hooks]
 F -->|Failure| X[Applicable PostToolUseFailure hooks]
 P --> G[Return result and continue agent loop]
 X --> G
 N --> G
```

This is a simplified teaching diagram. Actual event ordering and permission decisions depend on the runtime, settings and request. A tool failure event is different from a request rejected before execution; an ordinary test failure may be reported in command output and must still be interpreted. See the [hook lifecycle and failure event documentation](https://code.claude.com/docs/en/hooks).

Example policy: allow ordinary Git inspection, require approval for remote pushes, and reject pushes to protected branches. A dynamic hook can inspect the destination and test state, but command-text matching alone is not a security boundary. Use server-side branch protection for critical remote restrictions. A command executed directly by a hook runs under the hook's execution privileges rather than the agent's ordinary tool permission path. Treat hook code as trusted software. [Sources: hook reference](https://code.claude.com/docs/en/hooks) and [GitHub protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches).

## Exercise and questions

Configure a harmless PreToolUse handler that logs the tool name (not sensitive arguments), then confirm that the runtime invokes it without a model instruction. Consult the installed runtime's documentation before configuring hooks.

- Should an automatic commit be triggered by every file edit? No; an edit is not evidence of completion.
- Which mechanism should enforce a protected remote branch? Enforce it on the server, with local permissions and validation as additional controls.

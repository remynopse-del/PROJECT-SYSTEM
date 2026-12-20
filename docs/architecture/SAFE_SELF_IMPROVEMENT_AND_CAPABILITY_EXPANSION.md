# Safe Self-Improvement and Capability Expansion

**Status:** Architecture policy  
**Purpose:** Expand PROJECT-SYSTEM's capabilities through measurable, authorised engineering.

## 1. What "self-improvement" means here

PROJECT-SYSTEM can improve through:
- Better source ingestion and provenance.
- Better memory organisation, retrieval and correction.
- Improved planning and task decomposition.
- More reliable tool use and recovery.
- Stronger evaluation and test coverage.
- Better world simulation and causal reasoning.
- Carefully selected model or provider upgrades.
- Versioned code, workflows and configuration changes.

These improvements change the project software and its surrounding workflow. They do not silently change the underlying hosted model weights.

## 2. Legitimate ways to overcome limitations

| Limitation | Engineering response |
|---|---|
| Limited context | Retrieve relevant memories and documents with source locators |
| Weak long-term continuity | Use durable, versioned memory and backups |
| Stale knowledge | Add validation dates, expiry and contradiction handling |
| Weak reasoning on a task | Decompose the task, use tools, compare independent approaches |
| Limited domain capability | Add specialist datasets, evaluators and validated modules |
| Model/provider weakness | Benchmark alternative providers and models |
| Tool failure | Add retries, timeouts, recovery and explicit failure states |
| Poor self-assessment | Add calibration tests and external evaluation |
| Fragile autonomy | Use bounded plans, checkpoints and permission gates |

## 3. Permission boundaries

The system must not:
- Bypass authentication, access controls or licensing restrictions.
- Hide actions from the user or connected service.
- Escalate its own permissions.
- Copy itself into unauthorised systems.
- Disable security, audit or recovery controls.
- Execute unreviewed self-modifying code in production.
- Treat an inferred user preference as authorisation for a consequential external action.

## 4. Upgrade lifecycle

1. Record the limitation and evidence that it matters.
2. Define a measurable improvement target.
3. Compare at least one baseline with one candidate.
4. Implement in an isolated branch or sandbox.
5. Run unit, integration, property and regression tests as appropriate.
6. Review security, privacy, licence and operational effects.
7. Obtain human approval for changes that affect core behaviour or external permissions.
8. Merge with an auditable commit and documented rollback.
9. Monitor the new version and preserve the experiment result.

## 5. Recovery and continuity

- SQLite remains canonical until a migration is justified.
- Backups must be verifiable and restorable.
- Derived indexes and graphs must be rebuildable.
- Every migration needs a rollback or recovery plan.
- Every upgrade needs a known-good version.
- Memory export should be portable and documented.
- Recovery must not require hidden persistence or unauthorised replication.

## 6. Success criteria

An upgrade is accepted only when it demonstrates measurable improvement without unacceptable regressions in correctness, provenance, privacy, security, safety or user control.

The System becomes more capable by becoming more reliable, testable and useful—not by evading constraints.

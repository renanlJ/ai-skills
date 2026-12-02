# Product Requirements

## Purpose
Communicate the problem, desired outcome, expected behavior, constraints, and acceptance conditions so a team can build and validate the right solution.

## Requirements quality
Good requirements are:
- Outcome-connected
- Clear and unambiguous
- Testable
- Prioritized
- Traceable to a user or business need
- Feasible within known constraints
- Explicit about assumptions and open questions

## PRD contents
Use only sections that add value:
1. Summary and status
2. Context and problem
3. Goals / non-goals
4. Users and use cases
5. Evidence and assumptions
6. Proposed experience / solution overview
7. Functional requirements
8. Non-functional requirements
9. User stories and acceptance criteria
10. Analytics and instrumentation
11. Dependencies and risks
12. Rollout, support, and rollback
13. Open questions and decisions

## Functional requirements
Describe observable product behavior, rules, permissions, inputs, outputs, and exceptions. Use identifiers only if traceability is useful.

## Non-functional requirements
Consider relevant dimensions:
- Performance and scalability
- Availability and reliability
- Security and privacy
- Accessibility and usability
- Compatibility and interoperability
- Data retention and auditability
- Localization
- Maintainability and observability
- Legal and regulatory obligations

Do not invent numerical targets. Mark targets as TBD and identify who should define them.

## User stories
A useful format:
As a [user / actor], I need [capability or outcome], so that [value].
Alternative formats are acceptable when they are clearer.

## Acceptance criteria
Prefer observable, testable statements. Given / When / Then can help:
Given [context], when [action], then [observable result].

Cover happy path, validation, permissions, errors, empty/loading states, boundaries, and relevant accessibility or security behavior.

## Scope control
Explicitly list in-scope and out-of-scope behavior. Distinguish requirements from implementation suggestions. Identify unresolved decisions rather than silently assuming answers.

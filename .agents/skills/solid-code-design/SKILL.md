---
name: solid-code-design
description: Use when designing, writing, reviewing, or refactoring code with emphasis on SOLID principles, maintainability, dependency boundaries, testability, and avoiding over-engineering.
---

# SOLID Code Design

Use this skill when code structure matters: new services, refactors, domain logic, abstractions, serializers, calculators, importers, exporters, or any change where responsibilities and dependencies can drift.

## Principles

- Single Responsibility: keep each class, function, serializer, importer, exporter, or calculator focused on one reason to change.
- Open/Closed: extend behavior through existing extension points when the codebase already has them, but avoid speculative abstraction.
- Liskov Substitution: subclasses and strategy implementations must preserve the expectations of their base classes and callers.
- Interface Segregation: keep APIs narrow; do not force callers to depend on methods or fields they do not need.
- Dependency Inversion: depend on stable boundaries and injected collaborators where useful, especially for external services, caches, brokers, and data providers.

## Local Design Guidance

- Prefer existing project patterns before introducing a new architecture.
- Keep domain calculations separate from HTTP, serializer, task, and export formatting concerns.
- Do not hide financial behavior behind generic abstractions that make formulas harder to audit.
- Use small helper functions or classes only when they remove real duplication or clarify a domain boundary.
- Keep Django models focused on persistence and simple domain behavior; put orchestration in analyzers, services, calculators, importers, or tasks when that matches local patterns.
- Avoid circular imports and broad module dependencies.
- Preserve readable names for financial concepts; do not compress domain language into vague generic names.

## Review Checklist

- Identify the responsibility of each changed class/function in one sentence.
- Check whether new parameters, flags, or conditionals indicate a missing strategy or helper.
- Check whether a new abstraction has at least one real current use, not only a future possibility.
- Check whether tests can exercise the behavior without excessive database, cache, or network setup.
- Check whether error handling belongs near input validation, domain logic, or integration boundaries.
- Check whether the change keeps public API behavior stable unless the user explicitly asked to change it.

## Testing

- Add focused tests around behavior, not implementation details.
- For refactors, prefer characterization tests or existing snapshot/API tests to prove behavior stayed stable.
- When replacing conditionals with polymorphism or strategy mappings, test the mapping and at least one representative implementation.

## Output Expectations

- Explain the design tradeoff briefly when introducing an abstraction.
- Mention any intentional SOLID compromise when the existing codebase pattern or performance requirement makes it reasonable.
- Keep refactors scoped to the requested change unless the user asks for broader cleanup.

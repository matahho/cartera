---
name: cartera-coding-conventions
description: Use when writing, reviewing, or refactoring Cartera Core code to follow project coding conventions for type hints, naming, method purity, and side-effect signaling.
---

# Cartera Coding Conventions

Use this skill when editing production code, tests, serializers, importers, exporters, analyzers, services, tasks, or models in this project.

## Type Hints

- Avoid type hints when possible.
- Only use type hints when they are needed for Swagger/schema return types in serializers.
- When touching existing code that already has type hints, do not expand type-hint usage unless it is required for serializer/schema output.
- Prefer readable implementation and clear tests over type annotations.

## Names

- Use clear and concise variable, method, and class names.
- Prefer domain language that matches the project: portfolio, broker, security, action, NAV, AUM, TWRR, MWRR, commission, receivable, exporter, importer.
- Avoid vague names such as `data`, `obj`, `result`, or `item` when a precise domain name is obvious.
- Avoid overly long names that repeat context already provided by the class or module.

## Purity And Side Effects

- Prefer pure methods in the functional-programming sense: a method should not mutate its inputs.
- If mutation is necessary, make it explicit in the method name by including `with_side_effect`.
- Treat these as side effects:
  - Mutating an argument passed into the method.
  - Mutating shared mutable state.
  - Saving, deleting, or updating database records.
  - Writing files or external outputs.
  - Pushing to queues, caches, Redis, or external services.
- Do not use `with_side_effect` for simple object construction or returning a new changed value without mutating inputs.

## Review Checklist

- Are new type hints avoided unless required for Swagger/schema serializer behavior?
- Are variable and method names clear without being noisy?
- Does the method mutate any input? If yes, can it return a new value instead?
- If mutation is necessary, does the method name include `with_side_effect`?
- Are database writes and external effects obvious from the method name, class responsibility, or call site?
- Does the code preserve existing project patterns while applying these conventions?

## Output Expectations

- Mention any intentional side effect introduced by the change.
- If a method mutates input without `with_side_effect`, either rename it or explain why no rename was made.
- Keep convention-driven refactors scoped to the files involved in the requested task.

# Progressive Python Learning Curriculum

**Purpose:** Build practical Python fluency through explanation, exercises, tests and project applications. This is a curriculum and tracking template, not a claim that exercises have already been completed.

## How to use each lesson

Each lesson must contain:
- Concept and why it matters.
- Small runnable example written from scratch.
- At least three exercises: basic, applied and edge-case.
- Tests that demonstrate expected behaviour.
- A debugging challenge with an intentional defect.
- A short explanation in the learner's own words.
- A PROJECT-SYSTEM application candidate.
- Sources and version/date checked.

Do not move forward merely because code runs once. Move forward when the learner can explain it, modify it and test its boundaries.

## Level 1 — Foundations

1. Python installation, interpreter, REPL, scripts and virtual environments.
2. Variables, values, expressions, operators and truthiness.
3. Strings, numbers, booleans, None and conversion.
4. Lists, tuples, dictionaries and sets.
5. Conditions, loops, iteration and comprehensions.
6. Functions, parameters, return values, scope and docstrings.
7. Exceptions, validation and useful error messages.
8. Reading/writing files, paths, JSON and CSV.
9. Modules, imports and package layout.
10. Debugging tracebacks and using a debugger.

**Project exercises:** CLI argument parser; JSON save/load; validated claim record; source-catalogue search utility.

## Level 2 — Intermediate Python

11. Classes, instances, composition and dataclasses.
12. Iterators, generators and lazy processing.
13. Context managers and resource cleanup.
14. Type hints, unions, generics and protocols.
15. Enums, immutable data and value objects.
16. Logging and structured diagnostics.
17. Standard library: pathlib, collections, itertools, functools, datetime, sqlite3, hashlib and argparse.
18. Unit testing with pytest and fixtures.
19. Mocking external boundaries without over-mocking.
20. Packaging, pyproject.toml and editable installs.

**Project exercises:** a typed source registry; SQLite repository with transaction tests; parser with explicit error types; portable backup/restore command.

## Level 3 — Advanced Python

21. Decorators and descriptors.
22. Async programming, tasks, cancellation and timeouts.
23. Threads, processes and concurrency trade-offs.
24. Memory profiling and object lifetime.
25. Performance profiling and algorithmic complexity.
26. Protocol-oriented design and dependency injection.
27. Serialization, schema evolution and migrations.
28. Plugin architecture and optional dependencies.
29. Security boundaries, untrusted input and safe subprocess use.
30. Packaging and publishing a reusable library.

**Project exercises:** resilient async catalogue adapter; bounded worker queue; versioned event schema; optional semantic-search adapter.

## Level 4 — Computer science and engineering

31. Big-O and data structure selection.
32. Search, sorting, trees, graphs and shortest paths.
33. State machines, parsing and formal invariants.
34. Relational databases, indexes, transactions and query plans.
35. HTTP, APIs, retries, rate limits and idempotency.
36. Distributed systems and failure models.
37. Software architecture and domain boundaries.
38. Secure coding and threat modelling.
39. Observability and production diagnostics.
40. Design reviews and technical decision records.

**Project exercises:** graph traversal over claims; idempotent ingestion; workflow recovery after interruption; database migration and rollback test.

## Level 5 — Quality and specialist skills

41. Property-based testing with Hypothesis.
42. Stateful model-based testing.
43. Mutation testing and test-suite sensitivity.
44. Static analysis and type-checker configuration.
45. Coverage interpretation and risk-based test selection.
46. Fuzzing parsers and file intake.
47. Reproducible benchmarks and profiling.
48. CI matrices and release automation.
49. Dependency and supply-chain security.
50. Code review and upstream contribution.

## Assessment

For each topic record:
- Can explain the concept without copying the source.
- Can write a minimal implementation unaided.
- Can identify at least two failure modes.
- Can test ordinary, boundary and invalid inputs.
- Can debug a broken example.
- Can explain trade-offs and when not to use the technique.
- Has completed one project application or documented why it is not applicable.

## Learning record template

| Field | Entry |
|---|---|
| Lesson | |
| Date and Python version | |
| Primary source | |
| Exercise repository/commit | |
| Tests and command | |
| What was learned | |
| Failure found and fix | |
| Remaining uncertainty | |
| Project application | |
| Review status | Not started / in progress / reviewed |

## Learning resources

- Official tutorial: https://docs.python.org/3/tutorial/
- Python HOWTOs: https://docs.python.org/3/howto/
- Python standard library: https://docs.python.org/3/library/
- Python typing: https://typing.python.org/
- Exercism Python track: https://exercism.org/tracks/python
- The Algorithms Python: https://github.com/TheAlgorithms/Python
- Effective Python (book): https://effectivepython.com/
- Fluent Python (book): https://www.oreilly.com/library/view/fluent-python-2nd/9781492056348/
- Architecture Patterns with Python: https://www.cosmicpython.com/
- Hypothesis tutorial: https://github.com/rsokl/testing-tutorial

Use books and community materials as secondary explanations; validate API and language details against primary documentation.

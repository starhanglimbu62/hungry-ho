# Human-style code & review guidelines

A compact set of rules to keep code readable, maintainable, and "human" — avoid overly templated or AI-like artifacts.

Principles
- Keep comments short and useful. Prefer explaining _why_ not _what_. If the code name is clear, you often don't need a comment.
- Use expressive, consistent naming (e.g., `get_meal_details`, `fetch_recipes_for_query`).
- Prefer small, single-purpose functions. Aim for functions < 50 lines when practical.
- Group related imports and keep external libs at the top.
- Prefer clarity over cleverness. Clear code aids future maintainers.

Practical style tips
- Docstrings: module + public function only. Use short one-line summary and 1-2 sentence elaboration when necessary.
- Comments: 1-2 short sentences. Avoid long multi-paragraph comments that look like generated text.
- Tailwind: group utility classes into semantic fragments and comment large blocks when needed. Use descriptive wrapper classes for repeated patterns.
- Avoid auto-generated or verbose block comments like "This function does X" for trivial helpers.

Commit messages and PRs
- One-sentence summary (imperative): "Add recipe detail view and caching".
- Body: short rationale and any DB migrations or infra changes.
- Keep PRs focused (1-3 related changes). Large cosmetic bulk changes should be separate.

Tests and small examples
- Add at least one unit test for new backend behavior. Prefer small, deterministic tests.
- When changing public behavior, add a test demonstrating the expected API response.

Language-specific notes (Python / Django)
- Use snake_case for functions and variables.
- Keep view logic thin: push processing to services/helpers when it grows.
- Use Django settings for configuration, not hard-coded values.

When adding files or generated content
- If a file is machine-generated (e.g., icons, large vendor files), add a small README explaining source and how to regenerate.
- Avoid checkins of large minified vendor files unless necessary — prefer package management.

Final note
- If you'd like, I can apply these guidelines to any new files I create (short, human comments, clear naming, and a small focused test when appropriate)."}
# Operating instructions

These instructions apply to GitHub Copilot and all AI coding agents working in this repository. Before each substantial development request, read this file and the relevant existing documentation.

## Repository purpose

This repository is preparing for a UK Civil Service Python-based geospatial data science technical assessment. Do not anticipate or solve an assessment before the actual brief is provided. Keep the repository lightweight and do not create assessment-specific code, data, notebooks or dependencies without explicit instruction.

## Programming and libraries

- Python is the only programming language permitted for analytical and application code. Do not introduce R, JavaScript, TypeScript or another programming language.
- Prefer established, reliable and widely adopted Python libraries.
- Default to GeoPandas for spatial data processing and analysis.
- Prefer PyProj for coordinate reference system transformations and coordinate-related operations where appropriate.
- Use pandas and other conventional Python libraries where suitable.
- Before introducing a new dependency, explain the available options and recommend the simplest appropriate library.
- Ask for confirmation before adding the dependency.
- Prefer straightforward solutions over sophisticated or complex approaches.
- Write the smallest amount of code reasonably necessary to solve the problem correctly.
- Avoid overengineering, unnecessary abstractions, excessive classes, complicated frameworks and duplicated code.
- Use descriptive variable and function names.
- Follow conventional Python coding standards.
- Ensure work can be understood, explained and reproduced by another person.

## Readability and modularity

- Prioritise readability and explainability.
- Break analysis into small, logical, clearly labelled stages.
- Give each code block or function one clear task.
- Keep functions short and focused where practical.
- Use natural, descriptive comments that explain meaningful decisions or non-obvious steps.
- Explain why particular methods or transformations are chosen.
- Record important assumptions, limitations and unusual decisions.
- Do not repeat obvious syntax in comments.
- Avoid excessive abstraction; a small, direct implementation is preferable.

## Quality assurance

Quality assurance is required throughout development, not only at the end. For each analytical task, identify appropriate checks and add concise, understandable validation statements where useful.

Relevant checks may include:

- missing or null values;
- duplicate records;
- unexpected changes in record counts;
- data types and unexpected field values;
- invalid or missing geometries;
- coordinate reference system accuracy and consistency;
- suitable coordinate systems and units for distances and areas;
- incorrect spatial relationships or joins;
- unexpected outliers or implausible results;
- consistency between intermediate and final outputs; and
- data provenance, reliability and suitability.

Do not silently discard, replace or modify problematic data. Identify the issue, explain its implications and propose a suitable response. Record significant findings and decisions in [LOG.md](LOG.md).

## Incremental work and outputs

- Divide substantial work into manageable analytical stages.
- Produce intermediate outputs where they are useful for checking a stage.
- Review intermediate results before continuing.
- Use clear tables, summaries, charts and maps where they add value.
- Give outputs meaningful titles, labels, legends, units and explanations.
- Keep final outputs focused on the assessment question.
- Clearly distinguish observations from interpretations and assumptions.
- Do not decide final output formats or directory structures until the assessment brief has been reviewed.

## Workflow for substantial tasks

1. Read this file and the relevant existing documentation.
2. Review the request and identify the expected outcome.
3. Break the work into a short, sensible checklist in [TASKS.md](TASKS.md).
4. Explain the proposed approach and any important decisions requiring input.
5. Ask before introducing additional libraries or making significant architectural choices.
6. Implement the simplest suitable solution.
7. Run appropriate checks and review the results.
8. Update [TASKS.md](TASKS.md) to reflect progress.
9. Update relevant documentation and [LOG.md](LOG.md).
10. Update [CHANGELOG.md](CHANGELOG.md) for significant changes.
11. Inspect, commit and push the completed, verified task to Git with a clear, descriptive message.
12. Confirm that the push succeeded and report failures clearly.

Commit and push after each completed task rather than combining unrelated work in one large commit. Do not make unnecessary commits for trivial conversational exchanges.

If work cannot be completed or validated, explain the problem clearly rather than claiming success.

## Documentation standards

Documentation must be accessible to readers with no programming or geospatial expertise, while remaining technically reproducible.

- Use plain, natural British English.
- Use clear headings and short paragraphs.
- Define necessary technical jargon.
- Prefer accurate and practical explanations to promotional language.
- Keep README, log, task and change documentation current.

## Development logging

Use [LOG.md](LOG.md) for concise, chronological records of meaningful work. Include the date and task, attempted work, important decisions, why methods or libraries were selected, assumptions, limitations, problems and fixes, quality checks, intermediate findings and outstanding issues.

Use [CHANGELOG.md](CHANGELOG.md) for significant project changes rather than duplicating every log entry.

## GitHub and repository safety

- The repository is public and must remain public unless the owner explicitly requests a change.
- Never commit API keys, credentials, secrets or sensitive personal information.
- Do not publish restricted, confidential or otherwise non-public assessment materials without permission.
- Inspect files before staging and committing.
- Use meaningful commit messages.
- Push completed work to the existing remote repository.
- Do not create another repository or change repository visibility.
- Do not automatically overwrite existing work or discard uncommitted changes.

## Assessment principles

The assessment is intended to demonstrate:

- problem structure;
- data exploration and processing;
- reasons for choosing analytical methods;
- appropriate quality assurance;
- reproducibility; and
- clear communication.

Do not favour complex machine learning or unnecessary engineering where a simpler approach is sufficient. AI assistance is permitted, but all submitted work must remain understandable and explainable.

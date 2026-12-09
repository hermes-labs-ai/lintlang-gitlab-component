# LintLang GitLab CI/CD component

Run the released LintLang static scanner on agent instructions or tool definitions and publish GitLab Code Quality findings. The scanner makes no model or network calls during analysis. Installing its image and PyPI package requires network access.

## Components

### `code-quality`

Add this include to your project's `.gitlab-ci.yml`, preserving existing jobs and stages:

```yaml
include:
  - component: gitlab.com/rbosch1/lintlang-ci/code-quality@1.0.0
    inputs:
      path: AGENTS.md
      fail-on: fail
      lintlang-version: "0.9.0"
```

The component runs on merge request pipelines and the default branch. It does not automatically run on release tags or arbitrary feature-branch pushes. Its default stage is `test`; include that stage in your pipeline or set `stage` to one of your existing stages. `path` is one literal file or directory relative to the checkout. Variables in that input are not expanded.

| Input | Default | Meaning |
| --- | --- | --- |
| `path` | `AGENTS.md` | File or directory to scan. |
| `fail-on` | `fail` | `fail` blocks HIGH/CRITICAL findings; `review` also blocks MEDIUM; `none` reports findings without a severity gate. Input errors still fail. |
| `lintlang-version` | `0.9.0` | Exact stable PyPI scanner version, as `X.Y.Z`; requires 0.8.0 or later. |
| `baseline` | empty | Optional reviewed baseline file. Only new findings affect the verdict. |
| `job-name` | `lintlang-code-quality` | Unique job name; change it when including the component more than once. |
| `stage` | `test` | An existing pipeline stage. |
| `image` | `python:3.11-slim` | Image supplying Python 3.10+ and pip. |

The job retains `gl-code-quality-report.json` and `lintlang-full.json` even when a gate fails. Code Quality renders findings separately from the job's pass/fail status. Reports can include paths and source evidence; apply your project's normal artifact access and retention rules. No access token, model key, custom runner or privileged container is required by this component.

For advisory findings, set `fail-on: none`. Missing, unreadable or malformed inputs remain errors. A clean report means covered static checks found no issue; it does not establish runtime behavior or production safety. Review an existing backlog before adopting a stricter [baseline gate](https://lintlang.ai/docs/baselines).

## Version and source

Component **1.0.0** defaults to scanner **0.9.0**. These are separate version numbers. [SOURCE](SOURCE) binds the byte-identical template, Apache-2.0 license and synthetic fixtures to public GitHub commit `03aff0af993c431eb8cfcccf37abf82f6120992c`.

[Template source](https://github.com/hermes-labs-ai/lintlang/blob/03aff0af993c431eb8cfcccf37abf82f6120992c/templates/code-quality.yml) · [GitLab setup and report limits](https://github.com/hermes-labs-ai/lintlang/blob/03aff0af993c431eb8cfcccf37abf82f6120992c/docs/gitlab.md) · [Product documentation](https://lintlang.ai/) · [Report an issue](https://github.com/hermes-labs-ai/lintlang/issues)

## Maintainer checks and releases

The native pipeline includes this project's component at its exact commit, scans clean and deliberately bad synthetic fixtures, and checks both report formats. Self-test job rules deliberately run on branches and tags; this changes only the test harness, not the component's consumer rules. Namespaced fixture artifacts avoid collisions when the verification job downloads both jobs' outputs. The source check verifies the selected files against their immutable public GitHub origin.

To publish a Catalog version, the project must be public, have a description, and have its Owner enable **CI/CD Catalog project**. After a successful default-branch pipeline, create the protected SemVer tag `1.0.0`. The tag pipeline reruns the checks and uses GitLab's native `release` keyword with the built-in `CI_JOB_TOKEN`. No PAT or release API script is used. A repository, tag or successful local check alone does not prove a live Catalog entry.

Maintained by Hermes Labs. This packaging and test harness were prepared with AI assistance. Licensed under [Apache-2.0](LICENSE).

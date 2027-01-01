# LintLang GitLab CI/CD component

Run the released LintLang static scanner on agent instructions or tool definitions and publish GitLab Code Quality findings. The scanner makes no model or network calls during analysis. Installing its image and PyPI package requires network access.

## Components

### `code-quality`

Add this include to your project's `.gitlab-ci.yml`, preserving existing jobs and stages:

```yaml
include:
  - component: gitlab.com/rbosch1/lintlang-ci/code-quality@1.0.1
    inputs:
      path: AGENTS.md
      fail-on: fail
      lintlang-version: "1.0.1"
```

The component and scanner have separate versions. Keep the explicit scanner pin to run LintLang 1.0.1. Omitting it selects 0.10.0 on this component.

For example, under the heading `## If the service times out`, the instruction `Retry until success.` now blocks this job with H2. Set a limit such as `Retry at most twice, then report the error.` to clear the finding. When upgrading, compare both reports on the same revision before enforcing a gate. Set `fail-on: none` for the comparison.

The component runs on merge request pipelines and the default branch. It does not automatically run on release tags or arbitrary feature-branch pushes. Its default stage is `test`; include that stage in your pipeline or set `stage` to one of your existing stages. `path` is one literal file or directory relative to the checkout. Variables in that input are not expanded.

| Input | Default | Meaning |
| --- | --- | --- |
| `path` | `AGENTS.md` | File or directory to scan. |
| `fail-on` | `fail` | `fail` blocks HIGH/CRITICAL findings; `review` also blocks MEDIUM; `none` reports findings without a severity gate. Input errors still fail. |
| `lintlang-version` | `0.10.0` | Exact stable PyPI scanner version, as `X.Y.Z`; requires 0.8.0 or later. |
| `baseline` | empty | Optional reviewed baseline file. Only new findings affect the verdict. |
| `job-name` | `lintlang-code-quality` | Unique job name; change it when including the component more than once. |
| `stage` | `test` | An existing pipeline stage. |
| `image` | `python:3.11-slim` | Image supplying Python 3.10+ and pip. |

The job retains `gl-code-quality-report.json` and `lintlang-full.json` even when a gate fails. Code Quality renders findings separately from the job's pass/fail status. Reports can include paths and source evidence; apply your project's normal artifact access and retention rules. No access token, model key, custom runner or privileged container is required by this component.

For advisory findings, set `fail-on: none`. With the default scanner, a directory containing both valid instructions and malformed Python still fails the job. Earlier scanners up to 0.9.1 could exit successfully in advisory mode even when the full report showed an input error. A clean report means covered static checks found no issue; it does not establish runtime behavior or production safety. Review an existing backlog before adopting a stricter [baseline gate](https://lintlang.ai/docs/baselines).

## Version and source

Component **1.0.1** defaults to scanner **0.10.0**. These are separate version numbers. [SOURCE](SOURCE) binds the byte-identical template, Apache-2.0 license and synthetic fixtures to public GitHub commit `cdc8a88c1fb212a5384728ab0a2f5e4ca74107c9`.

[Template source](https://github.com/hermes-labs-ai/lintlang/blob/cdc8a88c1fb212a5384728ab0a2f5e4ca74107c9/templates/code-quality.yml) · [GitLab setup and report limits](https://github.com/hermes-labs-ai/lintlang/blob/cdc8a88c1fb212a5384728ab0a2f5e4ca74107c9/docs/gitlab.md) · [Product documentation](https://lintlang.ai/) · [Report an issue](https://github.com/hermes-labs-ai/lintlang/issues)

## Maintainer checks and releases

Run `python tests/verify_advisory.py` with the default scanner installed, then run `python tests/verify_quickstart.py` with the scanner pinned in the example. The latter runs the template script on an unbounded retry and its repair and checks the job status and both reports.

The native pipeline includes this project's component at its exact commit, scans clean and deliberately bad synthetic fixtures, and checks both report formats. Self-test job rules deliberately run on branches and tags; this changes only the test harness, not the component's consumer rules. Namespaced fixture artifacts avoid collisions when the verification job downloads both jobs' outputs. The source check verifies the selected files against their immutable public GitHub origin. It also runs the advisory script on a mixed directory and checks the exit status and both reports.

To publish a Catalog version, the project must be public, have a description, and have its Owner enable **CI/CD Catalog project**. After a successful default-branch pipeline, create the protected SemVer tag `1.0.1`. The tag pipeline reruns the checks and uses GitLab's native `release` keyword with the built-in `CI_JOB_TOKEN`. No PAT or release API script is used. A repository, tag or successful local check alone does not prove a live Catalog entry.

Maintained by Hermes Labs. This packaging and test harness were prepared with AI assistance. Licensed under [Apache-2.0](LICENSE).

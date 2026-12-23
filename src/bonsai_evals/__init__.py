"""`bonsai eval`: repeatable agent runs, kept as a collection for later analysis.

    collection   where the collection is, its problems and runs; `eval` and `eval list`
    run          `eval run <problem>`: clone, let the agent work, collect the results
    checks       the problem's checks in a sandbox, and signs of looking for them
    scoring      milestones, levels and critical requirements: what the checks add up to
    snapshots    copies of the working copy during a run, for when its end is broken
    report       `eval report`: metrics and report.md
    clean        `eval clean`: delete failed and interrupted runs
    authoring    `eval new` and `eval check`: write a problem, validate its checks
    suites       `eval run <suite>`: passes through a list of runs; a stopped pass resumes
    suitereport  `eval report <suite>`: one page per pass

An eval *problem* is what the agent is asked to solve. It is not a *task*: those
are the T0 … TN entries of the plan that `bonsai task` (the multi-session mode)
splits a goal into.
"""

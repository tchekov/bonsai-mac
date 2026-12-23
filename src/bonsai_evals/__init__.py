"""`bonsai eval`: repeatable agent runs, kept as a collection for later analysis.

    collection   where the collection is, its problems and runs; `eval` and `eval list`
    run          `eval run <problem>`: clone, let the agent work, collect the results
    checks       the problem's checks in a sandbox, and signs of looking for them
    scoring      milestones, levels and critical requirements: what the checks add up to
    snapshots    copies of the working copy during a run, for when its end is broken
    report       collecting a run, and its metrics
    runpage      a run's report.md, from what the run saved
    clean        `eval clean`: delete failed and interrupted runs
    authoring    `eval new` and `eval check`: write a problem, validate its checks
    suites       `eval run <suite>`: passes through a list of runs; a stopped pass resumes
    recheck      a run's checks again: `eval check <run>`, or those that were interrupted
    suitereport  one page per pass, and rewriting all pages after every run
    summary      one page for every run and benchmark, with the models side by side

An eval *problem* is what the agent is asked to solve. It is not a *task*: those
are the T0 … TN entries of the plan that `bonsai task` (the multi-session mode)
splits a goal into.
"""

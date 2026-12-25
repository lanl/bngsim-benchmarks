# Upstream issues

Every reference-engine failure the benchmarks find gets an upstream issue, one per root cause, and so does every problem they find in BNGsim. This directory holds what it takes to file each one:

- [PLAN.md](PLAN.md): the ledger's failures ([../published/reference-failures.md](../published/reference-failures.md)) grouped by root cause, each group with its target repo, its triage and its status. Generated; do not edit.
- [groups.yaml](groups.yaml): the grouping and the triage, reviewed by hand. A group triaged *bug* or *performance* gets an issue; one triaged *expected-behavior*, *ours*, *fixed-in-current* or *needs-check* says why not.
- `<engine>/<slug>/`: a kit, one per group to file. `ISSUE.md` is the draft (the first line is the title; the `<!-- kit notes -->` block at the end is for us and is not posted). The repro (`repro.py` or `repro.sh`) uses the engine alone: it downloads the model from its pinned URL, checks its sha256, runs it as the benchmark job did, and ends with `REPRODUCED: ...` or `NOT REPRODUCED: ...`. `requirements.txt` gives the exact versions; `status.json` the ledger rows the kit covers and what it was confirmed on.
- [filed.yaml](filed.yaml): every issue and comment filed. `bench publish --index` reads it, so each ledger row links the issue that covers it instead of saying "not filed yet".

Everything below needs only `git`, `gh` and Python 3; nothing here posts anything for you.

## Filing one, from a laptop

1. Update your checkout: `git pull`.
2. Open [PLAN.md](PLAN.md) and pick a group whose status ends in "to file". Its kit is the linked directory.
3. In the kit, run the repro and see it fail, then edit `ISSUE.md` into your own words:

   ```sh
   kit=$PWD/upstream/<engine>/<slug>
   python3 -m venv ~/kit-venv && . ~/kit-venv/bin/activate
   python -m pip install -r $kit/requirements.txt
   mkdir -p ~/kit-run && cd ~/kit-run      # the repro downloads its model here
   python $kit/repro.py                    # or: BNGPATH=/path/to/BioNetGen-2.9.7 sh $kit/repro.sh
   cd -
   ```

   The kit notes at the end of `ISSUE.md` say how it was verified and which duplicates were searched for.
4. Print the command that files it, check it, and run it:

   ```sh
   python3 tools/upstream_kits.py file <engine>/<slug>
   ```

   It prints `python3 tools/upstream_kits.py body <engine>/<slug> | gh issue create -R <repo> --title '...' --body-file -`. A kit that is a comment on an existing issue (its title line starts with "Comment on #n") prints `gh issue comment <n>` instead. `body` posts `ISSUE.md` without its title line and kit notes, with the repro pasted in a collapsed block (gh cannot attach files). Run `python3 tools/upstream_kits.py body <engine>/<slug>` alone to read exactly what will be posted.
5. Record the issue's URL, commit and push:

   ```sh
   python3 tools/upstream_kits.py record <engine>/<slug> https://github.com/<repo>/issues/<n>
   git add upstream && git commit -m "Record the upstream issue for <engine>/<slug>" && git push
   ```

   `record` adds it to `filed.yaml` and the kit's `status.json` and rewrites `PLAN.md`. The ledger links it from the next `bench publish --index` (run `pixi run bench publish --index --offline` and commit `published/` too, if you have the benchmark environment).

A project that does not track bugs on GitHub (COPASI's core: tracker.copasi.org) gets the steps to file it by hand instead of a gh command, and `body --plain` prints the text to paste. A comment on an existing issue is recorded the same way, with the comment's URL (`.../issues/<n>#issuecomment-<id>`); the ledger then links the issue it is on. When the duplicate search finds that someone already reported the same cause, `record --existing <kit> <url>` links that issue instead.

## Making and checking kits, on the cluster

- `python3 tools/upstream_kits.py plan` regroups the ledger after `bench publish --index` and rewrites `PLAN.md`; it fails if a row falls in no group or in two.
- `python3 tools/upstream_kits.py make <engine>/<slug>` scaffolds the kit of a group in `groups.yaml` (missing files only) and syncs its `status.json` with the group.
- `python3 tools/upstream_kits.py verify <engine>/<slug>` runs the repro against the engine the benchmark pins now, on a compute node, and records the outcome in `status.json` and `PLAN.md`. `--local` runs it in the current Python instead.

## Summary
<!-- What changed, and which resource ID(s) or page(s) are affected? -->

- Closes #<!-- issue number if applicable -->
- Type: [ ] New resource  [ ] Field/link fix  [ ] Weekly issue  [ ] Protocol/Atlas  [ ] UI/docs/recipe

## Source evidence & affiliation
- Official public HTTPS source(s): <!-- Prefer pinned commit + line or versioned release -->
- Relationship to affected project(s): [ ] Independent  [ ] Contributor  [ ] Maintainer  [ ] Other (explain)

## Checklist
- [ ] Only public HTTPS sources; **no** arXiv/DOI-only paper links, `/resolve/` or direct weight-file URLs (`.pt`/`.bin`/`.safetensors`/`.ckpt`), credentials, or personal data.
- [ ] Kept `id` and `resource_id` identical and stable (and updated both sides of `tasks`/`applications` membership if adding an entry).
- [ ] Left unverifiable claims unconfirmed (did not guess dates, licences, limits, or splits).
- [ ] Ran offline checks locally:
  - [ ] `python3 -B build.py --check`
  - [ ] `python3 -B tests/test_public.py`
  - [ ] `python3 -B tests/offline.py`
  - [ ] `node tests/rules.cjs`
- [ ] Affiliated projects (if any) keep `affiliated: true` and are excluded cleanly in `--community-only`.

# Maintainer setup

Complete these steps in GitHub after confirming the TODO repository owner and creating the repository.

- [ ] Enable two-factor authentication for maintainers.
- [ ] Set the repository description and topics: `khmer`, `nlp`, `lexicon`, `low-resource-languages`.
- [ ] Enable Discussions.
- [ ] Protect `main`: require pull requests and the `test` check; block force pushes.
- [ ] Enable Dependabot alerts and security updates.
- [ ] Enable secret scanning with push protection and private vulnerability reporting.
- [ ] Sync labels from `.github/labels.yml`.
- [ ] Create milestones P0–P4 and G1–G3 matching the project plan.
- [ ] Create a GitHub Project board.

Optional commands (NOT EXECUTED; confirm OWNER and repository before use):

```powershell
gh repo edit TODO(GITHUB_OWNER)/khmermorph --description "Khmer variant lexicon lookup tools"
gh label create bug --repo TODO(GITHUB_OWNER)/khmermorph
gh api repos/TODO(GITHUB_OWNER)/khmermorph/topics -X PUT -f names='["khmer","nlp","lexicon","low-resource-languages"]'
```

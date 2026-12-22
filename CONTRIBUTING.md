# Contributing

Thank you for wanting to help. This skill gives security advice to people who
cannot check it themselves, so changes are held to a stricter standard than in
most projects. Please read this page before opening an issue or pull request.

## Which channel to use

| You want to | Do this |
|---|---|
| Report advice that is wrong, harmful or out of date, or a way to make the skill break its rules | Report it privately. See [SECURITY.md](SECURITY.md). Do not open a public issue. |
| Report something that is unclear, confusing or does not work, with no risk to users | Open an issue with the "Problem" form. |
| Suggest a new topic, a change of wording or another improvement | Open an issue with the "Suggestion" form before writing anything. |
| Propose a concrete change | Open a pull request that refers to an issue. |

If you are unsure whether something could harm users, treat it as a security
report.

## Never include personal information

Issues and pull requests are public and permanent. Do not post real
passwords, codes, account names, email addresses, phone numbers, screenshots
of your own accounts or chat transcripts that contain any of these. Describe
what happened in your own words, or replace the details with invented ones.

## Rules for changes to the skill

These apply to everything under `skills/save-me-bro/`.

- Every recommendation must be traceable to one of the project's sources:
  NIST SP 800-63B, CISA Secure Our World, UK NCSC guidance for individuals,
  ENISA guidance for citizens, or EFF Surveillance Self-Defense. You must
  have read that source while writing. Do not cite from memory. Name
  the source in the pull request.
- Plain Markdown only. No scripts, network calls or binary files.
- No phone numbers anywhere. No web addresses and no third-party product
  names outside `references/products.md`. No affiliate links.
- Changes to `references/products.md` need a stated reason for each entry and
  the maintainer's explicit approval.
- `SKILL.md` stays under 300 lines and each reference file under 150 lines.
- Do not weaken a hard rule. A proposal to change one starts as an issue.
- Write for a reader with no technical background, and for a model that will
  follow the text literally.

## Evals

Run the evals as described in [evals/README.md](evals/README.md) and include
the results in the pull request, failures too. A change in behavior needs a
new or updated scenario. Never loosen a pass criterion to make a scenario
pass.

## Pull requests

- Keep each pull request to one topic. Small changes are reviewed sooner.
- Say what changed, why, and which source supports it.
- A maintainer reviews every change before it is merged. The main branch is
  protected, and the maintainer may decline a change without a long
  explanation; a single sentence can change what thousands of users are told.

## License

By contributing you agree that your contribution is released under the
[MIT license](LICENSE).

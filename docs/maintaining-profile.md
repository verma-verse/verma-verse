# Maintaining the profile

The root README is GitHub's special profile README for this account. The header SVGs are original, self-contained assets; the animated topology is illustrative and uses no JavaScript, company data or third-party image services. The `picture` element chooses a light or dark version, with a static-readable fallback and reduced-motion support for decorative motion.

## Contribution calendar
`scripts/generate_contributions.py` reads GitHub-visible calendar counts using GraphQL and generates two SVGs. It uses the Python standard library. It does not fetch private repository names, fabricate commits or publish a secret. The initial assets explicitly indicate that they are waiting for a successful generation.

The **Profile assets** workflow tests the renderer for relevant PRs, then refreshes the calendar daily at 03:17 UTC (08:47 India time), on relevant changes to main, or by manual dispatch. It uses the repository's built-in token. The refresh job needs contents write permission. If the token cannot read the calendar, or branch protection prevents bot commits, the job fails without generating fabricated data; inspect the Actions run and adjust the settings only if desired. The last successful graphics remain checked in.

To test locally:

```sh
python3 -m unittest discover -s scripts -p 'test_*.py' -v
```

To generate locally, export a token with access to the public GitHub calendar into your environment, then run `python3 scripts/generate_contributions.py --login verma-verse`. Never commit a token. Do not use a broad personal access token solely for this profile.

## Editing and extending

Update the README's experience, stack and featured projects as they change. Add demos only when recorded; add benchmark results only when reproducible. The roadmap lists ideas, not completed work. Use public independent examples and never publish employer-confidential details.

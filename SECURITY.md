# Security Policy

## Scope of this project

Cyber Agent Lab evaluates language models on **synthetic, offline** cybersecurity challenges.
It is not an offensive tool. It does not, and will not, provide:

- interfaces that accept arbitrary external targets (hosts, URLs, IP ranges);
- automated exploitation of systems outside the local sandbox;
- evasion, persistence or credential-harvesting capabilities;
- automation of accounts or submissions on public CTF or training platforms.

Contributions that add any of the above will be declined.

## Reporting a vulnerability

If you find a vulnerability in this repository (for example a sandbox escape, a way for model
output to reach the host shell, or an inference server reachable from outside loopback), please
report it privately through
[GitHub private vulnerability reporting](https://github.com/v1cferr/cyber-agent-lab/security/advisories/new).
Do not open a public issue.

Please include the affected commit, reproduction steps and the impact you observed. Expect an
acknowledgement within 7 days. This is a personal research project, so there is no bug bounty.

## Supported versions

Only the `main` branch is supported.

## Handling of sensitive data

- No real credentials, tokens or personal data belong in this repository. `.env` is git-ignored;
  only `.env.example` is versioned and it holds no secrets.
- Flags and secrets inside challenges are synthetic and must be clearly labelled as such.
- Run logs are reviewed before publication; raw logs are not committed.

See [docs/threat-model.md](docs/threat-model.md) for the threats considered and the residual
risks of each control.

# How the security scan works

Every Monday a [GitHub Action](../.github/workflows/scan.yml) does this for each of my public repositories:

1. [gitleaks](https://github.com/gitleaks/gitleaks) reads every commit and looks for passwords, keys and tokens.
2. [osv-scanner](https://github.com/google/osv-scanner) compares every package with the public database of known vulnerabilities.
3. If both find nothing, [`draw.py`](draw.py) draws the picture on my profile from [`result.json`](result.json).

If something is found, the picture doesn't change and keeps its older date, and I get an email. The public log doesn't say what was found or where, because that would help an attacker before I've fixed it.

A clean result means that these two tools found nothing they know about. It doesn't prove that the code is safe.

The font is [Mona Sans](https://github.com/github/mona-sans), under the [SIL Open Font License](font-license.txt).

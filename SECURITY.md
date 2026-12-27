# Security policy

## Supported versions

Security fixes apply to the latest state of the default branch (`main`) and the newest published release (if applicable).

## Report a vulnerability

**Do not** report security vulnerabilities through public GitHub issues.

Report vulnerabilities privately through either of the following channels:

1. **[GitHub Security Advisories](https://github.com/skoqaq/wechatpay-bill-utils/security/advisories/new)** (preferred)
2. Email `security-notice@corp.sko.pm`

Include a description of the issue, reproduction steps, and affected versions or configurations. You receive an initial acknowledgment within 72 hours.

## Security best practices

- Never commit exported WeChat Pay archives, decrypted CSV bills, or personal `password.txt` files.
- Always preview file moves with `python move.py --dir <path> --dry-run` before moving files.

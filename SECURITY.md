# Security Policy

## Supported Versions

| Version | Supported |
| ------- | --------- |
| 0.1.x   | ✅ Yes    |

## Reporting a Vulnerability

If you discover a security vulnerability in RivalWatch, please report it responsibly.

**DO NOT open a public GitHub issue for security vulnerabilities.**

Instead, please report it privately using **GitHub Private Vulnerability Reporting**:

- [Open a Private Security Advisory](https://github.com/ImaduddeenKhan/RivalWatch/security/advisories/new)

Please include:
1. A clear description of the vulnerability and potential impact
2. Steps to reproduce (or proof-of-concept)
3. Suggested fix or mitigation (if known)

We aim to acknowledge reports within **72 hours** and coordinate a fix before public disclosure.

## Built-In Protections

- **SSRF Validation**: User-submitted competitor URLs are validated (`validate_http_url`) to allow only `http://` and `https://` and block `localhost`, link-local, and private IP ranges.
- **Email HTML Escaping**: Outbound HTML alert emails escape untrusted competitor/page text before rendering.
- **Secret Isolation**: `GET /api/system/status` reports boolean configuration flags only and never returns API keys, SMTP passwords, or webhook URLs.

## Security Best Practices

- **Never commit `.env` files** to version control (`.gitignore` excludes them by default).
- **Use strong, random `SECRET_KEY`** values when deploying beyond localhost.
- **Bind to `127.0.0.1` for local use** (default in `scripts/run.py`). If deploying to a VPS, place RivalWatch behind HTTPS and add authentication at your reverse proxy.
- **Rotate API keys & webhooks** periodically and run `pip audit` / `npm audit`.
- **Respect target websites**: Ensure your scraping complies with applicable Terms of Service and `robots.txt`.

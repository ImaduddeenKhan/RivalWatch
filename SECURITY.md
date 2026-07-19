# Security Policy

## Supported Versions

| Version | Supported          |
| ------- | ------------------ |
| 0.1.x   | ✅ Yes             |

## Reporting a Vulnerability

If you discover a security vulnerability in RivalWatch, please report it responsibly.

**DO NOT open a public GitHub issue for security vulnerabilities.**

Instead, please:

1. **Email the maintainers** with details of the vulnerability
2. Include steps to reproduce the issue
3. Allow reasonable time for a fix before public disclosure

## Security Best Practices

When deploying RivalWatch:

- **Never commit `.env` files** to version control
- **Use strong, random `SECRET_KEY`** values in production
- **Rotate API keys** regularly
- **Use HTTPS** when deploying to production
- **Restrict CORS origins** to your actual dashboard domain
- **Run Docker containers as non-root** (our Dockerfile does this by default)
- **Keep dependencies updated** — run `pip audit` and `npm audit` regularly

## Known Security Considerations

- **Web Scraping**: RivalWatch scrapes public web pages. Ensure your use complies with the target website's Terms of Service and robots.txt
- **API Keys**: LLM API keys are stored in the `.env` file. Protect this file appropriately
- **SQLite Database**: The database file contains scraped content. Secure access to the `data/` directory

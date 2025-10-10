# Security Policy

## Supported Versions

| Version | Supported          |
| ------- | ------------------ |
| 0.1.x   | :white_check_mark: |

## Reporting a Vulnerability

We take the security of FlowState seriously. If you discover a security vulnerability, please follow these steps:

### How to Report

1. **DO NOT** open a public GitHub issue for security vulnerabilities
2. Email the maintainers directly at: [Your Email Here]
3. Include as much information as possible:
   - Type of vulnerability
   - Steps to reproduce
   - Potential impact
   - Suggested fix (if any)

### What to Expect

- **Acknowledgment**: We'll acknowledge receipt within 48 hours
- **Updates**: We'll provide updates on the progress within 7 days
- **Resolution**: We aim to resolve critical vulnerabilities within 30 days
- **Credit**: We'll credit you in the release notes (if desired)

## Security Best Practices for Users

### Configuration Security

1. **Never commit sensitive files:**
   - `.env` files
   - `opencode.json` (if configured)
   - Database files
   - API keys or tokens

2. **Use environment variables** for all sensitive configuration:
   ```bash
   # Good ✅
   LITELLM_API_KEY=your-key-here
   
   # Bad ❌
   const apiKey = "sk-abc123..."
   ```

3. **Protect your database:**
   - FlowState uses SQLite by default
   - Keep `flowstate.db` in `.gitignore`
   - Back up regularly
   - Consider encryption for sensitive data

### Desktop Application Security

FlowState is a desktop application that:

- Captures screenshots for activity tracking
- Processes data locally by default
- May connect to LLM services (Ollama, LiteLLM)

**Privacy Considerations:**
- Screenshots are stored locally
- Enable `privacy_mode` in `config.yaml` to filter sensitive content
- Review OCR output before syncing (if using cloud services)
- No data is sent to external services without your configuration

### Third-Party Dependencies

We regularly audit our dependencies for security vulnerabilities:

**Node.js (Frontend):**
```bash
npm audit
```

**Python (Backend):**
```bash
pip-audit
```

## Security Features

### Built-in Protection

- **Privacy Mode**: Filters sensitive content from screenshots
- **Local Processing**: Default configuration processes everything locally
- **No Telemetry**: We don't collect usage data
- **Isolated Storage**: Data stored in local SQLite database

### Recommended Security Configurations

In `backend/config.yaml`:

```yaml
snapshot:
  privacy_mode: true  # ✅ Enable privacy content filtering

database:
  type: "sqlite"      # ✅ Local storage (secure by default)
  
processor:
  enable_process_isolation: true  # ✅ Process isolation for reliability
```

## Known Security Considerations

### Screenshot Data

FlowState captures periodic screenshots which may contain:
- Personal information
- Passwords (if visible on screen)
- Confidential documents
- Private messages

**Recommendations:**
- Use privacy mode
- Review storage location
- Set up automated cleanup of old screenshots
- Exclude sensitive applications from capture

### LLM Integration

When using external LLM services:
- Data is sent to the configured endpoint
- Use local Ollama for maximum privacy
- Review LLM provider's privacy policy
- Consider data retention policies

### Tauri Security

FlowState uses Tauri for the desktop application:
- Regular Tauri updates for security patches
- Restricted API permissions
- No eval() or dangerous patterns
- Content Security Policy configured

## Acknowledgments

We appreciate security researchers who help keep FlowState safe:

<!-- List will be updated as vulnerabilities are reported and fixed -->

---

**Last Updated**: October 2025  
**Contact**: [Your Contact Information]

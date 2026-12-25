# Threat model

- Credentials are stored encrypted and omitted from API responses.
- External database access is planned for read-only roles.
- Identifier discovery is allowlisted.
- Agent and log text is treated as untrusted.
- Diagnostic SQL is advisory and must not execute writes.
- Payload and evidence limits are enforced.
- Reports retain redacted samples rather than full source records.

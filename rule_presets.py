PRESET_RULES = {
    "email": {
        "pattern": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b",
        "mask": "[EMAIL]",
        "description": "Matches common email address formats."
    },
    "phone_us": {
        "pattern": r"\b(?:\+1|1)?\s*[(]?\d{3}[)]?[-\s.]?\d{3}[-\s.]?\d{4}\b",
        "mask": "[PHONE_NUMBER]",
        "description": "Matches common US phone number formats (e.g., (123) 456-7890, 123-456-7890, 1 123 456 7890, +1 123.456.7890)."
    },
    "credit_card": {
        # Matches common 13-16 digit credit card number formats, including spaces and hyphens.
        # This is a generic regex and might match non-credit card numbers.
        # For higher accuracy, consider implementing Luhn algorithm checks or more specific issuer patterns.
        "pattern": r"\b(?:\d[ -]*?){13,16}\b",
        "mask": "[CREDIT_CARD]",
        "description": "Matches common 13-16 digit credit card number formats. (Note: This is a broad regex and may match non-credit card numbers.)"
    },
    "ip_address": {
        # Matches IPv4 addresses
        "pattern": r"\b(?:(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.){3}(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\b",
        "mask": "[IP_ADDRESS]",
        "description": "Matches IPv4 addresses."
    },
    "url": {
        # Matches common URL formats starting with http(s)://, ftp://, or www.
        "pattern": r"\b(?:https?://|ftp://|www\.)[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}(?::\d{2,5})?(?:/[^\s]*)?\b",
        "mask": "[URL]",
        "description": "Matches common URL formats (e.g., http://example.com, www.example.org/path)."
    },
    "ssn_us": {
        # Matches US Social Security Numbers (SSN) in the XXX-XX-XXXX format.
        "pattern": r"\b\d{3}-\d{2}-\d{4}\b",
        "mask": "[SSN]",
        "description": "Matches US Social Security Numbers (SSN) in the XXX-XX-XXXX format."
    },
    "uuid": {
        # Matches standard UUID/GUID formats (e.g., XXXXXXXX-XXXX-XXXX-XXXX-XXXXXXXXXXXX).
        "pattern": r"\b[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\b",
        "mask": "[UUID]",
        "description": "Matches standard UUID/GUID formats."
    },
    "date_iso": {
        # Matches ISO 8601 date format (YYYY-MM-DD).
        "pattern": r"\b\d{4}-(?:0[1-9]|1[0-2])-(?:0[1-9]|[12]\d|3[01])\b",
        "mask": "[DATE]",
        "description": "Matches ISO 8601 date format (YYYY-MM-DD)."
    },
    "timestamp_iso": {
        # Matches ISO 8601 timestamp format (YYYY-MM-DDTHH:MM:SS, with optional milliseconds and timezone).
        "pattern": r"\b\d{4}-(?:0[1-9]|1[0-2])-(?:0[1-9]|[12]\d|3[01])[T\s](?:[01]\d|2[0-3]):[0-5]\d:[0-5]\d(?:\.\d+)?(?:Z|[+-](?:[01]\d|2[0-3]):[0-5]\d)?\b",
        "mask": "[TIMESTAMP]",
        "description": "Matches ISO 8601 timestamp format (e.g., YYYY-MM-DDTHH:MM:SSZ)."
    },
    "mac_address": {
        # Matches MAC addresses in common formats (e.g., AA:BB:CC:DD:EE:FF or AA-BB-CC-DD-EE-FF).
        "pattern": r"\b(?:[0-9A-Fa-f]{2}[:-]){5}(?:[0-9A-Fa-f]{2})\b",
        "mask": "[MAC_ADDRESS]",
        "description": "Matches MAC addresses."
    },
    "aws_access_key_id": {
        # Matches AWS Access Key IDs, which typically start with specific prefixes and are 20 characters long.
        "pattern": r"\b(?:A3T[A-Z0-9]|AKIA|AGPA|AIDA|AROA|AIPA|ANPA|ANVA|ASIA)[A-Z0-9]{16}\b",
        "mask": "[AWS_ACCESS_KEY_ID]",
        "description": "Matches AWS Access Key IDs (e.g., AKIA...). This is a heuristic and may have false positives/negatives."
    },
    "aws_secret_access_key": {
        # Matches AWS Secret Access Keys, which are 40 characters, base64-encoded.
        "pattern": r"\b(?<![A-Za-z0-9/+=])[A-Za-z0-9/+=]{40}(?![A-Za-z0-9/+=])\b",
        "mask": "[AWS_SECRET_ACCESS_KEY]",
        "description": "Matches AWS Secret Access Keys (40 base64 characters). This is a heuristic and may have false positives/negatives."
    },
    "generic_token": {
        # Matches generic tokens that often appear as KEY=VALUE or "KEY": "VALUE"
        # This is a broad heuristic and should be used with caution.
        "pattern": r"\b(?:api_key|auth_token|secret|password|access_token|refresh_token)\s*[:=]\s*['\"]?[a-zA-Z0-9_-]{16,}(?:[a-zA-Z0-9+/=])?['\"]?\b",
        "mask": "[GENERIC_TOKEN]",
        "description": "Matches common key-value patterns for API keys, tokens, or secrets. This is a broad heuristic."
    },
}
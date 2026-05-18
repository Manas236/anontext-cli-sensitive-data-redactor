import os
import sys
import json
import logging
from typing import Dict, List, Any, Optional, Union

# Removed tomllib and tomli imports as per error summary.
# Now, only JSON is supported for external configuration files.

# Setup basic logging for the module
logger = logging.getLogger(__name__)

class ConfigError(Exception):
    """Custom exception for configuration related errors."""
    pass

class ConfigManager:
    """
    Manages the loading, parsing, and merging of AnonText configuration.

    It handles default settings, user-defined configuration files (JSON),
    and provides a unified access point to the application's configuration.

    Configuration loading priority (highest to lowest):
    1. Configuration file explicitly provided via `config_file_path` argument.
    2. Default user configuration file (e.g., ~/.config/anontext/config.json).
    3. Built-in default configuration.

    User-defined 'rules' in a config file entirely replace the built-in default rules.
    Other settings are merged, with user-defined values overriding defaults.
    """

    DEFAULT_CONFIG_NAME = "config.json" # Changed to .json
    DEFAULT_CONFIG_DIR = "anontext"

    def __init__(self, config_file_path: Optional[str] = None):
        """
        Initializes the ConfigManager.

        Args:
            config_file_path (Optional[str]): Path to a user-specified configuration file.
                                              If None, the manager will look for a default
                                              user config file.
        """
        self._config: Dict[str, Any] = {}
        self._load_defaults()
        self._load_user_config(config_file_path)
        logger.debug("Configuration manager initialized with final config.")

    def _load_defaults(self):
        """
        Loads the default built-in configuration and redaction rules.
        """
        self._config = {
            "rules": self._get_default_built_in_rules(),
            "default_mask": "[REDACTED]",
            "skip_patterns": [],  # List of regex patterns for file paths to skip
            "ignore_case_by_default": False,
            "output_encoding": "utf-8",
            "log_level": "INFO",
            "dry_run": False,
            "verbose": False,
            "quiet": False,
        }
        logger.debug("Default configuration loaded.")

    def _get_default_built_in_rules(self) -> List[Dict[str, Any]]:
        """
        Provides a set of built-in, default redaction rules.
        These are hardcoded or could be loaded from an internal package resource.
        """
        # In a larger project, these might be loaded from a JSON file
        # included with the package, e.g., using `importlib.resources`.
        default_rules = [
            {
                "name": "Email Address",
                "pattern": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b",
                "mask": "[EMAIL]",
                "flags": "re.IGNORECASE" # String representation of re.Flags
            },
            {
                "name": "US Phone Number",
                "pattern": r"(\+1|001)?[\s.-]?\(?\d{3}\)?[\s.-]?\d{3}[\s.-]?\d{4}",
                "mask": "[PHONE]",
                "flags": ""
            },
            {
                "name": "Credit Card Number (Amex, Visa, MC, Discover - basic)",
                "pattern": r"\b(?:4[0-9]{12}(?:[0-9]{3})?|5[1-5][0-9]{14}|6(?:011|5[0-9]{2})[0-9]{12}|3[47][0-9]{13}|3(?:0[0-5]|[68][0-9])[0-9]{11}|(?:2131|1800|35\d{3})\d{11})\b",
                "mask": "[CREDIT_CARD]",
                "flags": ""
            },
            {
                "name": "IPv4 Address",
                "pattern": r"\b(?:[0-9]{1,3}\.){3}[0-9]{1,3}\b",
                "mask": "[IP_ADDR]",
                "flags": ""
            }
        ]
        logger.debug(f"Loaded {len(default_rules)} built-in rules.")
        return default_rules

    def _load_user_config(self, config_file_path: Optional[str]):
        """
        Loads user-defined configuration, merging it with defaults.
        Priority:
        1. Config file specified via `config_file_path` argument.
        2. Default user config file (e.g., ~/.config/anontext/config.json).
        """
        user_config_data: Dict[str, Any] = {}

        if config_file_path:
            logger.debug(f"Attempting to load user config from specified path: {config_file_path}")
            user_config_data = self._read_and_parse_config_file(config_file_path)
        else:
            default_user_path = self._find_default_user_config_path()
            if default_user_path and os.path.exists(default_user_path):
                logger.debug(f"Attempting to load user config from default path: {default_user_path}")
                user_config_data = self._read_and_parse_config_file(default_user_path)
            else:
                logger.info("No user-specified config file found and no default user config exists. Using only built-in defaults.")

        if user_config_data:
            self._config = self._deep_merge_dicts(self._config, user_config_data)
            logger.debug("User configuration merged with defaults.")

    def _find_default_user_config_path(self) -> Optional[str]:
        """
        Determines the path to the default user configuration file.
        Follows XDG Base Directory Specification if XDG_CONFIG_HOME is set,
        otherwise falls back to ~/.config/anontext/config.json.
        """
        xdg_config_home = os.environ.get("XDG_CONFIG_HOME")
        if xdg_config_home:
            config_dir = os.path.join(xdg_config_home, self.DEFAULT_CONFIG_DIR)
        else:
            config_dir = os.path.join(os.path.expanduser("~"), ".config", self.DEFAULT_CONFIG_DIR)

        config_path = os.path.join(config_dir, self.DEFAULT_CONFIG_NAME)
        logger.debug(f"Default user config path determined as: {config_path}")
        return config_path

    def _read_and_parse_config_file(self, file_path: str) -> Dict[str, Any]:
        """
        Reads a configuration file and parses it based on its extension.
        Only supports .json.
        """
        if not os.path.exists(file_path):
            raise ConfigError(f"Configuration file not found: '{file_path}'")
        if not os.path.isfile(file_path):
            raise ConfigError(f"Path is not a file: '{file_path}'")

        _, ext = os.path.splitext(file_path)
        ext = ext.lower()
        config_data: Dict[str, Any] = {}

        try:
            # For JSON, reading as text (decode with utf-8) is preferred
            with open(file_path, "r", encoding="utf-8") as f:
                content_str = f.read()
        except IOError as e:
            raise ConfigError(f"Error reading configuration file '{file_path}': {e}")
        except UnicodeDecodeError as e:
            raise ConfigError(f"Error decoding configuration file '{file_path}' (expected UTF-8): {e}")

        if ext == ".json":
            try:
                config_data = json.loads(content_str)
            except json.JSONDecodeError as e:
                raise ConfigError(f"Error parsing JSON file '{file_path}': {e}")
        else:
            raise ConfigError(f"Unsupported configuration file type: '{ext}' for '{file_path}'. "
                              "Only .json is supported.") # Updated message

        self._validate_config(config_data)
        logger.debug(f"Successfully parsed config file: {file_path}")
        return config_data

    def _validate_config(self, config_data: Dict[str, Any]):
        """
        Validates the structure and content of the loaded configuration data.
        Ensures 'rules' exist and each rule has 'name' and 'pattern' as strings.
        """
        if "rules" in config_data:
            if not isinstance(config_data["rules"], list):
                raise ConfigError("Configuration error: 'rules' section must be a list.")
            for i, rule in enumerate(config_data["rules"]):
                if not isinstance(rule, dict):
                    raise ConfigError(f"Configuration error: Rule at index {i} must be a dictionary.")
                if "name" not in rule or not isinstance(rule["name"], str):
                    raise ConfigError(f"Configuration error: Rule at index {i} is missing a 'name' (string) or it's not a string.")
                if "pattern" not in rule or not isinstance(rule["pattern"], str):
                    raise ConfigError(f"Configuration error: Rule '{rule.get('name', f'index {i}')}' is missing a 'pattern' (string) or it's not a string.")
                if "mask" in rule and not isinstance(rule["mask"], str):
                    raise ConfigError(f"Configuration error: Rule '{rule['name']}' 'mask' must be a string if present.")
                if "flags" in rule and not isinstance(rule["flags"], str):
                    raise ConfigError(f"Configuration error: Rule '{rule['name']}' 'flags' must be a string if present.")
        
        if "skip_patterns" in config_data:
            if not isinstance(config_data["skip_patterns"], list):
                raise ConfigError("Configuration error: 'skip_patterns' must be a list.")
            for i, pattern in enumerate(config_data["skip_patterns"]):
                if not isinstance(pattern, str):
                    raise ConfigError(f"Configuration error: Skip pattern at index {i} must be a string.")
        
        if "default_mask" in config_data and not isinstance(config_data["default_mask"], str):
            raise ConfigError("Configuration error: 'default_mask' must be a string.")
        
        # Add more specific validation for other keys if necessary (e.g., log_level values)
        logger.debug("Configuration data validated.")

    def _deep_merge_dicts(self, base_dict: Dict, new_dict: Dict) -> Dict:
        """
        Recursively merges new_dict into base_dict.
        Values from new_dict overwrite values in base_dict.
        Special handling for the 'rules' list: if 'rules' is present in `new_dict`,
        it completely replaces the 'rules' from `base_dict`. This simplifies
        user configuration for rules.
        """
        merged = base_dict.copy()

        for key, value in new_dict.items():
            if key == "rules":
                # User-defined rules completely replace default rules.
                if isinstance(value, list):
                    merged[key] = value
                else:
                    logger.warning(f"User config 'rules' section is not a list. Ignoring user-defined rules and keeping defaults.")
            elif isinstance(value, dict) and isinstance(merged.get(key), dict):
                merged[key] = self._deep_merge_dicts(merged[key], value)
            else:
                merged[key] = value
        return merged

    def get_rules(self) -> List[Dict[str, Any]]:
        """
        Returns the list of redaction rules configured.
        Each rule is a dictionary with at least 'name' and 'pattern'.
        The consumer of this data (e.g., `rules.py`) is responsible for
        instantiating `RedactionRule` objects and compiling regexes.
        """
        return self._config.get("rules", [])

    def get_setting(self, key: str, default: Any = None) -> Any:
        """
        Returns the value for a specific configuration key.

        Args:
            key (str): The configuration key to retrieve.
            default (Any): The default value to return if the key is not found.

        Returns:
            Any: The configuration value or the default value.
        """
        return self._config.get(key, default)

    def get_all_settings(self) -> Dict[str, Any]:
        """
        Returns the entire configuration dictionary.
        """
        return self._config.copy() # Return a copy to prevent external modification

# The following __main__ block is for testing and demonstration purposes
# and would typically not be included in the final production module.
if __name__ == "__main__":
    logging.basicConfig(level=logging.DEBUG, format='%(levelname)s - %(name)s - %(message)s')

    print("--- Testing ConfigManager with defaults ---")
    config_mgr = ConfigManager()
    print(f"Default Mask: {config_mgr.get_setting('default_mask')}")
    print("Rules:")
    for rule in config_mgr.get_rules():
        print(f"  - Name: {rule['name']}, Pattern: '{rule['pattern']}', Mask: '{rule.get('mask')}', Flags: '{rule.get('flags')}'")
    print(f"Skip Patterns: {config_mgr.get_setting('skip_patterns')}")

    # --- Setup for testing user config files ---
    test_config_dir = "test_anontext_configs"
    os.makedirs(test_config_dir, exist_ok=True)
    test_json_path = os.path.join(test_config_dir, "user_config.json") # Only JSON is supported
    
    # Simulate default user config path
    default_user_config_base = os.path.join(os.path.expanduser("~"), ".config", "anontext")
    os.makedirs(default_user_config_base, exist_ok=True)
    default_user_config_path = os.path.join(default_user_config_base, "config.json") # Changed to .json

    # Create dummy JSON config file
    json_content = """
    {
        "rules": [
            { "name": "API Key", "pattern": "pk_test_[a-zA-Z0-9]{24}", "mask": "[API_KEY]" }
        ],
        "default_mask": "JSON_DEFAULT_MASK",
        "verbose": true,
        "log_level": "WARNING",
        "skip_patterns": ["\\.bak$", "\\.old$", "draft_.*\\.md$"]
    }
    """
    with open(test_json_path, "w", encoding="utf-8") as f:
        f.write(json_content)
    print(f"\nCreated test JSON config at: {test_json_path}")

    print("\n--- Testing ConfigManager with specific JSON file ---")
    try:
        config_mgr_json = ConfigManager(config_file_path=test_json_path)
        print(f"Default Mask: {config_mgr_json.get_setting('default_mask')}")
        print(f"Log Level: {config_mgr_json.get_setting('log_level')}")
        print(f"Verbose: {config_mgr_json.get_setting('verbose')}")
        print("Rules (should be replaced by user rules):")
        for rule in config_mgr_json.get_rules():
            print(f"  - Name: {rule['name']}, Pattern: '{rule['pattern']}', Mask: '{rule.get('mask')}', Flags: '{rule.get('flags')}'")
        print(f"Skip Patterns: {config_mgr_json.get_setting('skip_patterns')}")
    except ConfigError as e:
        print(f"Error loading JSON config: {e}")

    # Test invalid file type
    print("\n--- Testing ConfigManager with unsupported file type ---")
    invalid_file_path = os.path.join(test_config_dir, "invalid.txt")
    with open(invalid_file_path, "w", encoding="utf-8") as f:
        f.write("This is not a config file.")
    try:
        _ = ConfigManager(config_file_path=invalid_file_path)
    except ConfigError as e:
        print(f"Caught expected error: {e}")

    # Test default user config path
    print(f"\n--- Testing ConfigManager with default user config path ({default_user_config_path}) ---")
    with open(default_user_config_path, "w", encoding="utf-8") as f:
        f.write("""
        {
            "default_mask": "USER_DEFAULT_MASK",
            "rules": [
                { "name": "Temporary Default Rule", "pattern": "TEMP_SECRET", "mask": "[TMP_REDAC]" }
            ],
            "log_level": "WARNING"
        }
        """)
    print(f"Created temporary default user config (JSON) at: {default_user_config_path}")

    try:
        config_mgr_default_user = ConfigManager() # Should pick up the default user config
        print(f"Default Mask: {config_mgr_default_user.get_setting('default_mask')}")
        print(f"Log Level: {config_mgr_default_user.get_setting('log_level')}")
        print("Rules (should be from default user config):")
        for rule in config_mgr_default_user.get_rules():
            print(f"  - Name: {rule['name']}, Pattern: '{rule['pattern']}', Mask: '{rule.get('mask')}', Flags: '{rule.get('flags')}'")
    except ConfigError as e:
        print(f"Error loading default user config: {e}")

    # --- Cleanup test files and directories ---
    print("\n--- Cleaning up test environment ---")
    os.remove(test_json_path)
    os.remove(invalid_file_path)
    os.rmdir(test_config_dir)
    print("Removed temporary test config files and directory.")

    os.remove(default_user_config_path)
    # Remove empty parent directories if they were created during test
    if not os.listdir(default_user_config_base):
        os.rmdir(default_user_config_base)
        print(f"Removed empty default user config directory: {default_user_config_base}")
    # Consider if ~/.config should be removed - usually not.
    print("Removed temporary default user config.")
    print("All tests complete.")
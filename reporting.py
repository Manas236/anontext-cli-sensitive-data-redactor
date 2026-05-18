import os
from datetime import datetime
from typing import List, Dict, Any, Set, Tuple

# Assume RedactionResult and RedactionConfig are defined in redactor.py
# In a real project, these would be imported as:
# from .redactor import RedactionResult, RedactionConfig

# For the purpose of providing functional code for reporting.py,
# we include simple placeholder definitions for these classes.
# In production, these would be actual classes with more robust logic.
class RedactionResult:
    """
    Represents the outcome of redacting a single file.
    """
    def __init__(self, original_filepath: str, redacted_filepath: str, matches_by_pattern: Dict[str, List[Any]]):
        self.original_filepath = original_filepath
        self.redacted_filepath = redacted_filepath
        # matches_by_pattern: { 'pattern_name': [match_object_1, match_object_2, ...] }
        # The 'Any' type for match_object implies we only care about the count for reporting.
        self.matches_by_pattern = matches_by_pattern

    @property
    def total_redactions(self) -> int:
        """Calculates the total number of redactions performed in this file."""
        return sum(len(matches) for matches in self.matches_by_pattern.values())

    @property
    def patterns_found(self) -> Set[str]:
        """Returns a set of pattern names that were matched in this file."""
        return set(self.matches_by_pattern.keys())

class RedactionConfig:
    """
    Holds the configuration for the redaction process, including patterns and mask.
    """
    def __init__(self, patterns: Dict[str, str], mask: str = '[REDACTED]', output_dir: str = 'anontext_output'):
        # patterns: { 'pattern_name': 'regex_string' }
        self.patterns = patterns
        self.mask = mask
        self.output_dir = output_dir

# Assume write_text_to_file and display_message are defined in io_manager.py
# In a real project, these would be imported as:
# from .io_manager import write_text_to_file, display_message

# Placeholder functions for io_manager.py for standalone functionality.
def write_text_to_file(filepath: str, content: str):
    """
    Writes text content to a specified file, creating parent directories if necessary.
    Raises IOError if writing fails.
    """
    try:
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
    except IOError as e:
        raise IOError(f"Error writing to file {filepath}: {e}") from e

def display_message(message: str, is_error: bool = False):
    """
    Displays a message to the console. Can be styled as an error message.
    """
    if is_error:
        print(f"ERROR: {message}")
    else:
        print(message)
# End of placeholder definitions


def generate_summary_report(
    redaction_results: List[RedactionResult],
    config: RedactionConfig,
    start_time: datetime,
    end_time: datetime
) -> str:
    """
    Generates a concise summary report of the overall redaction process.

    Args:
        redaction_results: A list of RedactionResult objects from all processed files.
        config: The RedactionConfig object used for the process.
        start_time: The datetime when the redaction process started.
        end_time: The datetime when the redaction process ended.

    Returns:
        A string containing the formatted summary report.
    """
    total_files_processed = len(redaction_results)
    files_with_redactions = sum(1 for r in redaction_results if r.total_redactions > 0)
    total_redactions_performed = sum(r.total_redactions for r in redaaction_results)

    all_patterns_found = set()
    for r in redaction_results:
        all_patterns_found.update(r.patterns_found)

    duration = end_time - start_time

    report_lines = [
        "--- AnonText Redaction Summary Report ---",
        f"Generated On: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "",
        f"Total files processed: {total_files_processed}",
        f"Files with redactions: {files_with_redactions}",
        f"Total redactions performed: {total_redactions_performed}",
        f"Redaction Mask Used: '{config.mask}'",
        "",
        "Patterns Used in Configuration:",
    ]
    if config.patterns:
        for name, regex in config.patterns.items():
            report_lines.append(f"  - {name}: '{regex}'")
    else:
        report_lines.append("  No specific patterns were defined in the configuration.")

    report_lines.extend([
        "",
        "Patterns Matched (overall across all files):",
    ])
    if all_patterns_found:
        for pattern_name in sorted(list(all_patterns_found)):
            report_lines.append(f"  - {pattern_name}")
    else:
        report_lines.append("  No patterns were matched in any file.")

    report_lines.extend([
        "",
        f"Process Duration: {duration}",
        "-------------------------------------"
    ])

    return "\n".join(report_lines)


def generate_detailed_report(
    redaction_results: List[RedactionResult],
    config: RedactionConfig
) -> str:
    """
    Generates a detailed report, including per-file redaction statistics.

    Args:
        redaction_results: A list of RedactionResult objects from all processed files.
        config: The RedactionConfig object used for the process.

    Returns:
        A string containing the formatted detailed report.
    """
    report_lines = [
        "--- AnonText Detailed Redaction Report ---",
        f"Generated On: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "",
        "Configuration Details:",
        f"  Redaction Mask: '{config.mask}'",
        f"  Output Directory for Redacted Files: '{config.output_dir}'",
        "  Defined Patterns:",
    ]
    if config.patterns:
        for name, regex in config.patterns.items():
            report_lines.append(f"    - {name}: '{regex}'")
    else:
        report_lines.append("    No specific patterns were defined.")

    report_lines.append("\nFile-by-File Redaction Details:\n")

    if not redaction_results:
        report_lines.append("  No files were processed.")
    else:
        for i, result in enumerate(redaction_results):
            report_lines.append(f"--- File {i+1} ---")
            report_lines.append(f"  Original Path: {result.original_filepath}")
            report_lines.append(f"  Redacted Path: {result.redacted_filepath}")
            report_lines.append(f"  Total Redactions in File: {result.total_redactions}")
            report_lines.append("  Patterns Matched in File:")
            if result.matches_by_pattern:
                for pattern_name, matches in result.matches_by_pattern.items():
                    report_lines.append(f"    - {pattern_name}: {len(matches)} occurrences")
            else:
                report_lines.append("    No patterns matched in this file.")
            report_lines.append("") # Empty line for readability between files

    report_lines.append("----------------------------------------")
    return "\n".join(report_lines)

def _get_report_filepath(output_dir: str, report_type: str = "summary") -> str:
    """
    Helper function to generate a unique filename for reports based on timestamp.

    Args:
        output_dir: The directory where the report will be saved.
        report_type: A string indicating the type of report (e.g., "summary", "detailed").

    Returns:
        The full path to the report file.
    """
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"anontext_{report_type}_report_{timestamp}.txt"
    return os.path.join(output_dir, filename)

def save_report(
    content: str,
    output_dir: str,
    report_type: str = "summary",
    display_success: bool = True
) -> Tuple[bool, str]:
    """
    Saves the report content to a file in the specified output directory.

    Args:
        content: The string content of the report.
        output_dir: The directory where the report file should be saved.
        report_type: The type of report, used for filename generation (e.g., "summary").
        display_success: If True, a success message is displayed to the console upon saving.

    Returns:
        A tuple: (True, filepath) on success, or (False, error_message) on failure.
    """
    filepath = _get_report_filepath(output_dir, report_type)
    try:
        write_text_to_file(filepath, content)
        if display_success:
            display_message(f"'{report_type.capitalize()}' report saved to: {filepath}")
        return True, filepath
    except IOError as e:
        display_message(f"Failed to save '{report_type}' report to {filepath}: {e}", is_error=True)
        return False, str(e)
    except Exception as e:
        display_message(f"An unexpected error occurred while saving '{report_type}' report: {e}", is_error=True)
        return False, str(e)

def generate_and_save_reports(
    redaction_results: List[RedactionResult],
    config: RedactionConfig,
    start_time: datetime,
    end_time: datetime,
    report_output_dir: str = None
) -> Dict[str, str]:
    """
    Orchestrates the generation and saving of both summary and detailed reports.
    Also prints the summary report to the console.

    Args:
        redaction_results: A list of RedactionResult objects.
        config: The RedactionConfig object.
        start_time: The datetime when the process started.
        end_time: The datetime when the process ended.
        report_output_dir: Optional directory to save reports. If None, uses config.output_dir.

    Returns:
        A dictionary mapping report types ("summary", "detailed") to their saved file paths,
        or an error message if saving failed.
    """
    actual_report_output_dir = report_output_dir if report_output_dir else config.output_dir
    
    # Ensure the report output directory exists
    try:
        os.makedirs(actual_report_output_dir, exist_ok=True)
    except OSError as e:
        display_message(f"Error creating report output directory {actual_report_output_dir}: {e}", is_error=True)
        return {"error": f"Could not create report directory: {e}"}

    summary_report_content = generate_summary_report(redaction_results, config, start_time, end_time)
    detailed_report_content = generate_detailed_report(redaction_results, config)

    # Display summary to console
    display_message("\n" + summary_report_content + "\n")

    # Save reports
    saved_reports = {}
    
    summary_success, summary_path_or_error = save_report(summary_report_content, actual_report_output_dir, "summary", display_success=True)
    if summary_success:
        saved_reports["summary"] = summary_path_or_error
    else:
        saved_reports["summary_error"] = summary_path_or_error

    detailed_success, detailed_path_or_error = save_report(detailed_report_content, actual_report_output_dir, "detailed", display_success=True)
    if detailed_success:
        saved_reports["detailed"] = detailed_path_or_error
    else:
        saved_reports["detailed_error"] = detailed_path_or_error
        
    return saved_reports
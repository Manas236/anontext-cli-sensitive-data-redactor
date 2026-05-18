import os
import re
from pathlib import Path
from typing import List, Optional, Tuple

# Default common text file extensions for filtering.
# This list can be extended or configured externally.
DEFAULT_TEXT_FILE_EXTENSIONS = {
    ".txt", ".md", ".log", ".csv", ".json", ".xml", ".yml", ".yaml",
    ".htm", ".html", ".css", ".js", ".ts", ".jsx", ".tsx",
    ".py", ".java", ".c", ".cpp", ".h", ".hpp", ".go", ".rs", ".rb", ".php",
    ".sh", ".ps1", ".bat",
    ".sql", ".conf", ".ini", ".cfg", ".toml", ".env",
    ".tex", ".rst", ".adoc",
}

def _glob_to_regex(pattern: str) -> str:
    """
    Converts a glob pattern to a regex pattern.
    Handles '*' (matches zero or more characters) and '?' (matches exactly one character).
    All other characters are treated as literals.
    """
    # Escape all regex special characters first (e.g., '.' becomes '\.')
    regex_pattern = re.escape(pattern)
    # Then replace escaped glob wildcards with their regex equivalents
    regex_pattern = regex_pattern.replace(r'\*', '.*') # Replace escaped * with regex .*
    regex_pattern = regex_pattern.replace(r'\?', '.')  # Replace escaped ? with regex .
    # Add anchors to ensure the pattern matches the entire string
    return f"^{regex_pattern}$"

def _matches_any_pattern(path: Path, patterns: Optional[List[str]]) -> bool:
    """
    Checks if a path's name matches any of the given glob patterns using regex.
    Patterns are matched against the file's name (e.g., 'document.txt').
    Matching is case-insensitive for consistency with `default_text_extensions` handling.
    """
    if not patterns:
        return False
    for pattern in patterns:
        # Convert glob pattern to regex
        regex = _glob_to_regex(pattern)
        # Perform case-insensitive full match against the file's name
        if re.fullmatch(regex, path.name, re.IGNORECASE):
            return True
    return False

def find_source_files(
    source_path: Path,
    include_patterns: Optional[List[str]] = None,
    exclude_patterns: Optional[List[str]] = None,
    default_text_extensions: Optional[List[str]] = None
) -> List[Path]:
    """
    Recursively finds files from a given source path, applying include/exclude patterns
    and default text file extension filters.

    Args:
        source_path: The root path (file or directory) to start searching from.
        include_patterns: A list of glob patterns (e.g., '*.txt', 'report_*.md') for
                          filenames to explicitly include. If provided, a file must
                          match at least one pattern. Overrides `default_text_extensions`.
        exclude_patterns: A list of glob patterns for filenames to explicitly exclude.
                          Files matching any exclude pattern will be skipped.
        default_text_extensions: A list of file extensions (e.g., '.txt', '.md') to
                                 implicitly include if `include_patterns` is not provided.
                                 Case-insensitive. If None, uses `DEFAULT_TEXT_FILE_EXTENSIONS`.
                                 If an empty list, no default extension filtering is applied.

    Returns:
        A list of Path objects for files that should be processed.

    Raises:
        FileNotFoundError: If source_path does not exist.
        ValueError: If source_path is not a file or directory.
    """
    if not source_path.exists():
        raise FileNotFoundError(f"Source path not found: {source_path}")

    files_to_process: List[Path] = []
    
    # Determine effective default extensions
    effective_default_extensions_set = set()
    if not include_patterns: # Only apply default extensions if no explicit include patterns
        if default_text_extensions is None:
            effective_default_extensions_set = {ext.lower() for ext in DEFAULT_TEXT_FILE_EXTENSIONS}
        elif default_text_extensions: # If not None and not empty
            effective_default_extensions_set = {ext.lower() for ext in default_text_extensions}
        # If default_text_extensions is an empty list, then no extension filtering

    if source_path.is_file():
        file_path = source_path
        
        # Check exclusion first (highest priority)
        if _matches_any_pattern(file_path, exclude_patterns):
            return []

        # Check inclusion
        if include_patterns:
            if not _matches_any_pattern(file_path, include_patterns):
                return []
        elif effective_default_extensions_set: # Apply default extensions if no include patterns
            if file_path.suffix.lower() not in effective_default_extensions_set:
                return []
        
        files_to_process.append(file_path)

    elif source_path.is_dir():
        for root, _, files in os.walk(source_path):
            current_root = Path(root)
            for file_name in files:
                file_path = current_root / file_name

                # 1. Apply exclude patterns
                if _matches_any_pattern(file_path, exclude_patterns):
                    continue

                # 2. Apply include patterns or default text extensions
                if include_patterns:
                    if not _matches_any_pattern(file_path, include_patterns):
                        continue
                elif effective_default_extensions_set: # If no include patterns, use default extensions
                    if file_path.suffix.lower() not in effective_default_extensions_set:
                        continue
                # If neither include_patterns nor effective_default_extensions_set are specified,
                # the file passes (after exclusion).

                files_to_process.append(file_path)
    else:
        raise ValueError(f"Source path is not a regular file or directory: {source_path}")

    return files_to_process


def get_output_path_for_file(
    input_file_path: Path,
    source_root: Path,
    destination_root: Optional[Path] = None,
    in_place: bool = False,
    output_suffix: Optional[str] = None,
    output_prefix: Optional[str] = None
) -> Path:
    """
    Determines the output path for a given input file, respecting the original source
    and destination roots, and handling in-place or suffixed/prefixed outputs.

    Args:
        input_file_path: The specific Path object of the input file being processed.
        source_root: The original Path object provided by the user for input
                     (can be a single file or the root of a directory tree).
        destination_root: The original Path object provided by the user for output.
                          Can be a single file, a directory, or None.
        in_place: If True, indicates that the original file should be overwritten.
                  Overrides `destination_root` if `destination_root` is explicitly set
                  and `in_place` is True. Not compatible with `output_suffix` or `output_prefix`.
        output_suffix: An optional string to append to the filename's stem (before the extension).
                       (e.g., '_redacted'). Applied only if not `in_place`.
        output_prefix: An optional string to prepend to the filename's stem.
                       Applied only if not `in_place`.

    Returns:
        A Path object representing the desired output location for the processed file.

    Raises:
        ValueError: If `destination_root` is incompatible with the `source_root` type,
                    or if conflicting options are provided (e.g., in_place with suffix/prefix).
    """
    if in_place and (output_suffix or output_prefix):
        raise ValueError("Cannot use `in_place` with `output_suffix` or `output_prefix`.")
    if output_suffix and output_prefix:
        raise ValueError("Cannot use both `output_suffix` and `output_prefix`.")

    # If in-place modification is requested, the output path is simply the input path.
    if in_place:
        return input_file_path

    # Determine the base directory for output if destination_root is not explicitly provided
    # or if it's a directory that should contain the output.
    output_filename_stem: str = input_file_path.stem
    output_filename_suffix: str = input_file_path.suffix

    # Apply prefix/suffix to the filename stem if not in-place
    if output_prefix:
        output_filename_stem = output_prefix + output_filename_stem
    if output_suffix:
        output_filename_stem = output_filename_stem + output_suffix
    
    final_output_name = output_filename_stem + output_filename_suffix

    if destination_root is None:
        # If no destination root, output next to the input file
        # with applied suffix/prefix.
        return input_file_path.parent / final_output_name
    
    # Handle cases where destination_root is provided
    if source_root.is_file(): # Source is a single file
        if destination_root.is_dir():
            # Input file, output to a directory: destination_root/final_output_name
            return destination_root / final_output_name
        elif destination_root.suffix: # destination_root looks like a file (has an extension)
            # Input file, output to a specific file: destination_root
            # Suffix/prefix are ignored here as destination_root is explicit.
            return destination_root
        else: # destination_root is a path without an extension, assuming it's a directory
              # e.g. anontext input.txt -o output_dir
            return destination_root / final_output_name
    
    elif source_root.is_dir(): # Source is a directory
        if destination_root.suffix: # If destination_root looks like a file, this is an error
            raise ValueError(
                f"Cannot output a directory of files ({source_root}) to a single output file ({destination_root}). "
                "When processing a directory, the destination must also be a directory."
            )
        
        # Source is a directory, destination_root is also a directory (or will be created as such)
        # Preserve relative path structure
        relative_path_from_source = input_file_path.relative_to(source_root)
        
        # Construct the output path within the destination_root, applying prefix/suffix
        # only to the final filename component.
        output_parent_dir = destination_root / relative_path_from_source.parent
        return output_parent_dir / final_output_name
    else:
        raise ValueError(f"Invalid source_root type: {source_root}")


def prepare_io_paths(
    source_path: Path,
    destination_path: Optional[Path] = None,
    in_place: bool = False,
    output_suffix: Optional[str] = None,
    output_prefix: Optional[str] = None,
    include_patterns: Optional[List[str]] = None,
    exclude_patterns: Optional[List[str]] = None,
    default_text_extensions: Optional[List[str]] = None
) -> List[Tuple[Path, Path]]:
    """
    Prepares a list of (input_file_path, output_file_path) tuples for processing.

    This function integrates finding source files and determining their corresponding
    output paths, handling various scenarios like single file input, directory input,
    in-place modification, and output naming conventions (suffix/prefix).

    Args:
        source_path: The root path (file or directory) from which to read content.
        destination_path: The root path (file or directory) where processed content
                          should be written. If None and `in_place` is False,
                          output files are created next to their inputs with suffix/prefix.
        in_place: If True, files will be overwritten. `destination_path` is ignored.
                  Not compatible with `output_suffix` or `output_prefix`.
        output_suffix: An optional string to append to the filename's stem (before the extension)
                       (e.g., '_redacted'). Applied only if not `in_place`.
        output_prefix: An optional string to prepend to the filename's stem. Applied only if not `in_place`.
        include_patterns: A list of glob patterns for filenames to include during file discovery.
        exclude_patterns: A list of glob patterns for filenames to exclude during file discovery.
        default_text_extensions: A list of file extensions to implicitly include if
                                 `include_patterns` is not provided.

    Returns:
        A list of tuples, where each tuple contains (input_file_path, output_file_path).

    Raises:
        ValueError: If conflicting options are provided or if destination_path
                    is incompatible with source_path (e.g., writing a directory to a single file).
        FileNotFoundError: If source_path does not exist.
    """
    if not source_path.exists():
        raise FileNotFoundError(f"Source path not found: {source_path}")

    if in_place and (output_suffix or output_prefix):
        raise ValueError("Cannot use `in_place` with `output_suffix` or `output_prefix`.")

    input_files = find_source_files(
        source_path=source_path,
        include_patterns=include_patterns,
        exclude_patterns=exclude_patterns,
        default_text_extensions=default_text_extensions
    )

    if not input_files:
        return []

    io_pairs: List[Tuple[Path, Path]] = []

    for input_file in input_files:
        output_file = get_output_path_for_file(
            input_file_path=input_file,
            source_root=source_path,
            destination_root=destination_path,
            in_place=in_place,
            output_suffix=output_suffix,
            output_prefix=output_prefix
        )
        io_pairs.append((input_file, output_file))

    return io_pairs
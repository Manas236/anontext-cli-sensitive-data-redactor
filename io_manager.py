import os
import io

class FileReadError(Exception):
    """Custom exception for errors during file reading."""
    pass

class FileWriteError(Exception):
    """Custom exception for errors during file writing."""
    pass

class IOManager:
    """
    Manages file input/output operations for the AnonText utility.

    Provides methods to safely read content from a text file and write content
    to a text file, handling common I/O errors.
    """

    def read_file(self, filepath: str, encoding: str = 'utf-8') -> str:
        """
        Reads the entire content of a specified text file.

        Args:
            filepath (str): The path to the file to be read.
            encoding (str): The character encoding to use for reading the file.
                            Defaults to 'utf-8'.

        Returns:
            str: The entire content of the file as a string.

        Raises:
            FileReadError: If the file cannot be read due to reasons such as
                           not found, permission issues, or decoding errors.
        """
        if not os.path.exists(filepath):
            raise FileReadError(f"File not found: '{filepath}'")
        if not os.path.isfile(filepath):
            raise FileReadError(f"Path is not a file: '{filepath}'")
        if not os.access(filepath, os.R_OK):
            raise FileReadError(f"Permission denied to read file: '{filepath}'")

        try:
            with open(filepath, 'r', encoding=encoding) as f:
                content = f.read()
            return content
        except UnicodeDecodeError as e:
            raise FileReadError(f"Decoding error when reading '{filepath}' with encoding '{encoding}': {e}")
        except io.UnsupportedOperation as e:
            raise FileReadError(f"Unsupported operation when reading '{filepath}': {e}")
        except OSError as e: # Catch other OS-level errors
            raise FileReadError(f"OS error when reading '{filepath}': {e}")
        except Exception as e: # Catch any other unexpected errors
            raise FileReadError(f"An unexpected error occurred while reading '{filepath}': {e}")

    def write_file(self, filepath: str, content: str, encoding: str = 'utf-8') -> None:
        """
        Writes the given content to a specified text file.

        If the file already exists, its content will be overwritten.
        If the file does not exist, it will be created.
        Directories along the `filepath` will be created if they do not exist.

        Args:
            filepath (str): The path to the file where content will be written.
            content (str): The string content to write to the file.
            encoding (str): The character encoding to use for writing the file.
                            Defaults to 'utf-8'.

        Raises:
            FileWriteError: If the file cannot be written to due to reasons such as
                            permission issues, invalid path, or encoding errors.
        """
        output_dir = os.path.dirname(filepath)
        
        # 1. Ensure target directory exists and is accessible
        if output_dir: # If filepath includes a directory part
            if not os.path.exists(output_dir):
                try:
                    os.makedirs(output_dir)
                except OSError as e:
                    raise FileWriteError(f"Failed to create directory '{output_dir}': {e}")
            elif not os.path.isdir(output_dir):
                raise FileWriteError(f"Path '{output_dir}' exists but is not a directory.")
        
        # 2. Check write permissions before attempting to open the file
        if os.path.exists(filepath):
            # If the file already exists, check if it's writable
            if not os.access(filepath, os.W_OK):
                raise FileWriteError(f"Permission denied to overwrite existing file: '{filepath}'")
        else:
            # If creating a new file, check if the parent directory is writable.
            # If output_dir is empty (i.e., file in current directory), check current directory.
            dir_to_check_for_new_file = output_dir if output_dir else '.' 
            if not os.access(dir_to_check_for_new_file, os.W_OK):
                raise FileWriteError(f"Permission denied to create new file in directory '{dir_to_check_for_new_file}'. Target file: '{filepath}'")
        
        try:
            with open(filepath, 'w', encoding=encoding) as f:
                f.write(content)
        except UnicodeEncodeError as e:
            raise FileWriteError(f"Encoding error when writing to '{filepath}' with encoding '{encoding}': {e}")
        except io.UnsupportedOperation as e:
            raise FileWriteError(f"Unsupported operation when writing to '{filepath}': {e}")
        except OSError as e: # Catch other OS-level errors
            raise FileWriteError(f"OS error when writing to '{filepath}': {e}")
        except Exception as e: # Catch any other unexpected errors
            raise FileWriteError(f"An unexpected error occurred while writing to '{filepath}': {e}")
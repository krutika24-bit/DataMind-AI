"""
Data Loader Module

Handles ingestion of CSV and Excel files into pandas DataFrames.
Provides validation and basic error handling for file uploads.
"""

from pathlib import Path
from typing import Tuple, Union

import pandas as pd

from utils.config import SUPPORTED_EXTENSIONS, MAX_FILE_SIZE_BYTES
from utils.helpers import format_bytes

# Common encodings to try when reading CSV files (UTF-8 first, then fallbacks)
CSV_ENCODINGS = ["utf-8", "utf-8-sig", "latin-1", "cp1252", "iso-8859-1", "cp1250"]


def validate_file(file) -> Tuple[bool, str]:
    """
    Validate an uploaded file before processing.

    Checks:
        - File is not None
        - File extension is supported
        - File is not empty
        - File size is within limits

    Args:
        file: Streamlit UploadedFile object (or file-like object).

    Returns:
        Tuple of (is_valid, error_message). If valid, error_message is "".
    """
    if file is None:
        return False, "No file provided."

    # Check extension
    file_ext = Path(file.name).suffix.lower()
    if file_ext not in SUPPORTED_EXTENSIONS:
        return False, (
            f"Unsupported file type '{file_ext}'. "
            f"Supported: {', '.join(SUPPORTED_EXTENSIONS)}"
        )

    # Check size
    file.seek(0, 2)  # Seek to end
    file_size = file.tell()
    file.seek(0)  # Reset to beginning

    if file_size == 0:
        return False, "The uploaded file is empty."

    if file_size > MAX_FILE_SIZE_BYTES:
        return False, (
            f"File too large ({format_bytes(file_size)}). "
            f"Maximum allowed: {MAX_FILE_SIZE_BYTES // (1024*1024)} MB."
        )

    return True, ""


def load_csv(file) -> pd.DataFrame:
    """
    Load a CSV file into a pandas DataFrame with automatic encoding detection.

    Tries multiple encodings in order: UTF-8, UTF-8-SIG, Latin-1, CP1252, etc.
    This prevents crashes on files saved with non-UTF-8 encodings (e.g., Excel-exported CSVs).

    Args:
        file: Uploaded file object or path to CSV.

    Returns:
        Loaded DataFrame.

    Raises:
        pd.errors.EmptyDataError: If the CSV has no data.
        pd.errors.ParserError: If the CSV is malformed.
        UnicodeDecodeError: If none of the attempted encodings work.
        Exception: For any other read error.
    """
    last_error = None

    for encoding in CSV_ENCODINGS:
        try:
            file.seek(0)
            df = pd.read_csv(file, encoding=encoding)
            if df.empty:
                raise pd.errors.EmptyDataError("The CSV file contains no data.")
            return df
        except UnicodeDecodeError as exc:
            last_error = exc
            continue
        except pd.errors.EmptyDataError:
            raise
        except pd.errors.ParserError as exc:
            # Parser errors are usually structural (bad delimiters, etc.)
            # Don't try other encodings for these — re-raise immediately
            raise pd.errors.ParserError(
                f"Failed to parse CSV file. The file may be malformed or use "
                f"an unexpected delimiter. Details: {exc}"
            ) from exc
        except Exception as exc:
            last_error = exc
            continue

    # If we exhausted all encodings, raise the last error
    if last_error:
        raise last_error

    raise ValueError("Failed to load CSV file: unable to determine file encoding.")


def load_excel(file) -> pd.DataFrame:
    """
    Load an Excel file into a pandas DataFrame.

    Args:
        file: Uploaded file object or path to Excel.

    Returns:
        Loaded DataFrame (first sheet).

    Raises:
        ValueError: If the Excel file is empty or cannot be read.
        Exception: For any other read error.
    """
    try:
        file.seek(0)
        df = pd.read_excel(file, engine="openpyxl")
        if df.empty:
            raise ValueError("The Excel file contains no data.")
        return df
    except ValueError:
        raise
    except Exception as exc:
        raise ValueError(f"Failed to read Excel file: {str(exc)}") from exc


def load_dataset(file) -> Tuple[pd.DataFrame, str]:
    """
    Load a dataset from an uploaded file, auto-detecting type by extension.

    Args:
        file: Streamlit UploadedFile object.

    Returns:
        Tuple of (DataFrame, file_extension).

    Raises:
        ValueError: If file type is unsupported or loading fails.
    """
    file_ext = Path(file.name).suffix.lower()

    try:
        if file_ext == ".csv":
            df = load_csv(file)
        elif file_ext in (".xlsx", ".xls"):
            df = load_excel(file)
        else:
            raise ValueError(f"Unsupported file extension: {file_ext}")

        if df.empty:
            raise ValueError("The uploaded file contains no data.")

        return df, file_ext

    except ValueError:
        raise
    except Exception as exc:
        raise ValueError(f"Failed to load dataset: {str(exc)}") from exc
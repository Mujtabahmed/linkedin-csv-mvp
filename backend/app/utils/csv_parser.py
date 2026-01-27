import pandas as pd
import chardet
from typing import List, Dict, Any, Optional
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


class CSVParser:
    """Parse LinkedIn CSV exports with encoding detection and flexible column mapping."""

    # Common column name variations for LinkedIn CSV exports
    COLUMN_MAPPINGS = {
        "first_name": ["First Name", "FirstName", "first_name", "Given Name"],
        "last_name": ["Last Name", "LastName", "last_name", "Family Name", "Surname"],
        "full_name": ["Full Name", "FullName", "full_name", "Name", "Contact Name"],
        "email": ["Email", "Email Address", "email", "email_address", "E-mail"],
        "company": ["Company", "company", "Organization", "Current Company"],
        "position": ["Position", "position", "Title", "Job Title", "Current Position"],
        "connected_on": ["Connected On", "connected_on", "Connection Date", "Date Connected"],
        "linkedin_url": ["LinkedIn URL", "linkedin_url", "Profile URL", "URL", "LinkedIn Profile"],
    }

    @staticmethod
    def detect_encoding(file_path: str) -> str:
        """Detect file encoding using chardet."""
        try:
            with open(file_path, "rb") as f:
                raw_data = f.read(10000)  # Read first 10KB
                result = chardet.detect(raw_data)
                encoding = result["encoding"]
                confidence = result["confidence"]

                logger.info(
                    f"Detected encoding: {encoding} with {confidence:.2%} confidence"
                )

                # Default to utf-8 if confidence is low
                if confidence < 0.7:
                    logger.warning(
                        f"Low confidence ({confidence:.2%}), defaulting to utf-8"
                    )
                    return "utf-8"

                return encoding
        except Exception as e:
            logger.error(f"Failed to detect encoding: {e}, defaulting to utf-8")
            return "utf-8"

    @staticmethod
    def find_column(df: pd.DataFrame, target_field: str) -> Optional[str]:
        """Find the actual column name in DataFrame for a target field."""
        possible_names = CSVParser.COLUMN_MAPPINGS.get(target_field, [])

        for col in df.columns:
            if col in possible_names:
                return col

        # Try case-insensitive match
        for col in df.columns:
            for possible in possible_names:
                if col.lower() == possible.lower():
                    return col

        return None

    @staticmethod
    def parse_csv(file_path: str, uploaded_by_email: str, upload_id: str) -> List[Dict[str, Any]]:
        """
        Parse CSV file and return list of connection dictionaries.

        Args:
            file_path: Path to CSV file
            uploaded_by_email: Email of team member who uploaded
            upload_id: Upload ID for tracking

        Returns:
            List of connection dictionaries
        """
        try:
            # Detect encoding
            encoding = CSVParser.detect_encoding(file_path)

            # Read CSV
            df = pd.read_csv(file_path, encoding=encoding)

            logger.info(f"CSV loaded: {len(df)} rows, {len(df.columns)} columns")
            logger.info(f"Columns: {df.columns.tolist()}")

            # Map columns to standardized field names
            field_mapping = {}
            for target_field in CSVParser.COLUMN_MAPPINGS.keys():
                actual_col = CSVParser.find_column(df, target_field)
                if actual_col:
                    field_mapping[target_field] = actual_col

            logger.info(f"Field mapping: {field_mapping}")

            # Parse rows
            connections = []
            for idx, row in df.iterrows():
                try:
                    connection = CSVParser._parse_row(row, field_mapping, upload_id)
                    if connection:  # Only add if we have some data
                        connections.append(connection)
                except Exception as e:
                    logger.warning(f"Failed to parse row {idx}: {e}")
                    continue

            logger.info(f"Successfully parsed {len(connections)} connections")
            return connections

        except Exception as e:
            logger.error(f"Failed to parse CSV: {e}")
            raise

    @staticmethod
    def _parse_row(row: pd.Series, field_mapping: Dict[str, str], upload_id: str) -> Optional[Dict[str, Any]]:
        """Parse a single CSV row."""
        connection = {"upload_id": upload_id}

        # Extract mapped fields
        for target_field, actual_col in field_mapping.items():
            value = row.get(actual_col)
            if pd.notna(value):  # Skip NaN values
                connection[target_field] = str(value).strip()

        # Build full_name if not present
        if "full_name" not in connection:
            first = connection.get("first_name", "")
            last = connection.get("last_name", "")
            if first or last:
                connection["full_name"] = f"{first} {last}".strip()

        # Skip if no meaningful data
        if not connection.get("full_name") and not connection.get("email"):
            return None

        # Store raw data for audit
        connection["raw_data"] = row.to_dict()

        return connection

    @staticmethod
    def validate_csv_structure(file_path: str) -> Dict[str, Any]:
        """
        Validate CSV structure and return summary.

        Returns:
            {
                "valid": bool,
                "row_count": int,
                "columns": list,
                "errors": list,
                "warnings": list
            }
        """
        errors = []
        warnings = []

        try:
            # Detect encoding
            encoding = CSVParser.detect_encoding(file_path)

            # Try to read CSV
            df = pd.read_csv(file_path, encoding=encoding)

            # Check for empty file
            if len(df) == 0:
                errors.append("CSV file is empty")

            # Check for required fields (at least name or email)
            has_name = any(
                CSVParser.find_column(df, field)
                for field in ["full_name", "first_name", "last_name"]
            )
            has_email = CSVParser.find_column(df, "email") is not None

            if not has_name and not has_email:
                errors.append(
                    "CSV must contain at least name columns (First Name, Last Name) or Email column"
                )

            # Warnings for missing optional fields
            if not CSVParser.find_column(df, "company"):
                warnings.append("Company column not found")

            if not CSVParser.find_column(df, "position"):
                warnings.append("Position/Title column not found")

            return {
                "valid": len(errors) == 0,
                "row_count": len(df),
                "columns": df.columns.tolist(),
                "errors": errors,
                "warnings": warnings,
            }

        except Exception as e:
            return {
                "valid": False,
                "row_count": 0,
                "columns": [],
                "errors": [f"Failed to read CSV: {str(e)}"],
                "warnings": [],
            }


# Test function
if __name__ == "__main__":
    # Example usage
    parser = CSVParser()

    # Validate
    validation = parser.validate_csv_structure("sample.csv")
    print(f"Validation: {validation}")

    # Parse
    if validation["valid"]:
        connections = parser.parse_csv(
            "sample.csv", "john@emberai.com", "upload-123"
        )
        print(f"Parsed {len(connections)} connections")
        if connections:
            print(f"Sample: {connections[0]}")

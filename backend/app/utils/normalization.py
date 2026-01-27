import re
from nameparser import HumanName
from typing import Dict, Optional
import logging

try:
    from cleanco import basename
except ImportError:
    basename = None

logger = logging.getLogger(__name__)


class Normalizer:
    """Normalize names and company names for better matching."""

    # Common company suffixes to remove
    COMPANY_SUFFIXES = [
        "Inc.",
        "Inc",
        "LLC",
        "L.L.C.",
        "Corporation",
        "Corp.",
        "Corp",
        "Limited",
        "Ltd.",
        "Ltd",
        "Co.",
        "Company",
        "LLP",
        "LP",
        "PLC",
        "S.A.",
        "GmbH",
        "AG",
        "N.V.",
        "B.V.",
        "S.L.",
    ]

    @staticmethod
    def normalize_name(full_name: str) -> Dict[str, str]:
        """
        Normalize a person's name using nameparser.

        Args:
            full_name: Full name string (e.g., "Dr. Jonathan Smith Jr.")

        Returns:
            {
                "first_name": "jonathan",
                "last_name": "smith",
                "full_name": "jonathan smith",
                "original": "Dr. Jonathan Smith Jr."
            }
        """
        if not full_name:
            return {
                "first_name": "",
                "last_name": "",
                "full_name": "",
                "original": "",
            }

        try:
            # Parse name using nameparser
            name = HumanName(full_name)

            # Extract components
            first = name.first.lower().strip()
            last = name.last.lower().strip()

            # Handle middle names and suffixes
            middle = name.middle.lower().strip() if name.middle else ""

            # Build normalized full name (first + last, no titles/suffixes)
            normalized_full = f"{first} {last}".strip()

            # Handle common nicknames
            first = Normalizer._expand_nickname(first)

            return {
                "first_name": first,
                "last_name": last,
                "middle_name": middle,
                "full_name": normalized_full,
                "original": full_name,
            }

        except Exception as e:
            logger.warning(f"Failed to parse name '{full_name}': {e}")
            # Fallback to simple split
            parts = full_name.lower().strip().split()
            return {
                "first_name": parts[0] if parts else "",
                "last_name": parts[-1] if len(parts) > 1 else "",
                "full_name": " ".join(parts),
                "original": full_name,
            }

    @staticmethod
    def _expand_nickname(first_name: str) -> str:
        """Expand common nicknames to full names for better matching."""
        nickname_map = {
            "bob": "robert",
            "rob": "robert",
            "bill": "william",
            "will": "william",
            "dick": "richard",
            "rick": "richard",
            "jim": "james",
            "jimmy": "james",
            "jon": "jonathan",
            "joe": "joseph",
            "mike": "michael",
            "tom": "thomas",
            "dan": "daniel",
            "dave": "david",
            "chris": "christopher",
            "matt": "matthew",
            "steve": "stephen",
            "ben": "benjamin",
            "sam": "samuel",
            "alex": "alexander",
            "andy": "andrew",
            "tony": "anthony",
        }

        return nickname_map.get(first_name.lower(), first_name)

    @staticmethod
    def normalize_company(company_name: str) -> str:
        """
        Normalize company name by removing suffixes and standardizing format.

        Args:
            company_name: Company name (e.g., "Acme Corporation Inc.")

        Returns:
            Normalized company name (e.g., "acme")
        """
        if not company_name:
            return ""

        # Use cleanco if available
        if basename:
            try:
                normalized = basename(company_name)
                return normalized.lower().strip()
            except Exception as e:
                logger.debug(f"cleanco failed for '{company_name}': {e}")

        # Fallback: manual normalization
        normalized = company_name.lower().strip()

        # Remove common suffixes
        for suffix in Normalizer.COMPANY_SUFFIXES:
            # Remove suffix with various separators
            patterns = [
                f" {suffix}$",  # " Inc."
                f", {suffix}$",  # ", Inc."
                f".{suffix}$",  # ".Inc."
            ]
            for pattern in patterns:
                normalized = re.sub(
                    pattern, "", normalized, flags=re.IGNORECASE
                )

        # Remove extra whitespace
        normalized = re.sub(r"\s+", " ", normalized).strip()

        # Remove trailing periods
        normalized = normalized.rstrip(".")

        return normalized

    @staticmethod
    def normalize_email(email: str) -> str:
        """
        Normalize email address to lowercase.

        Args:
            email: Email address

        Returns:
            Normalized email (lowercase, trimmed)
        """
        if not email:
            return ""

        return email.lower().strip()

    @staticmethod
    def normalize_person(person_data: Dict) -> Dict:
        """
        Normalize all relevant fields of a person.

        Args:
            person_data: Person dictionary

        Returns:
            Dictionary with normalized fields
        """
        normalized = {}

        # Normalize name
        full_name = person_data.get("full_name", "")
        if not full_name and person_data.get("first_name") and person_data.get("last_name"):
            full_name = f"{person_data['first_name']} {person_data['last_name']}"

        name_parts = Normalizer.normalize_name(full_name)
        normalized.update(name_parts)

        # Normalize email
        if person_data.get("email"):
            normalized["email"] = Normalizer.normalize_email(person_data["email"])

        # Normalize company
        if person_data.get("current_company") or person_data.get("company"):
            company = person_data.get("current_company") or person_data.get("company")
            normalized["company"] = Normalizer.normalize_company(company)

        # Normalize LinkedIn URL
        if person_data.get("linkedin_url"):
            normalized["linkedin_url"] = (
                person_data["linkedin_url"].lower().strip()
            )

        return normalized

    @staticmethod
    def extract_domain_from_email(email: str) -> Optional[str]:
        """
        Extract domain from email address.

        Args:
            email: Email address (e.g., "john@acme.com")

        Returns:
            Domain (e.g., "acme.com") or None
        """
        if not email or "@" not in email:
            return None

        try:
            domain = email.split("@")[1].lower().strip()
            return domain
        except IndexError:
            return None

    @staticmethod
    def are_same_domain(email1: str, email2: str) -> bool:
        """Check if two emails have the same domain."""
        domain1 = Normalizer.extract_domain_from_email(email1)
        domain2 = Normalizer.extract_domain_from_email(email2)

        if not domain1 or not domain2:
            return False

        return domain1 == domain2


# Example usage and tests
if __name__ == "__main__":
    normalizer = Normalizer()

    # Test name normalization
    print("Name Normalization Tests:")
    print("-" * 50)

    test_names = [
        "Dr. Jonathan Smith Jr.",
        "Jon Smith",
        "J. Smith",
        "Smith, Jonathan",
        "Bob Johnson",
    ]

    for name in test_names:
        normalized = normalizer.normalize_name(name)
        print(f"{name:30} -> {normalized['full_name']}")

    print("\nCompany Normalization Tests:")
    print("-" * 50)

    test_companies = [
        "Acme Corporation Inc.",
        "Acme Corp.",
        "Acme Inc",
        "Acme",
        "Google LLC",
        "Microsoft Corporation",
        "Apple Inc.",
    ]

    for company in test_companies:
        normalized = normalizer.normalize_company(company)
        print(f"{company:30} -> {normalized}")

    print("\nEmail Domain Tests:")
    print("-" * 50)

    email1 = "john@acme.com"
    email2 = "jane@acme.com"
    email3 = "bob@other.com"

    print(f"{email1} and {email2}: Same domain? {normalizer.are_same_domain(email1, email2)}")
    print(f"{email1} and {email3}: Same domain? {normalizer.are_same_domain(email1, email3)}")

from rapidfuzz import fuzz, process
from typing import Dict, List, Tuple, Optional
import logging

logger = logging.getLogger(__name__)


class FuzzyMatcher:
    """Fuzzy matching utilities for entity resolution."""

    def __init__(
        self,
        name_weight: float = 0.6,
        company_weight: float = 0.4,
        same_company_bonus: float = 0.15,
    ):
        """
        Initialize fuzzy matcher with weights.

        Args:
            name_weight: Weight for name similarity (default 0.6)
            company_weight: Weight for company similarity (default 0.4)
            same_company_bonus: Bonus for exact company match after normalization (default 0.15)
        """
        self.name_weight = name_weight
        self.company_weight = company_weight
        self.same_company_bonus = same_company_bonus

    def calculate_name_similarity(self, name1: str, name2: str) -> float:
        """
        Calculate name similarity using multiple algorithms.

        Returns similarity score between 0.0 and 1.0
        """
        if not name1 or not name2:
            return 0.0

        name1 = name1.lower().strip()
        name2 = name2.lower().strip()

        # Exact match
        if name1 == name2:
            return 1.0

        # Token sort ratio (handles word order differences)
        # "Jon Smith" vs "Smith Jon" -> high similarity
        token_sort = fuzz.token_sort_ratio(name1, name2) / 100.0

        # Partial ratio (handles substring matches)
        # "Jonathan Smith" vs "Jon Smith" -> high similarity
        partial = fuzz.partial_ratio(name1, name2) / 100.0

        # Weighted average (prefer token sort for full names)
        similarity = (token_sort * 0.7) + (partial * 0.3)

        return similarity

    def calculate_company_similarity(self, company1: str, company2: str) -> float:
        """
        Calculate company similarity.

        Returns similarity score between 0.0 and 1.0
        """
        if not company1 or not company2:
            return 0.0

        company1 = company1.lower().strip()
        company2 = company2.lower().strip()

        # Exact match
        if company1 == company2:
            return 1.0

        # Token set ratio (handles different word orders and extra tokens)
        # "Acme Corporation Inc" vs "Acme Corp" -> high similarity
        similarity = fuzz.token_set_ratio(company1, company2) / 100.0

        return similarity

    def calculate_confidence(
        self,
        person1: Dict,
        person2: Dict,
        normalized1: Dict = None,
        normalized2: Dict = None,
    ) -> float:
        """
        Calculate confidence score for potential duplicate match.

        Args:
            person1: First person dict
            person2: Second person dict
            normalized1: Optional pre-normalized data for person1
            normalized2: Optional pre-normalized data for person2

        Returns:
            Confidence score between 0.0 and 1.0
        """
        # Deterministic matches (100% confidence)
        if person1.get("email") and person2.get("email"):
            if person1["email"].lower() == person2["email"].lower():
                return 1.0

        if person1.get("linkedin_url") and person2.get("linkedin_url"):
            if person1["linkedin_url"].lower() == person2["linkedin_url"].lower():
                return 1.0

        # Use normalized data if provided, otherwise use raw data
        name1 = (
            normalized1.get("full_name")
            if normalized1
            else person1.get("full_name", "")
        )
        name2 = (
            normalized2.get("full_name")
            if normalized2
            else person2.get("full_name", "")
        )
        company1 = (
            normalized1.get("company")
            if normalized1
            else person1.get("current_company", "")
        )
        company2 = (
            normalized2.get("company")
            if normalized2
            else person2.get("current_company", "")
        )

        # Calculate similarities
        name_sim = self.calculate_name_similarity(name1, name2)
        company_sim = self.calculate_company_similarity(company1, company2)

        # Weighted confidence score
        base_confidence = (
            name_sim * self.name_weight + company_sim * self.company_weight
        )

        # Bonus for exact company match (after normalization)
        if company_sim >= 0.95:  # Near-exact company match
            base_confidence = min(base_confidence + self.same_company_bonus, 1.0)

        return base_confidence

    def find_best_matches(
        self,
        query_person: Dict,
        candidate_persons: List[Dict],
        threshold: float = 0.5,
        top_k: int = 5,
    ) -> List[Tuple[Dict, float]]:
        """
        Find best matching candidates for a query person.

        Args:
            query_person: Person to find matches for
            candidate_persons: List of candidate persons
            threshold: Minimum confidence threshold (default 0.5)
            top_k: Return top K matches (default 5)

        Returns:
            List of (person, confidence) tuples sorted by confidence
        """
        matches = []

        for candidate in candidate_persons:
            # Skip self-comparison
            if query_person.get("id") == candidate.get("id"):
                continue

            confidence = self.calculate_confidence(query_person, candidate)

            if confidence >= threshold:
                matches.append((candidate, confidence))

        # Sort by confidence (descending)
        matches.sort(key=lambda x: x[1], reverse=True)

        return matches[:top_k]

    def is_likely_duplicate(
        self, person1: Dict, person2: Dict, auto_merge_threshold: float = 0.9
    ) -> Tuple[bool, float]:
        """
        Check if two persons are likely duplicates.

        Args:
            person1: First person
            person2: Second person
            auto_merge_threshold: Threshold for auto-merge (default 0.9)

        Returns:
            (is_duplicate, confidence) tuple
        """
        confidence = self.calculate_confidence(person1, person2)

        return (confidence >= auto_merge_threshold, confidence)

    def classify_match_type(self, confidence: float) -> str:
        """
        Classify match type based on confidence score.

        Returns:
            "exact" (1.0), "high" (0.9-0.99), "medium" (0.7-0.89),
            "low" (0.5-0.69), or "no_match" (<0.5)
        """
        if confidence == 1.0:
            return "exact"
        elif confidence >= 0.9:
            return "high"
        elif confidence >= 0.7:
            return "medium"
        elif confidence >= 0.5:
            return "low"
        else:
            return "no_match"


# Example usage and tests
if __name__ == "__main__":
    matcher = FuzzyMatcher()

    # Test case 1: "Jon Smith at Acme" vs "Jonathan Smith at Acme Corporation"
    person_a = {
        "full_name": "Jon Smith",
        "current_company": "Acme",
        "current_title": "VP Engineering",
    }

    person_b = {
        "full_name": "Jonathan Smith",
        "current_company": "Acme Corporation",
        "current_title": "VP Eng",
    }

    confidence = matcher.calculate_confidence(person_a, person_b)
    match_type = matcher.classify_match_type(confidence)

    print(f"Test 1: {person_a['full_name']} vs {person_b['full_name']}")
    print(f"Confidence: {confidence:.2%}")
    print(f"Match type: {match_type}")
    print()

    # Test case 2: Same email (deterministic match)
    person_c = {"full_name": "John Doe", "email": "john@acme.com"}
    person_d = {"full_name": "J. Doe", "email": "john@acme.com"}

    confidence2 = matcher.calculate_confidence(person_c, person_d)
    print(f"Test 2: Same email")
    print(f"Confidence: {confidence2:.2%} (should be 100%)")
    print()

    # Test case 3: Different people, same company
    person_e = {"full_name": "Alice Johnson", "current_company": "Google"}
    person_f = {"full_name": "Bob Smith", "current_company": "Google"}

    confidence3 = matcher.calculate_confidence(person_e, person_f)
    print(f"Test 3: Different people, same company")
    print(f"Confidence: {confidence3:.2%} (should be low)")

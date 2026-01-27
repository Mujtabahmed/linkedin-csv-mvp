import logging
from typing import List, Dict, Any, Tuple
from collections import defaultdict

from app.utils.fuzzy_matching import FuzzyMatcher
from app.utils.normalization import Normalizer
from app.db.neo4j_client import neo4j_client
from app.db.postgres_client import postgres_client
from app.config.settings import settings

logger = logging.getLogger(__name__)


class EntityResolutionService:
    """Service for detecting and merging duplicate entities."""

    def __init__(self):
        self.fuzzy_matcher = FuzzyMatcher()
        self.normalizer = Normalizer()
        self.auto_merge_threshold = settings.AUTO_MERGE_THRESHOLD  # 0.9
        self.review_threshold = settings.FUZZY_MATCH_THRESHOLD  # 0.5

    def find_duplicates(self, limit: int = 1000) -> List[Dict[str, Any]]:
        """
        Find potential duplicate persons using fuzzy matching with blocking.

        Returns:
            List of match candidates with confidence scores
        """
        logger.info("Starting entity resolution...")

        # Get all persons from Neo4j
        all_persons = neo4j_client.get_all_persons(limit=limit)

        if not all_persons:
            logger.warning("No persons found for deduplication")
            return []

        logger.info(f"Found {len(all_persons)} persons to deduplicate")

        # Group by company for blocking (reduce O(n²) comparisons)
        company_blocks = self._create_company_blocks(all_persons)

        # Find duplicates within each block
        all_matches = []

        for company, persons in company_blocks.items():
            if len(persons) < 2:
                continue  # No need to compare if only one person

            logger.info(f"Processing company block '{company}' with {len(persons)} persons")
            matches = self._find_duplicates_in_block(persons)
            all_matches.extend(matches)

        logger.info(f"Found {len(all_matches)} potential duplicates")

        # Sort by confidence (highest first)
        all_matches.sort(key=lambda x: x["confidence"], reverse=True)

        return all_matches

    def _create_company_blocks(self, persons: List[Dict]) -> Dict[str, List[Dict]]:
        """Group persons by normalized company name for blocking."""
        blocks = defaultdict(list)

        for person_data in persons:
            person = person_data["person"]
            company = person_data.get("company")

            if company:
                company_name = company.get("name", "")
            else:
                company_name = person.get("current_company", "")

            # Normalize company name
            normalized_company = self.normalizer.normalize_company(company_name) if company_name else "unknown"

            blocks[normalized_company].append(person)

        return blocks

    def _find_duplicates_in_block(self, persons: List[Dict]) -> List[Dict[str, Any]]:
        """Find duplicates within a company block using fuzzy matching."""
        matches = []

        for i in range(len(persons)):
            for j in range(i + 1, len(persons)):
                person_a = persons[i]
                person_b = persons[j]

                # Normalize both persons
                normalized_a = self.normalizer.normalize_person(person_a)
                normalized_b = self.normalizer.normalize_person(person_b)

                # Calculate confidence
                confidence = self.fuzzy_matcher.calculate_confidence(
                    person_a, person_b, normalized_a, normalized_b
                )

                # Only include if above review threshold
                if confidence >= self.review_threshold:
                    match_type = self.fuzzy_matcher.classify_match_type(confidence)

                    matches.append({
                        "person_a": person_a,
                        "person_b": person_b,
                        "confidence": confidence,
                        "match_type": match_type,
                        "should_auto_merge": confidence >= self.auto_merge_threshold,
                    })

        return matches

    def auto_merge_duplicates(self, matches: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Automatically merge high-confidence duplicates.

        Args:
            matches: List of match candidates

        Returns:
            {
                "merged_count": int,
                "skipped_count": int,
                "errors": list
            }
        """
        merged_count = 0
        skipped_count = 0
        errors = []

        for match in matches:
            if not match["should_auto_merge"]:
                skipped_count += 1
                continue

            try:
                person_a = match["person_a"]
                person_b = match["person_b"]
                confidence = match["confidence"]

                # Merge person_b into person_a
                self.merge_persons(
                    person_a["id"],
                    person_b["id"],
                    confidence,
                    merge_reason="auto_merge_high_confidence",
                )

                merged_count += 1
                logger.info(
                    f"Auto-merged {person_b.get('full_name')} into {person_a.get('full_name')} "
                    f"(confidence: {confidence:.2%})"
                )

            except Exception as e:
                logger.error(f"Failed to merge persons: {e}")
                errors.append({
                    "person_a_id": person_a.get("id"),
                    "person_b_id": person_b.get("id"),
                    "error": str(e),
                })

        return {
            "merged_count": merged_count,
            "skipped_count": skipped_count,
            "errors": errors,
        }

    def merge_persons(
        self,
        keep_id: str,
        merge_id: str,
        confidence: float,
        merge_reason: str = "manual",
    ) -> bool:
        """
        Merge two person entities.

        Args:
            keep_id: ID of person to keep
            merge_id: ID of person to merge into keep_id
            confidence: Confidence score of match
            merge_reason: Reason for merge

        Returns:
            Success boolean
        """
        try:
            # Get both persons
            person_keep = neo4j_client.get_person_by_id(keep_id)
            person_merge = neo4j_client.get_person_by_id(merge_id)

            if not person_keep or not person_merge:
                raise ValueError("One or both persons not found")

            # Merge data (keep most complete values)
            merged_data = self._merge_person_data(person_keep, person_merge)

            # Update person_keep with merged data
            neo4j_client.update_person(keep_id, merged_data)

            # Transfer relationships from person_merge to person_keep
            # (This would require custom Cypher queries to move relationships)
            # For MVP, we'll use a simpler approach: just delete person_merge
            # In production, you'd want to preserve all relationship history

            # Record merge history in PostgreSQL
            postgres_client.insert_merge_history({
                "canonical_person_id": keep_id,
                "merged_person_id": merge_id,
                "confidence": confidence,
                "merge_reason": merge_reason,
            })

            logger.info(f"Merged person {merge_id} into {keep_id}")

            return True

        except Exception as e:
            logger.error(f"Failed to merge persons: {e}")
            raise

    def _merge_person_data(self, person_a: Dict, person_b: Dict) -> Dict:
        """
        Merge data from two persons, keeping most complete values.

        Args:
            person_a: First person (canonical)
            person_b: Second person (to be merged)

        Returns:
            Merged data dictionary
        """
        merged = {}

        # Fields to merge
        fields = [
            "full_name",
            "first_name",
            "last_name",
            "email",
            "linkedin_url",
            "current_title",
            "current_company",
        ]

        for field in fields:
            val_a = person_a.get(field)
            val_b = person_b.get(field)

            # Prefer non-null, non-empty values
            if val_a:
                merged[field] = val_a
            elif val_b:
                merged[field] = val_b

            # For some fields, prefer longer/more detailed values
            if field in ["current_title", "full_name"]:
                if val_a and val_b:
                    merged[field] = val_a if len(val_a) >= len(val_b) else val_b

        return merged

    def get_matches_for_review(
        self, min_confidence: float = 0.5, max_confidence: float = 0.9
    ) -> List[Dict[str, Any]]:
        """
        Get matches that need human review (between thresholds).

        Args:
            min_confidence: Minimum confidence (default 0.5)
            max_confidence: Maximum confidence (default 0.9)

        Returns:
            List of matches for review
        """
        all_matches = self.find_duplicates()

        review_matches = [
            match
            for match in all_matches
            if min_confidence <= match["confidence"] < max_confidence
        ]

        return review_matches


# Global entity resolution service instance
entity_resolution_service = EntityResolutionService()

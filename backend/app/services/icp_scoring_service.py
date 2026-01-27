import logging
from typing import List, Dict, Any, Optional

from app.db.neo4j_client import neo4j_client
from app.config.icp_config import icp_config
from app.utils.prompt_templates import format_icp_reasoning_prompt
from app.integrations.openai_client import openai_client

logger = logging.getLogger(__name__)


class ICPScoringService:
    """Service for calculating ICP scores for prospects."""

    def __init__(self):
        self.icp_config = icp_config

    def calculate_score(
        self,
        person: Dict[str, Any],
        company: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Calculate ICP score for a person.

        Args:
            person: Person data
            company: Company data (optional)

        Returns:
            {
                "person_fit_score": float (0-100),
                "company_fit_score": float (0-100),
                "relationship_strength_score": float (0-100),
                "overall_icp_score": float (0-100),
                "icp_tier": str (A/B/C/D),
                "reasoning": str
            }
        """
        # Calculate person fit
        person_fit = self._calculate_person_fit(person)

        # Calculate company fit
        company_fit = self._calculate_company_fit(company) if company else 50.0

        # Calculate relationship strength
        relationship_strength = self._calculate_relationship_strength(person)

        # Calculate overall score
        overall_score = self.icp_config.calculate_overall_score(
            company_fit, person_fit, relationship_strength
        )

        # Get tier
        tier = self.icp_config.get_tier(overall_score)

        # Generate reasoning (optional, can be expensive)
        reasoning = self._generate_reasoning(
            person, company, person_fit, company_fit, relationship_strength, overall_score, tier
        )

        return {
            "person_fit_score": person_fit,
            "company_fit_score": company_fit,
            "relationship_strength_score": relationship_strength,
            "overall_icp_score": overall_score,
            "icp_tier": tier,
            "scoring_reasoning": reasoning,
        }

    def _calculate_person_fit(self, person: Dict[str, Any]) -> float:
        """Calculate person fit score (0-100)."""
        seniority = person.get("seniority_level", "Unknown")
        function = person.get("function", "Unknown")
        is_decision_maker = person.get("is_decision_maker")

        # Extract title keywords
        title = person.get("current_title", "").lower()
        title_keywords = []
        for keyword in self.icp_config.PERSON_FIT_CRITERIA["title_keywords"].keys():
            if keyword.lower() in title:
                title_keywords.append(keyword)

        # Calculate using ICP config
        person_fit = self.icp_config.get_person_fit_score(
            seniority=seniority,
            function=function,
            is_decision_maker=is_decision_maker,
            title_keywords=title_keywords,
        )

        return person_fit

    def _calculate_company_fit(self, company: Optional[Dict[str, Any]]) -> float:
        """Calculate company fit score (0-100)."""
        if not company:
            return 50.0  # Neutral score for unknown company

        funding_stage = company.get("funding_stage", "Unknown")
        employee_count = company.get("employee_count", "Unknown")
        industry = company.get("industry", "Unknown")

        # Growth signals (would need additional data)
        growth_signals = []

        # Calculate using ICP config
        company_fit = self.icp_config.get_company_fit_score(
            funding_stage=funding_stage,
            employee_size=employee_count,
            industry=industry,
            growth_signals=growth_signals,
        )

        return company_fit

    def _calculate_relationship_strength(self, person: Dict[str, Any]) -> float:
        """Calculate relationship strength score (0-100)."""
        connection_degree = person.get("connection_degree", "Unknown")

        # For MVP, we don't track multiple paths, so set to False
        has_multiple_paths = False

        # Calculate using ICP config
        relationship_strength = self.icp_config.get_relationship_strength_score(
            connection_degree=connection_degree,
            has_multiple_paths=has_multiple_paths,
        )

        return relationship_strength

    def _generate_reasoning(
        self,
        person: Dict,
        company: Optional[Dict],
        person_fit: float,
        company_fit: float,
        relationship_strength: float,
        overall_score: float,
        tier: str,
    ) -> str:
        """Generate reasoning for ICP score (simple rule-based for MVP)."""
        # For MVP, use simple rule-based reasoning instead of LLM (save costs)
        reasons = []

        # Person fit analysis
        if person_fit >= 70:
            reasons.append(f"Strong person fit ({person_fit:.0f}/100): Good match on seniority and function")
        elif person_fit >= 50:
            reasons.append(f"Moderate person fit ({person_fit:.0f}/100): Some alignment with ICP")
        else:
            reasons.append(f"Weak person fit ({person_fit:.0f}/100): Limited match with target profile")

        # Company fit analysis
        if company:
            if company_fit >= 70:
                reasons.append(f"Strong company fit ({company_fit:.0f}/100): Right stage and size")
            elif company_fit >= 50:
                reasons.append(f"Moderate company fit ({company_fit:.0f}/100): Some gaps in ideal profile")
            else:
                reasons.append(f"Weak company fit ({company_fit:.0f}/100): Outside target criteria")
        else:
            reasons.append("Company data unavailable for full assessment")

        # Tier recommendation
        if tier == "A":
            reasons.append("Priority prospect - schedule outreach immediately")
        elif tier == "B":
            reasons.append("Good prospect - add to outreach queue")
        elif tier == "C":
            reasons.append("Possible prospect - consider for future campaigns")
        else:
            reasons.append("Low priority - deprioritize or nurture long-term")

        return ". ".join(reasons) + "."

    def score_persons(
        self, person_ids: List[str] = None, limit: int = 100
    ) -> Dict[str, Any]:
        """
        Score multiple persons and update their ICP scores in Neo4j.

        Args:
            person_ids: Specific person IDs to score (None = score all)
            limit: Max number of persons to score

        Returns:
            {
                "scored_count": int,
                "errors": list
            }
        """
        scored_count = 0
        errors = []

        try:
            # Get persons to score
            if person_ids:
                persons_data = [
                    {"person": neo4j_client.get_person_by_id(pid), "company": None}
                    for pid in person_ids
                ]
                persons_data = [pd for pd in persons_data if pd["person"]]
            else:
                persons_data = neo4j_client.get_all_persons(limit=limit)

            logger.info(f"Scoring {len(persons_data)} persons...")

            for person_data in persons_data:
                try:
                    person = person_data["person"]
                    company = person_data.get("company")

                    # Calculate score
                    score_result = self.calculate_score(person, company)

                    # Update person in Neo4j
                    updates = {
                        "person_fit_score": score_result["person_fit_score"],
                        "company_fit_score": score_result["company_fit_score"],
                        "overall_icp_score": score_result["overall_icp_score"],
                        "icp_tier": score_result["icp_tier"],
                        "scoring_reasoning": score_result["scoring_reasoning"],
                    }

                    neo4j_client.update_person(person["id"], updates)
                    scored_count += 1

                except Exception as e:
                    logger.error(f"Failed to score person {person.get('id')}: {e}")
                    errors.append({
                        "person_id": person.get("id"),
                        "error": str(e),
                    })

            logger.info(f"Scored {scored_count} persons with {len(errors)} errors")

            return {
                "scored_count": scored_count,
                "errors": errors,
            }

        except Exception as e:
            logger.error(f"Scoring failed: {e}")
            return {
                "scored_count": scored_count,
                "errors": [{"error": str(e)}],
            }

    def get_leaderboard(
        self, tier: Optional[str] = None, min_score: float = 0, limit: int = 100
    ) -> List[Dict[str, Any]]:
        """
        Get ICP leaderboard (top prospects).

        Args:
            tier: Filter by tier (A/B/C/D)
            min_score: Minimum ICP score
            limit: Max results

        Returns:
            List of prospects with scores
        """
        prospects = neo4j_client.search_prospects(
            min_score=min_score,
            tier=tier,
            limit=limit,
        )

        return prospects


# Global ICP scoring service instance
icp_scoring_service = ICPScoringService()

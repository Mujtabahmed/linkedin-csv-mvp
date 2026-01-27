"""
ICP (Ideal Customer Profile) Configuration for Ember AI

Target: Engineering leaders (VPs, Directors, Managers, CTOs)
at growing tech companies (Series A-C, 50-500 employees)
"""

from typing import Dict, List


class ICPConfig:
    """Configuration for ICP scoring algorithm."""

    # Overall dimension weights (must sum to 1.0)
    COMPANY_FIT_WEIGHT = 0.40
    PERSON_FIT_WEIGHT = 0.40
    RELATIONSHIP_STRENGTH_WEIGHT = 0.20

    # Company Fit Criteria (max 75 points)
    COMPANY_FIT_CRITERIA = {
        "funding_stage": {
            "Series A": 30,
            "Series B": 30,
            "Series C": 30,
            "Seed": 15,
            "Series D": 20,
            "Series E+": 10,
            "Pre-seed": 10,
            "Public": 0,
            "Unknown": 15,  # Neutral score for unknown
        },
        "employee_size": {
            "50-200": 20,
            "200-500": 20,
            "10-50": 10,
            "500-1000": 5,
            "1-10": 5,
            "1000+": 0,
            "Unknown": 10,
        },
        "industry": {
            "Technology": 15,
            "SaaS": 15,
            "Software": 15,
            "FinTech": 12,
            "HealthTech": 12,
            "AI/ML": 15,
            "DevTools": 15,
            "Enterprise Software": 13,
            "Consumer Tech": 10,
            "E-commerce": 8,
            "Unknown": 8,
        },
        "growth_signals": {
            "recent_funding": 10,
            "hiring": 5,
            "expansion": 5,
        },
    }

    # Person Fit Criteria (max 70 points)
    PERSON_FIT_CRITERIA = {
        "seniority": {
            "C-Level": 25,  # CTO, CIO, etc.
            "VP": 25,
            "Director": 22,
            "Manager": 18,
            "Senior": 10,
            "IC": 5,  # Individual Contributor
            "Founder": 25,
            "Unknown": 12,
        },
        "function": {
            "Engineering": 20,
            "Product": 18,
            "Technology": 20,
            "DevOps": 18,
            "Platform": 18,
            "Infrastructure": 18,
            "CTO Office": 20,
            "Sales": 8,
            "Marketing": 8,
            "Operations": 10,
            "Finance": 5,
            "HR": 5,
            "Unknown": 10,
        },
        "decision_maker": {
            True: 15,
            False: 5,
            None: 10,
        },
        "title_keywords": {
            "AI": 5,
            "ML": 5,
            "DevTools": 5,
            "Platform": 5,
            "Developer": 5,
            "API": 3,
            "Cloud": 3,
            "Architecture": 3,
        },
    }

    # Relationship Strength (max 25 points)
    RELATIONSHIP_STRENGTH = {
        "1st": 20,
        "2nd": 12,
        "3rd": 6,
        "Unknown": 10,
        "multiple_paths_bonus": 5,
    }

    # Tier classification thresholds
    TIER_THRESHOLDS = {
        "A": 80,  # 80-100
        "B": 60,  # 60-79
        "C": 40,  # 40-59
        "D": 0,   # 0-39
    }

    # Max scores for normalization
    MAX_COMPANY_FIT = 75
    MAX_PERSON_FIT = 70
    MAX_RELATIONSHIP_STRENGTH = 25

    @classmethod
    def get_tier(cls, score: float) -> str:
        """Get tier classification based on score."""
        if score >= cls.TIER_THRESHOLDS["A"]:
            return "A"
        elif score >= cls.TIER_THRESHOLDS["B"]:
            return "B"
        elif score >= cls.TIER_THRESHOLDS["C"]:
            return "C"
        else:
            return "D"

    @classmethod
    def get_company_fit_score(
        cls,
        funding_stage: str = "Unknown",
        employee_size: str = "Unknown",
        industry: str = "Unknown",
        growth_signals: List[str] = None,
    ) -> float:
        """Calculate company fit score (0-100)."""
        score = 0
        growth_signals = growth_signals or []

        # Funding stage
        score += cls.COMPANY_FIT_CRITERIA["funding_stage"].get(funding_stage, 10)

        # Employee size
        score += cls.COMPANY_FIT_CRITERIA["employee_size"].get(employee_size, 10)

        # Industry
        score += cls.COMPANY_FIT_CRITERIA["industry"].get(industry, 8)

        # Growth signals
        for signal in growth_signals:
            score += cls.COMPANY_FIT_CRITERIA["growth_signals"].get(signal, 0)

        # Normalize to 0-100
        normalized = (score / cls.MAX_COMPANY_FIT) * 100
        return min(normalized, 100.0)

    @classmethod
    def get_person_fit_score(
        cls,
        seniority: str = "Unknown",
        function: str = "Unknown",
        is_decision_maker: bool = None,
        title_keywords: List[str] = None,
    ) -> float:
        """Calculate person fit score (0-100)."""
        score = 0
        title_keywords = title_keywords or []

        # Seniority
        score += cls.PERSON_FIT_CRITERIA["seniority"].get(seniority, 12)

        # Function
        score += cls.PERSON_FIT_CRITERIA["function"].get(function, 10)

        # Decision maker
        score += cls.PERSON_FIT_CRITERIA["decision_maker"].get(is_decision_maker, 10)

        # Title keywords (sum up to max 10 points)
        keyword_score = 0
        for keyword in title_keywords:
            keyword_score += cls.PERSON_FIT_CRITERIA["title_keywords"].get(keyword, 0)
        score += min(keyword_score, 10)

        # Normalize to 0-100
        normalized = (score / cls.MAX_PERSON_FIT) * 100
        return min(normalized, 100.0)

    @classmethod
    def get_relationship_strength_score(
        cls, connection_degree: str = "Unknown", has_multiple_paths: bool = False
    ) -> float:
        """Calculate relationship strength score (0-100)."""
        score = cls.RELATIONSHIP_STRENGTH.get(connection_degree, 10)

        if has_multiple_paths:
            score += cls.RELATIONSHIP_STRENGTH["multiple_paths_bonus"]

        # Normalize to 0-100
        normalized = (score / cls.MAX_RELATIONSHIP_STRENGTH) * 100
        return min(normalized, 100.0)

    @classmethod
    def calculate_overall_score(
        cls, company_fit: float, person_fit: float, relationship_strength: float
    ) -> float:
        """Calculate overall ICP score using weighted formula."""
        overall = (
            company_fit * cls.COMPANY_FIT_WEIGHT
            + person_fit * cls.PERSON_FIT_WEIGHT
            + relationship_strength * cls.RELATIONSHIP_STRENGTH_WEIGHT
        )
        return round(overall, 2)


# Global ICP config instance
icp_config = ICPConfig()

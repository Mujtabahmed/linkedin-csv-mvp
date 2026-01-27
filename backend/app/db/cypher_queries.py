"""
Reusable Cypher query templates for common graph operations.
"""

# ==================== Search Queries ====================

SEARCH_BY_COMPANY = """
MATCH (p:Person)-[:WORKS_AT]->(c:Company {name: $company_name})
RETURN p, c
ORDER BY p.overall_icp_score DESC
LIMIT $limit
"""

SEARCH_BY_TITLE = """
MATCH (p:Person)
WHERE p.current_title CONTAINS $title_keyword
OPTIONAL MATCH (p)-[:WORKS_AT]->(c:Company)
RETURN p, c
ORDER BY p.overall_icp_score DESC
LIMIT $limit
"""

SEARCH_BY_ICP_TIER = """
MATCH (p:Person {icp_tier: $tier})
OPTIONAL MATCH (p)-[:WORKS_AT]->(c:Company)
RETURN p, c
ORDER BY p.overall_icp_score DESC
LIMIT $limit
"""

SEARCH_WITH_FILTERS = """
MATCH (p:Person)
WHERE p.overall_icp_score >= $min_score
  {tier_filter}
  {seniority_filter}
  {function_filter}
OPTIONAL MATCH (p)-[:WORKS_AT]->(c:Company)
WHERE c.name =~ $company_pattern
RETURN p, c
ORDER BY p.overall_icp_score DESC
LIMIT $limit
"""

# ==================== Introduction Path Queries ====================

FIND_INTRODUCTION_PATH = """
MATCH (tm:TeamMember {email: $team_member_email})
MATCH (tm)<-[:UPLOADED_BY]-(upload:Upload)<-[:UPLOADED_BY]-(contact:Person)
MATCH (target:Person)-[:WORKS_AT]->(c:Company {name: $target_company})
MATCH path = shortestPath((contact)-[:KNOWS*1..{max_hops}]-(target))
RETURN DISTINCT
    contact.full_name AS introducer,
    contact.current_title AS introducer_title,
    target.full_name AS target_person,
    target.current_title AS target_title,
    target.overall_icp_score AS target_score,
    length(path) AS degrees,
    [node IN nodes(path) | node.full_name] AS path_names
ORDER BY degrees ASC, target_score DESC
LIMIT 10
"""

WHO_KNOWS_AT_COMPANY = """
MATCH (tm:TeamMember {email: $team_member_email})
MATCH (tm)<-[:UPLOADED_BY]-(upload:Upload)<-[:UPLOADED_BY]-(my_contact:Person)
MATCH (target:Person)-[:WORKS_AT]->(c:Company {name: $company_name})
MATCH (my_contact)-[:KNOWS]-(target)
RETURN DISTINCT
    my_contact.full_name AS my_connection,
    my_contact.current_company AS my_connection_company,
    target.full_name AS person_at_company,
    target.current_title AS their_title,
    target.overall_icp_score AS icp_score
ORDER BY icp_score DESC
"""

# ==================== Network Analysis ====================

GET_PERSON_NETWORK = """
MATCH (p:Person {id: $person_id})
OPTIONAL MATCH (p)-[r:KNOWS]-(connected:Person)
OPTIONAL MATCH (p)-[:WORKS_AT]->(c:Company)
RETURN p, collect(DISTINCT connected) AS connections, c
"""

GET_COMPANY_EMPLOYEES = """
MATCH (c:Company {name: $company_name})
MATCH (p:Person)-[:WORKS_AT]->(c)
RETURN p, c
ORDER BY p.overall_icp_score DESC
"""

FIND_COLLEAGUES = """
MATCH (p1:Person {id: $person_id})-[:WORKS_AT]->(c:Company)
MATCH (p2:Person)-[:WORKS_AT]->(c)
WHERE p1.id <> p2.id
RETURN p2, c
ORDER BY p2.overall_icp_score DESC
LIMIT 50
"""

# ==================== ICP Leaderboard ====================

GET_TOP_PROSPECTS = """
MATCH (p:Person)
WHERE p.overall_icp_score IS NOT NULL
OPTIONAL MATCH (p)-[:WORKS_AT]->(c:Company)
RETURN p, c
ORDER BY p.overall_icp_score DESC
LIMIT $limit
"""

GET_PROSPECTS_BY_TIER = """
MATCH (p:Person {icp_tier: $tier})
OPTIONAL MATCH (p)-[:WORKS_AT]->(c:Company)
RETURN p, c
ORDER BY p.overall_icp_score DESC
LIMIT $limit
"""

# ==================== Deduplication Queries ====================

FIND_POTENTIAL_DUPLICATES_BY_EMAIL = """
MATCH (p:Person)
WHERE p.email = $email
RETURN p
"""

FIND_POTENTIAL_DUPLICATES_BY_NAME_AND_COMPANY = """
MATCH (p:Person)
WHERE p.full_name =~ $name_pattern
  AND p.current_company =~ $company_pattern
RETURN p
"""

GET_ALL_PERSONS_FOR_DEDUPLICATION = """
MATCH (p:Person)
OPTIONAL MATCH (p)-[:WORKS_AT]->(c:Company)
RETURN p, c
ORDER BY p.created_at DESC
"""

# ==================== Enrichment Queries ====================

GET_PERSONS_NEEDING_ENRICHMENT = """
MATCH (p:Person)
WHERE p.seniority_level IS NULL
   OR p.function IS NULL
   OR p.is_decision_maker IS NULL
RETURN p
LIMIT $limit
"""

GET_COMPANIES_NEEDING_ENRICHMENT = """
MATCH (c:Company)
WHERE c.industry IS NULL
   OR c.employee_count IS NULL
   OR c.funding_stage IS NULL
RETURN c
LIMIT $limit
"""

# ==================== Statistics Queries ====================

GET_STATS = """
MATCH (p:Person)
OPTIONAL MATCH (c:Company)
OPTIONAL MATCH (tm:TeamMember)
RETURN
    count(DISTINCT p) AS total_people,
    count(DISTINCT c) AS total_companies,
    count(DISTINCT tm) AS total_team_members,
    avg(p.overall_icp_score) AS avg_icp_score,
    count(DISTINCT CASE WHEN p.icp_tier = 'A' THEN p END) AS tier_a_count,
    count(DISTINCT CASE WHEN p.icp_tier = 'B' THEN p END) AS tier_b_count,
    count(DISTINCT CASE WHEN p.icp_tier = 'C' THEN p END) AS tier_c_count,
    count(DISTINCT CASE WHEN p.icp_tier = 'D' THEN p END) AS tier_d_count
"""

# ==================== Merge Operations ====================

MERGE_PERSONS = """
MATCH (p1:Person {id: $keep_id})
MATCH (p2:Person {id: $merge_id})
OPTIONAL MATCH (p2)-[r2]->(connected)
CREATE (p1)-[r_new:KNOWS]->(connected)
SET r_new = properties(r2)
DETACH DELETE p2
RETURN p1
"""

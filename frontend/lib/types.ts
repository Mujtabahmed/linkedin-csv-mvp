export interface Person {
  id: string;
  full_name: string;
  email?: string;
  current_title?: string;
  current_company?: string;
  seniority_level?: string;
  function?: string;
  is_decision_maker?: boolean;
  overall_icp_score?: number;
  icp_tier?: string;
  scoring_reasoning?: string;
}

export interface Company {
  id: string;
  name: string;
  domain?: string;
  industry?: string;
  employee_count?: string;
  funding_stage?: string;
}

export interface Prospect {
  person: Person;
  company?: Company;
}

export interface UploadResponse {
  upload_id: string;
  status: string;
  row_count?: number;
  persons_created?: number;
  companies_created?: number;
  error?: string;
}

export interface LeaderboardResponse {
  prospects: Prospect[];
  total_count: number;
}

export interface SearchResponse {
  results: Prospect[];
  total_count: number;
  filters_applied: Record<string, any>;
}

export interface Stats {
  total_people: number;
  total_companies: number;
  total_team_members: number;
  avg_icp_score: number;
  tier_a_count: number;
  tier_b_count: number;
  tier_c_count: number;
  tier_d_count: number;
}

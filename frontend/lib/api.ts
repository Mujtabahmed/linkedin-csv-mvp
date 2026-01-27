const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export const api = {
  // Upload
  uploadCSV: async (file: File, uploadedBy: string, uploadedByEmail: string) => {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('uploaded_by', uploadedBy);
    formData.append('uploaded_by_email', uploadedByEmail);

    const response = await fetch(`${API_BASE_URL}/api/v1/upload/`, {
      method: 'POST',
      body: formData,
    });

    return response.json();
  },

  // Search
  searchProspects: async (params: any) => {
    const queryString = new URLSearchParams(params).toString();
    const response = await fetch(`${API_BASE_URL}/api/v1/search/?${queryString}`);
    return response.json();
  },

  getPersons: async (limit: number = 100) => {
    const response = await fetch(`${API_BASE_URL}/api/v1/search/persons?limit=${limit}`);
    return response.json();
  },

  // ICP Scoring
  calculateScores: async (person_ids?: string[], limit: number = 100) => {
    const response = await fetch(`${API_BASE_URL}/api/v1/score/calculate`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ person_ids, limit }),
    });
    return response.json();
  },

  getLeaderboard: async (tier?: string, min_score: number = 0, limit: number = 100) => {
    const params = new URLSearchParams({ min_score: min_score.toString(), limit: limit.toString() });
    if (tier) params.append('tier', tier);
    const response = await fetch(`${API_BASE_URL}/api/v1/score/leaderboard?${params}`);
    return response.json();
  },

  // Enrichment
  enrichPersons: async (person_ids?: string[], limit: number = 100) => {
    const response = await fetch(`${API_BASE_URL}/api/v1/enrich/persons`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ person_ids, limit }),
    });
    return response.json();
  },

  // Deduplication
  runDeduplication: async (limit: number = 1000) => {
    const response = await fetch(`${API_BASE_URL}/api/v1/dedupe/run?limit=${limit}`, {
      method: 'POST',
    });
    return response.json();
  },

  autoMerge: async () => {
    const response = await fetch(`${API_BASE_URL}/api/v1/dedupe/auto-merge`, {
      method: 'POST',
    });
    return response.json();
  },

  // Graph
  getStats: async () => {
    const response = await fetch(`${API_BASE_URL}/api/v1/graph/stats`);
    return response.json();
  },

  findIntroPath: async (team_member_email: string, target_company: string, max_hops: number = 2) => {
    const response = await fetch(`${API_BASE_URL}/api/v1/graph/intro-path`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ team_member_email, target_company, max_hops }),
    });
    return response.json();
  },
};

export default api;

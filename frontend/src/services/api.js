import axios from 'axios';

// Base URL for the backend API
const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

// Create axios instance
const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor
api.interceptors.request.use(
  (config) => {
    // Add any auth tokens here if needed
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor
api.interceptors.response.use(
  (response) => {
    return response;
  },
  (error) => {
    console.error('API Error:', error);
    return Promise.reject(error);
  }
);

// API endpoints
export const apiService = {
  // Voter Registration
  registerVoter: async (voterData) => {
    const response = await api.post('/api/voters/register', voterData);
    return response.data;
  },

  // Elections
  createElection: async (electionData) => {
    const response = await api.post('/api/elections/create', electionData);
    return response.data;
  },

  getElections: async () => {
    const response = await api.get('/api/elections');
    return response.data;
  },

  getElection: async (electionId) => {
    const response = await api.get(`/api/elections/${electionId}`);
    return response.data;
  },

  deleteElection: async (electionId) => {
    const response = await api.delete(`/api/elections/${electionId}`);
    return response.data;
  },

  // Ballots
  distributeBallots: async (electionId) => {
    const response = await api.post(`/api/elections/${electionId}/distribute`);
    return response.data;
  },

  getBallot: async (token) => {
    const response = await api.get(`/api/ballots/${token}`);
    return response.data;
  },

  // Votes
  submitVote: async (token, voteData) => {
    const response = await api.post(`/api/votes/submit`, {
      ballot_token: token,
      vote_data: voteData,
    });
    return response.data;
  },

  // Results
  calculateResults: async (electionId) => {
    const response = await api.post(`/api/elections/${electionId}/calculate-results`);
    return response.data;
  },

  getResults: async (electionId) => {
    const response = await api.get(`/api/elections/${electionId}/results`);
    return response.data;
  },

  announceResults: async (electionId) => {
    const response = await api.post(`/api/elections/${electionId}/announce`);
    return response.data;
  },

  // Statistics
  getSystemStats: async () => {
    const response = await api.get('/api/stats');
    return response.data;
  },

  // CrewAI Orchestration
  runCompleteElectionWorkflow: async (electionData) => {
    const response = await api.post('/api/crewai/complete-election', electionData);
    return response.data;
  },

  runVoterRegistrationWorkflow: async (votersData) => {
    const response = await api.post('/api/crewai/register-voters', votersData);
    return response.data;
  },

  runElectionMonitoringWorkflow: async (electionId) => {
    const response = await api.post(`/api/crewai/monitor-election/${electionId}`);
    return response.data;
  },

  getCrewAIStatus: async () => {
    const response = await api.get('/api/crewai/status');
    return response.data;
  },
};

export default api;

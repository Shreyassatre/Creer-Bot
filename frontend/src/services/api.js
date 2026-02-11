import axios from "axios";

const API_BASE = process.env.REACT_APP_API_URL || "http://localhost:8000";

const api = axios.create({
  baseURL: API_BASE,
  headers: {
    "Content-Type": "application/json",
  },
});

// Start a new chat session
export const startChat = async () => {
  const response = await api.post("/api/chat/start");
  return response.data;
};

// Send a message
export const sendMessage = async (conversationId, userMessage) => {
  const response = await api.post("/api/chat/message", {
    conversation_id: conversationId,
    user_message: userMessage,
  });
  return response.data;
};

// Update profile (called when profile_update_required = true)
export const updateProfile = async (conversationId) => {
  const response = await api.post("/api/chat/profile/update", {
    conversation_id: conversationId,
    user_message: "",
  });
  return response.data;
};

// Get profile (read-only)
export const getProfile = async (conversationId) => {
  const response = await api.get(`/api/chat/profile/${conversationId}`);
  return response.data;
};

// Analyze conversation (final)
export const analyzeChat = async (conversationId) => {
  const response = await api.post("/api/chat/analyze", {
    conversation_id: conversationId,
    user_message: "",
  });
  return response.data;
};

// Explore a career path
export const exploreCareer = async (careerPath) => {
  const response = await api.post("/api/career/explore", {
    career_path: careerPath,
  });
  return response.data;
};

export default api;

export const generateSop = async (conversationId) => {
  const response = await api.post("/api/career/generate-sop", {
    conversation_id: conversationId,
  });
  return response.data;
};

export const downloadReport = async (conversationId) => {
  const response = await api.post("/api/career/download-report", 
    { conversation_id: conversationId },
    { responseType: 'blob' } // Crucial for handling binary files
  );
  
  // Create a download link dynamically
  const url = window.URL.createObjectURL(new Blob([response.data]));
  const link = document.createElement('a');
  link.href = url;
  link.setAttribute('download', 'My_Career_Report.pdf');
  document.body.appendChild(link);
  link.click();
  link.remove();
};

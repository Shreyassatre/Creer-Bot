import React from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { FaTimes, FaBook, FaGlobe, FaChartLine, FaExternalLinkAlt } from "react-icons/fa";

const ExploreModal = ({ data, onClose }) => {
  if (!data) return null;

  return (
    <div className="analysis-overlay">
      <div className="analysis-dashboard explore-modal">
        <button className="analysis-close" onClick={onClose}>
          <FaTimes />
        </button>

        <div className="dashboard-header">
          <h2 className="analysis-title">🚀 Career Deep Dive</h2>
          <h3 className="explore-role-title">{data.career_path}</h3>
        </div>

        <div className="explore-grid">
          {/* Preparation Guide */}
          <div className="analysis-section">
            <h3><FaBook /> How to Prepare</h3>
            <div className="markdown-content">
              <ReactMarkdown remarkPlugins={[remarkGfm]}>
                {data.preparation_guide}
              </ReactMarkdown>
            </div>
          </div>

          {/* Current Trends */}
          <div className="analysis-section">
            <h3><FaChartLine /> Industry Trends</h3>
            <div className="markdown-content">
              <ReactMarkdown remarkPlugins={[remarkGfm]}>
                {data.current_trends}
              </ReactMarkdown>
            </div>
          </div>

          {/* Resources */}
          <div className="analysis-section full-width">
            <h3><FaGlobe /> Recommended Resources</h3>
            <div className="resources-list">
              {data.resources && data.resources.map((res, index) => {
                // Check if resource string looks like "Name: URL"
                const parts = res.split(': http');
                const label = parts[0];
                const link = parts.length > 1 ? 'http' + parts[1] : null;

                return (
                  <div key={index} className="resource-item">
                    {link ? (
                      <a href={link} target="_blank" rel="noopener noreferrer" className="resource-link">
                        <span className="res-label">{label}</span>
                        <FaExternalLinkAlt className="link-icon" />
                      </a>
                    ) : (
                      <span className="res-text">{res}</span>
                    )}
                  </div>
                );
              })}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default ExploreModal;
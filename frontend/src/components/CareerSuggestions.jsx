import React, { useState } from "react";
import { FaChartLine, FaArrowRight, FaChevronDown, FaChevronUp } from "react-icons/fa";

const ScoreBar = ({ score, confidence }) => {
  const percentage = Math.round(score * 100);
  const getColor = () => {
    if (score >= 0.7) return "#10b981";
    if (score >= 0.4) return "#f59e0b";
    return "#6b7280";
  };

  return (
    <div className="score-bar-container">
      <div className="score-bar">
        <div
          className="score-fill"
          style={{ width: `${percentage}%`, backgroundColor: getColor() }}
        />
      </div>
      <div className="score-labels">
        <span className="score-pct">{percentage}%</span>
        <span className={`confidence-badge ${confidence}`}>{confidence}</span>
      </div>
    </div>
  );
};

const CareerSuggestions = ({ careers, onExplore }) => {
  const [isExpanded, setIsExpanded] = useState(false);

  const hasData = careers && careers.length > 0;

  return (
    <div className="career-suggestions-wrapper">
      {/* Collapsed Header — always visible */}
      <button
        className={`career-collapse-header ${isExpanded ? "expanded" : ""}`}
        onClick={() => setIsExpanded(!isExpanded)}
      >
        <div className="collapse-header-left">
          <FaChartLine className="collapse-icon" />
          <span className="collapse-title">Career Matches</span>
          {hasData && (
            <span className="career-count-badge">{careers.length}</span>
          )}
        </div>
        <div className="collapse-header-right">
          {hasData && !isExpanded && (
            <span className="top-career-preview">
              {careers[0]?.career_path} ({Math.round(careers[0]?.match_score * 100)}%)
            </span>
          )}
          {isExpanded ? <FaChevronUp /> : <FaChevronDown />}
        </div>
      </button>

      {/* Expanded Content */}
      <div className={`career-collapse-body ${isExpanded ? "open" : ""}`}>
        {!hasData ? (
          <div className="career-empty-msg">
            Career matches will appear as we learn more about you.
          </div>
        ) : (
          <div className="career-list">
            {careers.map((career, index) => (
              <div key={index} className="career-card">
                <div className="career-card-header">
                  <span className="career-rank">#{index + 1}</span>
                  <h4 className="career-name">{career.career_path}</h4>
                </div>
                <ScoreBar
                  score={career.match_score}
                  confidence={career.confidence}
                />
                {career.supporting_signals &&
                  career.supporting_signals.length > 0 && (
                    <div className="career-signals">
                      {career.supporting_signals.map((signal, i) => (
                        <span key={i} className="signal-tag">
                          {signal}
                        </span>
                      ))}
                    </div>
                  )}
                {onExplore && (
                  <button
                    className="explore-button"
                    onClick={() => onExplore(career.career_path)}
                  >
                    Explore <FaArrowRight />
                  </button>
                )}
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export default CareerSuggestions;
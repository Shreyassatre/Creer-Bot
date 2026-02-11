import React from "react";
import ProfileCard from "./ProfileCard";
import CareerSuggestions from "./CareerSuggestions";

const SidePanel = ({
  profile,
  completeness,
  careers,
  isOpen,
  onToggle,
  profileUpdating,
  onExplore,
}) => {
  return (
    <>
      <button className="side-panel-toggle" onClick={onToggle}>
        {isOpen ? "✕" : "👤"}
      </button>

      <div className={`side-panel ${isOpen ? "open" : ""}`}>
        <div className="side-panel-header">
          <h2>Student Profile</h2>
          {profileUpdating && (
            <span className="updating-dot" title="Updating..." />
          )}
        </div>

        <div className="side-panel-content">
          {/* Minimal progress */}
          <div className="progress-strip">
            <span className="progress-label">Progress</span>
            <div className="progress-bar-mini">
              <div
                className="progress-fill-mini"
                style={{ width: `${completeness}%` }}
              />
            </div>
            <span className="progress-pct">{completeness}%</span>
          </div>

          {/* Profile details */}
          <ProfileCard profile={profile} />

          {/* Collapsible career suggestions */}
          <CareerSuggestions careers={careers} onExplore={onExplore} />
        </div>
      </div>
    </>
  );
};

export default SidePanel;
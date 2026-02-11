import React, { useState } from "react";
import { FaTimes, FaCopy, FaCheck } from "react-icons/fa";

const SopModal = ({ text, onClose }) => {
  const [copied, setCopied] = useState(false);

  const handleCopy = () => {
    navigator.clipboard.writeText(text);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000); // Reset after 2 seconds
  };

  return (
    <div className="analysis-overlay">
      <div className="analysis-dashboard sop-modal">
        <button className="analysis-close" onClick={onClose}>
          <FaTimes />
        </button>
        <div className="dashboard-header">
          <h2 className="analysis-title">📝 Generated Essay / SOP</h2>
          <p className="analysis-subtitle">
            A draft based on your profile. Be sure to edit and personalize it!
          </p>
        </div>
        <div className="sop-content-wrapper">
          <div className="sop-text">{text}</div>
        </div>
        <button className="copy-button" onClick={handleCopy}>
          {copied ? <FaCheck /> : <FaCopy />}
          {copied ? "Copied!" : "Copy to Clipboard"}
        </button>
      </div>
    </div>
  );
};

export default SopModal;
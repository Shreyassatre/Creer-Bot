import React from "react";

const VoiceOrb = ({
  isActive,
  isListening,
  isSpeaking,
  isProcessing,
  isSupported,
  onToggle,
}) => {
  if (!isSupported) {
    return (
      <div className="voice-orb-container">
        <div className="voice-unsupported">
          ⚠️ Voice not supported.
        </div>
      </div>
    );
  }

  // Logic to decide which image to show
  // Show GIF if: Speaking, Listening, or Processing (Thinking)
  const showAnimation = isActive && (isListening || isSpeaking || isProcessing);

  // Paths to your assets in the public folder
  const animSrc = "/images/Ivy_animation.gif";
  const staticSrc = "Ivy_static.png";

  const getLabel = () => {
    if (!isActive) return "Tap to start conversation";
    if (isProcessing) return "Thinking...";
    if (isSpeaking) return "Ivy is speaking...";
    if (isListening) return "Listening...";
    return "Ivy is ready";
  };

  return (
    <div className="voice-orb-container">
      <button
        className="voice-orb"
        onClick={onToggle}
        aria-label={isActive ? "Stop conversation" : "Start conversation"}
      >
        <img 
          src={showAnimation ? animSrc : staticSrc} 
          alt="Ivy Assistant"
        />
      </button>
      <span className="orb-label" style={{fontWeight: 500}}>
        {getLabel()}
      </span>
    </div>
  );
};

export default VoiceOrb;
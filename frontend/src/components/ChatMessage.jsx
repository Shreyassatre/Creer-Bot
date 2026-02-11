import React from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { FaRobot, FaUser } from "react-icons/fa";

const ChatMessage = ({ message }) => {
  const isBot = message.role === "bot";

  return (
    <div className={`chat-message ${isBot ? "bot" : "user"}`}>
      <div className="message-avatar">
        {isBot ? null : <FaUser />}
      </div>
      <div className="message-content">
        <div className="message-sender">{isBot ? "Career AI" : "You"}</div>
        
        {/* Changed: Use ReactMarkdown for the text */}
        <div className="message-text markdown-body">
          <ReactMarkdown remarkPlugins={[remarkGfm]}>
            {message.text}
          </ReactMarkdown>
        </div>

        <div className="message-time">
          {new Date(message.timestamp).toLocaleTimeString([], {
            hour: "2-digit",
            minute: "2-digit",
          })}
        </div>
      </div>
    </div>
  );
};

export default ChatMessage;
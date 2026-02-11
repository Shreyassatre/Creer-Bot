// FILE: src/components/AnalysisDashboard.jsx

import React from "react";
import { 
  FaTimes, FaCheckCircle, FaLightbulb, FaTools, FaBriefcase, FaBrain, FaHeart, FaBolt, FaFilePdf
} from "react-icons/fa";
import { 
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell,
  PieChart, Pie
} from 'recharts';

const COLORS = ['#6c5ce7', '#00b894', '#0984e3', '#fdcb6e', '#e17055'];

const AnalysisDashboard = ({ profile, onClose, onExplore, onDownload, isDownloading }) => {
  if (!profile) return null;

  // --- Prepare Data from Live Profile ---

  // 1. Career Match Data (Bar Chart)
  // Ensure we have suggestions, fallback to empty array
  const suggestions = profile.career_suggestions || [];
  
  // Sort by score and take top 5
  const careerData = suggestions
    .sort((a, b) => (b.match_score || 0) - (a.match_score || 0))
    .slice(0, 5)
    .map(rec => ({
      name: rec.career_path,
      score: Math.round((rec.match_score || 0) * 100), // Convert 0.8 -> 80
      shortName: rec.career_path.split(' ').slice(0, 2).join(' ') // Truncate for label
    }));

  // 2. Profile Composition Data (Pie Chart)
  // We count the number of tags collected in each category
  const traitDistribution = [
    { name: 'Interests', value: (profile.interests || []).length || 1 },
    { name: 'Strengths', value: (profile.strengths || []).length || 1 },
    { name: 'Preferences', value: (profile.work_style_preferences || []).length || 1 },
    { name: 'Values', value: (profile.values || []).length || 1 },
  ];

  // Custom Tooltip for Charts
  const CustomTooltip = ({ active, payload, label }) => {
    if (active && payload && payload.length) {
      return (
        <div style={{ background: '#1e1e2e', border: '1px solid #2a2a3d', padding: '10px', borderRadius: '8px' }}>
          <p style={{ color: '#e4e4ed', fontWeight: 'bold', margin: 0 }}>{label || payload[0].name}</p>
          <p style={{ color: '#a29bfe', margin: 0 }}>
            {payload[0].value}{payload[0].payload.score ? '%' : ''} {payload[0].payload.score ? 'Match' : 'Items'}
          </p>
        </div>
      );
    }
    return null;
  };

  return (
    <div className="analysis-overlay">
      <div className="analysis-dashboard">
        <button className="analysis-close" onClick={onClose}>
          <FaTimes />
        </button>

        <div className="dashboard-header">
           <h2 className="analysis-title">🎯 Your Career Profile Analysis</h2>
           <p className="analysis-subtitle">A live snapshot of your discovered strengths and best-fit careers.</p>
        </div>

        {/* ─── ROW 1: PROFILE VISUALS ─── */}
        <div className="dashboard-grid">
            
            {/* LEFT: Trait Distribution (Pie) */}
            <div className="analysis-section chart-card">
                <h3><FaBrain /> Profile DNA</h3>
                <div style={{ width: '100%', height: 200 }}>
                    <ResponsiveContainer>
                        <PieChart>
                            <Pie
                                data={traitDistribution}
                                innerRadius={60}
                                outerRadius={80}
                                paddingAngle={5}
                                dataKey="value"
                            >
                                {traitDistribution.map((entry, index) => (
                                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                                ))}
                            </Pie>
                            <Tooltip contentStyle={{background: '#1e1e2e', border: 'none'}} itemStyle={{color: '#000000'}} />
                        </PieChart>
                    </ResponsiveContainer>
                </div>
                <div className="chart-legend">
                    {traitDistribution.map((entry, index) => (
                        <div key={index} className="legend-item">
                            <span className="dot" style={{background: COLORS[index % COLORS.length]}}></span>
                            <span>{entry.name}</span>
                        </div>
                    ))}
                </div>
            </div>

            {/* RIGHT: Text Summary */}
            <div className="analysis-section profile-text-card">
                <h3><FaBriefcase /> Candidate Summary</h3>
                <div className="profile-summary-content">
                    <div className="summary-row">
                        <span className="lbl">Name:</span>
                        <span className="val">{profile.name || "Student"}</span>
                    </div>
                    <div className="summary-row">
                        <span className="lbl">Grade:</span>
                        <span className="val">{profile.grade || "Not specified"}</span>
                    </div>
                    
                    <div className="tags-container" style={{marginTop: '10px'}}>
                        <strong><FaBolt style={{color: '#00b894', fontSize: '10px'}}/> Top Strengths:</strong>
                        <div className="analysis-tags">
                            {(profile.strengths || []).length > 0 ? (
                                profile.strengths.slice(0, 5).map((s, i) => (
                                    <span key={i} className="tag strength">{s}</span>
                                ))
                            ) : <span className="text-muted text-sm">Not detected yet</span>}
                        </div>
                    </div>
                    
                    <div className="tags-container" style={{marginTop: '10px'}}>
                        <strong><FaHeart style={{color: '#6c5ce7', fontSize: '10px'}}/> Interests:</strong>
                        <div className="analysis-tags">
                            {(profile.interests || []).length > 0 ? (
                                profile.interests.slice(0, 5).map((w, i) => (
                                    <span key={i} className="tag interest">{w}</span>
                                ))
                            ) : <span className="text-muted text-sm">Not detected yet</span>}
                        </div>
                    </div>
                </div>
            </div>
        </div>

        {/* ─── ROW 2: CAREER MATCH CHART ─── */}
        <div className="analysis-section">
            <h3><FaTools /> Top Career Matches</h3>
            <p className="section-desc">Confidence scores based on your conversation history.</p>
            
            {careerData.length > 0 ? (
                <div style={{ width: '100%', height: 250, marginTop: '20px' }}>
                    <ResponsiveContainer width="100%" height="100%">
                        <BarChart data={careerData} layout="vertical" margin={{ top: 5, right: 30, left: 40, bottom: 5 }}>
                            <XAxis type="number" domain={[0, 100]} hide />
                            <YAxis type="category" dataKey="shortName" tick={{fill: '#1a1a24', fontSize: 12}} width={120} />
                            <Tooltip content={<CustomTooltip />} cursor={{fill: 'rgba(0,0,0,0.05)'}} />
                            <Bar dataKey="score" barSize={20} radius={[0, 4, 4, 0]}>
                                {careerData.map((entry, index) => (
                                    <Cell key={`cell-${index}`} fill={entry.score > 75 ? '#10b981' : entry.score > 50 ? '#f59e0b' : '#6c5ce7'} />
                                ))}
                            </Bar>
                        </BarChart>
                    </ResponsiveContainer>
                </div>
            ) : (
                <div className="empty-chart-msg">
                    No career matches found yet. Keep chatting!
                </div>
            )}
        </div>

        {/* ─── ROW 3: DETAILED RECOMMENDATIONS ─── */}
        {suggestions.length > 0 && (
            <>
                <h3 className="section-header" style={{marginTop: '20px', marginBottom: '10px'}}>Detailed Breakdown</h3>
                <div className="recommendations-grid">
                    {suggestions.slice(0, 3).map((rec, index) => {
                         const score = Math.round((rec.match_score || 0) * 100);
                         return (
                            <div key={index} className="recommendation-card detailed">
                                <div className="rec-header">
                                    <div className="rec-title-group">
                                        <span className="rec-number">#{index + 1}</span>
                                        <h4>{rec.career_path}</h4>
                                    </div>
                                    <span className="rec-score-badge" style={{
                                        background: score > 75 ? 'rgba(16,185,129,0.2)' : 'rgba(108,92,231,0.2)',
                                        color: score > 75 ? '#10b981' : '#a29bfe'
                                    }}>
                                        {score}% Match
                                    </span>
                                </div>

                                <div className="rec-body">
                                    <div className="rec-section">
                                        <strong><FaCheckCircle className="icon-sm"/> Matching Signals:</strong>
                                        {/* Use supporting_signals from live profile */}
                                        <ul>
                                            {(rec.supporting_signals || []).slice(0, 3).map((r, i) => (
                                                <li key={i}>{r}</li>
                                            ))}
                                        </ul>
                                    </div>
                                    
                                    <div className="rec-section">
                                        <strong>Confidence:</strong>
                                        <div className="micro-tags">
                                            <span style={{textTransform: 'capitalize'}}>{rec.confidence || 'Low'}</span>
                                        </div>
                                    </div>
                                </div>

                                <button 
                                    className="explore-button full-width"
                                    onClick={() => {
                                        onClose(); // Close modal to show chat
                                        onExplore(rec.career_path);
                                    }}
                                >
                                    <FaLightbulb /> Explore Path
                                </button>
                            </div>
                         );
                    })}
                </div>
                <div className="dashboard-footer">
          <button
            className="download-button"
            onClick={onDownload}
            disabled={isDownloading}
          >
            <FaFilePdf />
            {isDownloading ? "Generating..." : "Download PDF Report"}
          </button>
        </div>
            </>
        )}
      </div>
    </div>
  );
};

export default AnalysisDashboard;
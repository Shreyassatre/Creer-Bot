import React from "react";
import {
  FaUser,
  FaMapMarkerAlt,
  FaGraduationCap,
  FaHeart,
  FaGamepad,
  FaBook,
  FaBookDead,
  FaBolt,
  FaExclamationTriangle,
  FaBrain,
  FaBriefcase,
  FaLightbulb,
  FaStar,
  FaRocket,
  FaUsers,
} from "react-icons/fa";

const DetailRow = ({ icon, label, value }) => {
  if (!value) return null;
  return (
    <div className="detail-row">
      <span className="detail-icon">{icon}</span>
      <span className="detail-label">{label}</span>
      <span className="detail-value">{value}</span>
    </div>
  );
};

const TagSection = ({ icon, label, items }) => {
  if (!items || items.length === 0) return null;
  return (
    <div className="tag-section">
      <div className="tag-section-header">
        <span className="detail-icon">{icon}</span>
        <span className="tag-label">{label}</span>
      </div>
      <div className="tag-list">
        {items.map((item, i) => (
          <span key={i} className="tag-chip">
            {item}
          </span>
        ))}
      </div>
    </div>
  );
};

const ProfileCard = ({ profile }) => {
  // Empty state
  if (!profile || isProfileEmpty(profile)) {
    return (
      <div className="profile-empty">
        <FaUser className="empty-avatar" />
        <p>Start talking — your profile builds automatically as we chat.</p>
      </div>
    );
  }

  return (
    <div className="profile-details-card">
      {/* Identity Section */}
      {(profile.name || profile.age || profile.grade || profile.location) && (
        <div className="profile-identity">
          <div className="identity-avatar">
            <FaUser />
          </div>
          <div className="identity-info">
            {profile.name && <h3 className="identity-name">{profile.name}</h3>}
            <div className="identity-meta">
              {profile.grade && <span>📚 {profile.grade}</span>}
              {profile.age && <span>🎂 {profile.age} yrs</span>}
              {profile.location && (
                <span>
                  <FaMapMarkerAlt /> {profile.location}
                </span>
              )}
            </div>
          </div>
        </div>
      )}

      {/* All discovered details */}
      <div className="profile-sections">
        <TagSection
          icon={<FaHeart />}
          label="Interests"
          items={profile.interests}
        />
        <TagSection
          icon={<FaGamepad />}
          label="Hobbies"
          items={profile.hobbies}
        />
        <TagSection
          icon={<FaBook />}
          label="Liked Subjects"
          items={profile.preferred_subjects}
        />
        <TagSection
          icon={<FaBookDead />}
          label="Disliked Subjects"
          items={profile.disliked_subjects}
        />
        <TagSection
          icon={<FaBolt />}
          label="Strengths"
          items={profile.strengths}
        />
        <TagSection
          icon={<FaExclamationTriangle />}
          label="Weaknesses"
          items={profile.weaknesses}
        />
        <TagSection
          icon={<FaBrain />}
          label="Personality"
          items={profile.personality_traits}
        />
        <TagSection
          icon={<FaBriefcase />}
          label="Work Style"
          items={profile.work_style_preferences}
        />
        <TagSection
          icon={<FaStar />}
          label="Values"
          items={profile.values}
        />
        <TagSection
          icon={<FaRocket />}
          label="Dream Jobs"
          items={profile.dream_jobs_mentioned}
        />
        <TagSection
          icon={<FaUsers />}
          label="Role Models"
          items={profile.role_models}
        />

        {profile.learning_style && (
          <DetailRow
            icon={<FaLightbulb />}
            label="Learning Style"
            value={profile.learning_style}
          />
        )}
      </div>
    </div>
  );
};

// Check if profile has any meaningful data
function isProfileEmpty(profile) {
  if (!profile) return true;
  const {
    name,
    age,
    grade,
    location,
    interests,
    hobbies,
    preferred_subjects,
    strengths,
    personality_traits,
    work_style_preferences,
    values,
    dream_jobs_mentioned,
    learning_style,
  } = profile;

  const hasScalar = name || age || grade || location || learning_style;
  const hasArray = [
    interests,
    hobbies,
    preferred_subjects,
    strengths,
    personality_traits,
    work_style_preferences,
    values,
    dream_jobs_mentioned,
  ].some((arr) => arr && arr.length > 0);

  return !hasScalar && !hasArray;
}

export default ProfileCard;
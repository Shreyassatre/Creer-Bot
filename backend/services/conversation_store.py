import uuid
from schemas.profile_models import ConversationState, LiveProfileData

# In-Memory Database
sessions = {}


class ConversationStore:
    def create_session(self):
        conv_id = str(uuid.uuid4())
        sessions[conv_id] = {
            "history": [],
            "state": ConversationState().dict(),
            "profile": LiveProfileData().dict(),
            "turn_count": 0,
        }
        return conv_id

    def get_session(self, conv_id: str):
        return sessions.get(conv_id)

    def add_message(self, conv_id: str, role: str, content: str):
        if conv_id in sessions:
            sessions[conv_id]["history"].append({"role": role, "parts": [content]})
            if role == "user":
                sessions[conv_id]["turn_count"] += 1

    def update_state(self, conv_id: str, new_state: dict):
        if conv_id in sessions:
            sessions[conv_id]["state"] = new_state

    def get_profile(self, conv_id: str) -> dict:
        session = sessions.get(conv_id)
        if not session:
            return None
        return session["profile"]

    def update_profile(self, conv_id: str, profile_patch: dict):
        """
        Merge new profile data into existing profile.
        Lists are UNIONED (no duplicates), scalars are OVERWRITTEN if non-null.
        Career suggestions are merged by career_path key.
        """
        if conv_id not in sessions:
            return

        existing = sessions[conv_id]["profile"]
        turn = sessions[conv_id]["turn_count"]

        for key, new_value in profile_patch.items():
            if key == "last_updated_turn":
                continue
            if new_value is None:
                continue

            # ── Special handling for career_suggestions ──
            if key == "career_suggestions" and isinstance(new_value, list):
                self._merge_career_suggestions(existing, new_value, turn)
                continue

            old_value = existing.get(key)

            # If the field is a list, union without duplicates
            if isinstance(old_value, list) and isinstance(new_value, list):
                merged = list(old_value)
                for item in new_value:
                    if item and isinstance(item, str):
                        if item.lower() not in [x.lower() for x in merged if isinstance(x, str)]:
                            merged.append(item)
                    elif item and isinstance(item, dict):
                        merged.append(item)
                existing[key] = merged
            # If scalar and new value is meaningful, overwrite
            elif new_value not in (None, "", 0):
                existing[key] = new_value

        existing["last_updated_turn"] = turn
        sessions[conv_id]["profile"] = existing

    def _merge_career_suggestions(self, existing_profile: dict, new_suggestions: list, turn: int):
        """
        Merge career suggestions by career_path name.
        - If career already exists: update score, merge signals, update confidence
        - If new career: add it with first_suggested_at_turn
        - Careers NOT in new_suggestions are kept (not removed) — scores decay naturally
        """
        existing_careers = existing_profile.get("career_suggestions", [])

        # Build lookup by normalized career_path
        career_map = {}
        for career in existing_careers:
            if isinstance(career, dict):
                normalized = career.get("career_path", "").strip().lower()
                career_map[normalized] = career

        for new_career in new_suggestions:
            if not isinstance(new_career, dict):
                continue

            career_path = new_career.get("career_path", "").strip()
            if not career_path:
                continue

            normalized = career_path.lower()

            if normalized in career_map:
                # UPDATE existing career
                old = career_map[normalized]

                # Update score (use new score — AI recalculates based on full context)
                old["match_score"] = new_career.get("match_score", old.get("match_score", 0.0))

                # Merge supporting signals (deduplicate)
                old_signals = old.get("supporting_signals", [])
                new_signals = new_career.get("supporting_signals", [])
                for signal in new_signals:
                    if signal and signal.lower() not in [s.lower() for s in old_signals]:
                        old_signals.append(signal)
                old["supporting_signals"] = old_signals

                # Update confidence
                old["confidence"] = new_career.get("confidence", old.get("confidence", "low"))
                old["last_updated_at_turn"] = turn

                career_map[normalized] = old
            else:
                # ADD new career
                new_career["first_suggested_at_turn"] = turn
                new_career["last_updated_at_turn"] = turn
                career_map[normalized] = new_career

        # Convert back to list sorted by match_score descending
        existing_profile["career_suggestions"] = sorted(
            career_map.values(),
            key=lambda x: x.get("match_score", 0),
            reverse=True,
        )

    def get_top_career_suggestions(self, conv_id: str, limit: int = 5) -> list:
        """Return top N career suggestions sorted by match_score."""
        session = sessions.get(conv_id)
        if not session:
            return []

        careers = session["profile"].get("career_suggestions", [])
        sorted_careers = sorted(
            careers,
            key=lambda x: x.get("match_score", 0) if isinstance(x, dict) else 0,
            reverse=True,
        )
        return sorted_careers[:limit]

    def get_profile_completeness(self, conv_id: str) -> int:
        """Calculate how complete the profile is (0-100)."""
        session = sessions.get(conv_id)
        if not session:
            return 0

        profile = session["profile"]

        field_weights = {
            "name": 5,
            "grade": 5,
            "interests": 12,
            "hobbies": 8,
            "preferred_subjects": 12,
            "strengths": 12,
            "personality_traits": 8,
            "work_style_preferences": 8,
            "learning_style": 5,
            "values": 8,
            "career_suggestions": 17,  # important signal
        }

        score = 0
        for field, weight in field_weights.items():
            value = profile.get(field)
            if value is None:
                continue
            if isinstance(value, list):
                if field == "career_suggestions":
                    # At least 2 career suggestions with score > 0.5 = full credit
                    high_conf = [
                        c for c in value
                        if isinstance(c, dict) and c.get("match_score", 0) >= 0.5
                    ]
                    if len(high_conf) >= 2:
                        score += weight
                    elif len(high_conf) == 1:
                        score += weight * 0.6
                    elif len(value) >= 1:
                        score += weight * 0.3
                else:
                    if len(value) >= 2:
                        score += weight
                    elif len(value) == 1:
                        score += weight * 0.5
            elif isinstance(value, str) and value.strip():
                score += weight
            elif isinstance(value, (int, float)) and value:
                score += weight

        return min(int(score), 100)

    def get_transcript_text(self, conv_id: str):
        session = sessions.get(conv_id)
        if not session:
            return []
        return [{"sender": m["role"], "text": m["parts"][0]} for m in session["history"]]
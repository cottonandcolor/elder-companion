/**
 * WellnessView - Renders the daily wellness summary for caregivers.
 */
class WellnessView {
    constructor(containerId) {
        this.container = document.getElementById(containerId);
    }

    render(summary) {
        if (!this.container) return;

        const moodEmoji = this._moodEmoji(summary.mood?.dominant);
        const scoreColor = summary.wellness_score >= 7 ? '#4ade80' :
                          summary.wellness_score >= 4 ? '#fbbf24' : '#f87171';

        this.container.innerHTML = `
            <div class="summary-content">
                <h2>Daily Wellness Report</h2>
                <p class="summary-subtitle">for ${this._esc(summary.user_name)} &mdash; ${summary.date}</p>

                <div class="wellness-score-card">
                    <div class="score-circle" style="border-color: ${scoreColor}">
                        <span class="score-number" style="color: ${scoreColor}">${summary.wellness_score}</span>
                        <span class="score-label">/10</span>
                    </div>
                    <div class="score-detail">
                        <div class="mood-display">${moodEmoji} Mood: <strong>${summary.mood?.dominant || 'N/A'}</strong></div>
                        <div class="duration-display">Session: ${summary.session_duration_minutes || 0} minutes</div>
                    </div>
                </div>

                ${this._renderEmergencies(summary.emergencies || [])}
                ${this._renderConcerns(summary.health_concerns || [])}
                ${this._renderMedications(summary.medications || {})}
                ${this._renderActivities(summary.activities || [])}
                ${this._renderMoodHistory(summary.mood?.history || [])}

                <div class="summary-section">
                    <h3>Session Overview</h3>
                    <div class="overview-stats">
                        <div class="stat-item">
                            <span class="stat-num">${summary.memories_shared || 0}</span>
                            <span class="stat-desc">Memories Shared</span>
                        </div>
                        <div class="stat-item">
                            <span class="stat-num">${(summary.topics_discussed || []).length}</span>
                            <span class="stat-desc">Topics Discussed</span>
                        </div>
                        <div class="stat-item">
                            <span class="stat-num">${summary.social_engagement || 0}</span>
                            <span class="stat-desc">Social Suggestions</span>
                        </div>
                    </div>
                </div>
            </div>
        `;
    }

    _renderEmergencies(emergencies) {
        if (emergencies.length === 0) return '';
        const items = emergencies.map(e => `
            <div class="emergency-item">
                <strong>${this._esc(e.type)}</strong>: ${this._esc(e.description)}
            </div>
        `).join('');
        return `
            <div class="summary-section emergency-section">
                <h3>Emergencies Detected</h3>
                ${items}
            </div>`;
    }

    _renderConcerns(concerns) {
        if (concerns.length === 0) return `
            <div class="summary-section">
                <h3>Health Concerns</h3>
                <p class="no-data">No health concerns detected today.</p>
            </div>`;

        const items = concerns.map(c => `
            <div class="concern-item concern-${c.severity}">
                <span class="concern-badge">${c.severity}</span>
                <span>${this._esc(c.detail)}</span>
            </div>
        `).join('');
        return `
            <div class="summary-section">
                <h3>Health Concerns (${concerns.length})</h3>
                ${items}
            </div>`;
    }

    _renderMedications(meds) {
        const taken = meds.taken || [];
        const missed = meds.missed || [];
        if (taken.length === 0 && missed.length === 0) return '';

        return `
            <div class="summary-section">
                <h3>Medications</h3>
                ${taken.length ? `<p class="meds-taken">Taken: ${taken.map(m => this._esc(m)).join(', ')}</p>` : ''}
                ${missed.length ? `<p class="meds-missed">Missed: ${missed.map(m => this._esc(m)).join(', ')}</p>` : ''}
            </div>`;
    }

    _renderActivities(activities) {
        if (activities.length === 0) return '';
        const items = activities.map(a => `<li>${this._esc(a.type)}: ${this._esc(a.suggestion)}</li>`).join('');
        return `
            <div class="summary-section">
                <h3>Activities</h3>
                <ul class="activity-list">${items}</ul>
            </div>`;
    }

    _renderMoodHistory(history) {
        if (history.length === 0) return '';
        const items = history.map(m => `
            <span class="mood-tag mood-${m.mood}">${this._moodEmoji(m.mood)} ${m.mood}</span>
        `).join('');
        return `
            <div class="summary-section">
                <h3>Mood Throughout Session</h3>
                <div class="mood-tags">${items}</div>
            </div>`;
    }

    _moodEmoji(mood) {
        const map = {
            happy: '😊', content: '🙂', neutral: '😐',
            lonely: '😔', sad: '😢', confused: '😵', agitated: '😤',
        };
        return map[mood] || '🙂';
    }

    _esc(t) {
        const d = document.createElement('div');
        d.textContent = t || '';
        return d.innerHTML;
    }

    clear() {
        if (this.container) this.container.innerHTML = '';
    }
}

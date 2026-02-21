/**
 * ElderCompanionApp - Main application for the Elder Companion.
 * Simplified interface: one big button to talk, minimal controls.
 */
class ElderCompanionApp {
    constructor() {
        this.ws = null;
        this.audioCapture = new AudioCapture();
        this.audioPlayer = new AudioPlayer();
        this.wellnessView = new WellnessView('summary-container');

        this.sessionId = null;
        this.isConnected = false;
        this.isTalking = false;
        this.startTime = null;
        this.timerInterval = null;

        this._bindEvents();
    }

    _bindEvents() {
        document.getElementById('start-btn').addEventListener('click', () => {
            this._startSession();
        });

        document.getElementById('talk-btn').addEventListener('click', () => {
            this._toggleTalk();
        });

        document.getElementById('end-btn').addEventListener('click', () => {
            this._endSession();
        });

        document.getElementById('new-session-btn').addEventListener('click', () => {
            this._resetToSetup();
        });
    }

    async _startSession() {
        const userName = document.getElementById('user-name').value.trim() || 'Friend';
        const medsInput = document.getElementById('medications').value.trim();
        const medications = medsInput ? medsInput.split(',').map(s => s.trim()).filter(Boolean) : [];
        const caregiverName = document.getElementById('caregiver-name').value.trim();

        this.sessionId = 'sunny_' + Date.now().toString(36);

        const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
        const wsUrl = `${protocol}//${window.location.host}/ws/companion/${this.sessionId}`;

        try {
            await this._connectWebSocket(wsUrl);

            this.ws.send(JSON.stringify({
                type: 'config',
                user_name: userName,
                medications: medications,
                caregiver_name: caregiverName,
            }));

            // Start audio
            await this.audioCapture.start(this.ws);
            this.isTalking = true;
            this.audioPlayer.init();
            await this.audioPlayer.resume();

            // Start timer
            this.startTime = Date.now();
            this.timerInterval = setInterval(() => this._updateTimer(), 1000);

            // Update UI
            document.getElementById('display-name').textContent = userName;
            this._showView('companion-view');
            this._updateTalkBtn(true);

        } catch (err) {
            console.error('Failed to start:', err);
            this._showError('Could not connect. Please try again.');
        }
    }

    _connectWebSocket(url) {
        return new Promise((resolve, reject) => {
            this.ws = new WebSocket(url);

            this.ws.onopen = () => {
                this.isConnected = true;
                resolve();
            };

            this.ws.onmessage = (event) => {
                this._handleMessage(event.data);
            };

            this.ws.onclose = () => {
                this.isConnected = false;
            };

            this.ws.onerror = () => {
                reject(new Error('Connection failed'));
            };
        });
    }

    _handleMessage(data) {
        try {
            const msg = JSON.parse(data);

            switch (msg.type) {
                case 'connection_ready':
                    console.log('Connected to Sunny');
                    break;

                case 'audio_response':
                    this.audioPlayer.play(msg.data, msg.mime_type);
                    this._pulseAvatar();
                    break;

                case 'wellness_update':
                    this._updateWellnessDisplay(msg);
                    break;

                case 'emergency_alert':
                    this._showEmergency(msg);
                    break;

                case 'caregiver_alert':
                    this._showCaregiverAlert(msg);
                    break;

                case 'daily_summary':
                    this.wellnessView.render(msg.summary);
                    this._showView('summary-view');
                    break;

                case 'error':
                    console.error('Error:', msg.message);
                    break;
            }
        } catch (err) {
            console.error('Parse error:', err);
        }
    }

    _toggleTalk() {
        if (this.isTalking) {
            this.audioCapture.stop();
            this.isTalking = false;
        } else {
            this.audioCapture.start(this.ws);
            this.isTalking = true;
        }
        this._updateTalkBtn(this.isTalking);
    }

    _endSession() {
        if (this.timerInterval) {
            clearInterval(this.timerInterval);
            this.timerInterval = null;
        }

        if (this.ws && this.ws.readyState === WebSocket.OPEN) {
            this.ws.send(JSON.stringify({ type: 'end_session' }));
        }

        this.audioCapture.stop();
        this.isTalking = false;

        document.getElementById('summary-container').innerHTML =
            '<div class="loading-summary">Sunny is preparing your wellness report...</div>';
        this._showView('summary-view');

        setTimeout(() => {
            if (this.ws) this.ws.close();
        }, 15000);
    }

    _resetToSetup() {
        if (this.ws) this.ws.close();
        this.audioCapture.stop();
        this.audioPlayer.destroy();
        this.wellnessView.clear();
        this.sessionId = null;
        this.isConnected = false;
        this.isTalking = false;
        this._showView('setup-view');
    }

    // --- UI Helpers ---

    _showView(viewId) {
        document.querySelectorAll('.view').forEach(v => v.classList.remove('active'));
        document.getElementById(viewId).classList.add('active');
    }

    _updateTalkBtn(active) {
        const btn = document.getElementById('talk-btn');
        btn.classList.toggle('talking', active);
        btn.querySelector('.talk-label').textContent = active ? 'Listening...' : 'Tap to Talk';
    }

    _updateTimer() {
        if (!this.startTime) return;
        const elapsed = Math.floor((Date.now() - this.startTime) / 1000);
        const mm = String(Math.floor(elapsed / 60)).padStart(2, '0');
        const ss = String(elapsed % 60).padStart(2, '0');
        const el = document.getElementById('session-timer');
        if (el) el.textContent = `${mm}:${ss}`;
    }

    _updateWellnessDisplay(data) {
        const moodEl = document.getElementById('current-mood');
        if (moodEl && data.current_mood) {
            const emojis = {
                happy: '😊', content: '🙂', neutral: '😐',
                lonely: '😔', sad: '😢', confused: '😵', agitated: '😤',
            };
            moodEl.textContent = `${emojis[data.current_mood] || ''} ${data.current_mood}`;
        }
        const timeEl = document.getElementById('session-duration');
        if (timeEl) timeEl.textContent = `${data.session_minutes || 0} min`;
    }

    _pulseAvatar() {
        const avatar = document.getElementById('sunny-avatar');
        if (avatar) {
            avatar.classList.add('speaking');
            setTimeout(() => avatar.classList.remove('speaking'), 2000);
        }
    }

    _showEmergency(msg) {
        const el = document.getElementById('emergency-banner');
        if (el) {
            el.innerHTML = `<strong>Emergency Detected:</strong> ${this._esc(msg.description)}. Please check on them or call 911.`;
            el.classList.add('visible');
        }
    }

    _showCaregiverAlert(msg) {
        const container = document.getElementById('alerts-container');
        if (!container) return;
        const div = document.createElement('div');
        div.className = `alert-card alert-${msg.urgency}`;
        div.innerHTML = `<strong>${this._esc(msg.alert_type)}</strong>: ${this._esc(msg.message)}`;
        container.prepend(div);
        setTimeout(() => div.remove(), 15000);
    }

    _showError(message) {
        const el = document.getElementById('error-display');
        if (el) {
            el.textContent = message;
            el.classList.add('visible');
            setTimeout(() => el.classList.remove('visible'), 5000);
        }
    }

    _esc(t) {
        const d = document.createElement('div');
        d.textContent = t || '';
        return d.innerHTML;
    }
}

document.addEventListener('DOMContentLoaded', () => {
    window.app = new ElderCompanionApp();
});

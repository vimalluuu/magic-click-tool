/**
 * Magic Click Control Panel JavaScript
 * Handles system control, camera previews, and settings management
 */

class MagicClickControl {
    constructor() {
        this.websocket = null;
        this.currentSession = null;
        this.sessionStartTime = null;
        this.sessionTimer = null;
        this.cameraACanvas = null;
        this.cameraBCanvas = null;
        this.cameraAContext = null;
        this.cameraBContext = null;
        
        this.stats = {
            photosCapture: 0,
            facesRecognized: 0,
            displaysTriggered: 0
        };
        
        this.init();
    }
    
    init() {
        console.log('Initializing Magic Click Control Panel...');
        
        // Initialize canvas elements
        this.initCanvases();
        
        // Set up WebSocket connection
        this.connectWebSocket();
        
        // Set up event listeners
        this.setupEventListeners();
        
        // Load initial data
        this.loadSystemStatus();
        this.loadPhotosGallery();
        
        console.log('Control panel initialized');
    }
    
    initCanvases() {
        this.cameraACanvas = document.getElementById('camera-a-preview');
        this.cameraBCanvas = document.getElementById('camera-b-preview');
        
        if (this.cameraACanvas) {
            this.cameraAContext = this.cameraACanvas.getContext('2d');
        }
        if (this.cameraBCanvas) {
            this.cameraBContext = this.cameraBCanvas.getContext('2d');
        }
    }
    
    connectWebSocket() {
        const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
        const wsUrl = `${protocol}//${window.location.host}/ws/control`;
        
        try {
            this.websocket = new WebSocket(wsUrl);
            
            this.websocket.onopen = () => {
                console.log('Control WebSocket connected');
                this.updateSystemStatus(true);
            };
            
            this.websocket.onmessage = (event) => {
                try {
                    const data = JSON.parse(event.data);
                    this.handleControlMessage(data);
                } catch (error) {
                    console.error('Error parsing WebSocket message:', error);
                }
            };
            
            this.websocket.onclose = () => {
                console.log('Control WebSocket disconnected');
                this.updateSystemStatus(false);
                
                // Attempt to reconnect after 3 seconds
                setTimeout(() => {
                    this.connectWebSocket();
                }, 3000);
            };
            
            this.websocket.onerror = (error) => {
                console.error('Control WebSocket error:', error);
                this.updateSystemStatus(false);
            };
            
        } catch (error) {
            console.error('Error creating WebSocket connection:', error);
            this.updateSystemStatus(false);
        }
    }
    
    handleControlMessage(data) {
        console.log('Received control message:', data);
        
        switch (data.type) {
            case 'system_status':
                this.updateSystemStatusData(data);
                break;
            case 'session_update':
                this.updateSessionData(data);
                break;
            case 'camera_frame':
                this.updateCameraPreview(data);
                break;
            case 'stats_update':
                this.updateStats(data.stats);
                break;
            case 'photos_update':
                this.loadPhotosGallery();
                break;
            case 'error':
                this.showError(data.message);
                break;
            default:
                console.warn('Unknown control message type:', data.type);
        }
    }
    
    setupEventListeners() {
        // Session control buttons
        document.getElementById('start-session-btn').addEventListener('click', () => {
            this.startSession();
        });
        
        document.getElementById('stop-session-btn').addEventListener('click', () => {
            this.stopSession();
        });
        
        document.getElementById('reset-session-btn').addEventListener('click', () => {
            this.resetSession();
        });
        
        document.getElementById('clear-data-btn').addEventListener('click', () => {
            this.clearAllData();
        });
        
        // Display controls
        document.getElementById('theme-select').addEventListener('change', (e) => {
            this.changeDisplayTheme(e.target.value);
        });
        
        document.getElementById('test-display-btn').addEventListener('click', () => {
            this.testDisplay();
        });
        
        document.getElementById('show-fallback-btn').addEventListener('click', () => {
            this.showFallbackDisplay();
        });
        
        // Gallery controls
        document.getElementById('refresh-gallery-btn').addEventListener('click', () => {
            this.loadPhotosGallery();
        });
        
        document.getElementById('download-all-btn').addEventListener('click', () => {
            this.downloadAllPhotos();
        });
        
        document.getElementById('quality-filter').addEventListener('change', (e) => {
            this.filterPhotosByQuality(e.target.value);
        });
        
        // Settings
        document.getElementById('save-settings-btn').addEventListener('click', () => {
            this.saveSettings();
        });
        
        document.getElementById('reset-settings-btn').addEventListener('click', () => {
            this.resetSettings();
        });
        
        // Range inputs
        document.querySelectorAll('input[type="range"]').forEach(range => {
            range.addEventListener('input', (e) => {
                const valueSpan = e.target.nextElementSibling;
                if (valueSpan && valueSpan.classList.contains('range-value')) {
                    valueSpan.textContent = e.target.value;
                }
            });
        });
        
        // Modal
        this.setupModal();
    }
    
    setupModal() {
        const modal = document.getElementById('photo-modal');
        const closeBtn = modal.querySelector('.close');
        
        closeBtn.addEventListener('click', () => {
            modal.style.display = 'none';
        });
        
        window.addEventListener('click', (e) => {
            if (e.target === modal) {
                modal.style.display = 'none';
            }
        });
        
        // Modal action buttons
        document.getElementById('trigger-display-btn').addEventListener('click', () => {
            const photoId = document.getElementById('modal-photo-id').textContent;
            this.triggerPhotoDisplay(photoId);
        });
        
        document.getElementById('download-photo-btn').addEventListener('click', () => {
            const photoId = document.getElementById('modal-photo-id').textContent;
            this.downloadPhoto(photoId);
        });
    }
    
    // Session Management
    async startSession() {
        try {
            const response = await fetch('/api/session/start', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' }
            });
            
            const result = await response.json();
            
            if (result.success) {
                this.currentSession = result.session_id;
                this.sessionStartTime = new Date();
                this.startSessionTimer();
                this.updateSessionButtons(true);
                this.showSuccess('Session started successfully');
            } else {
                this.showError('Failed to start session: ' + result.error);
            }
        } catch (error) {
            console.error('Error starting session:', error);
            this.showError('Error starting session');
        }
    }
    
    async stopSession() {
        try {
            const response = await fetch('/api/session/stop', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' }
            });
            
            const result = await response.json();
            
            if (result.success) {
                this.currentSession = null;
                this.sessionStartTime = null;
                this.stopSessionTimer();
                this.updateSessionButtons(false);
                this.showSuccess('Session stopped successfully');
            } else {
                this.showError('Failed to stop session: ' + result.error);
            }
        } catch (error) {
            console.error('Error stopping session:', error);
            this.showError('Error stopping session');
        }
    }
    
    async resetSession() {
        if (confirm('Are you sure you want to reset the current session? This will clear all captured photos.')) {
            try {
                const response = await fetch('/api/session/reset', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' }
                });
                
                const result = await response.json();
                
                if (result.success) {
                    this.resetStats();
                    this.loadPhotosGallery();
                    this.showSuccess('Session reset successfully');
                } else {
                    this.showError('Failed to reset session: ' + result.error);
                }
            } catch (error) {
                console.error('Error resetting session:', error);
                this.showError('Error resetting session');
            }
        }
    }
    
    async clearAllData() {
        if (confirm('Are you sure you want to clear ALL data? This action cannot be undone.')) {
            try {
                const response = await fetch('/api/data/clear', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' }
                });
                
                const result = await response.json();
                
                if (result.success) {
                    this.resetStats();
                    this.loadPhotosGallery();
                    this.showSuccess('All data cleared successfully');
                } else {
                    this.showError('Failed to clear data: ' + result.error);
                }
            } catch (error) {
                console.error('Error clearing data:', error);
                this.showError('Error clearing data');
            }
        }
    }
    
    // UI Updates
    updateSystemStatus(connected) {
        const statusElement = document.getElementById('system-status');
        const statusDot = statusElement.querySelector('.status-dot');
        const statusText = statusElement.querySelector('.status-text');
        
        if (connected) {
            statusDot.classList.remove('offline');
            statusDot.classList.add('online');
            statusText.textContent = 'System Online';
        } else {
            statusDot.classList.remove('online');
            statusDot.classList.add('offline');
            statusText.textContent = 'System Offline';
        }
    }
    
    updateSessionButtons(sessionActive) {
        document.getElementById('start-session-btn').disabled = sessionActive;
        document.getElementById('stop-session-btn').disabled = !sessionActive;
        document.getElementById('reset-session-btn').disabled = !sessionActive;
        
        const sessionInfo = document.getElementById('current-session');
        if (sessionActive && this.currentSession) {
            sessionInfo.textContent = `Session: ${this.currentSession.substring(0, 8)}...`;
        } else {
            sessionInfo.textContent = 'No Active Session';
        }
    }
    
    startSessionTimer() {
        this.sessionTimer = setInterval(() => {
            if (this.sessionStartTime) {
                const elapsed = new Date() - this.sessionStartTime;
                const hours = Math.floor(elapsed / 3600000);
                const minutes = Math.floor((elapsed % 3600000) / 60000);
                const seconds = Math.floor((elapsed % 60000) / 1000);
                
                const timeString = `${hours.toString().padStart(2, '0')}:${minutes.toString().padStart(2, '0')}:${seconds.toString().padStart(2, '0')}`;
                document.getElementById('session-duration').textContent = timeString;
            }
        }, 1000);
    }
    
    stopSessionTimer() {
        if (this.sessionTimer) {
            clearInterval(this.sessionTimer);
            this.sessionTimer = null;
        }
        document.getElementById('session-duration').textContent = '00:00:00';
    }
    
    updateStats(stats) {
        if (stats.photos_captured !== undefined) {
            document.getElementById('photos-captured').textContent = stats.photos_captured;
        }
        if (stats.faces_recognized !== undefined) {
            document.getElementById('faces-recognized').textContent = stats.faces_recognized;
        }
        if (stats.displays_triggered !== undefined) {
            document.getElementById('displays-triggered').textContent = stats.displays_triggered;
        }
    }
    
    resetStats() {
        this.updateStats({
            photos_captured: 0,
            faces_recognized: 0,
            displays_triggered: 0
        });
    }
    
    // Display Management
    async changeDisplayTheme(theme) {
        try {
            const response = await fetch('/api/display/theme', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ theme: theme })
            });
            
            const result = await response.json();
            
            if (result.success) {
                this.showSuccess(`Display theme changed to ${theme}`);
            } else {
                this.showError('Failed to change theme: ' + result.error);
            }
        } catch (error) {
            console.error('Error changing theme:', error);
            this.showError('Error changing theme');
        }
    }
    
    async testDisplay() {
        try {
            const response = await fetch('/api/display/test', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' }
            });
            
            const result = await response.json();
            
            if (result.success) {
                this.showSuccess('Test display triggered');
            } else {
                this.showError('Failed to trigger test display: ' + result.error);
            }
        } catch (error) {
            console.error('Error triggering test display:', error);
            this.showError('Error triggering test display');
        }
    }
    
    async showFallbackDisplay() {
        try {
            const response = await fetch('/api/display/fallback', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' }
            });
            
            const result = await response.json();
            
            if (result.success) {
                this.showSuccess('Fallback display shown');
            } else {
                this.showError('Failed to show fallback display: ' + result.error);
            }
        } catch (error) {
            console.error('Error showing fallback display:', error);
            this.showError('Error showing fallback display');
        }
    }
    
    // Utility Methods
    showSuccess(message) {
        // Simple success notification - could be enhanced with a proper notification system
        console.log('Success:', message);
        alert('Success: ' + message);
    }
    
    showError(message) {
        // Simple error notification - could be enhanced with a proper notification system
        console.error('Error:', message);
        alert('Error: ' + message);
    }
    
    async loadSystemStatus() {
        try {
            const response = await fetch('/api/system/status');
            const status = await response.json();
            
            this.updateSystemStatusData(status);
        } catch (error) {
            console.error('Error loading system status:', error);
        }
    }
    
    updateSystemStatusData(data) {
        // Update camera statuses, session info, etc.
        console.log('System status updated:', data);
    }
    
    async loadPhotosGallery() {
        try {
            const response = await fetch('/api/photos');
            const photos = await response.json();
            
            this.renderPhotosGallery(photos);
        } catch (error) {
            console.error('Error loading photos gallery:', error);
        }
    }
    
    renderPhotosGallery(photos) {
        const gallery = document.getElementById('photos-gallery');
        
        if (!photos || photos.length === 0) {
            gallery.innerHTML = `
                <div class="no-photos">
                    <i class="fas fa-camera"></i>
                    <p>No photos captured yet</p>
                </div>
            `;
            return;
        }
        
        gallery.innerHTML = photos.map(photo => `
            <div class="photo-item" onclick="window.magicClickControl.showPhotoModal('${photo.photo_id}')">
                <img src="/api/photo/${photo.photo_id}/thumbnail" alt="Photo ${photo.photo_id}">
                <div class="quality-badge" style="background-color: ${this.getQualityColor(photo.quality_score)}">
                    ${this.getQualityLabel(photo.quality_score)}
                </div>
                <div class="photo-info">
                    <h4>${photo.photo_id.substring(0, 8)}...</h4>
                    <p>Quality: ${photo.quality_score.toFixed(2)}</p>
                    <p>Displays: ${photo.display_count}</p>
                    <p>${new Date(photo.capture_timestamp).toLocaleString()}</p>
                </div>
            </div>
        `).join('');
    }
    
    getQualityColor(score) {
        if (score >= 0.8) return '#2196F3';
        if (score >= 0.6) return '#4CAF50';
        if (score >= 0.4) return '#FF9800';
        return '#F44336';
    }
    
    getQualityLabel(score) {
        if (score >= 0.8) return 'Excellent';
        if (score >= 0.6) return 'Great';
        if (score >= 0.4) return 'Good';
        return 'Fair';
    }
    
    showPhotoModal(photoId) {
        // Implementation for showing photo modal
        console.log('Show photo modal for:', photoId);
        const modal = document.getElementById('photo-modal');
        modal.style.display = 'block';
        
        // Load photo details
        this.loadPhotoDetails(photoId);
    }
    
    async loadPhotoDetails(photoId) {
        try {
            const response = await fetch(`/api/photo/${photoId}`);
            const photo = await response.json();
            
            document.getElementById('modal-photo').src = `/api/photo/${photoId}`;
            document.getElementById('modal-photo-id').textContent = photoId;
            document.getElementById('modal-quality').textContent = photo.quality_score.toFixed(2);
            document.getElementById('modal-timestamp').textContent = new Date(photo.capture_timestamp).toLocaleString();
            document.getElementById('modal-display-count').textContent = photo.display_count;
        } catch (error) {
            console.error('Error loading photo details:', error);
        }
    }
    
    async saveSettings() {
        const settings = {
            recognition_threshold: parseFloat(document.getElementById('recognition-threshold').value),
            min_quality_score: parseFloat(document.getElementById('min-quality-score').value),
            capture_frames: parseInt(document.getElementById('capture-frames').value),
            capture_interval: parseFloat(document.getElementById('capture-interval').value),
            display_duration: parseFloat(document.getElementById('display-duration').value)
        };
        
        try {
            const response = await fetch('/api/settings', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(settings)
            });
            
            const result = await response.json();
            
            if (result.success) {
                this.showSuccess('Settings saved successfully');
            } else {
                this.showError('Failed to save settings: ' + result.error);
            }
        } catch (error) {
            console.error('Error saving settings:', error);
            this.showError('Error saving settings');
        }
    }
    
    resetSettings() {
        if (confirm('Reset all settings to default values?')) {
            document.getElementById('recognition-threshold').value = 0.6;
            document.getElementById('min-quality-score').value = 0.4;
            document.getElementById('capture-frames').value = 5;
            document.getElementById('capture-interval').value = 0.2;
            document.getElementById('display-duration').value = 5;
            
            // Update range value displays
            document.querySelectorAll('input[type="range"]').forEach(range => {
                const valueSpan = range.nextElementSibling;
                if (valueSpan && valueSpan.classList.contains('range-value')) {
                    valueSpan.textContent = range.value;
                }
            });
            
            this.showSuccess('Settings reset to defaults');
        }
    }
}

// Initialize control panel when page loads
document.addEventListener('DOMContentLoaded', () => {
    window.magicClickControl = new MagicClickControl();
});

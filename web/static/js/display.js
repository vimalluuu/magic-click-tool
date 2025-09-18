/**
 * Magic Click Display JavaScript
 * Handles photo display, animations, and WebSocket communication
 */

class MagicClickDisplay {
    constructor() {
        this.websocket = null;
        this.currentTheme = 'default';
        this.displayTimeout = null;
        this.isDisplaying = false;
        
        this.elements = {
            photoDisplay: document.getElementById('photo-display'),
            fallbackDisplay: document.getElementById('fallback-display'),
            loadingDisplay: document.getElementById('loading-display'),
            displayedPhoto: document.getElementById('displayed-photo'),
            surpriseMessage: document.getElementById('surprise-message'),
            qualityBadge: document.getElementById('quality-badge'),
            timestamp: document.getElementById('timestamp'),
            connectionStatus: document.getElementById('connection-status'),
            themeSelector: document.getElementById('theme-selector'),
            photoSound: document.getElementById('photo-sound'),
            successSound: document.getElementById('success-sound')
        };
        
        this.init();
    }
    
    init() {
        console.log('Initializing Magic Click Display...');
        
        // Set up WebSocket connection
        this.connectWebSocket();
        
        // Set up theme selector
        this.setupThemeSelector();
        
        // Set up keyboard shortcuts for admin
        this.setupKeyboardShortcuts();
        
        // Start with fallback display
        this.showFallbackDisplay();
        
        console.log('Magic Click Display initialized');
    }
    
    connectWebSocket() {
        const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
        const wsUrl = `${protocol}//${window.location.host}/ws/display`;
        
        try {
            this.websocket = new WebSocket(wsUrl);
            
            this.websocket.onopen = () => {
                console.log('WebSocket connected');
                this.updateConnectionStatus(true);
            };
            
            this.websocket.onmessage = (event) => {
                try {
                    const data = JSON.parse(event.data);
                    this.handleDisplayMessage(data);
                } catch (error) {
                    console.error('Error parsing WebSocket message:', error);
                }
            };
            
            this.websocket.onclose = () => {
                console.log('WebSocket disconnected');
                this.updateConnectionStatus(false);
                
                // Attempt to reconnect after 3 seconds
                setTimeout(() => {
                    this.connectWebSocket();
                }, 3000);
            };
            
            this.websocket.onerror = (error) => {
                console.error('WebSocket error:', error);
                this.updateConnectionStatus(false);
            };
            
        } catch (error) {
            console.error('Error creating WebSocket connection:', error);
            this.updateConnectionStatus(false);
        }
    }
    
    handleDisplayMessage(data) {
        console.log('Received display message:', data);
        
        switch (data.type) {
            case 'photo_match':
                this.displayPhoto(data);
                break;
            case 'fallback':
                this.showFallbackDisplay();
                break;
            case 'loading':
                this.showLoadingDisplay();
                break;
            case 'theme_change':
                this.changeTheme(data.theme);
                break;
            case 'test_display':
                this.testDisplay(data);
                break;
            default:
                console.warn('Unknown display message type:', data.type);
        }
    }
    
    displayPhoto(data) {
        if (this.isDisplaying) {
            console.log('Already displaying photo, ignoring new request');
            return;
        }
        
        this.isDisplaying = true;
        
        // Play sound effect
        this.playSound('photo');
        
        // Show loading first
        this.showLoadingDisplay();
        
        // Load the image
        const img = new Image();
        img.onload = () => {
            // Set photo source
            this.elements.displayedPhoto.src = img.src;
            
            // Update photo info
            this.updatePhotoInfo(data);
            
            // Show photo display
            this.showPhotoDisplay();
            
            // Play success sound
            setTimeout(() => {
                this.playSound('success');
            }, 500);
            
            // Set timeout to return to fallback
            const displayDuration = (data.display_duration || 5) * 1000;
            this.displayTimeout = setTimeout(() => {
                this.hidePhotoDisplay();
            }, displayDuration);
        };
        
        img.onerror = () => {
            console.error('Failed to load photo:', data.image_path);
            this.showFallbackDisplay();
            this.isDisplaying = false;
        };
        
        // Start loading image
        img.src = `/api/photo/${data.photo_id}`;
    }
    
    updatePhotoInfo(data) {
        // Update quality badge
        const qualityScore = data.quality_score || 0;
        let qualityText = 'Good';
        let qualityColor = '#4CAF50';
        
        if (qualityScore >= 0.8) {
            qualityText = 'Excellent';
            qualityColor = '#2196F3';
        } else if (qualityScore >= 0.6) {
            qualityText = 'Great';
            qualityColor = '#4CAF50';
        } else if (qualityScore >= 0.4) {
            qualityText = 'Good';
            qualityColor = '#FF9800';
        } else {
            qualityText = 'Fair';
            qualityColor = '#F44336';
        }
        
        this.elements.qualityBadge.textContent = qualityText;
        this.elements.qualityBadge.style.backgroundColor = qualityColor;
        
        // Update timestamp
        if (data.capture_timestamp) {
            const date = new Date(data.capture_timestamp);
            this.elements.timestamp.textContent = date.toLocaleTimeString();
        }
        
        // Update surprise message based on display count
        const displayCount = data.display_count || 1;
        const messages = [
            { title: "We Spotted You! 📸", subtitle: "Here's your amazing moment!" },
            { title: "Look Who's Back! 🌟", subtitle: "Another perfect shot!" },
            { title: "You're a Star! ⭐", subtitle: "Captured your best angle!" },
            { title: "Picture Perfect! 💫", subtitle: "You look fantastic!" }
        ];
        
        const messageIndex = Math.min(displayCount - 1, messages.length - 1);
        const message = messages[messageIndex];
        
        this.elements.surpriseMessage.querySelector('h1').textContent = message.title;
        this.elements.surpriseMessage.querySelector('p').textContent = message.subtitle;
    }
    
    showPhotoDisplay() {
        this.hideAllDisplays();
        this.elements.photoDisplay.classList.remove('hidden');
        this.elements.photoDisplay.classList.add('active');
    }
    
    showFallbackDisplay() {
        this.hideAllDisplays();
        this.elements.fallbackDisplay.classList.remove('hidden');
        this.elements.fallbackDisplay.classList.add('active');
        this.isDisplaying = false;
    }
    
    showLoadingDisplay() {
        this.hideAllDisplays();
        this.elements.loadingDisplay.classList.remove('hidden');
        this.elements.loadingDisplay.classList.add('active');
    }
    
    hidePhotoDisplay() {
        this.elements.photoDisplay.classList.add('hidden');
        this.elements.photoDisplay.classList.remove('active');
        
        // Clear timeout
        if (this.displayTimeout) {
            clearTimeout(this.displayTimeout);
            this.displayTimeout = null;
        }
        
        // Return to fallback after animation
        setTimeout(() => {
            this.showFallbackDisplay();
        }, 500);
    }
    
    hideAllDisplays() {
        const displays = [
            this.elements.photoDisplay,
            this.elements.fallbackDisplay,
            this.elements.loadingDisplay
        ];
        
        displays.forEach(display => {
            display.classList.add('hidden');
            display.classList.remove('active');
        });
    }
    
    updateConnectionStatus(connected) {
        if (connected) {
            this.elements.connectionStatus.classList.add('connected');
            this.elements.connectionStatus.classList.remove('disconnected');
        } else {
            this.elements.connectionStatus.classList.remove('connected');
            this.elements.connectionStatus.classList.add('disconnected');
        }
    }
    
    setupThemeSelector() {
        const themeButtons = document.querySelectorAll('.theme-btn');
        
        themeButtons.forEach(button => {
            button.addEventListener('click', () => {
                const theme = button.dataset.theme;
                this.changeTheme(theme);
            });
        });
    }
    
    changeTheme(theme) {
        // Remove existing theme classes
        document.body.classList.remove(
            'theme-default', 'theme-party', 'theme-elegant', 'theme-fun'
        );
        
        // Add new theme class
        if (theme !== 'default') {
            document.body.classList.add(`theme-${theme}`);
        }
        
        // Update active button
        document.querySelectorAll('.theme-btn').forEach(btn => {
            btn.classList.remove('active');
            if (btn.dataset.theme === theme) {
                btn.classList.add('active');
            }
        });
        
        this.currentTheme = theme;
        console.log(`Theme changed to: ${theme}`);
    }
    
    setupKeyboardShortcuts() {
        document.addEventListener('keydown', (event) => {
            // Admin shortcuts (hidden from normal users)
            if (event.ctrlKey && event.shiftKey) {
                switch (event.key) {
                    case 'T':
                        // Toggle theme selector
                        this.elements.themeSelector.classList.toggle('hidden');
                        event.preventDefault();
                        break;
                    case 'F':
                        // Force fallback display
                        this.showFallbackDisplay();
                        event.preventDefault();
                        break;
                    case 'R':
                        // Reload page
                        window.location.reload();
                        event.preventDefault();
                        break;
                }
            }
        });
    }
    
    playSound(type) {
        try {
            let audio;
            switch (type) {
                case 'photo':
                    audio = this.elements.photoSound;
                    break;
                case 'success':
                    audio = this.elements.successSound;
                    break;
                default:
                    return;
            }
            
            if (audio) {
                audio.currentTime = 0;
                audio.play().catch(error => {
                    console.log('Audio play failed (user interaction required):', error);
                });
            }
        } catch (error) {
            console.error('Error playing sound:', error);
        }
    }
    
    testDisplay(data) {
        // Test display functionality
        const testData = {
            type: 'photo_match',
            photo_id: 'test',
            image_path: data.test_image || '/static/images/test-photo.jpg',
            quality_score: 0.85,
            capture_timestamp: new Date().toISOString(),
            display_duration: 3,
            display_count: 1
        };
        
        this.displayPhoto(testData);
    }
    
    // Public API methods
    forceDisplayPhoto(photoData) {
        this.displayPhoto(photoData);
    }
    
    forceShowFallback() {
        this.showFallbackDisplay();
    }
    
    getCurrentTheme() {
        return this.currentTheme;
    }
    
    isConnected() {
        return this.websocket && this.websocket.readyState === WebSocket.OPEN;
    }
}

// Initialize display when page loads
document.addEventListener('DOMContentLoaded', () => {
    window.magicClickDisplay = new MagicClickDisplay();
});

// Handle page visibility changes
document.addEventListener('visibilitychange', () => {
    if (document.hidden) {
        console.log('Page hidden');
    } else {
        console.log('Page visible');
        // Reconnect WebSocket if needed
        if (window.magicClickDisplay && !window.magicClickDisplay.isConnected()) {
            window.magicClickDisplay.connectWebSocket();
        }
    }
});


// Enhanced Magic Click Tool JavaScript
class MagicEnhancer {
    constructor() {
        this.particleCount = 0;
        this.maxParticles = 30;
        this.init();
    }
    
    init() {
        this.createParticleContainer();
        this.enhancePhotoDisplay();
    }
    
    createParticleContainer() {
        if (!document.querySelector('.magic-particles')) {
            const container = document.createElement('div');
            container.className = 'magic-particles';
            document.body.appendChild(container);
        }
    }
    
    createParticle() {
        if (this.particleCount >= this.maxParticles) return;
        
        const particle = document.createElement('div');
        particle.className = 'particle';
        particle.style.left = Math.random() * 100 + '%';
        particle.style.animationDelay = Math.random() * 2 + 's';
        particle.style.animationDuration = (Math.random() * 2 + 3) + 's';
        
        const container = document.querySelector('.magic-particles');
        container.appendChild(particle);
        this.particleCount++;
        
        setTimeout(() => {
            if (particle.parentNode) {
                particle.parentNode.removeChild(particle);
                this.particleCount--;
            }
        }, 5000);
    }
    
    enhancePhotoDisplay() {
        // Override the original displayPhoto function
        const originalDisplayPhoto = window.displayPhoto;
        window.displayPhoto = (photoData) => {
            // Add enhanced class
            const photoContainer = document.querySelector('.photo-container');
            const messageElement = document.querySelector('.surprise-message');
            
            if (photoContainer) {
                photoContainer.classList.add('enhanced');
            }
            if (messageElement) {
                messageElement.classList.add('enhanced');
            }
            
            // Create particle burst
            for (let i = 0; i < 15; i++) {
                setTimeout(() => this.createParticle(), i * 100);
            }
            
            // Call original function
            if (originalDisplayPhoto) {
                originalDisplayPhoto(photoData);
            }
            
            // Add sound effect (if available)
            this.playMagicSound();
        };
    }
    
    playMagicSound() {
        // Create a simple audio context for a magical sound
        try {
            const audioContext = new (window.AudioContext || window.webkitAudioContext)();
            const oscillator = audioContext.createOscillator();
            const gainNode = audioContext.createGain();
            
            oscillator.connect(gainNode);
            gainNode.connect(audioContext.destination);
            
            oscillator.frequency.setValueAtTime(800, audioContext.currentTime);
            oscillator.frequency.exponentialRampToValueAtTime(400, audioContext.currentTime + 0.5);
            
            gainNode.gain.setValueAtTime(0.1, audioContext.currentTime);
            gainNode.gain.exponentialRampToValueAtTime(0.01, audioContext.currentTime + 0.5);
            
            oscillator.start(audioContext.currentTime);
            oscillator.stop(audioContext.currentTime + 0.5);
        } catch (e) {
            console.log('Audio not available, but visual effects are working!');
        }
    }
}

// Initialize enhanced features when page loads
document.addEventListener('DOMContentLoaded', () => {
    window.magicEnhancer = new MagicEnhancer();
    console.log('🎭✨ Magic Click Tool Enhanced Edition Loaded! ✨🎭');
});

// Enhanced theme switching
function switchToEnhancedTheme(themeName) {
    document.body.className = `theme-${themeName} enhanced`;
    
    // Create celebration particles
    if (window.magicEnhancer) {
        for (let i = 0; i < 20; i++) {
            setTimeout(() => window.magicEnhancer.createParticle(), i * 50);
        }
    }
}

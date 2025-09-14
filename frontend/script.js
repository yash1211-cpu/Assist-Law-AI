class LegalChatbot {
    constructor() {
        this.apiBase = 'http://localhost:5000/api';
        this.currentMessage = '';
        this.currentResponse = '';
        this.chatHistory = [];
        this.isLoggedIn = false;
        this.currentUser = null;
        
        this.initializeEventListeners();
        this.initializeLoader();
        this.loadRecentSearches();
        this.checkAuthStatus();
    }
    
    initializeLoader() {
        const loader = document.getElementById('loader');
        const progress = document.getElementById('progress');
        const startButton = document.getElementById('startButton');
        const app = document.getElementById('app');
        
        // Simulate loading progress
        let width = 0;
        const interval = setInterval(() => {
            if (width >= 100) {
                clearInterval(interval);
                startButton.style.opacity = "1";
                startButton.style.transform = "translateY(0)";
            } else {
                width += 2;
                progress.style.width = width + '%';
            }
        }, 50);
        
        // Start chat button
        startButton.addEventListener('click', () => {
            loader.style.opacity = "0";
            setTimeout(() => {
                loader.style.display = "none";
                app.style.display = "block";
                setTimeout(() => {
                    app.style.opacity = "1";
                }, 50);
            }, 500);
        });
    }
    
    initializeEventListeners() {
        const sendButton = document.getElementById('sendButton');
        const userInput = document.getElementById('userInput');
        const fileInput = document.getElementById('fileInput');
        const newChatBtn = document.getElementById('newChatBtn');
        const profileBtn = document.getElementById('profileBtn');
        const showLoginBtn = document.getElementById('showLogin');
        const showRegisterBtn = document.getElementById('showRegister');
        const loginForm = document.getElementById('loginForm');
        const registerForm = document.getElementById('registerForm');
        const editProfileForm = document.getElementById('editProfileForm');
        const logoutBtn = document.getElementById('logoutBtn');
        const editProfileBtn = document.getElementById('editProfileBtn');
        
        // Chat functionality
        sendButton.addEventListener('click', () => this.sendMessage());
        userInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                this.sendMessage();
            }
        });
        
        fileInput.addEventListener('change', (e) => this.handleFileUpload(e));
        
        // New chat button
        if (newChatBtn) {
            newChatBtn.addEventListener('click', (e) => {
                e.preventDefault();
                this.startNewChat();
            });
        }
        
        // Profile button
        if (profileBtn) {
            profileBtn.addEventListener('click', (e) => {
                e.preventDefault();
                if (this.isLoggedIn) {
                    this.showProfileModal();
                } else {
                    this.showLoginModal();
                }
            });
        }
        
        // Auth modals
        if (showLoginBtn) {
            showLoginBtn.addEventListener('click', (e) => {
                e.preventDefault();
                this.hideAllModals();
                this.showLoginModal();
            });
        }
        
        if (showRegisterBtn) {
            showRegisterBtn.addEventListener('click', (e) => {
                e.preventDefault();
                this.hideAllModals();
                this.showRegisterModal();
            });
        }
        
        // Form submissions
        if (loginForm) {
            loginForm.addEventListener('submit', (e) => {
                e.preventDefault();
                this.handleLogin();
            });
        }
        
        if (registerForm) {
            registerForm.addEventListener('submit', (e) => {
                e.preventDefault();
                this.handleRegister();
            });
        }
        
        if (editProfileForm) {
            editProfileForm.addEventListener('submit', (e) => {
                e.preventDefault();
                this.handleEditProfile();
            });
        }
        
        // Logout button
        if (logoutBtn) {
            logoutBtn.addEventListener('click', () => {
                this.handleLogout();
            });
        }
        
        // Edit profile button
        if (editProfileBtn) {
            editProfileBtn.addEventListener('click', () => {
                this.showEditProfileModal();
            });
        }
        
        // Close modals when clicking on X
        document.querySelectorAll('.close-modal').forEach(closeBtn => {
            closeBtn.addEventListener('click', () => {
                this.hideAllModals();
            });
        });
        
        // Close modals when clicking outside
        document.querySelectorAll('.modal').forEach(modal => {
            modal.addEventListener('click', (e) => {
                if (e.target === modal) {
                    this.hideAllModals();
                }
            });
        });
        
        // Add welcome animation
        setTimeout(() => {
            document.querySelector('.typing-animation').style.display = 'none';
            document.querySelector('.welcome-text').style.opacity = '1';
        }, 2000);
    }
    
    checkAuthStatus() {
        // Check if user is logged in (from localStorage)
        const userData = localStorage.getItem('legalMindUser');
        if (userData) {
            this.currentUser = JSON.parse(userData);
            this.isLoggedIn = true;
            this.updateUIForLoggedInUser();
        }
    }
    
    updateUIForLoggedInUser() {
        // Update user display name and status
        document.getElementById('userDisplayName').textContent = this.currentUser.name;
        document.getElementById('userStatus').textContent = 'Online';
        
        // Update profile modal if it's open
        if (this.isLoggedIn) {
            document.getElementById('profileName').textContent = this.currentUser.name;
            document.getElementById('profileEmail').textContent = this.currentUser.email;
            
            // Update stats (these would normally come from the backend)
            document.getElementById('chatsCount').textContent = this.currentUser.stats?.chats || 0;
            document.getElementById('documentsCount').textContent = this.currentUser.stats?.documents || 0;
            document.getElementById('queriesCount').textContent = this.currentUser.stats?.queries || 0;
        }
    }
    
    showLoginModal() {
        document.getElementById('loginModal').style.display = 'block';
    }
    
    showRegisterModal() {
        document.getElementById('registerModal').style.display = 'block';
    }
    
    showProfileModal() {
        // Update profile info before showing
        if (this.isLoggedIn) {
            document.getElementById('profileName').textContent = this.currentUser.name;
            document.getElementById('profileEmail').textContent = this.currentUser.email;
            
            // Update stats (these would normally come from the backend)
            document.getElementById('chatsCount').textContent = this.currentUser.stats?.chats || 0;
            document.getElementById('documentsCount').textContent = this.currentUser.stats?.documents || 0;
            document.getElementById('queriesCount').textContent = this.currentUser.stats?.queries || 0;
        }
        
        document.getElementById('profileModal').style.display = 'block';
    }
    
    showEditProfileModal() {
        // Pre-fill the form with current user data
        document.getElementById('editName').value = this.currentUser.name;
        document.getElementById('editEmail').value = this.currentUser.email;
        
        // Hide profile modal and show edit profile modal
        this.hideAllModals();
        document.getElementById('editProfileModal').style.display = 'block';
    }
    
    hideAllModals() {
        document.querySelectorAll('.modal').forEach(modal => {
            modal.style.display = 'none';
        });
    }
    
    async handleLogin() {
        const email = document.getElementById('loginEmail').value;
        const password = document.getElementById('loginPassword').value;
        
        try {
            // In a real app, this would be an API call to your backend
            // For demo purposes, we'll simulate a login
            const response = await fetch(`${this.apiBase}/login`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ email, password })
            });
            
            const data = await response.json();
            
            if (data.success) {
                // Store user data in localStorage
                this.currentUser = data.user;
                localStorage.setItem('legalMindUser', JSON.stringify(data.user));
                this.isLoggedIn = true;
                
                // Update UI
                this.updateUIForLoggedInUser();
                
                // Hide login modal
                this.hideAllModals();
                
                // Show success message
                this.addMessage('Login successful! Welcome back.', 'bot');
            } else {
                alert('Login failed: ' + data.message);
            }
        } catch (error) {
            // For demo purposes, we'll simulate a successful login
            this.currentUser = {
                id: 1,
                name: 'Demo User',
                email: email,
                stats: {
                    chats: 12,
                    documents: 5,
                    queries: 27
                }
            };
            
            localStorage.setItem('legalMindUser', JSON.stringify(this.currentUser));
            this.isLoggedIn = true;
            this.updateUIForLoggedInUser();
            this.hideAllModals();
            this.addMessage('Login successful! Welcome back.', 'bot');
        }
    }
    
    async handleRegister() {
        const name = document.getElementById('registerName').value;
        const email = document.getElementById('registerEmail').value;
        const password = document.getElementById('registerPassword').value;
        const confirmPassword = document.getElementById('registerConfirm').value;
        
        if (password !== confirmPassword) {
            alert('Passwords do not match!');
            return;
        }
        
        try {
            // In a real app, this would be an API call to your backend
            const response = await fetch(`${this.apiBase}/register`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ name, email, password })
            });
            
            const data = await response.json();
            
            if (data.success) {
                // Store user data in localStorage
                this.currentUser = data.user;
                localStorage.setItem('legalMindUser', JSON.stringify(data.user));
                this.isLoggedIn = true;
                
                // Update UI
                this.updateUIForLoggedInUser();
                
                // Hide register modal
                this.hideAllModals();
                
                // Show success message
                this.addMessage('Registration successful! Welcome to LegalMind AI.', 'bot');
            } else {
                alert('Registration failed: ' + data.message);
            }
        } catch (error) {
            // For demo purposes, we'll simulate a successful registration
            this.currentUser = {
                id: Date.now(),
                name: name,
                email: email,
                stats: {
                    chats: 0,
                    documents: 0,
                    queries: 0
                }
            };
            
            localStorage.setItem('legalMindUser', JSON.stringify(this.currentUser));
            this.isLoggedIn = true;
            this.updateUIForLoggedInUser();
            this.hideAllModals();
            this.addMessage('Registration successful! Welcome to LegalMind AI.', 'bot');
        }
    }
    
    async handleEditProfile() {
        const name = document.getElementById('editName').value;
        const email = document.getElementById('editEmail').value;
        const currentPassword = document.getElementById('currentPassword').value;
        const newPassword = document.getElementById('newPassword').value;
        const confirmNewPassword = document.getElementById('confirmNewPassword').value;
        
        if (newPassword && newPassword !== confirmNewPassword) {
            alert('New passwords do not match!');
            return;
        }
        
        try {
            // In a real app, this would be an API call to your backend
            const response = await fetch(`${this.apiBase}/update-profile`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ 
                    userId: this.currentUser.id,
                    name, 
                    email, 
                    currentPassword,
                    newPassword 
                })
            });
            
            const data = await response.json();
            
            if (data.success) {
                // Update user data in localStorage
                this.currentUser = data.user;
                localStorage.setItem('legalMindUser', JSON.stringify(data.user));
                
                // Update UI
                this.updateUIForLoggedInUser();
                
                // Hide edit profile modal
                this.hideAllModals();
                
                // Show success message
                this.addMessage('Profile updated successfully!', 'bot');
            } else {
                alert('Profile update failed: ' + data.message);
            }
        } catch (error) {
            // For demo purposes, we'll simulate a successful update
            this.currentUser.name = name;
            this.currentUser.email = email;
            localStorage.setItem('legalMindUser', JSON.stringify(this.currentUser));
            this.updateUIForLoggedInUser();
            this.hideAllModals();
            this.addMessage('Profile updated successfully!', 'bot');
        }
    }
    
    handleLogout() {
        // Clear user data
        localStorage.removeItem('legalMindUser');
        this.currentUser = null;
        this.isLoggedIn = false;
        
        // Update UI
        document.getElementById('userDisplayName').textContent = 'Guest User';
        document.getElementById('userStatus').textContent = 'Offline';
        
        // Hide profile modal
        this.hideAllModals();
        
        // Show logout message
        this.addMessage('You have been logged out successfully.', 'bot');
    }
    
    startNewChat() {
        // Save current chat to recent searches if it has content
        if (this.chatHistory.length > 0) {
            this.saveToRecentSearches();
        }
        
        // Clear chat messages
        const chatMessages = document.getElementById('chatMessages');
        chatMessages.innerHTML = '';
        
        // Add welcome message
        const welcomeMsg = document.createElement('div');
        welcomeMsg.className = 'message bot-message welcome-message';
        welcomeMsg.innerHTML = `
            <p class="welcome-text">Hello! I'm your AI legal assistant. How can I help you with Indian legal matters today?</p>
        `;
        chatMessages.appendChild(welcomeMsg);
        
        // Reset chat history
        this.chatHistory = [];
    }
    
    saveToRecentSearches() {
        // Get existing recent searches or initialize empty array
        const recentSearches = JSON.parse(localStorage.getItem('recentSearches') || '[]');
        
        // Add current chat (first message as title)
        const chatTitle = this.chatHistory.length > 0 
            ? (this.chatHistory[0].text.length > 30 
                ? this.chatHistory[0].text.substring(0, 30) + '...' 
                : this.chatHistory[0].text)
            : 'New Chat';
            
        recentSearches.unshift({
            id: Date.now(),
            title: chatTitle,
            timestamp: new Date().toLocaleString(),
            messages: [...this.chatHistory]
        });
        
        // Keep only the 10 most recent
        if (recentSearches.length > 10) {
            recentSearches.pop();
        }
        
        // Save to localStorage
        localStorage.setItem('recentSearches', JSON.stringify(recentSearches));
        
        // Update UI
        this.loadRecentSearches();
    }
    
    loadRecentSearches() {
        const recentSearches = JSON.parse(localStorage.getItem('recentSearches') || '[]');
        const recentList = document.getElementById('recentList');
        
        // Clear existing recent items
        if (recentList) {
            recentList.innerHTML = '';
        }
        
        // Add recent searches to the list
        recentSearches.forEach(search => {
            const recentItem = document.createElement('div');
            recentItem.className = 'recent-item';
            recentItem.textContent = search.title;
            
            // Add click event to load this chat
            recentItem.addEventListener('click', () => {
                this.loadChat(search);
            });
            
            if (recentList) {
                recentList.appendChild(recentItem);
            }
        });
    }
    
    loadChat(chatData) {
        // Clear current chat
        const chatMessages = document.getElementById('chatMessages');
        chatMessages.innerHTML = '';
        
        // Load messages from chat data
        chatData.messages.forEach(msg => {
            this.addMessage(msg.text, msg.type, false);
        });
        
        // Update chat history
        this.chatHistory = [...chatData.messages];
    }
    
    async handleFileUpload(event) {
        const file = event.target.files[0];
        if (!file) return;
        
        const fileName = document.getElementById('fileName');
        fileName.textContent = `Selected: ${file.name}`;
        
        // Auto-submit the file for analysis
        await this.analyzeDocument(file);
    }
    
    async analyzeDocument(file) {
        const formData = new FormData();
        formData.append('file', file);
        
        this.showTypingIndicator();
        
        try {
            const response = await fetch(`${this.apiBase}/analyze-document`, {
                method: 'POST',
                body: formData
            });
            
            const data = await response.json();
            this.removeTypingIndicator();
            
            if (data.error) {
                this.addMessage('Error analyzing document: ' + data.error, 'bot');
            } else {
                this.addMessage(`📄 Document Analysis for "${data.filename}":\n\n${data.analysis}`, 'bot');
            }
        } catch (error) {
            this.removeTypingIndicator();
            this.addMessage('Error analyzing document. Please try again.', 'bot');
        }
    }
    
    async sendMessage() {
        const userInput = document.getElementById('userInput');
        const message = userInput.value.trim();
        
        if (!message) return;
        
        this.currentMessage = message;
        userInput.value = '';
        
        // Add user message to chat
        this.addMessage(message, 'user');
        this.showTypingIndicator();
        
        // Add to chat history
        this.chatHistory.push({
            type: 'user',
            text: message,
            timestamp: new Date().toISOString()
        });
        
        try {
            const response = await fetch(`${this.apiBase}/chat`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ message })
            });
            
            const data = await response.json();
            this.removeTypingIndicator();
            
            if (data.error) {
                this.addMessage('Error: ' + data.error, 'bot');
                this.chatHistory.push({
                    type: 'bot',
                    text: 'Error: ' + data.error,
                    timestamp: new Date().toISOString()
                });
            } else {
                this.currentResponse = data.response;
                this.addMessage(data.response, 'bot');
                this.chatHistory.push({
                    type: 'bot',
                    text: data.response,
                    timestamp: new Date().toISOString()
                });
                
                // Update user stats if logged in
                if (this.isLoggedIn) {
                    this.currentUser.stats.queries = (this.currentUser.stats.queries || 0) + 1;
                    localStorage.setItem('legalMindUser', JSON.stringify(this.currentUser));
                    this.updateUIForLoggedInUser();
                }
            }
        } catch (error) {
            this.removeTypingIndicator();
            this.addMessage('Sorry, I encountered an error. Please try again.', 'bot');
            this.chatHistory.push({
                type: 'bot',
                text: 'Sorry, I encountered an error. Please try again.',
                timestamp: new Date().toISOString()
            });
        }
    }
    
    addMessage(text, type, saveToHistory = true) {
        const chatMessages = document.getElementById('chatMessages');
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${type}-message`;
        
        // Convert URLs to clickable links
        const formattedText = this.convertUrlsToLinks(text);
        
        const messageText = document.createElement('div');
        messageText.innerHTML = formattedText;
        messageText.style.whiteSpace = 'pre-wrap';
        
        messageDiv.appendChild(messageText);
        chatMessages.appendChild(messageDiv);
        
        // Add click event listeners to links
        messageDiv.querySelectorAll('a').forEach(link => {
            link.addEventListener('click', (e) => {
                e.preventDefault();
                window.open(link.href, '_blank');
            });
        });
        
        // Scroll to bottom
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }
    
    convertUrlsToLinks(text) {
        // Regular expression to match URLs
        const urlRegex = /(https?:\/\/[^\s]+)/g;
        
        // Replace URLs with anchor tags
        return text.replace(urlRegex, (url) => {
            // Clean up URL by removing any trailing punctuation
            const cleanUrl = url.replace(/[.,;:!?]$/, '');
            return `<a href="${cleanUrl}" target="_blank" style="color: #4f46e5; text-decoration: underline;">${cleanUrl}</a>`;
        });
    }
    
    showTypingIndicator() {
        const chatMessages = document.getElementById('chatMessages');
        const typingDiv = document.createElement('div');
        typingDiv.className = 'message bot-message typing-indicator';
        typingDiv.id = 'typingIndicator';
        
        typingDiv.innerHTML = `
            <div class="typing-dot"></div>
            <div class="typing-dot"></div>
            <div class="typing-dot"></div>
        `;
        
        chatMessages.appendChild(typingDiv);
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }
    
    removeTypingIndicator() {
        const typingIndicator = document.getElementById('typingIndicator');
        if (typingIndicator) {
            typingIndicator.remove();
        }
    }
}

// Initialize the chatbot when the page loads
document.addEventListener('DOMContentLoaded', () => {
    new LegalChatbot();
});
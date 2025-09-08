class ChatBot {
    constructor() {
        this.messageInput = document.getElementById('messageInput');
        this.sendButton = document.getElementById('sendButton');
        this.chatMessages = document.getElementById('chatMessages');
        this.loadingIndicator = document.getElementById('loadingIndicator');
        this.downloadSection = document.querySelector('.download-section');
        this.weatherInfo = document.getElementById('weatherInfo');
        this.currentRegion = '서울';
        
        this.initializeEventListeners();
        this.initializeScrollObserver();
        this.loadRegions();
        this.loadWeatherInfo();
        this.scrollToTop();
    }

    initializeEventListeners() {
        // 전송 버튼 클릭 이벤트
        this.sendButton.addEventListener('click', () => this.sendMessage());
        
        // Enter 키 이벤트
        this.messageInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                this.sendMessage();
            }
        });
        
        // 입력 필드 포커스 시 스크롤 (메시지가 있을 때만 하단으로)
        this.messageInput.addEventListener('focus', () => {
            const chatContent = this.chatMessages.querySelector('.chat-content');
            const hasMessages = chatContent && chatContent.children.length > 1; // welcome-message 제외
            if (hasMessages) {
                setTimeout(() => this.scrollToBottom(), 300);
            }
        });
    }

    initializeScrollObserver() {
        // 스크롤 이벤트 감지
        this.chatMessages.addEventListener('scroll', () => {
            this.checkScrollPosition();
        });
    }

    checkScrollPosition() {
        const scrollTop = this.chatMessages.scrollTop;
        const scrollHeight = this.chatMessages.scrollHeight;
        const clientHeight = this.chatMessages.clientHeight;
        
        // 스크롤이 하단 99% 이상에 도달했을 때 다운로드 버튼 표시
        const scrollPercentage = (scrollTop + clientHeight) / scrollHeight;
        
        if (scrollPercentage >= 0.99 && this.downloadSection) {
            this.downloadSection.classList.add('visible');
        } else if (this.downloadSection) {
            this.downloadSection.classList.remove('visible');
        }
    }

    async sendMessage() {
        const message = this.messageInput.value.trim();
        if (!message) return;

        // 사용자 메시지 추가
        this.addMessage(message, 'user');
        this.messageInput.value = '';
        this.setLoading(true);

        try {
            const response = await fetch('/chat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ message: message })
            });

            const data = await response.json();

            if (data.status === 'success') {
                this.addMessage(data.response, 'bot');
            } else {
                this.addMessage(data.error || '죄송합니다. 오류가 발생했습니다.', 'bot', true);
            }
        } catch (error) {
            console.error('채팅 오류:', error);
            this.addMessage('네트워크 오류가 발생했습니다. 인터넷 연결을 확인해 주세요.', 'bot', true);
        } finally {
            this.setLoading(false);
        }
    }

    addMessage(text, sender, isError = false) {
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${sender}-message`;
        
        // 메시지 아바타
        const avatarDiv = document.createElement('div');
        avatarDiv.className = 'message-avatar';
        avatarDiv.innerHTML = sender === 'bot' 
            ? '<i class="fas fa-user-circle"></i>' 
            : '<i class="fas fa-user"></i>';
        
        // 메시지 내용
        const contentDiv = document.createElement('div');
        contentDiv.className = 'message-content';
        
        if (isError) {
            contentDiv.style.background = '#fee2e2';
            contentDiv.style.color = '#dc2626';
            contentDiv.style.borderLeft = '3px solid #dc2626';
        }
        
        // 텍스트 처리 (줄바꿈 및 마크다운 스타일 처리)
        const formattedText = this.formatMessage(text);
        contentDiv.innerHTML = `<p>${formattedText}</p>`;
        
        messageDiv.appendChild(avatarDiv);
        messageDiv.appendChild(contentDiv);
        
        // 채팅 컨텐츠 영역 찾기
        const chatContent = this.chatMessages.querySelector('.chat-content');
        
        // 안전하게 메시지 추가
        if (this.loadingIndicator && this.loadingIndicator.parentNode === chatContent) {
            chatContent.insertBefore(messageDiv, this.loadingIndicator);
        } else if (chatContent) {
            chatContent.appendChild(messageDiv);
        } else {
            this.chatMessages.appendChild(messageDiv);
        }
        this.scrollToBottom();
    }

    formatMessage(text) {
        return text
            // 줄바꿈 처리
            .replace(/\n/g, '<br>')
            // 볼드 텍스트 (**text** -> <strong>text</strong>)
            .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
            // 이탤릭 텍스트 (*text* -> <em>text</em>)
            .replace(/\*(.*?)\*/g, '<em>$1</em>')
            // 하이퍼링크 (http:// 또는 https://)
            .replace(/(https?:\/\/[^\s]+)/g, '<a href="$1" target="_blank" rel="noopener noreferrer">$1</a>');
    }

    setLoading(isLoading) {
        if (isLoading) {
            this.loadingIndicator.classList.remove('hidden');
            this.sendButton.disabled = true;
            this.messageInput.disabled = true;
        } else {
            this.loadingIndicator.classList.add('hidden');
            this.sendButton.disabled = false;
            this.messageInput.disabled = false;
            this.messageInput.focus();
        }
        this.scrollToBottom();
    }

    scrollToTop() {
        setTimeout(() => {
            this.chatMessages.scrollTop = 0;
            this.checkScrollPosition();
        }, 100);
    }

    scrollToBottom() {
        setTimeout(() => {
            this.chatMessages.scrollTop = this.chatMessages.scrollHeight;
            this.checkScrollPosition();
        }, 100);
    }

    async loadRegions() {
        try {
            const response = await fetch('/weather/regions');
            const data = await response.json();
            
            if (data.status === 'success') {
                this.regions = data.regions;
                this.createRegionSelector();
            }
        } catch (error) {
            console.error('지역 정보 로딩 오류:', error);
        }
    }

    createRegionSelector() {
        const weatherInfo = this.weatherInfo;
        const selectorHtml = `
            <div class="region-selector">
                <select id="regionSelect" onchange="chatBot.changeRegion(this.value)">
                    ${this.regions.map(region => 
                        `<option value="${region}" ${region === this.currentRegion ? 'selected' : ''}>${region}</option>`
                    ).join('')}
                </select>
            </div>
        `;
        
        // 기존 셀렉터가 있으면 제거
        const existingSelector = weatherInfo.querySelector('.region-selector');
        if (existingSelector) {
            existingSelector.remove();
        }
        
        weatherInfo.insertAdjacentHTML('afterbegin', selectorHtml);
    }

    async changeRegion(region) {
        this.currentRegion = region;
        await this.loadWeatherInfo();
    }

    async loadWeatherInfo() {
        try {
            const response = await fetch(`/weather?region=${this.currentRegion}`, {
                method: 'GET',
                headers: {
                    'Content-Type': 'application/json',
                }
            });

            const data = await response.json();

            if (data.status === 'success' && data.weather) {
                this.displayWeatherInfo(data.weather);
            } else {
                this.displayWeatherError();
            }
        } catch (error) {
            console.error('날씨 정보 로딩 오류:', error);
            this.displayWeatherError();
        }
    }

    displayWeatherInfo(weatherData) {
        const { temperature, condition, humidity, precipitation, region } = weatherData;
        
        // 날씨 상태에 따른 아이콘 선택
        let weatherIcon = 'fas fa-sun';
        if (condition.includes('비') || condition.includes('소나기')) {
            weatherIcon = 'fas fa-cloud-rain';
        } else if (condition.includes('눈')) {
            weatherIcon = 'fas fa-snowflake';
        } else if (condition.includes('구름') || condition.includes('흐림')) {
            weatherIcon = 'fas fa-cloud';
        }

        // 기존 지역 셀렉터 유지
        const regionSelector = this.weatherInfo.querySelector('.region-selector');
        
        const weatherContent = `
            <div class="weather-content">
                <div class="weather-main">
                    <i class="${weatherIcon} weather-icon"></i>
                    <span>${temperature}°C</span>
                </div>
                <div class="weather-details">
                    ${region || this.currentRegion} · ${condition}
                </div>
            </div>
        `;
        
        if (regionSelector) {
            this.weatherInfo.innerHTML = regionSelector.outerHTML + weatherContent;
        } else {
            this.weatherInfo.innerHTML = weatherContent;
        }
        
        // 이벤트 리스너 재설정
        if (this.regions) {
            this.createRegionSelector();
        }
    }

    displayWeatherError() {
        this.weatherInfo.innerHTML = `
            <div class="weather-error">
                <i class="fas fa-exclamation-circle"></i>
                <span>날씨 정보 없음</span>
            </div>
        `;
    }
}

// DOM이 로드되면 채팅봇 초기화
let chatBot;
document.addEventListener('DOMContentLoaded', () => {
    chatBot = new ChatBot();
});

// 페이지 가시성 변경 시 스크롤 조정
document.addEventListener('visibilitychange', () => {
    if (!document.hidden) {
        setTimeout(() => {
            const chatMessages = document.getElementById('chatMessages');
            if (chatMessages) {
                chatMessages.scrollTop = chatMessages.scrollHeight;
            }
        }, 100);
    }
});

// 윈도우 리사이즈 시 스크롤 조정
window.addEventListener('resize', () => {
    setTimeout(() => {
        const chatMessages = document.getElementById('chatMessages');
        if (chatMessages) {
            chatMessages.scrollTop = chatMessages.scrollHeight;
        }
    }, 100);
});

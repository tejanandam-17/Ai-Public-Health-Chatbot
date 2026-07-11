"""
AI PUBLIC HEALTH CHATBOT - Complete Working Version
Copy this entire code and save as app.py
Run with: python app.py
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from typing import Optional, List, Dict
from datetime import datetime
import re
import uvicorn

# ==================== DATA MODELS ====================

class UserQuery(BaseModel):
    text: str
    session_id: Optional[str] = None

class QueryResponse(BaseModel):
    response: str
    sources: List[Dict] = []
    is_emergency: bool = False
    disclaimer: str = "⚠️ Educational purposes only. Consult a doctor for medical advice."

# ==================== KNOWLEDGE BASE ====================

KNOWLEDGE_BASE = {
    "covid": {
        "title": "COVID-19 Information",
        "content": """**COVID-19 Symptoms:**
• Fever or chills
• Cough
• Shortness of breath
• Fatigue
• Loss of taste or smell

**Prevention:**
• Get vaccinated
• Wear masks in crowds
• Wash hands frequently
• Maintain social distance

**When to seek help:**
• Difficulty breathing
• Persistent chest pain
• Confusion
• Bluish lips or face""",
        "source": "WHO & CDC"
    },
    "vaccine": {
        "title": "Childhood Vaccination",
        "content": """**Vaccination Schedule:**
• Birth: Hepatitis B
• 2 months: DTaP, Hib, Polio, PCV13
• 4 months: DTaP, Hib, Polio, PCV13
• 6 months: DTaP, Hib, Polio, PCV13
• 12-15 months: MMR, Varicella
• 4-6 years: DTaP, Polio, MMR

**Important:** Always consult your pediatrician for personalized schedule.""",
        "source": "CDC"
    },
    "nutrition": {
        "title": "Balanced Nutrition",
        "content": """**Healthy Eating Guide:**
• Eat 5+ servings of fruits/vegetables daily
• Choose whole grains over refined
• Include lean proteins
• Stay hydrated (8+ glasses water)
• Limit processed foods and sugar
• Practice portion control

**Key Nutrients:**
• Vitamin C: Citrus, berries
• Vitamin D: Sunlight, fortified foods
• Iron: Leafy greens, beans
• Calcium: Dairy, fortified alternatives""",
        "source": "USDA & WHO"
    },
    "mental": {
        "title": "Mental Health & Wellness",
        "content": """**Mental Health Tips:**
• Exercise 30 minutes daily
• Get 7-9 hours of sleep
• Practice mindfulness/meditation
• Stay connected with loved ones
• Set healthy boundaries
• Seek help when needed

**Warning Signs:**
• Persistent sadness (>2 weeks)
• Excessive worry
• Sleep problems
• Withdrawal from activities
• Thoughts of self-harm

**Crisis Resources:**
• Suicide Prevention: 988
• Crisis Text: 741741
• Emergency: 911""",
        "source": "NIMH & WHO"
    },
    "hygiene": {
        "title": "Personal Hygiene",
        "content": """**Hand Washing Steps:**
1. Wet hands with clean water
2. Apply soap and lather
3. Scrub all surfaces for 20 seconds
4. Rinse thoroughly
5. Dry with clean towel

**When to Wash:**
• Before eating
• After using bathroom
• After coughing/sneezing
• After touching public surfaces
• When visibly dirty

**Other Hygiene:**
• Shower daily
• Brush teeth twice daily
• Wear clean clothes
• Keep nails trimmed""",
        "source": "CDC & WHO"
    },
    "preventive": {
        "title": "Preventive Healthcare",
        "content": """**Recommended Screenings:**
• Blood pressure: Every 2 years
• Cholesterol: Every 4-6 years
• Diabetes: Every 3 years (45+)
• Cancer screenings based on age/gender

**Healthy Lifestyle:**
• Exercise 150+ minutes/week
• Maintain healthy weight
• Don't smoke
• Limit alcohol
• Get 7-9 hours sleep

**Vaccinations:**
• Annual flu shot
• COVID-19 boosters
• Tdap every 10 years
• Shingles (50+)
• Pneumonia (65+)""",
        "source": "USPSTF & CDC"
    }
}

EMERGENCY_KEYWORDS = [
    "chest pain", "heart attack", "stroke", 
    "difficulty breathing", "severe bleeding", 
    "unconscious", "suicidal", "overdose",
    "emergency", "911", "ambulance"
]

# ==================== CREATE APP ====================

app = FastAPI(title="AI Health Chatbot", version="1.0.0")

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==================== API ENDPOINTS ====================

@app.get("/")
async def root():
    return {
        "message": "🩺 AI Health Chatbot is running!",
        "status": "online",
        "docs": "/docs",
        "endpoints": {
            "health": "/api/health",
            "chat": "/api/chat (POST)",
            "categories": "/api/categories",
            "frontend": "/chat"
        }
    }

@app.get("/chat")
async def chat_interface():
    """Embedded chat interface"""
    return HTMLResponse("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>🩺 AI Health Chatbot</title>
        <style>
            * { margin: 0; padding: 0; box-sizing: border-box; }
            body {
                font-family: -apple-system, sans-serif;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
                display: flex;
                justify-content: center;
                align-items: center;
                padding: 20px;
            }
            .container {
                background: white;
                border-radius: 20px;
                box-shadow: 0 20px 60px rgba(0,0,0,0.3);
                width: 100%;
                max-width: 800px;
                height: 90vh;
                display: flex;
                flex-direction: column;
                overflow: hidden;
            }
            .header {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                padding: 20px;
                text-align: center;
            }
            .header h1 { font-size: 24px; }
            .header p { opacity: 0.9; font-size: 14px; }
            .disclaimer {
                background: #fff3cd;
                padding: 10px 20px;
                font-size: 13px;
                color: #856404;
                text-align: center;
                border-bottom: 2px solid #ffc107;
            }
            .quick-actions {
                padding: 10px 20px;
                background: #f8f9fa;
                border-bottom: 1px solid #eee;
                display: flex;
                gap: 8px;
                overflow-x: auto;
            }
            .quick-btn {
                flex-shrink: 0;
                padding: 6px 14px;
                border: 1px solid #ddd;
                border-radius: 20px;
                background: white;
                cursor: pointer;
                font-size: 12px;
                white-space: nowrap;
                transition: all 0.3s;
            }
            .quick-btn:hover {
                background: #667eea;
                color: white;
            }
            .messages {
                flex: 1;
                overflow-y: auto;
                padding: 20px;
                background: #f8f9fa;
            }
            .welcome {
                text-align: center;
                padding: 30px 20px;
                color: #333;
            }
            .welcome h2 { color: #667eea; margin-bottom: 10px; }
            .welcome .features {
                display: grid;
                grid-template-columns: repeat(3, 1fr);
                gap: 10px;
                margin: 20px 0;
            }
            .welcome .feature {
                background: white;
                padding: 10px;
                border-radius: 10px;
                font-size: 14px;
            }
            .message {
                margin-bottom: 12px;
                display: flex;
            }
            .message.user { justify-content: flex-end; }
            .message.bot { justify-content: flex-start; }
            .message .bubble {
                max-width: 80%;
                padding: 10px 16px;
                border-radius: 15px;
                word-wrap: break-word;
                line-height: 1.6;
            }
            .message.user .bubble {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
            }
            .message.bot .bubble {
                background: white;
                color: #333;
                box-shadow: 0 2px 10px rgba(0,0,0,0.05);
            }
            .emergency .bubble {
                background: #dc3545 !important;
                color: white !important;
            }
            .input-area {
                display: flex;
                gap: 10px;
                padding: 20px;
                background: white;
                border-top: 1px solid #eee;
            }
            .input-area textarea {
                flex: 1;
                padding: 12px;
                border: 2px solid #ddd;
                border-radius: 25px;
                resize: none;
                font-family: inherit;
                font-size: 14px;
            }
            .input-area textarea:focus {
                outline: none;
                border-color: #667eea;
            }
            .input-area button {
                width: 50px;
                height: 50px;
                border: none;
                border-radius: 50%;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                font-size: 24px;
                cursor: pointer;
                transition: all 0.3s;
            }
            .input-area button:hover {
                transform: scale(1.05);
                box-shadow: 0 4px 15px rgba(102,126,234,0.4);
            }
            .typing {
                display: none;
                padding: 10px 16px;
                background: white;
                border-radius: 15px;
                max-width: fit-content;
                margin-bottom: 12px;
            }
            .typing span { animation: dot-bounce 1.4s infinite; }
            @keyframes dot-bounce {
                0%, 60%, 100% { transform: translateY(0); }
                30% { transform: translateY(-5px); }
            }
            .source-tag {
                display: inline-block;
                background: #e9ecef;
                padding: 2px 10px;
                border-radius: 12px;
                font-size: 11px;
                margin-top: 8px;
            }
            @media (max-width: 600px) {
                .container { height: 100vh; border-radius: 0; }
                .welcome .features { grid-template-columns: repeat(2, 1fr); }
            }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🩺 AI Health Assistant</h1>
                <p>Your Public Health Information Guide</p>
            </div>
            <div class="disclaimer">
                ⚠️ Educational purposes only. In emergencies, call 911.
            </div>
            <div class="quick-actions" id="quickActions">
                <button class="quick-btn" data-query="What are COVID-19 symptoms?">🦠 COVID</button>
                <button class="quick-btn" data-query="Tell me about vaccination">💉 Vaccines</button>
                <button class="quick-btn" data-query="How to eat healthy?">🥗 Diet</button>
                <button class="quick-btn" data-query="How to manage stress?">🧠 Mental</button>
                <button class="quick-btn" data-query="How to wash hands?">🧼 Hygiene</button>
                <button class="quick-btn" data-query="I have chest pain">🚨 Emergency</button>
            </div>
            <div class="messages" id="messagesContainer">
                <div class="welcome" id="welcome">
                    <h2>👋 Welcome!</h2>
                    <p>Ask me about health topics or click a quick button.</p>
                    <div class="features">
                        <div class="feature">🩺 Symptoms</div>
                        <div class="feature">💉 Vaccines</div>
                        <div class="feature">🥗 Nutrition</div>
                        <div class="feature">🧠 Mental Health</div>
                        <div class="feature">🧼 Hygiene</div>
                        <div class="feature">🛡️ Prevention</div>
                    </div>
                </div>
                <div id="messages"></div>
                <div class="typing" id="typing">
                    <span>AI is thinking</span>
                    <span>.</span><span>.</span><span>.</span>
                </div>
            </div>
            <div class="input-area">
                <textarea id="chatInput" placeholder="Type your health question..." rows="2"></textarea>
                <button id="sendButton">➤</button>
            </div>
        </div>

        <script>
            const API_URL = window.location.origin;
            let isLoading = false;
            const messagesDiv = document.getElementById('messages');
            const welcomeDiv = document.getElementById('welcome');
            const typingDiv = document.getElementById('typing');
            const chatInput = document.getElementById('chatInput');
            const sendButton = document.getElementById('sendButton');
            const container = document.getElementById('messagesContainer');

            document.querySelectorAll('.quick-btn').forEach(btn => {
                btn.addEventListener('click', () => {
                    const query = btn.dataset.query;
                    sendMessage(query);
                });
            });

            sendButton.addEventListener('click', () => {
                const text = chatInput.value.trim();
                if (text && !isLoading) {
                    chatInput.value = '';
                    sendMessage(text);
                }
            });

            chatInput.addEventListener('keydown', (e) => {
                if (e.key === 'Enter' && !e.shiftKey) {
                    e.preventDefault();
                    sendButton.click();
                }
            });

            async function sendMessage(text) {
                if (isLoading) return;
                welcomeDiv.style.display = 'none';
                addMessage(text, 'user');
                isLoading = true;
                sendButton.disabled = true;
                typingDiv.style.display = 'block';
                scrollToBottom();

                try {
                    const response = await fetch(`${API_URL}/api/chat`, {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ text })
                    });
                    const data = await response.json();
                    typingDiv.style.display = 'none';
                    addMessage(data.response, 'bot', data);
                } catch (error) {
                    typingDiv.style.display = 'none';
                    addMessage('❌ Error: Backend not running. Run: python app.py', 'bot');
                } finally {
                    isLoading = false;
                    sendButton.disabled = false;
                    chatInput.focus();
                }
            }

            function addMessage(text, sender, data = null) {
                const wrapper = document.createElement('div');
                wrapper.className = `message ${sender}`;
                if (data?.is_emergency) wrapper.className += ' emergency';
                
                const bubble = document.createElement('div');
                bubble.className = 'bubble';
                bubble.innerHTML = text.replace(/\\n/g, '<br>');
                
                if (data?.sources && data.sources.length > 0) {
                    const sourcesDiv = document.createElement('div');
                    sourcesDiv.style.marginTop = '8px';
                    data.sources.forEach(s => {
                        const tag = document.createElement('span');
                        tag.className = 'source-tag';
                        tag.textContent = '📚 ' + (s.source || 'Source');
                        sourcesDiv.appendChild(tag);
                    });
                    bubble.appendChild(sourcesDiv);
                }
                
                wrapper.appendChild(bubble);
                messagesDiv.appendChild(wrapper);
                scrollToBottom();
            }

            function scrollToBottom() {
                container.scrollTop = container.scrollHeight;
            }
        </script>
    </body>
    </html>
    """)

@app.get("/api/health")
async def health():
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

@app.post("/api/chat")
async def chat(query: UserQuery):
    text = query.text.lower()
    
    # Check emergency
    for keyword in EMERGENCY_KEYWORDS:
        if keyword in text:
            return QueryResponse(
                response="⚠️ **EMERGENCY DETECTED**\n\nPlease call 911 immediately. Do not wait.\n\nIf you're having thoughts of self-harm, call 988.",
                is_emergency=True
            )
    
    # Search knowledge base
    response_text = "I don't have specific information about that. Please consult a healthcare provider."
    sources = []
    
    if "covid" in text or "corona" in text:
        response_text = KNOWLEDGE_BASE["covid"]["content"]
        sources = [{"source": KNOWLEDGE_BASE["covid"]["source"]}]
    elif "vaccine" in text or "vaccination" in text:
        response_text = KNOWLEDGE_BASE["vaccine"]["content"]
        sources = [{"source": KNOWLEDGE_BASE["vaccine"]["source"]}]
    elif "diet" in text or "nutrition" in text or "eat" in text:
        response_text = KNOWLEDGE_BASE["nutrition"]["content"]
        sources = [{"source": KNOWLEDGE_BASE["nutrition"]["source"]}]
    elif "mental" in text or "anxiety" in text or "stress" in text:
        response_text = KNOWLEDGE_BASE["mental"]["content"]
        sources = [{"source": KNOWLEDGE_BASE["mental"]["source"]}]
    elif "wash" in text or "hygiene" in text or "clean" in text:
        response_text = KNOWLEDGE_BASE["hygiene"]["content"]
        sources = [{"source": KNOWLEDGE_BASE["hygiene"]["source"]}]
    elif "prevent" in text or "screening" in text or "checkup" in text:
        response_text = KNOWLEDGE_BASE["preventive"]["content"]
        sources = [{"source": KNOWLEDGE_BASE["preventive"]["source"]}]
    elif "symptom" in text or "feel" in text:
        response_text = "**Monitor your symptoms:**\n\n• Track any changes\n• Rest and stay hydrated\n• If symptoms worsen or persist, consult a doctor\n• Seek immediate care for severe symptoms"
    
    return QueryResponse(response=response_text, sources=sources)

@app.get("/api/categories")
async def categories():
    return {
        "categories": [
            {"id": "symptom", "name": "🩺 Symptoms"},
            {"id": "vaccine", "name": "💉 Vaccines"},
            {"id": "nutrition", "name": "🥗 Nutrition"},
            {"id": "mental", "name": "🧠 Mental Health"},
            {"id": "hygiene", "name": "🧼 Hygiene"},
            {"id": "preventive", "name": "🛡️ Prevention"}
        ]
    }

# ==================== RUN APP ====================

if __name__ == "__main__":
    print("=" * 60)
    print("🩺 AI PUBLIC HEALTH CHATBOT")
    print("=" * 60)
    print("✅ Server starting...")
    print("📍 Visit: http://localhost:8000")
    print("💬 Chat: http://localhost:8000/chat")
    print("📖 API Docs: http://localhost:8000/docs")
    print("=" * 60)
    uvicorn.run(app, host="127.0.0.1", port=8000)
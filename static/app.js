let authToken = localStorage.getItem('token') || null;
let currentPredictionId = null;

// DOM Elements
const authView = document.getElementById('auth-view');
const dashboardView = document.getElementById('dashboard-view');
const loginForm = document.getElementById('login-form');
const authEmail = document.getElementById('auth-email');
const authPassword = document.getElementById('auth-password');
const toggleAuthBtn = document.getElementById('toggle-auth');
const authError = document.getElementById('auth-error');
const logoutBtn = document.getElementById('logout-btn');

const navItems = document.querySelectorAll('.nav-item');
const sections = {
    'predict-section': document.getElementById('predict-section'),
    'chat-section': document.getElementById('chat-section'),
    'profile-section': document.getElementById('profile-section')
};

let isLogin = true;

// Initialize View
function init() {
    if (authToken) {
        showDashboard();
        fetchProfile();
    } else {
        showAuth();
    }
}

// Navigation
navItems.forEach(item => {
    item.addEventListener('click', (e) => {
        navItems.forEach(n => n.classList.remove('active'));
        e.target.classList.add('active');
        
        const targetId = e.target.getAttribute('data-target');
        Object.values(sections).forEach(s => s.classList.add('hidden'));
        sections[targetId].classList.remove('hidden');
    });
});

function showAuth() {
    authView.classList.remove('hidden');
    dashboardView.classList.add('hidden');
}

function showDashboard() {
    authView.classList.add('hidden');
    dashboardView.classList.remove('hidden');
}

// Auth Toggle
toggleAuthBtn.addEventListener('click', (e) => {
    e.preventDefault();
    isLogin = !isLogin;
    const btn = loginForm.querySelector('button');
    if (isLogin) {
        btn.textContent = 'Login';
        toggleAuthBtn.textContent = 'Register';
    } else {
        btn.textContent = 'Register';
        toggleAuthBtn.textContent = 'Login';
    }
    authError.classList.add('hidden');
});

// Login / Register
loginForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    const email = authEmail.value;
    const password = authPassword.value;
    
    try {
        if (isLogin) {
            const formData = new URLSearchParams();
            formData.append('username', email);
            formData.append('password', password);
            
            const res = await fetch('/login', {
                method: 'POST',
                body: formData
            });
            
            if (!res.ok) throw new Error('Invalid credentials');
            const data = await res.json();
            authToken = data.access_token;
            localStorage.setItem('token', authToken);
            init();
        } else {
            const res = await fetch('/register', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ email, password })
            });
            
            if (!res.ok) {
                const data = await res.json();
                throw new Error(data.detail || 'Registration failed');
            }
            alert('Registered successfully. Please login.');
            toggleAuthBtn.click();
        }
    } catch (err) {
        authError.textContent = err.message;
        authError.classList.remove('hidden');
    }
});

logoutBtn.addEventListener('click', () => {
    authToken = null;
    localStorage.removeItem('token');
    init();
});

// Profile
const profileForm = document.getElementById('profile-form');
async function fetchProfile() {
    try {
        const res = await fetch('/profile', {
            headers: { 'Authorization': `Bearer ${authToken}` }
        });
        const data = await res.json();
        if (data.full_name) {
            document.getElementById('prof-name').value = data.full_name;
            document.getElementById('prof-age').value = data.age;
        }
    } catch (err) {
        console.error("Error fetching profile", err);
    }
}

profileForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    const full_name = document.getElementById('prof-name').value;
    const age = parseFloat(document.getElementById('prof-age').value);
    
    try {
        await fetch('/profile', {
            method: 'PUT',
            headers: { 
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${authToken}`
            },
            body: JSON.stringify({ full_name, age })
        });
        const msg = document.getElementById('profile-msg');
        msg.classList.remove('hidden');
        setTimeout(() => msg.classList.add('hidden'), 3000);
    } catch (err) {
        console.error("Error saving profile", err);
    }
});

// Prediction
const predictForm = document.getElementById('predict-form');
const resultContainer = document.getElementById('result-container');
const btnPredict = document.getElementById('btn-predict');
const downloadBtn = document.getElementById('download-report-btn');

predictForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    btnPredict.textContent = "Analyzing...";
    btnPredict.disabled = true;
    
    const payload = {
        Age: parseFloat(document.getElementById('p-age').value),
        Glucose: parseFloat(document.getElementById('p-glucose').value),
        BloodPressure: parseFloat(document.getElementById('p-bp').value),
        BMI: parseFloat(document.getElementById('p-bmi').value),
        HbA1c: parseFloat(document.getElementById('p-hba1c').value),
        Cholesterol: parseFloat(document.getElementById('p-chol').value),
        
        Pregnancies: parseFloat(document.getElementById('p-preg').value),
        SkinThickness: parseFloat(document.getElementById('p-skin').value),
        Insulin: parseFloat(document.getElementById('p-ins').value),
        DiabetesPedigreeFunction: parseFloat(document.getElementById('p-dpf').value),
        ExerciseFrequency: parseFloat(document.getElementById('p-ex').value),
        DietHabits: parseFloat(document.getElementById('p-diet').value),
        SmokingStatus: parseFloat(document.getElementById('p-smoke').value),
        AlcoholConsumption: parseFloat(document.getElementById('p-alc').value),
        SleepDuration: parseFloat(document.getElementById('p-sleep').value),
        ParentDiabetesHistory: parseFloat(document.getElementById('p-parent').value),
        GeneticRiskScore: parseFloat(document.getElementById('p-gen').value)
    };
    
    try {
        const res = await fetch('/predict', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${authToken}`
            },
            body: JSON.stringify(payload)
        });
        
        if (!res.ok) throw new Error('Prediction failed');
        const data = await res.json();
        
        document.getElementById('result-risk-level').textContent = data.risk_level;
        document.getElementById('result-risk-level').style.color = data.prediction === 1 ? 'var(--danger)' : 'var(--accent)';
        document.getElementById('result-probability').textContent = `Probability: ${data.probability}`;
        
        const reasonsList = document.getElementById('result-reasons');
        reasonsList.innerHTML = '';
        data.reasons.forEach(r => {
            const li = document.createElement('li');
            li.textContent = r;
            reasonsList.appendChild(li);
        });
        
        // Setup download button
        downloadBtn.href = `/report/${data.prediction_id}`;
        // Wait, the API requires JWT auth for /report/{id} in FastAPI currently: 
        // `@app.get("/report/{prediction_id}") def get_prediction_report(..., current_user = Depends(get_current_user))`
        // But a direct link `<a href="...">` won't send the Authorization header.
        // Let's implement a fetch download instead.
        downloadBtn.onclick = async (ev) => {
            ev.preventDefault();
            const repRes = await fetch(`/report/${data.prediction_id}`, { headers: { 'Authorization': `Bearer ${authToken}` }});
            if (repRes.ok) {
                const blob = await repRes.blob();
                const url = window.URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.href = url;
                a.download = `Diabetes_Risk_Report_${data.prediction_id}.pdf`;
                a.click();
            } else {
                alert("Failed to download report");
            }
        };
        
        resultContainer.classList.remove('hidden');
    } catch (err) {
        alert(err.message);
    } finally {
        btnPredict.textContent = "Run Assessment";
        btnPredict.disabled = false;
    }
});

// Chat
const chatForm = document.getElementById('chat-form');
const chatInput = document.getElementById('chat-input');
const chatMessages = document.getElementById('chat-messages');

function appendMessage(text, sender) {
    const div = document.createElement('div');
    div.className = `chat-message ${sender}`;
    div.textContent = text;
    chatMessages.appendChild(div);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

chatForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    const msg = chatInput.value;
    if(!msg) return;
    
    appendMessage(msg, 'user');
    chatInput.value = '';
    
    try {
        const res = await fetch('/assistant/chat', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${authToken}`
            },
            body: JSON.stringify({ message: msg })
        });
        
        const data = await res.json();
        if(!res.ok) throw new Error(data.detail || 'Chat failed');
        
        appendMessage(data.response, 'bot');
    } catch (err) {
        appendMessage("Error: " + err.message, 'bot');
    }
});

init();

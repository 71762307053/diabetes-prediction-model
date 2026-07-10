import React, { useState, useEffect } from 'react';
import axios from 'axios';
import './index.css';

const API_BASE = 'http://127.0.0.1:8000';

function App() {
  const [token, setToken] = useState(localStorage.getItem('token') || null);
  const [view, setView] = useState('predict'); // 'predict', 'chat', 'profile'
  
  // Auth state
  const [isLogin, setIsLogin] = useState(true);
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [authError, setAuthError] = useState('');

  // Profile state
  const [profileName, setProfileName] = useState('');
  const [profileAge, setProfileAge] = useState('');

  // Predict state
  const [predictData, setPredictData] = useState({
    Age: 40, Glucose: 120, BloodPressure: 80, BMI: 25, HbA1c: 5.5, Cholesterol: 180,
    Pregnancies: 0, SkinThickness: 20, Insulin: 80, DiabetesPedigreeFunction: 0.5,
    ExerciseFrequency: 3, DietHabits: 2, SmokingStatus: 0, AlcoholConsumption: 0,
    SleepDuration: 7, ParentDiabetesHistory: 0, GeneticRiskScore: 1
  });
  const [predictResult, setPredictResult] = useState(null);

  // Chat state
  const [chatMsg, setChatMsg] = useState('');
  const [chatHistory, setChatHistory] = useState([{ sender: 'bot', text: 'Hello! I am your AI Health Assistant. How can I help?' }]);

  useEffect(() => {
    if (token) fetchProfile();
  }, [token]);

  const fetchProfile = async () => {
    try {
      const res = await axios.get(`${API_BASE}/profile`, { headers: { Authorization: `Bearer ${token}` } });
      if (res.data.full_name) {
        setProfileName(res.data.full_name);
        setProfileAge(res.data.age);
      }
    } catch (e) { console.error(e); }
  };

  const handleAuth = async (e) => {
    e.preventDefault();
    setAuthError('');
    try {
      if (isLogin) {
        const formData = new URLSearchParams();
        formData.append('username', email);
        formData.append('password', password);
        const res = await axios.post(`${API_BASE}/login`, formData);
        setToken(res.data.access_token);
        localStorage.setItem('token', res.data.access_token);
      } else {
        await axios.post(`${API_BASE}/register`, { email, password });
        alert('Registered! Please login.');
        setIsLogin(true);
      }
    } catch (err) {
      setAuthError(err.response?.data?.detail || 'Authentication failed');
    }
  };

  const handleLogout = () => {
    setToken(null);
    localStorage.removeItem('token');
  };

  const handleProfileSave = async (e) => {
    e.preventDefault();
    try {
      await axios.put(`${API_BASE}/profile`, { full_name: profileName, age: parseFloat(profileAge) }, { headers: { Authorization: `Bearer ${token}` } });
      alert('Profile saved!');
    } catch (e) { console.error(e); }
  };

  const handlePredict = async (e) => {
    e.preventDefault();
    try {
      const res = await axios.post(`${API_BASE}/predict`, predictData, { headers: { Authorization: `Bearer ${token}` } });
      setPredictResult(res.data);
    } catch (e) { alert('Prediction failed'); }
  };

  const handleDownload = async () => {
    if (!predictResult?.prediction_id) return;
    try {
      const res = await axios.get(`${API_BASE}/report/${predictResult.prediction_id}`, {
        headers: { Authorization: `Bearer ${token}` }, responseType: 'blob'
      });
      const url = window.URL.createObjectURL(new Blob([res.data]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', `Diabetes_Report_${predictResult.prediction_id}.pdf`);
      document.body.appendChild(link);
      link.click();
    } catch (e) { alert('Download failed'); }
  };

  const handleChat = async (e) => {
    e.preventDefault();
    if (!chatMsg) return;
    const msg = chatMsg;
    setChatMsg('');
    setChatHistory(prev => [...prev, { sender: 'user', text: msg }]);
    try {
      const res = await axios.post(`${API_BASE}/assistant/chat`, { message: msg }, { headers: { Authorization: `Bearer ${token}` } });
      setChatHistory(prev => [...prev, { sender: 'bot', text: res.data.response }]);
    } catch (e) {
      setChatHistory(prev => [...prev, { sender: 'bot', text: 'Error connecting to assistant.' }]);
    }
  };

  if (!token) {
    return (
      <div className="app-container" style={{ justifyContent: 'center', alignItems: 'center' }}>
        <div className="glass-panel" style={{ width: '100%', maxWidth: '400px' }}>
          <h2 className="gradient-text" style={{ textAlign: 'center', marginBottom: '2rem' }}>AI Health Assistant</h2>
          <form onSubmit={handleAuth}>
            <div className="form-group"><label>Email</label><input type="email" value={email} onChange={e => setEmail(e.target.value)} className="form-input" required /></div>
            <div className="form-group"><label>Password</label><input type="password" value={password} onChange={e => setPassword(e.target.value)} className="form-input" required /></div>
            <button type="submit" className="btn btn-primary" style={{ width: '100%', marginBottom: '1rem' }}>{isLogin ? 'Login' : 'Register'}</button>
            <p style={{ textAlign: 'center', fontSize: '0.85rem', color: 'var(--text-muted)' }}>
              {isLogin ? "Don't have an account? " : "Already have an account? "}
              <span style={{ color: 'var(--secondary)', cursor: 'pointer' }} onClick={() => setIsLogin(!isLogin)}>
                {isLogin ? 'Register' : 'Login'}
              </span>
            </p>
            {authError && <div style={{ color: 'var(--danger)', marginTop: '1rem', textAlign: 'center', fontSize: '0.85rem' }}>{authError}</div>}
          </form>
        </div>
      </div>
    );
  }

  return (
    <div className="app-container">
      <aside className="sidebar">
        <h2 className="gradient-text" style={{ marginBottom: '2rem', fontSize: '1.5rem' }}>AI Health</h2>
        <nav style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem', flex: 1 }}>
          <div className={`nav-item ${view === 'predict' ? 'active' : ''}`} onClick={() => setView('predict')}>Risk Assessment</div>
          <div className={`nav-item ${view === 'chat' ? 'active' : ''}`} onClick={() => setView('chat')}>AI Assistant</div>
          <div className={`nav-item ${view === 'profile' ? 'active' : ''}`} onClick={() => setView('profile')}>My Profile</div>
        </nav>
        <button className="btn btn-secondary" onClick={handleLogout}>Logout</button>
      </aside>

      <main className="main-content">
        {view === 'predict' && (
          <section>
            <h2 style={{ marginBottom: '1.5rem' }}>New Risk Assessment</h2>
            <div className="glass-panel" style={{ marginBottom: '2rem' }}>
              <form onSubmit={handlePredict} style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1.5rem' }}>
                <div className="form-group"><label>Age</label><input type="number" value={predictData.Age} onChange={e=>setPredictData({...predictData, Age: e.target.value})} className="form-input" required /></div>
                <div className="form-group"><label>Glucose</label><input type="number" value={predictData.Glucose} onChange={e=>setPredictData({...predictData, Glucose: e.target.value})} className="form-input" required /></div>
                <div className="form-group"><label>Blood Pressure</label><input type="number" value={predictData.BloodPressure} onChange={e=>setPredictData({...predictData, BloodPressure: e.target.value})} className="form-input" required /></div>
                <div className="form-group"><label>BMI</label><input type="number" step="0.1" value={predictData.BMI} onChange={e=>setPredictData({...predictData, BMI: e.target.value})} className="form-input" required /></div>
                <div className="form-group"><label>HbA1c</label><input type="number" step="0.1" value={predictData.HbA1c} onChange={e=>setPredictData({...predictData, HbA1c: e.target.value})} className="form-input" required /></div>
                <div className="form-group"><label>Cholesterol</label><input type="number" value={predictData.Cholesterol} onChange={e=>setPredictData({...predictData, Cholesterol: e.target.value})} className="form-input" required /></div>
                <div style={{ gridColumn: 'span 2', marginTop: '1rem' }}><button type="submit" className="btn btn-primary">Run Assessment</button></div>
              </form>
            </div>
            
            {predictResult && (
              <div className="glass-panel">
                <h3 className="gradient-text" style={{ fontSize: '1.5rem', color: predictResult.prediction === 1 ? 'var(--danger)' : 'var(--accent)' }}>
                  {predictResult.risk_level}
                </h3>
                <p style={{ color: 'var(--text-muted)', marginBottom: '1rem' }}>Probability: {predictResult.probability}</p>
                <ul style={{ color: 'var(--text-muted)', marginBottom: '1.5rem', paddingLeft: '1.5rem' }}>
                  {predictResult.reasons.map((r, i) => <li key={i}>{r}</li>)}
                </ul>
                <button className="btn btn-secondary" onClick={handleDownload}>Download PDF Report</button>
              </div>
            )}
          </section>
        )}

        {view === 'chat' && (
          <section>
            <h2 style={{ marginBottom: '1.5rem' }}>AI Health Assistant</h2>
            <div className="glass-panel" style={{ padding: 0 }}>
              <div className="chat-container">
                <div className="chat-messages">
                  {chatHistory.map((msg, idx) => (
                    <div key={idx} className={`chat-message ${msg.sender}`}>{msg.text}</div>
                  ))}
                </div>
                <form onSubmit={handleChat} className="chat-input-area">
                  <input type="text" value={chatMsg} onChange={e=>setChatMsg(e.target.value)} className="form-input" placeholder="Ask about your health..." />
                  <button type="submit" className="btn btn-primary">Send</button>
                </form>
              </div>
            </div>
          </section>
        )}

        {view === 'profile' && (
          <section>
            <h2 style={{ marginBottom: '1.5rem' }}>My Profile</h2>
            <div className="glass-panel" style={{ maxWidth: '500px' }}>
              <form onSubmit={handleProfileSave}>
                <div className="form-group"><label>Full Name</label><input type="text" value={profileName} onChange={e=>setProfileName(e.target.value)} className="form-input" required /></div>
                <div className="form-group"><label>Age</label><input type="number" value={profileAge} onChange={e=>setProfileAge(e.target.value)} className="form-input" required /></div>
                <button type="submit" className="btn btn-primary">Save Profile</button>
              </form>
            </div>
          </section>
        )}
      </main>
    </div>
  );
}

export default App;

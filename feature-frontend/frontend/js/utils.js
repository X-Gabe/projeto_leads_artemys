// Shared utilities for 2-phase authentication

const API_BASE = '/api/v1/access';

// API call helper
async function apiCall(endpoint, method = 'POST', data = null) {
  try {
    const options = {
      method,
      headers: { 'Content-Type': 'application/json' }
    };
    if (data) options.body = JSON.stringify(data);
    
    const response = await fetch(`${API_BASE}${endpoint}`, options);
    const result = await response.json();
    
    if (!response.ok) {
      throw new Error(result.error || 'API error');
    }
    return result;
  } catch (error) {
    console.error('API error:', error);
    throw error;
  }
}

// Session storage helpers
function saveSession(data) {
  sessionStorage.setItem('session', JSON.stringify(data));
}

function getSession() {
  const data = sessionStorage.getItem('session');
  return data ? JSON.parse(data) : null;
}

function clearSession() {
  sessionStorage.removeItem('session');
}

// Form validation
function validateEmail(email) {
  const regex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
  return regex.test(email);
}

function validatePhone(phone) {
  const cleaned = phone.replace(/\D/g, '');
  return cleaned.length >= 10;
}

function formatPhone(phone) {
  const cleaned = phone.replace(/\D/g, '');
  return '+55' + cleaned;
}

// UI helpers
function showError(message) {
  const alert = document.createElement('div');
  alert.className = 'alert alert-danger';
  alert.textContent = message;
  document.body.insertBefore(alert, document.body.firstChild);
  setTimeout(() => alert.remove(), 5000);
}

function showSuccess(message) {
  const alert = document.createElement('div');
  alert.className = 'alert alert-success';
  alert.textContent = message;
  document.body.insertBefore(alert, document.body.firstChild);
  setTimeout(() => alert.remove(), 3000);
}

function setLoading(button, loading = true) {
  if (loading) {
    button.disabled = true;
    button.textContent = 'Carregando...';
  } else {
    button.disabled = false;
    button.textContent = button.dataset.originalText || 'Enviar';
  }
}

// OTP timer helper
function startOTPTimer(duration, callback) {
  let remaining = duration;
  const timer = setInterval(() => {
    remaining--;
    if (callback) callback(remaining);
    if (remaining <= 0) clearInterval(timer);
  }, 1000);
  return timer;
}

export { apiCall, saveSession, getSession, clearSession, validateEmail, validatePhone, formatPhone, showError, showSuccess, setLoading, startOTPTimer };

const API_BASE = '/api/v1';

async function apiCall(endpoint, method = 'POST', data = null) {
    try {
        const options = {
            method,
            headers: { 'Content-Type': 'application/json' }
        };

        if (data) options.body = JSON.stringify(data);

        // Garante que a URL seja montada corretamente
        const url = `${API_BASE}${endpoint}`;
        
        console.log(`[API Call] ${method} ${url}`); // Log para debug

        const response = await fetch(url, options);
        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.error || 'Erro na comunicação com o servidor');
        }

        return result;

    } catch (error) {
        console.error('API Error:', error);
        throw error;
    }
}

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

function validatePhone(phone) {
    const cleaned = phone.replace(/\D/g, '');
    return cleaned.length >= 10;
}

function formatPhone(phone) {
    const cleaned = phone.replace(/\D/g, '');
    return '+55' + cleaned;
}

function showError(message) {
    // Procura div de erro existente ou cria uma nova
    let alert = document.getElementById('alert-box');
    if (!alert) {
        alert = document.createElement('div');
        alert.id = 'alert-box';
        alert.style.position = 'fixed';
        alert.style.top = '20px';
        alert.style.left = '50%';
        alert.style.transform = 'translateX(-50%)';
        alert.style.zIndex = '9999';
        alert.style.padding = '15px 20px';
        alert.style.borderRadius = '8px';
        alert.style.fontWeight = 'bold';
        document.body.appendChild(alert);
    }
    
    alert.className = 'error-message'; // Adicione estilo CSS para .error-message
    alert.style.backgroundColor = '#ef4444';
    alert.style.color = 'white';
    alert.textContent = message;
    alert.style.display = 'block';
    
    setTimeout(() => { alert.style.display = 'none'; }, 4000);
}

function showSuccess(message) {
    let alert = document.getElementById('alert-box');
    if (!alert) {
        alert = document.createElement('div');
        alert.id = 'alert-box';
        alert.style.position = 'fixed';
        alert.style.top = '20px';
        alert.style.left = '50%';
        alert.style.transform = 'translateX(-50%)';
        alert.style.zIndex = '9999';
        alert.style.padding = '15px 20px';
        alert.style.borderRadius = '8px';
        alert.style.fontWeight = 'bold';
        document.body.appendChild(alert);
    }

    alert.className = 'success-message';
    alert.style.backgroundColor = '#22c55e';
    alert.style.color = 'white';
    alert.textContent = message;
    alert.style.display = 'block';

    setTimeout(() => { alert.style.display = 'none'; }, 2500);
}

function setLoading(button, loading = true) {
    if (!button) return;

    if (loading) {
        if (!button.dataset.originalText) {
            button.dataset.originalText = button.textContent;
        }
        button.disabled = true;
        button.textContent = 'Aguarde...';
    } else {
        button.disabled = false;
        button.textContent = button.dataset.originalText || 'Enviar';
    }
}

function startOTPTimer(duration, callback) {
    let remaining = duration;
    callback(remaining); // Chamada inicial
    
    const timer = setInterval(() => {
        remaining--;
        callback(remaining);
        if (remaining <= 0) clearInterval(timer);
    }, 1000);
    return timer;
}

export { apiCall,
    saveSession,
    getSession,
    clearSession,
    validatePhone,
    formatPhone,
    showError,
    showSuccess,
    setLoading, 
    startOTPTimer };
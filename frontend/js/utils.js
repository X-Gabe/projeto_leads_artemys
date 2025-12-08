const API_BASE = '/api/v1/access';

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
            throw new Error(result.error || 'Erro na API');
        }

        return result;

    } catch (error) {
        console.error('API error:', error);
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
    // Aceita apenas números, mínimo 10 dígitos
    const cleaned = phone.replace(/\D/g, '');
    return cleaned.length >= 10;
}

// --- ESTA FUNÇÃO ESTAVA FALTANDO ---
function validateEmail(email) {
    const re = /^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$/;
    return re.test(String(email).toLowerCase());
}
// -----------------------------------

function formatPhone(phone) {
    const cleaned = phone.replace(/\D/g, '');
    return cleaned.startsWith('55') ? `+${cleaned}` : `+55${cleaned}`;
}

function showError(message) {
    const existing = document.querySelector('.alert-danger');
    if (existing) existing.remove();

    const alert = document.createElement('div');
    alert.className = 'alert alert-danger';
    alert.textContent = message;
    
    // Insere no topo
    const container = document.querySelector('.card') || document.body;
    container.insertBefore(alert, container.firstChild);
    
    setTimeout(() => alert.remove(), 4000);
}

function showSuccess(message) {
    const existing = document.querySelector('.alert-success');
    if (existing) existing.remove();

    const alert = document.createElement('div');
    alert.className = 'alert alert-success';
    alert.textContent = message;
    
    const container = document.querySelector('.card') || document.body;
    container.insertBefore(alert, container.firstChild);
    
    setTimeout(() => alert.remove(), 3000);
}

function setLoading(button, loading = true) {
    if (!button) return;

    if (loading) {
        button.dataset.originalText = button.textContent;
        button.disabled = true;
        button.textContent = 'Carregando...';
    } else {
        button.disabled = false;
        button.textContent = button.dataset.originalText || 'Enviar';
    }
}

function startOTPTimer(duration, callback) {
    let remaining = duration;
    callback(remaining); // Chama imediatamente

    const timer = setInterval(() => {
        remaining--;
        callback(remaining);

        if (remaining <= 0) clearInterval(timer);
    }, 1000);

    return timer;
}

export {
    apiCall,
    saveSession,
    getSession,
    clearSession,
    validatePhone,
    validateEmail, // Exportando a função adicionada
    formatPhone,
    showError,
    showSuccess,
    setLoading,
    startOTPTimer
};
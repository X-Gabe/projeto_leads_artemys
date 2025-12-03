// Phase 1: User Registration
import { apiCall, validateEmail, validatePhone, formatPhone, showError, showSuccess, saveSession, setLoading } from './utils.js';

document.addEventListener('DOMContentLoaded', () => {
  const form = document.getElementById('registerForm');
  const submitBtn = document.getElementById('submitBtn');
  
  if (form) {
    submitBtn.dataset.originalText = submitBtn.textContent;
    form.addEventListener('submit', handleRegister);
  }
});

async function handleRegister(e) {
  e.preventDefault();
  
  const fullName = document.getElementById('fullName').value.trim();
  const email = document.getElementById('email').value.trim();
  const phone = document.getElementById('phone').value.trim();
  const lgpdConsent = document.getElementById('lgpdConsent').checked;
  const submitBtn = document.getElementById('submitBtn');
  
  // Validation
  if (!fullName || fullName.length < 3) {
    showError('Nome completo é obrigatório (mínimo 3 caracteres)');
    return;
  }
  
  if (!validateEmail(email)) {
    showError('Email inválido');
    return;
  }
  
  if (!validatePhone(phone)) {
    showError('Telefone inválido (mínimo 10 dígitos)');
    return;
  }
  
  if (!lgpdConsent) {
    showError('Você deve aceitar os termos de privacidade');
    return;
  }
  
  try {
    setLoading(submitBtn, true);
    
    const result = await apiCall('/register', 'POST', {
      full_name: fullName,
      email,
      phone: formatPhone(phone),
      lgpd_consent: true
    });
    
    // Save session and redirect to phone verification
    saveSession(result);
    showSuccess('Registrado com sucesso! Redirecionando...');
    setTimeout(() => window.location.href = '/verify-otp.html?type=/verify-phone.html?type=phone
  } catch (error) {
    showError(error.message);
  } finally {
    setLoading(submitBtn, false);
  }
}

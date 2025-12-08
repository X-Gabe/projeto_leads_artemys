// frontend/js/register.js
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
  
  if (!fullName || fullName.length < 3) {
    showError('Nome completo é obrigatório');
    return;
  }
  
  if (!validateEmail(email)) {
    showError('Email inválido');
    return;
  }
  
  if (!validatePhone(phone)) {
    showError('Telefone inválido');
    return;
  }
  
  if (!lgpdConsent) {
    showError('Você deve aceitar os termos de privacidade');
    return;
  }
  
  try {
    setLoading(submitBtn, true);
    
    // Chama API de registro
    const result = await apiCall('/access/register', 'POST', {
      full_name: fullName,
      email,
      phone: formatPhone(phone),
      lgpd_consent: true
    });
    
    // Salva sessão no navegador
    saveSession(result);
    
    showSuccess('Registrado! Enviando WhatsApp...');
    
    // Redireciona para validação de TELEFONE (Fase 1)
    setTimeout(() => window.location.href = '/verify-otp.html?type=phone', 1500);
    
  } catch (error) {
    showError(error.message || 'Erro no registro');
  } finally {
    setLoading(submitBtn, false);
  }
}
import { apiCall, validatePhone, formatPhone, showError, showSuccess, saveSession, setLoading } from './utils.js';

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
  const phone = document.getElementById('phone').value.trim();
  // Captura email se o campo existir
  const email = document.getElementById('email') ? document.getElementById('email').value.trim() : '';
  const lgpdConsent = document.getElementById('lgpdConsent').checked;
  const submitBtn = document.getElementById('submitBtn');

  if (!fullName || fullName.length < 3) {
    showError('Nome completo é obrigatório');
    return;
  }

  if (!validatePhone(phone)) {
    showError('Telefone inválido');
    return;
  }
  
  if (document.getElementById('email') && !email) {
      showError('E-mail é obrigatório');
      return;
  }

  if (!lgpdConsent) {
    showError('Você deve aceitar os termos de privacidade');
    return;
  }

  try {
    setLoading(submitBtn, true);

    const result = await apiCall('/access/register', 'POST', {
      full_name: fullName,
      phone: formatPhone(phone),
      email: email,
      lgpd_consent: true
    });

    saveSession(result);
    showSuccess('Registrado! Enviando WhatsApp...');

    setTimeout(() => {
      // Redireciona para a página genérica de OTP configurada para telefone
      window.location.href = '/verify-otp.html?type=phone';
    }, 1500);

  } catch (error) {
    showError(error.message || 'Erro no registro');
  } finally {
    setLoading(submitBtn, false);
  }
}
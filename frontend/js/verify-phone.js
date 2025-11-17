// Phase 1: Phone OTP Verification
import { apiCall, showError, showSuccess, startOTPTimer, getSession, clearSession, setLoading } from './utils.js';

let session = null;
let otpTimer = null;

document.addEventListener('DOMContentLoaded', () => {
  session = getSession();
  if (!session) window.location.href = '/register.html';
  
  const form = document.getElementById('verifyForm');
  const submitBtn = document.getElementById('submitBtn');
  const resendBtn = document.getElementById('resendBtn');
  
  if (form) {
    submitBtn.dataset.originalText = submitBtn.textContent;
    form.addEventListener('submit', handleVerify);
    resendBtn.addEventListener('click', handleResendOTP);
    startTimer();
  }
});

function startTimer() {
  const timerEl = document.getElementById('timer');
  const resendBtn = document.getElementById('resendBtn');
  resendBtn.disabled = true;
  
  otpTimer = startOTPTimer(300, (remaining) => {
    const mins = Math.floor(remaining / 60);
    const secs = remaining % 60;
    timerEl.textContent = `${mins}:${secs.toString().padStart(2, '0')}`;
    
    if (remaining <= 0) {
      resendBtn.disabled = false;
      showError('Código expirou! Solicite um novo.');
    }
  });
}

async function handleVerify(e) {
  e.preventDefault();
  const otp = document.getElementById('otp').value.trim();
  const submitBtn = document.getElementById('submitBtn');
  
  if (otp.length !== 6) {
    showError('Código OTP deve ter 6 dígitos');
    return;
  }
  
  try {
    setLoading(submitBtn, true);
    const result = await apiCall(`/verify-phone`, 'POST', {
      session_id: session.id,
      otp
    });
    
    showSuccess('Phone verificado! Redirecionando...');
    setTimeout(() => window.location.href = '/renew.html', 1500);
  } catch (error) {
    showError(error.message);
  } finally {
    setLoading(submitBtn, false);
  }
}

async function handleResendOTP() {
  try {
    await apiCall('/verify-phone', 'POST', { session_id: session.id, resend: true });
    showSuccess('Novo código enviado!');
    startTimer();
  } catch (error) {
    showError(error.message);
  }
}

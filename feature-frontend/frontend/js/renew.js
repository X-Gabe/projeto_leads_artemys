// Phase 2: Access Renewal
import { apiCall, showError, showSuccess, getSession, setLoading } from './utils.js';

let session = null;

document.addEventListener('DOMContentLoaded', () => {
  session = getSession();
  if (!session) window.location.href = '/register.html';
  
  const renewBtn = document.getElementById('renewBtn');
  if (renewBtn) {
    renewBtn.addEventListener('click', handleRenew);
  }
});

async function handleRenew() {
  const renewBtn = document.getElementById('renewBtn');
  
  try {
    setLoading(renewBtn, true);
    const result = await apiCall('/renew', 'POST', { session_id: session.id });
    
    showSuccess('Renovação iniciada! Verifique seu email...');
    setTimeout(() => window.location.href = '/verify-email.html', 1500);
  } catch (error) {
    showError(error.message);
  } finally {
    setLoading(renewBtn, false);
  }
}

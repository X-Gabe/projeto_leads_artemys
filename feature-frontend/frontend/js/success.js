/**
 * Success Page Logic - Projeto Leads Artemys
 * Displays session information with countdown timer
 * Auto-redirects after 30 minutes
 */

// Initialize success page on load
document.addEventListener('DOMContentLoaded', function() {
  displaySessionInfo();
  startCountdownTimer();
});

/**
 * Display user session information on success page
 * Shows name, phone, email, and verification status
 */
function displaySessionInfo() {
  const session = getSession();
  
  if (!session) {
    window.location.href = '/frontend/register.html';
    return;
  }
  
  // Display session information
  const infoElement = document.getElementById('session-info');
  if (infoElement) {
    infoElement.innerHTML = `
      <div class="success-details">
        <p><strong>Nome:</strong> ${session.full_name}</p>
        <p><strong>Telefone:</strong> ${session.phone}</p>
        <p><strong>E-mail:</strong> ${session.email || 'Não informado'}</p>
        <p><strong>Status:</strong> <span class="status-badge">Verificado</span></p>
      </div>
    `;
  }
}

/**
 * Start countdown timer for 30 minutes
 * Auto-redirects to registration after timeout
 */
function startCountdownTimer() {
  let timeRemaining = 30 * 60; // 30 minutes in seconds
  const timerElement = document.getElementById('countdown-timer');
  
  const interval = setInterval(() => {
    timeRemaining--;
    
    const minutes = Math.floor(timeRemaining / 60);
    const seconds = timeRemaining % 60;
    
    if (timerElement) {
      timerElement.textContent = `${minutes.toString().padStart(2, '0')}:${seconds.toString().padStart(2, '0')}`;
    }
    
    // Redirect when timer reaches 0
    if (timeRemaining <= 0) {
      clearInterval(interval);
      redirectToRegistration();
    }
  }, 1000);
}

/**
 * Redirect user to registration page
 * Called when session expires or manual redirect
 */
function redirectToRegistration() {
  showSuccess('Sua sessão expirou. Redirecionando para registro...');
  clearSession();
  
  setTimeout(() => {
    window.location.href = '/frontend/register.html';
  }, 2000);
}

/**
 * Handle logout button click
 */
function handleLogout() {
  clearSession();
  window.location.href = '/frontend/register.html';
}

// Attach logout handler to button if it exists
const logoutBtn = document.getElementById('logout-btn');
if (logoutBtn) {
  logoutBtn.addEventListener('click', handleLogout);
}

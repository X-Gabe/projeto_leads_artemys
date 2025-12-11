import { apiCall, showError, showSuccess, getSession, setLoading } from './utils.js';

document.addEventListener('DOMContentLoaded', () => {
    // Procura botões que podem disparar a renovação (ex: em renew.html ou success.html)
    const renewBtn = document.getElementById('renewBtn'); 
    if (renewBtn) {
        renewBtn.addEventListener('click', handleRenew);
    }
});

async function handleRenew() {
    const session = getSession();
    
    // Se não tiver sessão salva, manda registrar de novo
    if (!session || !session.session_id) {
        showError("Sessão não encontrada. Por favor, registre-se novamente.");
        setTimeout(() => window.location.href = 'register.html', 2000);
        return;
    }

    const renewBtn = document.getElementById('renewBtn');
    
    try {
        setLoading(renewBtn, true);
        
        // Chama endpoint de renovação que dispara o E-mail
        const endpoint = `/access/${session.session_id}/renew-request`;
        
        const result = await apiCall(endpoint, 'POST', {});
        
        if (result.success) {
            showSuccess("Código enviado para seu e-mail!");
            // Redireciona para a tela de verificação de OTP configurada para e-mail
            setTimeout(() => {
                window.location.href = 'verify-otp.html?type=email';
            }, 1500);
        }
    } catch (error) {
        showError(error.message || "Erro ao solicitar renovação");
    } finally {
        setLoading(renewBtn, false);
    }
}
import { apiCall, showError, showSuccess, startOTPTimer, setLoading, getSession } from './utils.js';

class OTPVerifier {
    constructor() {
        this.init();
    }

    init() {
        // Detecta o tipo (phone ou email) pela URL. Ex: verify-otp.html?type=email
        const urlParams = new URLSearchParams(window.location.search);
        this.type = urlParams.get('type') || 'phone';
        
        // Recupera a sessão salva no registro
        this.session = getSession();
        if (!this.session || !this.session.session_id) {
            showError("Sessão não encontrada. Redirecionando...");
            setTimeout(() => window.location.href = 'register.html', 2000);
            return;
        }

        this.setupUI();
        
        // Configura formulário
        const form = document.getElementById('verifyForm');
        if (form) form.addEventListener('submit', (e) => this.handleSubmit(e));
        
        // Configura botão de reenvio
        const resendBtn = document.getElementById('resendBtn');
        if (resendBtn) resendBtn.addEventListener('click', () => this.handleResend());

        // Inicia timer
        this.startTimer();
    }

    setupUI() {
        // Ajusta textos da tela dependendo se é SMS ou Email
        const methodLabel = document.getElementById('methodLabel');
        const instruction = document.getElementById('headerSubtitle');
        
        if (this.type === 'email') {
            if (methodLabel) methodLabel.value = "E-mail"; // Input readonly
            if (instruction) instruction.textContent = `Digite o código enviado para ${this.session.email || 'seu e-mail'}`;
        } else {
            if (methodLabel) methodLabel.value = "WhatsApp";
            if (instruction) instruction.textContent = `Digite o código enviado para ${this.session.phone || 'seu telefone'}`;
        }
    }

    async handleSubmit(e) {
        e.preventDefault();
        const otpInput = document.getElementById('otpInput');
        const otp = otpInput.value.trim();
        const submitBtn = document.getElementById('submitBtn');

        if (otp.length !== 6) {
            showError("O código deve ter 6 dígitos.");
            return;
        }

        try {
            setLoading(submitBtn, true);
            
            // Monta a URL correta: /access/123/verify-phone ou /access/123/verify-email
            const endpoint = `/access/${this.session.session_id}/verify-${this.type}`;
            
            const result = await apiCall(endpoint, 'POST', { otp });

            if (result.success) {
                showSuccess(result.message || "Verificado com sucesso!");
                setTimeout(() => {
                    // Redireciona conforme resposta do backend ou padrão
                    window.location.href = result.redirect || 'success.html';
                }, 1500);
            }
        } catch (error) {
            showError(error.message);
        } finally {
            setLoading(submitBtn, false);
        }
    }

    async handleResend() {
        const resendBtn = document.getElementById('resendBtn');
        try {
            // Lógica de reenvio
            if (this.type === 'phone') {
                // Backend não tem rota explícita de "resend SMS", sugerimos reiniciar para segurança
                // ou implemente um endpoint específico se necessário.
                showError("Para reenviar via WhatsApp, por favor reinicie o processo.");
                setTimeout(() => window.location.href = 'register.html', 2000);
                return;
            } 
            
            // Para e-mail, usamos o renew-request que dispara o email
            setLoading(resendBtn, true);
            const endpoint = `/access/${this.session.session_id}/renew-request`;
            
            await apiCall(endpoint, 'POST', {});
            
            showSuccess("Novo código enviado!");
            this.startTimer();

        } catch (error) {
            showError(error.message);
        } finally {
            setLoading(resendBtn, false);
        }
    }

    startTimer() {
        const timerDisplay = document.getElementById('timerDisplay');
        const resendBtn = document.getElementById('resendBtn');
        if(resendBtn) resendBtn.disabled = true;
        
        // 5 minutos (300s)
        startOTPTimer(300, (remaining) => {
            const m = Math.floor(remaining / 60);
            const s = remaining % 60;
            if(timerDisplay) timerDisplay.textContent = `${m}:${s < 10 ? '0'+s : s}`;
            
            if (remaining <= 0) {
                if(timerDisplay) timerDisplay.textContent = "Código expirado";
                if(resendBtn) resendBtn.disabled = false;
            }
        });
    }
}

// Inicializa quando o DOM estiver pronto
document.addEventListener('DOMContentLoaded', () => {
    new OTPVerifier();
});
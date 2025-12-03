// ===== Unified OTP Verification Module =====
// Consolidated from verify-email.js and verify-phone.js
// Supports: email, phone verification with configurable endpoints

import { apiCall, showError, showSuccess, startOTPTimer, setLoading } from './utils.js';

class OTPVerifier {
    /**
     * Initialize OTP Verifier
     * @param {string} type - 'email' or 'phone'
     * @param {object} config - Configuration object
     */
    constructor(type, config = {}) {
        this.type = type; // 'email' or 'phone'
        this.endpoint = config.endpoint || (type === 'email' ? '/email-verify' : '/phone-verify');
        this.formId = config.formId || 'verifyForm';
        this.inputId = config.inputId || 'otpInput';
        this.submitBtnId = config.submitBtnId || 'submitBtn';
        this.resendBtnId = config.resendBtnId || 'resendBtn';
        this.timerElementId = config.timerElementId || 'timerDisplay';
        this.otpLength = config.otpLength || 6;
        this.timerDuration = config.timerDuration || 300; // 5 minutes
        this.maxAttempts = config.maxAttempts || 3;
        
        this.attempts = 0;
        this.otpTimer = null;
        this.session = null;
        
        this.init();
    }
    
    /**
     * Initialize event listeners and page state
     */
    init() {
        // Check session
        this.session = this.getSession();
        if (!this.session) {
            window.location.href = '/register.html';
            return;
        }
        
        // Setup event listeners
        const form = document.getElementById(this.formId);
        const submitBtn = document.getElementById(this.submitBtnId);
        const resendBtn = document.getElementById(this.resendBtnId);
        const otpInput = document.getElementById(this.inputId);
        
        if (form) form.addEventListener('submit', (e) => this.handleSubmit(e));
        if (submitBtn) submitBtn.addEventListener('click', (e) => this.handleSubmit(e));
        if (resendBtn) resendBtn.addEventListener('click', () => this.requestNewOTP());
        if (otpInput) {
            otpInput.addEventListener('input', (e) => this.validateInput(e));
            otpInput.addEventListener('keydown', (e) => this.handleKeydown(e));
        }
        
        // Auto-focus
        if (otpInput) otpInput.focus();
    }
    
    /**
     * Handle form submission
     */
    async handleSubmit(e) {
        e.preventDefault();
        
        if (this.attempts >= this.maxAttempts) {
            showError(`Máximo de tentativas (${this.maxAttempts}) excedido. Solicite um novo código.`);
            return;
        }
        
        const otpInput = document.getElementById(this.inputId);
        const otp = otpInput.value.trim();
        
        if (!this.validateOTP(otp)) {
            showError(`Código inválido. Digite ${this.otpLength} dígitos.`);
            return;
        }
        
        try {
            const submitBtn = document.getElementById(this.submitBtnId);
            setLoading(submitBtn, true);
            
            const data = {
                [this.type === 'email' ? 'email' : 'phone']: this.session[this.type],
                otp: otp
            };
            
            const response = await apiCall(this.endpoint, 'POST', data);
            
            if (response.status === 'success') {
                showSuccess('Código verificado com sucesso!');
                this.saveSession({ ...this.session, [`${this.type}_verified`]: true });
                
                // Redirect after 2 seconds
                setTimeout(() => {
                    window.location.href = response.redirect || '/success.html';
                }, 2000);
            } else {
                this.attempts++;
                showError(response.message || 'Falha na verificação. Tente novamente.');
            }
        } catch (error) {
            this.attempts++;
            showError('Erro ao verificar código: ' + error.message);
        } finally {
            const submitBtn = document.getElementById(this.submitBtnId);
            setLoading(submitBtn, false);
        }
    }
    
    /**
     * Request new OTP code
     */
    async requestNewOTP() {
        try {
            const resendBtn = document.getElementById(this.resendBtnId);
            setLoading(resendBtn, true);
            
            const data = {
                [this.type]: this.session[this.type]
            };
            
            const response = await apiCall(`${this.endpoint}/resend`, 'POST', data);
            
            if (response.status === 'success') {
                showSuccess(`Novo código enviado para seu ${this.type === 'email' ? 'email' : 'telefone'}.`);
                this.attempts = 0;
                document.getElementById(this.inputId).value = '';
                this.startTimer();
            } else {
                showError(response.message || 'Erro ao solicitar novo código.');
            }
        } catch (error) {
            showError('Erro: ' + error.message);
        } finally {
            const resendBtn = document.getElementById(this.resendBtnId);
            setLoading(resendBtn, false);
        }
    }
    
    /**
     * Validate OTP input format
     */
    validateOTP(otp) {
        const regex = new RegExp(`^\\d{${this.otpLength}}$`);
        return regex.test(otp);
    }
    
    /**
     * Validate input as user types
     */
    validateInput(e) {
        const input = e.target;
        // Remove non-digits
        input.value = input.value.replace(/\D/g, '');
        // Limit to otpLength
        if (input.value.length > this.otpLength) {
            input.value = input.value.slice(0, this.otpLength);
        }
        // Auto-submit when full
        if (input.value.length === this.otpLength) {
            // Optional: auto-submit after a short delay
            // this.handleSubmit({ preventDefault: () => {} });
        }
    }
    
    /**
     * Handle keyboard events
     */
    handleKeydown(e) {
        if (e.key === 'Enter') {
            this.handleSubmit({ preventDefault: () => {} });
        }
    }
    
    /**
     * Start OTP timer countdown
     */
    startTimer() {
        const timerElement = document.getElementById(this.timerElementId);
        const resendBtn = document.getElementById(this.resendBtnId);
        
        if (resendBtn) resendBtn.disabled = true;
        
        startOTPTimer(this.timerDuration, (remaining) => {
            if (timerElement) {
                const minutes = Math.floor(remaining / 60);
                const seconds = remaining % 60;
                timerElement.textContent = `${minutes}:${seconds.toString().padStart(2, '0')}`;
            }
            
            if (remaining <= 0 && resendBtn) {
                resendBtn.disabled = false;
                if (timerElement) timerElement.textContent = 'Código expirado';
            }
        });
    }
    
    /**
     * Get session from storage
     */
    getSession() {
        const data = sessionStorage.getItem('session');
        return data ? JSON.parse(data) : null;
    }
    
    /**
     * Save session to storage
     */
    saveSession(data) {
        sessionStorage.setItem('session', JSON.stringify(data));
    }
}

// Initialize based on page type
window.addEventListener('DOMContentLoaded', () => {
    const params = new URLSearchParams(window.location.search);
    const type = params.get('type') || 'email'; // Default to email
    
    const config = {
        endpoint: `/api/v1/access/${type}-verify`,
        type: type,
        formId: 'verifyForm',
        inputId: 'otpInput',
        submitBtnId: 'submitBtn',
        resendBtnId: 'resendBtn',
        timerElementId: 'timerDisplay'
    };
    
    window.otpVerifier = new OTPVerifier(type, config);
});

export { OTPVerifier };

// ===== Unified OTP Verification Module =====
// Full version adapted ONLY for phone/WhatsApp verification

import { apiCall, showError, showSuccess, startOTPTimer, setLoading } from './utils.js';

class OTPVerifier {

    constructor(type, config = {}) {
        this.type = type; // now always "phone"

        this.endpoint = config.endpoint || '/phone-verify';
        this.formId = config.formId || 'verifyForm';
        this.inputId = config.inputId || 'otpInput';
        this.submitBtnId = config.submitBtnId || 'submitBtn';
        this.resendBtnId = config.resendBtnId || 'resendBtn';
        this.timerElementId = config.timerElementId || 'timerDisplay';

        this.otpLength = 6;
        this.timerDuration = 300;
        this.maxAttempts = 3;

        this.attempts = 0;
        this.session = null;

        this.init();
    }

    init() {
        this.session = this.getSession();
        if (!this.session) {
            window.location.href = '/register.html';
            return;
        }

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
            otpInput.focus();
        }
    }

    async handleSubmit(e) {
        e.preventDefault();

        if (this.attempts >= this.maxAttempts) {
            showError(`Máximo de tentativas (${this.maxAttempts}) excedido.`);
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
                phone: this.session.phone,
                otp: otp
            };

            const response = await apiCall(this.endpoint, 'POST', data);

            if (response.status === 'success') {
                showSuccess('Código verificado com sucesso!');
                this.saveSession({ ...this.session, phone_verified: true });

                setTimeout(() => {
                    window.location.href = response.redirect || '/success.html';
                }, 1200);
            } else {
                this.attempts++;
                showError(response.message || 'Falha na verificação.');
            }

        } catch (error) {
            this.attempts++;
            showError('Erro ao verificar código: ' + error.message);
        } finally {
            const submitBtn = document.getElementById(this.submitBtnId);
            setLoading(submitBtn, false);
        }
    }

    async requestNewOTP() {
        try {
            const resendBtn = document.getElementById(this.resendBtnId);
            setLoading(resendBtn, true);

            const data = { phone: this.session.phone };

            const response = await apiCall(`${this.endpoint}/resend`, 'POST', data);

            if (response.status === 'success') {
                showSuccess('Novo código enviado via WhatsApp!');
                this.attempts = 0;
                document.getElementById(this.inputId).value = '';
                this.startTimer();
            } else {
                showError(response.message);
            }

        } catch (error) {
            showError('Erro ao gerar novo código.');
        } finally {
            const resendBtn = document.getElementById(this.resendBtnId);
            setLoading(resendBtn, false);
        }
    }

    validateOTP(otp) {
        return /^\d{6}$/.test(otp);
    }

    validateInput(e) {
        const input = e.target;
        input.value = input.value.replace(/\D/g, '').slice(0, this.otpLength);
    }

    handleKeydown(e) {
        if (e.key === 'Enter') {
            this.handleSubmit({ preventDefault: () => {} });
        }
    }

    startTimer() {
        const timerElement = document.getElementById(this.timerElementId);
        const resendBtn = document.getElementById(this.resendBtnId);

        resendBtn.disabled = true;

        startOTPTimer(this.timerDuration, (remaining) => {
            const minutes = Math.floor(remaining / 60);
            const seconds = remaining % 60;

            timerElement.textContent = `${minutes}:${seconds.toString().padStart(2, '0')}`;

            if (remaining <= 0) {
                timerElement.textContent = 'Código expirado';
                resendBtn.disabled = false;
            }
        });
    }

    getSession() {
        const data = sessionStorage.getItem('session');
        return data ? JSON.parse(data) : null;
    }

    saveSession(data) {
        sessionStorage.setItem('session', JSON.stringify(data));
    }
}

window.addEventListener('DOMContentLoaded', () => {
    const config = {
        endpoint: `/phone-verify`,
        type: 'phone',
        formId: 'verifyForm',
        inputId: 'otpInput',
        submitBtnId: 'submitBtn',
        resendBtnId: 'resendBtn',
        timerElementId: 'timerDisplay'
    };

    window.otpVerifier = new OTPVerifier('phone', config);
});

export { OTPVerifier };

import { apiCall, showError, showSuccess, startOTPTimer, setLoading, validatePhone, formatPhone } from './utils.js';

class OTPVerifier {

    constructor(type, config = {}) {
        this.type = type;  
        this.endpoint = config.endpoint || '/phone-verify';
        this.formId = config.formId;
        this.inputId = config.inputId;
        this.submitBtnId = config.submitBtnId;
        this.resendBtnId = config.resendBtnId;
        this.timerElementId = config.timerElementId;

        this.otpLength = 6;
        this.timerDuration = 300;
        this.maxAttempts = 3;
        this.attempts = 0;

        this.init();
    }

    init() {
        const form = document.getElementById(this.formId);
        const resendBtn = document.getElementById(this.resendBtnId);
        const otpInput = document.getElementById(this.inputId);

        if (form) form.addEventListener('submit', (e) => this.handleSubmit(e));
        if (resendBtn) resendBtn.addEventListener('click', () => this.requestNewOTP());

        if (otpInput) {
            otpInput.addEventListener('input', (e) => this.validateInput(e));
            otpInput.addEventListener('keydown', (e) => this.handleKeydown(e));
        }
    }

    async handleSubmit(e) {
        e.preventDefault();

        const phoneInput = document.getElementById("phone");
        const otpInput = document.getElementById(this.inputId);

        const rawPhone = phoneInput.value.trim();
        const otp = otpInput.value.trim();

        if (!validatePhone(rawPhone)) {
            showError("Telefone inválido.");
            return;
        }

        if (!this.validateOTP(otp)) {
            showError(`Código inválido. Digite ${this.otpLength} dígitos.`);
            return;
        }

        if (this.attempts >= this.maxAttempts) {
            showError(`Máximo de tentativas (${this.maxAttempts}) excedido.`);
            return;
        }

        const phone = formatPhone(rawPhone);

        try {
            const submitBtn = document.getElementById(this.submitBtnId);
            setLoading(submitBtn, true);

            const response = await apiCall(this.endpoint, 'POST', { phone, otp });

            if (response.status === 'success') {
                showSuccess("Código verificado com sucesso!");
                setTimeout(() => {
                    window.location.href = response.redirect || "./success.html";
                }, 1200);
            } else {
                this.attempts++;
                showError(response.message || "Falha na verificação.");
            }

        } catch (err) {
            this.attempts++;
            showError("Erro ao verificar código: " + err.message);

        } finally {
            const submitBtn = document.getElementById(this.submitBtnId);
            setLoading(submitBtn, false);
        }
    }

    async requestNewOTP() {
        const phoneInput = document.getElementById("phone");
        const rawPhone = phoneInput.value.trim();

        if (!validatePhone(rawPhone)) {
            showError("Informe um telefone válido antes de reenviar.");
            return;
        }

        const phone = formatPhone(rawPhone);

        try {
            const resendBtn = document.getElementById(this.resendBtnId);
            setLoading(resendBtn, true);

            const response = await apiCall(`${this.endpoint}/resend`, 'POST', { phone });

            if (response.status === 'success') {
                showSuccess("Novo código enviado!");
                this.attempts = 0;
                document.getElementById(this.inputId).value = "";
                this.startTimer();
            } else {
                showError(response.message);
            }

        } catch (err) {
            showError("Erro ao gerar novo código.");
        } finally {
            const resendBtn = document.getElementById(this.resendBtnId);
            setLoading(resendBtn, false);
        }
    }

    validateOTP(otp) {
        return /^\d{6}$/.test(otp);
    }

    validateInput(e) {
        e.target.value = e.target.value.replace(/\D/g, '').slice(0, this.otpLength);
    }

    handleKeydown(e) {
        if (e.key === "Enter") {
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

            timerElement.textContent = `${minutes}:${seconds.toString().padStart(2, "0")}`;

            if (remaining <= 0) {
                timerElement.textContent = "Código expirado";
                resendBtn.disabled = false;
            }
        });
    }
}

window.addEventListener("DOMContentLoaded", () => {
    const config = {
        endpoint: "/phone-verify",
        type: "phone",
        formId: "verifyForm",
        inputId: "otpInput",
        submitBtnId: "submitBtn",
        resendBtnId: "resendBtn",
        timerElementId: "timerDisplay"
    };

    window.otpVerifier = new OTPVerifier("phone", config);
});

export { OTPVerifier };

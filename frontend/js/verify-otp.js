import {
    apiCall,
    showError,
    showSuccess,
    startOTPTimer,
    setLoading,
    validatePhone,
    formatPhone
} from './utils.js';

class OTPVerifier {

    constructor(config) {
        this.endpoint = config.endpoint;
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

        form.addEventListener('submit', (e) => this.handleSubmit(e));
        resendBtn.addEventListener('click', () => this.requestNewOTP());

        otpInput.addEventListener('input', (e) => {
            e.target.value = e.target.value.replace(/\D/g, '').slice(0, this.otpLength);
        });
    }

    async handleSubmit(e) {
        e.preventDefault();

        const phone = document.getElementById("phone").value.trim();
        const otp = document.getElementById(this.inputId).value.trim();

        if (!validatePhone(phone)) {
            showError("Telefone inválido.");
            return;
        }

        if (!/^\d{6}$/.test(otp)) {
            showError("Código inválido.");
            return;
        }

        if (this.attempts >= this.maxAttempts) {
            showError("Número máximo de tentativas excedido.");
            return;
        }

        try {
            setLoading(this.submitBtnId, true);

            const response = await apiCall(this.endpoint, "POST", {
                phone: formatPhone(phone),
                otp
            });

            if (response.status === "success") {
                showSuccess("Código verificado com sucesso!");
                setTimeout(() => {
                    window.location.href = response.redirect || "success.html";
                }, 1200);
            } else {
                this.attempts++;
                showError(response.message || "Código incorreto.");
            }

        } catch (err) {
            this.attempts++;
            showError("Erro ao verificar código.");
        } finally {
            setLoading(this.submitBtnId, false);
        }
    }

    async requestNewOTP() {
        const phone = document.getElementById("phone").value.trim();

        if (!validatePhone(phone)) {
            showError("Informe um telefone válido.");
            return;
        }

        try {
            setLoading(this.resendBtnId, true);

            const response = await apiCall(`${this.endpoint}/resend`, "POST", {
                phone: formatPhone(phone)
            });

            if (response.status === "success") {
                showSuccess("Novo código enviado!");
                this.attempts = 0;
                this.startTimer();
            } else {
                showError(response.message);
            }

        } catch {
            showError("Erro ao reenviar código.");
        } finally {
            setLoading(this.resendBtnId, false);
        }
    }

    startTimer() {
        const timer = document.getElementById(this.timerElementId);
        const resendBtn = document.getElementById(this.resendBtnId);

        resendBtn.disabled = true;

        startOTPTimer(this.timerDuration, (remaining) => {
            if (remaining <= 0) {
                timer.textContent = "Código expirado";
                resendBtn.disabled = false;
                return;
            }

            const min = Math.floor(remaining / 60);
            const sec = remaining % 60;
            timer.textContent = `${min}:${sec.toString().padStart(2, "0")}`;
        });
    }
}

document.addEventListener("DOMContentLoaded", () => {
    new OTPVerifier({
        endpoint: "/phone-verify",
        formId: "verifyForm",
        inputId: "otpInput",
        submitBtnId: "submitBtn",
        resendBtnId: "resendBtn",
        timerElementId: "timerDisplay"
    });
});

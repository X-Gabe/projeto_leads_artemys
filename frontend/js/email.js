const form = document.getElementById("emailForm");
const emailInput = document.getElementById("emailInput");
const otpInput = document.getElementById("otpInput");
const otpField = document.getElementById("otpField");
const errorBox = document.getElementById("errorMessage");
const loader = document.getElementById("loader");
const stepText = document.getElementById("stepText");
const submitBtn = document.getElementById("submitBtn");
const lgpdConsent = document.getElementById("lgpdConsent");

let step = "email"; // email | otp

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  errorBox.textContent = "";

  if (!lgpdConsent.checked) {
    errorBox.textContent = "Você precisa aceitar os termos para continuar.";
    return;
  }

  loader.style.display = "flex";

  try {
    if (step === "email") {
      const email = emailInput.value.trim();

      if (!email || !email.includes("@")) {
        throw "Insira um e-mail válido.";
      }

      const res = await fetch("/api/v1/access/email", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email })
      });

      const result = await res.json();

      if (!result.success) {
        throw result.message || "Erro ao enviar o código.";
      }

      step = "otp";
      otpField.style.display = "block";
      emailInput.disabled = true;
      submitBtn.textContent = "Confirmar código";
      stepText.textContent =
        "Enviamos um código para seu e-mail. Digite abaixo para confirmar.";

    } else {
      const otp = otpInput.value.trim();
      const email = emailInput.value.trim();

      if (otp.length !== 6) {
        throw "O código deve conter 6 dígitos.";
      }

      const res = await fetch("/api/v1/access/email/verify", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, otp })
      });

      const result = await res.json();

      if (!result.success) {
        throw result.message || "Código incorreto.";
      }

      window.location.href = "success.html";
    }

  } catch (err) {
    errorBox.textContent = err;
  } finally {
    loader.style.display = "none";
  }
});

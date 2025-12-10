// ======================================================
//  email.js
//  Lógica da tela de cadastro de e-mail
// ======================================================

// Referências aos elementos
const form = document.getElementById("emailForm");
const emailInput = document.getElementById("emailInput");
const errorBox = document.getElementById("errorMessage");
const loader = document.getElementById("loader");

// ----------------------------------------------------------
// Listener principal — ocorre ao enviar o formulário
// ----------------------------------------------------------
form.addEventListener("submit", async (e) => {
  e.preventDefault();

  const email = emailInput.value.trim();

  // ------------------------------------------------------
  // Validação simples para evitar requisição desnecessária
  // ------------------------------------------------------
  if (!email || !email.includes("@") || !email.includes(".")) {
    errorBox.textContent = "Insira um e-mail válido.";
    return;
  }

  // Limpa erro anterior
  errorBox.textContent = "";

  // Mostra animação de carregamento
  loader.style.display = "flex";

  try {
    // ------------------------------------------------------
    // Envia o e-mail ao backend para iniciar o envio do OTP
    // ------------------------------------------------------
    const response = await fetch("/api/v1/access/email", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email }),
    });

    const result = await response.json();

    if (result.success) {
      // Redireciona para verificação OTP
      window.location.href = "verify_otp.html?type=email";
    } else {
      errorBox.textContent =
        result.message || "Não foi possível continuar. Tente novamente.";
    }

  } catch (err) {
    // Erro de rede / servidor
    errorBox.textContent = "Erro de conexão. Tente novamente.";
  }

  // Oculta loader após finalizar fluxo
  loader.style.display = "none";
});

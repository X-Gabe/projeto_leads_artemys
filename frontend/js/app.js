const App = (() => {
  let cfg = null;
  let txn = null;

  function init(config) {
    cfg = config;
    document.getElementById("btnStart").addEventListener("click", sendOtp);
    document.getElementById("loginForm").addEventListener("submit", validateOtp);
  }

  function normPhone(v) {
    return v.replace(/[^\d\+]/g, "");
  }

  // ENVIA O CÓDIGO VIA WHATSAPP
  async function sendOtp() {
    const phone = normPhone(document.getElementById("phone").value);
    const consent = document.getElementById("consentMarketing").checked;

    if (!phone || phone.length < 10) {
      return showError("Informe um telefone válido.");
    }

    hideError();

    try {
      // registra consentimento
      fetch(cfg.backBaseUrl + cfg.endpoints.consent, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          username: phone,
          consent_marketing: consent,
          ts: new Date().toISOString()
        })
      }).catch(() => {});

      // envia OTP via WhatsApp
      const res = await fetch(cfg.backBaseUrl + cfg.endpoints.start, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ phone })
      });

      if (!res.ok) throw new Error();
      const data = await res.json();

      txn = data.transaction_id;

      showError("Código enviado pelo WhatsApp!");

    } catch (err) {
      showError("Erro ao enviar código. Tente novamente.");
    }
  }

  // VALIDA O OTP
  async function validateOtp(e) {
    const otp = document.getElementById("otp").value.trim();

    if (!otp) {
      e.preventDefault();
      return showError("Digite o código recebido.");
    }

    try {
      const res = await fetch(cfg.backBaseUrl + cfg.endpoints.verify, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ transaction_id: txn, otp })
      });

      if (!res.ok) throw new Error();
    } catch (err) {
      e.preventDefault();
      return showError("Código incorreto ou expirado.");
    }
  }

  function showError(msg) {
    document.getElementById("error").textContent = msg;
  }

  function hideError() {
    document.getElementById("error").textContent = "";
  }

  function openDoc(kind) {
    alert("Documento disponível após autenticação.");
    return false;
  }

  return { init, openDoc };
})();


const App = (() => {
  let cfg = null;
  let txn = null;

  function init(config) {
    cfg = config;
    const btnStart = document.getElementById('btnStart');
    const btnLogin = document.getElementById('btnLogin');
    const form = document.getElementById('loginForm');
    if (btnStart) btnStart.addEventListener('click', startIdentity);
    if (form) form.addEventListener('submit', onSubmitLogin);
    detectCNA();
  }

  function detectCNA() {
    const tip = document.getElementById('cna-tip');
    if (tip) tip.style.display = 'block';
  }

  function normCPF(v) { return v.replace(/[^\d]/g, ''); }
  function normPhone(v) { return v.replace(/[^\d\+]/g, ''); }
  function isValidCPF(cpf) {
    cpf = normCPF(cpf);
    if (!cpf || cpf.length !== 11 || /^(\d)\1+$/.test(cpf)) return false;
    let s=0; for (let i=0;i<9;i++) s+=parseInt(cpf[i])*(10-i);
    let d=11-(s%11); d=(d>9)?0:d; if (d!==parseInt(cpf[9])) return false;
    s=0; for (let i=0;i<10;i++) s+=parseInt(cpf[i])*(11-i);
    d=11-(s%11); d=(d>9)?0:d; return d===parseInt(cpf[10]);
  }

  async function startIdentity() {
    const cpf = document.getElementById('cpf').value;
    const phone = document.getElementById('phone').value;
    const email = document.getElementById('email').value || null;
    const consent = document.getElementById('consentMarketing').checked;

    if (!isValidCPF(cpf)) { return showError('CPF inválido'); }
    hideError();

    try {
      // registra consentimento sem bloquear o fluxo
      fetch(cfg.backBaseUrl + cfg.endpoints.consent, {
        method: 'POST',
        headers: {'Content-Type':'application/json'},
        body: JSON.stringify({
          username: normCPF(cpf),
          email, consent_marketing: consent, ts: new Date().toISOString()
        })
      }).catch(()=>{});

      const res = await fetch(cfg.backBaseUrl + cfg.endpoints.start, {
        method: 'POST',
        headers: {'Content-Type':'application/json'},
        body: JSON.stringify({
          cpf: normCPF(cpf),
          phone: normPhone(phone),
          email
        })
      });
      if (!res.ok) throw new Error('Falha ao iniciar verificação');
      const data = await res.json();
      txn = data.transaction_id;
      document.getElementById('otpBox').style.display = 'block';
      document.getElementById('btnLogin').style.display = 'inline-block';
    } catch (e) {
      showError('Não foi possível enviar o código. Tente novamente.');
    }
  }

  function hideError(){ const el = document.getElementById('error'); if (el) el.textContent=''; }
  function showError(msg){ const el = document.getElementById('error'); if (el) el.textContent=msg; }

  async function onSubmitLogin(e) {
    const otp = document.getElementById('otp').value.trim();
    if (!otp) { showError('Informe o código de verificação'); e.preventDefault(); return; }
    hideError();

    try {
      const res = await fetch(cfg.backBaseUrl + cfg.endpoints.verify, {
        method: 'POST',
        headers: {'Content-Type':'application/json'},
        body: JSON.stringify({ transaction_id: txn, otp })
      });
      if (!res.ok) throw new Error('OTP inválido');
      // Ao confirmar, submeter o POST ao HotSpot
    } catch(e) {
      showError('Código inválido ou expirado'); e.preventDefault(); return;
    }
    // permite o submit para $(link-login-only)
  }

  function openDoc(kind) {
    alert('Documento disponível após autenticação para não interromper o CNA.');
    return false;
  }

  return { init, openDoc };
})();

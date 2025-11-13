const App = (() => {
  let cfg = null;

  function init(config) {
    cfg = config;

    // Dica para CNA (Apple/Android/Windows) – manter login na janela do sistema
    detectCNA();

    // Intercepta submit: registra consentimento no back antes do POST ao HotSpot
    const form = document.getElementById('loginForm');
    if (form) {
      form.addEventListener('submit', onSubmitLogin);
    }
  }

  function detectCNA() {
    // Heurística leve: muitos CNAs usam WebView sem barra de URL e UA reduzido
    const ua = navigator.userAgent.toLowerCase();
    const isIOS = /iphone|ipad|ipod/.test(ua);
    const isAndroid = /android/.test(ua);
    const isCNA = isIOS || isAndroid; // simplificada: manter UX textual
    const tip = document.getElementById('cna-tip');
    if (tip && isCNA) tip.style.display = 'block';
  }

  async function onSubmitLogin(e) {
    e.preventDefault();
    const form = e.currentTarget;

    const payload = {
      username: form.username.value.trim(),
      email: form.email.value.trim() || null,
      consent_marketing: !!form.consent_marketing.checked,
      ts: new Date().toISOString()
    };

    // Registrar consentimento em back-end (walled-garden deve liberar este host)
    try {
      await fetch(cfg.backBaseUrl + cfg.endpoints.consent, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
        credentials: 'omit',
        redirect: 'follow',
      });
    } catch (err) {
      // Não bloquear login por falha de telemetria; prosseguir
      console.warn('Falha registro consentimento:', err);
    }

    // Após persistir consentimento, enviar POST ao HotSpot
    form.submit();
  }

  function openPolicy(ev) {
    ev.preventDefault();
    alert('A política será aberta após autenticação para não interromper o CNA.');
    return false;
  }

  function openTerms(ev) {
    ev.preventDefault();
    alert('Os termos serão exibidos após autenticação para não interromper o CNA.');
    return false;
  }

  return { init, openPolicy, openTerms };
})();

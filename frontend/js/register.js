// Importa funções utilitárias usadas pelo sistema
// (chamada à API, validações, mensagens, salvar sessão etc.)
import { apiCall, validatePhone, formatPhone, showError, showSuccess, saveSession, setLoading } from './utils.js';


// Quando a página terminar de carregar…
document.addEventListener('DOMContentLoaded', () => {

  // Pega o formulário de registro
  const form = document.getElementById('registerForm');

  // Pega o botão de enviar
  const submitBtn = document.getElementById('submitBtn');

  // Se o formulário existir na página…
  if (form) {

    // Armazena o texto original do botão (para restaurar depois do loading)
    submitBtn.dataset.originalText = submitBtn.textContent;

    // Adiciona evento ao enviar o formulário
    form.addEventListener('submit', handleRegister);
  }
});


// Função executada quando o usuário clica em "Registrar"
async function handleRegister(e) {
  // Evita que o formulário recarregue a página ao enviar
  e.preventDefault();

  // Pega os valores digitados pelo usuário
  const fullName = document.getElementById('fullName').value.trim();
  const phone = document.getElementById('phone').value.trim();
  const lgpdConsent = document.getElementById('lgpdConsent').checked;

  // Referência ao botão de enviar (para exibir loading)
  const submitBtn = document.getElementById('submitBtn');

  // ----- VALIDAÇÕES BÁSICAS -----

  // Verifica se o nome foi preenchido corretamente
  if (!fullName || fullName.length < 3) {
    showError('Nome completo é obrigatório');
    return;
  }

  // Valida se o telefone está no formato correto
  if (!validatePhone(phone)) {
    showError('Telefone inválido');
    return;
  }

  // Verifica se o usuário marcou a caixa de LGPD
  if (!lgpdConsent) {
    showError('Você deve aceitar os termos de privacidade');
    return;
  }

  // Usa try/catch para tratar erros da API sem travar a página
  try {

    // Ativa o modo "carregando" no botão
    setLoading(submitBtn, true);

    // Faz a chamada POST para o backend, enviando os dados
    // (Formata o telefone para um padrão limpo antes)
    const result = await apiCall('/access/register', 'POST', {
      full_name: fullName,
      phone: formatPhone(phone),
      lgpd_consent: true
    });

    // Salva as informações da sessão localmente (localStorage/sessionStorage)
    saveSession(result);

    // Aviso de sucesso ao usuário
    showSuccess('Registrado! Enviando WhatsApp...');

    // Aguarda 1,5s e redireciona para a tela de validação OTP
    setTimeout(() => {
      window.location.href = '/verify-otp.html?type=phone';
    }, 1500);

  } catch (error) {

    // Exibe erro retornado pela API ou erro genérico
    showError(error.message || 'Erro no registro');

  } finally {

    // Restaura o estado original do botão (tira o loading)
    setLoading(submitBtn, false);
  }
}

// ===== Admin Dashboard - Monitoramento em Tempo Real =====

// Configurações API
const API_BASE_URL = 'http://localhost:5000/api/v1';
const ADMIN_TOKEN = localStorage.getItem('admin_token') || null;

// Estado global
let dashboardState = {
    usersOnline: 0,
    requestsCount: 0,
    activeAlerts: 0,
    successRate: 100,
    activityData: [],
    alerts: [],
    incidents: [],
    users: [],
};

// Inicialização
window.addEventListener('DOMContentLoaded', () => {
    initializeDashboard();
});

function initializeDashboard() {
    // Configurar navegação
    setupNavigation();
    
    // Atualizar relógio
    updateTime();
    setInterval(updateTime, 1000);
    
    // Carregar dados
    loadDashboardData();
    
    // Atualizar dados em tempo real
    setInterval(loadDashboardData, 5000);
    
    // Simular atividades (em produção, virão da API)
    simulateActivities();
}

function setupNavigation() {
    const navItems = document.querySelectorAll('.nav-item');
    
    navItems.forEach(item => {
        item.addEventListener('click', (e) => {
            e.preventDefault();
            
            // Remover classe active de todos
            navItems.forEach(i => i.classList.remove('active'));
            item.classList.add('active');
            
            // Mostrar seção correspondente
            const sectionId = item.getAttribute('data-section');
            showSection(sectionId);
        });
    });
}

function showSection(sectionId) {
    const sections = document.querySelectorAll('.content-section');
    
    sections.forEach(section => {
        section.classList.remove('active');
    });
    
    const activeSection = document.getElementById(sectionId);
    if (activeSection) {
        activeSection.classList.add('active');
    }
}

function updateTime() {
    const timeDisplay = document.getElementById('timeDisplay');
    const now = new Date();
    const time = now.toLocaleTimeString('pt-BR', {
        hour: '2-digit',
        minute: '2-digit',
        second: '2-digit'
    });
    timeDisplay.textContent = time;
}

function loadDashboardData() {
    // Simulando dados em produção viriam da API
    updateKPIs();
    loadActivities();
    loadAlerts();
    loadIncidents();
    loadUsers();
}

function updateKPIs() {
    // Simular atualização de KPIs
    const usersOnline = Math.floor(Math.random() * 150) + 20;
    const requestsCount = Math.floor(Math.random() * 5000) + 1000;
    const activeAlerts = Math.floor(Math.random() * 10);
    const successRate = Math.floor(Math.random() * 10) + 90;
    
    dashboardState.usersOnline = usersOnline;
    dashboardState.requestsCount = requestsCount;
    dashboardState.activeAlerts = activeAlerts;
    dashboardState.successRate = successRate;
    
    // Atualizar UI
    document.getElementById('usersOnline').textContent = usersOnline;
    document.getElementById('requestsCount').textContent = requestsCount.toLocaleString();
    document.getElementById('activeAlerts').textContent = activeAlerts;
    document.getElementById('successRate').textContent = successRate + '%';
    
    // Atualizar status do sistema
    const status = activeAlerts === 0 ? 'Sistema Online' : `${activeAlerts} Alertas Ativos`;
    document.getElementById('statusIndicador').textContent = status;
}

function loadActivities() {
    const activityFeed = document.getElementById('activityFeed');
    
    // Simulando atividades
    const activities = [
        { type: 'login', user: 'usuario1@artemys.com', time: '00:05 ago', status: 'success' },
        { type: 'update', user: 'usuario2@artemys.com', time: '00:12 ago', status: 'success' },
        { type: 'delete', user: 'admin@artemys.com', time: '00:18 ago', status: 'success' },
        { type: 'create', user: 'usuario3@artemys.com', time: '00:25 ago', status: 'success' },
    ];
    
    if (activities.length === 0) {
        activityFeed.innerHTML = '<div class="activity-item">Nenhuma atividade recente</div>';
        return;
    }
    
    activityFeed.innerHTML = activities.map(activity => `
        <div class="activity-item">
            <span>${getActivityIcon(activity.type)}</span>
            <div>
                <strong>${activity.user}</strong><br>
                <small>${getActivityLabel(activity.type)} - ${activity.time}</small>
            </div>
        </div>
    `).join('');
}

function getActivityIcon(type) {
    const icons = {
        'login': '🔓',
        'logout': '🔒',
        'create': '➕',
        'update': '✏️',
        'delete': '🗑️'
    };
    return icons[type] || '📌';
}

function getActivityLabel(type) {
    const labels = {
        'login': 'Login',
        'logout': 'Logout',
        'create': 'Criação',
        'update': 'Atualização',
        'delete': 'Exclusão'
    };
    return labels[type] || type;
}

function loadAlerts() {
    const alertsContainer = document.getElementById('alertsContainer');
    
    const alerts = [
        { severity: 'high', title: 'Múltiplas tentativas de login falhadas', description: 'IP: 192.168.1.100', time: '5 min atrás' },
        { severity: 'medium', title: 'Limite de requisições aproximando', description: 'Taxa: 4,500/5,000', time: '15 min atrás' },
    ];
    
    if (alerts.length === 0) {
        alertsContainer.innerHTML = '<div style="text-align: center; padding: 40px; color: var(--accent);">✓ Nenhum alerta ativo</div>';
        return;
    }
    
    alertsContainer.innerHTML = alerts.map(alert => `
        <div class="alert-card ${alert.severity}">
            <div>
                <div class="alert-title">${alert.title}</div>
                <div style="font-size: 12px; color: var(--muted);">${alert.description}</div>
                <div class="alert-time">${alert.time}</div>
            </div>
            <button style="background: none; border: none; color: var(--muted); cursor: pointer; font-size: 20px;">×</button>
        </div>
    `).join('');
}

function loadIncidents() {
    const incidentsContainer = document.getElementById('incidentsContainer');
    
    const incidents = [
        { severity: 'critical', title: 'Tentativa de acesso a conteúdo ilícito', status: 'investigating', time: '2024-01-15 14:30' },
        { severity: 'high', title: 'Anomalia em tráfego de rede', status: 'open', time: '2024-01-15 13:45' },
    ];
    
    if (incidents.length === 0) {
        incidentsContainer.innerHTML = '<div style="text-align: center; padding: 40px; color: var(--accent);">✓ Nenhum incidente</div>';
        return;
    }
    
    incidentsContainer.innerHTML = incidents.map(incident => `
        <div class="incident-card ${incident.severity}">
            <div>
                <div class="alert-title">${incident.title}</div>
                <div style="font-size: 12px; margin-top: 8px;">
                    <span style="color: var(--accent); background: rgba(34, 197, 94, 0.2); padding: 2px 8px; border-radius: 4px;">${incident.status}</span>
                </div>
                <div class="alert-time">${incident.time}</div>
            </div>
        </div>
    `).join('');
}

function loadUsers() {
    const usersTable = document.getElementById('usersTable');
    
    const users = [
        { name: 'João Silva', email: 'joao@artemys.com', ip: '192.168.1.100', lastActivity: '2 min atrás', status: 'online' },
        { name: 'Maria Santos', email: 'maria@artemys.com', ip: '192.168.1.101', lastActivity: '5 min atrás', status: 'online' },
        { name: 'Admin User', email: 'admin@artemys.com', ip: '192.168.1.50', lastActivity: 'agora', status: 'online' },
    ];
    
    const tableHTML = `
        <table>
            <thead>
                <tr>
                    <th>Nome</th>
                    <th>Email</th>
                    <th>IP</th>
                    <th>Última Atividade</th>
                    <th>Status</th>
                </tr>
            </thead>
            <tbody>
                ${users.map(user => `
                    <tr>
                        <td>${user.name}</td>
                        <td>${user.email}</td>
                        <td>${user.ip}</td>
                        <td>${user.lastActivity}</td>
                        <td><span style="color: var(--accent); font-weight: 600;">● ${user.status}</span></td>
                    </tr>
                `).join('')}
            </tbody>
        </table>
    `;
    
    usersTable.innerHTML = tableHTML;
}

function simulateActivities() {
    // Simular novas atividades periodicamente
    setInterval(() => {
        const activityTypes = ['login', 'logout', 'create', 'update', 'delete'];
        const randomType = activityTypes[Math.floor(Math.random() * activityTypes.length)];
        // Aqui você pode processar novas atividades
    }, 15000);
}

function logout() {
    if (confirm('Tem certeza que deseja sair?')) {
        localStorage.removeItem('admin_token');
        window.location.href = 'login.html';
    }
}

// Funções auxiliares para integração com API
async function fetchFromAPI(endpoint, options = {}) {
    if (!ADMIN_TOKEN) {
        console.error('Token de admin não encontrado');
        window.location.href = 'login.html';
        return null;
    }
    
    try {
        const response = await fetch(`${API_BASE_URL}${endpoint}`, {
            ...options,
            headers: {
                'Authorization': `Bearer ${ADMIN_TOKEN}`,
                'Content-Type': 'application/json',
                ...options.headers
            }
        });
        
        if (!response.ok) {
            throw new Error(`API Error: ${response.statusText}`);
        }
        
        return await response.json();
    } catch (error) {
        console.error('Erro ao buscar dados da API:', error);
        return null;
    }
}

// Exportar funções globais
window.logout = logout;
window.showSection = showSection;


/* ===== ADDITIONAL FUNCTIONS FOR ALL 9 ADMIN SECTIONS ===== */

// Modal Functions
function openModal(modalId) {
  const modal = document.getElementById(modalId);
  if (modal) {
    modal.classList.add('active');
  }
}

function closeModal(modalId) {
  const modal = document.getElementById(modalId);
  if (modal) {
    modal.classList.remove('active');
  }
}

// Close modal when clicking outside content
document.addEventListener('click', (e) => {
  if (e.target.classList.contains('modal')) {
    e.target.classList.remove('active');
  }
});

// Users Management Functions
function handleAddUser(e) {
  e.preventDefault();
  const formData = new FormData(e.target);
  const userData = Object.fromEntries(formData);
  
  console.log('Adding user:', userData);
  // TODO: Send to API
  // await fetchFromAPI('/users', { method: 'POST', body: JSON.stringify(userData) });
  
  closeModal('addUserModal');
  e.target.reset();
  alert('Usuário adicionado com sucesso!');
}

function handleDeleteUser(userId) {
  if (confirm('Tem certeza que deseja deletar este usuário?')) {
    console.log('Deleting user:', userId);
    // TODO: Send to API
    alert('Usuário deletado com sucesso!');
  }
}

// Devices Management
function handleBlockDevice(deviceId) {
  const mac = prompt('Digite o MAC address do dispositivo:');
  if (mac) {
    console.log('Blocking device:', deviceId, 'MAC:', mac);
    // TODO: Send to API
    alert('Dispositivo bloqueado com sucesso!');
  }
}

function handleUnblockDevice(deviceId) {
  if (confirm('Tem certeza que deseja desbloquear este dispositivo?')) {
    console.log('Unblocking device:', deviceId);
    // TODO: Send to API
    alert('Dispositivo desbloqueado com sucesso!');
  }
}

// Bandwidth Control
function handleSetBandwidth(e) {
  e.preventDefault();
  const formData = new FormData(e.target);
  const bandwidthData = Object.fromEntries(formData);
  
  console.log('Setting bandwidth:', bandwidthData);
  // TODO: Send to API
  alert('Limite de banda definido com sucesso!');
}

// IP/MAC Blocking
function handleBlockIP(e) {
  e.preventDefault();
  const formData = new FormData(e.target);
  const blockData = Object.fromEntries(formData);
  
  console.log('Blocking:', blockData);
  // TODO: Send to API
  alert('IP/MAC bloqueado com sucesso!');
}

function handleUnblockIP(ipAddress) {
  if (confirm(`Desbloquear ${ipAddress}?`)) {
    console.log('Unblocking:', ipAddress);
    // TODO: Send to API
    alert('IP/MAC desbloqueado com sucesso!');
  }
}

// Network Management
function handleAddNetwork(e) {
  e.preventDefault();
  const formData = new FormData(e.target);
  const networkData = Object.fromEntries(formData);
  
  console.log('Adding network:', networkData);
  // TODO: Send to API
  alert('Rede adicionada com sucesso!');
  closeModal('addNetworkModal');
  e.target.reset();
}

function handleDeleteNetwork(networkId) {
  if (confirm('Tem certeza que deseja deletar esta rede?')) {
    console.log('Deleting network:', networkId);
    // TODO: Send to API
    alert('Rede deletada com sucesso!');
  }
}

// Reporting Functions
function generateReport(reportType) {
  console.log('Generating report:', reportType);
  
  const reportData = {
    type: reportType,
    startDate: document.getElementById('startDate')?.value,
    endDate: document.getElementById('endDate')?.value,
    timestamp: new Date().toISOString()
  };
  
  console.log('Report data:', reportData);
  // TODO: Send to API and download
  alert(`Relatório de ${reportType} gerado com sucesso!`);
}

function exportReportPDF(reportType) {
  console.log('Exporting PDF:', reportType);
  alert(`Exportando ${reportType} em PDF...`);
}

// Configuration Functions
function handleSaveConfiguration(e) {
  e.preventDefault();
  const formData = new FormData(e.target);
  const configData = Object.fromEntries(formData);
  
  console.log('Saving configuration:', configData);
  // TODO: Send to API
  alert('Configuração salva com sucesso!');
}

function enable2FA() {
  const secret = prompt('Digite a chave de autenticação de 2 fatores:');
  if (secret) {
    console.log('Enabling 2FA with secret:', secret);
    // TODO: Send to API
    alert('2FA habilitado com sucesso!');
  }
}

function testEmailAlert() {
  const email = prompt('Digite o email para teste:');
  if (email) {
    console.log('Testing email alert:', email);
    // TODO: Send to API
    alert('Email de teste enviado!');
  }
}

function testTimeoutAlert() {
  const timeout = prompt('Digite o tempo de timeout em segundos:');
  if (timeout) {
    console.log('Testing timeout alert:', timeout);
    // TODO: Send to API
    alert('Alerta de timeout testado!');
  }
}

// Audit Log Filtering
function filterAuditLog() {
  const filterType = document.getElementById('logFilterType')?.value;
  const filterValue = document.getElementById('logFilterValue')?.value;
  
  console.log('Filtering audit log:', filterType, filterValue);
  // TODO: Fetch filtered data from API
}

function exportAuditLog() {
  console.log('Exporting audit log');
  // TODO: Export log to CSV/JSON
  alert('Log auditado exportado!');
}

// Search and Filter Functions
function searchTable(tableId, query) {
  const table = document.getElementById(tableId);
  if (!table) return;
  
  const rows = table.querySelectorAll('tbody tr');
  rows.forEach(row => {
    const text = row.textContent.toLowerCase();
    row.style.display = text.includes(query.toLowerCase()) ? '' : 'none';
  });
}

// Real-time Notifications
function showNotification(message, type = 'info') {
  const notification = document.createElement('div');
  notification.className = `alert alert-${type}`;
  notification.textContent = message;
  document.body.appendChild(notification);
  
  setTimeout(() => {
    notification.remove();
  }, 5000);
}

// Data Refresh Functions
function refreshDeviceList() {
  console.log('Refreshing device list...');
  loadDashboardData();
}

function refreshUserList() {
  console.log('Refreshing user list...');
  loadUsers();
}

function refreshActivityLog() {
  console.log('Refreshing activity log...');
  loadActivities();
}

// Batch Operations
function handleBatchBlock() {
  const selectedDevices = Array.from(document.querySelectorAll('.device-checkbox:checked')).map(cb => cb.value);
  if (selectedDevices.length === 0) {
    alert('Selecione pelo menos um dispositivo');
    return;
  }
  
  if (confirm(`Bloquear ${selectedDevices.length} dispositivo(s)?`)) {
    console.log('Batch blocking devices:', selectedDevices);
    // TODO: Send to API
    alert('Dispositivos bloqueados com sucesso!');
  }
}

function handleBatchUnblock() {
  const selectedDevices = Array.from(document.querySelectorAll('.device-checkbox:checked')).map(cb => cb.value);
  if (selectedDevices.length === 0) {
    alert('Selecione pelo menos um dispositivo');
    return;
  }
  
  if (confirm(`Desbloquear ${selectedDevices.length} dispositivo(s)?`)) {
    console.log('Batch unblocking devices:', selectedDevices);
    // TODO: Send to API
    alert('Dispositivos desbloqueados com sucesso!');
  }
}

function handleBatchDelete() {
  const selectedUsers = Array.from(document.querySelectorAll('.user-checkbox:checked')).map(cb => cb.value);
  if (selectedUsers.length === 0) {
    alert('Selecione pelo menos um usuário');
    return;
  }
  
  if (confirm(`Deletar ${selectedUsers.length} usuário(s)?`)) {
    console.log('Batch deleting users:', selectedUsers);
    // TODO: Send to API
    alert('Usuários deletados com sucesso!');
  }
}

// Export global functions
window.openModal = openModal;
window.closeModal = closeModal;
window.handleAddUser = handleAddUser;
window.handleDeleteUser = handleDeleteUser;
window.handleBlockDevice = handleBlockDevice;
window.handleUnblockDevice = handleUnblockDevice;
window.handleSetBandwidth = handleSetBandwidth;
window.handleBlockIP = handleBlockIP;
window.handleUnblockIP = handleUnblockIP;
window.handleAddNetwork = handleAddNetwork;
window.handleDeleteNetwork = handleDeleteNetwork;
window.generateReport = generateReport;
window.exportReportPDF = exportReportPDF;
window.handleSaveConfiguration = handleSaveConfiguration;
window.enable2FA = enable2FA;
window.testEmailAlert = testEmailAlert;
window.testTimeoutAlert = testTimeoutAlert;
window.filterAuditLog = filterAuditLog;
window.exportAuditLog = exportAuditLog;
window.searchTable = searchTable;
window.showNotification = showNotification;
window.refreshDeviceList = refreshDeviceList;
window.refreshUserList = refreshUserList;
window.refreshActivityLog = refreshActivityLog;
window.handleBatchBlock = handleBatchBlock;
window.handleBatchUnblock = handleBatchUnblock;
window.handleBatchDelete = handleBatchDelete;

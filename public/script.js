// Estado da aplicação
let appState = {
    isConnected: false,
    selectedPort: null,
    currentState: 'DESCONECTADO'
};

// Referências DOM
const portSelect = document.getElementById('portSelect');
const connectBtn = document.getElementById('connectBtn');
const disconnectBtn = document.getElementById('disconnectBtn');
const statusLight = document.getElementById('statusLight');
const statusText = document.getElementById('statusText');
const connectedPortInfo = document.getElementById('connectedPortInfo');
const connectedPort = document.getElementById('connectedPort');

const carGreenLight = document.getElementById('carGreen');
const carYellowLight = document.getElementById('carYellow');
const carRedLight = document.getElementById('carRed');
const pedGreenLight = document.getElementById('pedGreen');
const pedRedLight = document.getElementById('pedRed');
const currentStateDisplay = document.getElementById('currentState');

const requestCrossingBtn = document.getElementById('requestCrossingBtn');
const commandInput = document.getElementById('commandInput');
const sendCommandBtn = document.getElementById('sendCommandBtn');
const logContainer = document.getElementById('logContainer');
const clearLogBtn = document.getElementById('clearLogBtn');

// Funções Utilitárias
function log(message, type = 'info') {
    const timestamp = new Date().toLocaleTimeString();
    const logEntry = document.createElement('p');
    logEntry.className = `log-entry ${type}`;
    logEntry.textContent = `[${timestamp}] ${message}`;
    logContainer.appendChild(logEntry);
    logContainer.scrollTop = logContainer.scrollHeight;
}

function updateConnectionStatus() {
    if (appState.isConnected) {
        statusLight.classList.remove('disconnected');
        statusLight.classList.add('connected');
        statusText.textContent = 'Conectado';
        connectBtn.disabled = true;
        disconnectBtn.disabled = false;
        requestCrossingBtn.disabled = false;
        commandInput.disabled = false;
        sendCommandBtn.disabled = false;
    } else {
        statusLight.classList.remove('connected');
        statusLight.classList.add('disconnected');
        statusText.textContent = 'Desconectado';
        connectBtn.disabled = false;
        disconnectBtn.disabled = true;
        requestCrossingBtn.disabled = true;
        commandInput.disabled = true;
        sendCommandBtn.disabled = true;
        connectedPortInfo.style.display = 'none';
    }
}

function updateTrafficLights(state) {
    // Remover classe active de todos os lights
    [carGreenLight, carYellowLight, carRedLight, pedGreenLight, pedRedLight].forEach(light => {
        light.classList.remove('active');
    });

    // Ativar os lights corretos baseado no estado
    switch (state) {
        case 'CICLO_CARROS_VERDE':
            carGreenLight.classList.add('active');
            pedRedLight.classList.add('active');
            break;
        case 'CICLO_CARROS_AMARELO':
            carYellowLight.classList.add('active');
            pedRedLight.classList.add('active');
            break;
        case 'CICLO_CARROS_VERMELHO':
            carRedLight.classList.add('active');
            pedRedLight.classList.add('active');
            break;
        case 'TRAVESSIA_PEDESTRES':
            carRedLight.classList.add('active');
            pedGreenLight.classList.add('active');
            break;
    }

    currentStateDisplay.textContent = translateState(state);
}

function translateState(state) {
    const translations = {
        'CICLO_CARROS_VERDE': '🚗 Carros em Verde',
        'CICLO_CARROS_AMARELO': '🚗 Carros em Amarelo',
        'CICLO_CARROS_VERMELHO': '🚗 Carros em Vermelho',
        'TRAVESSIA_PEDESTRES': '🚶 Travessia de Pedestres',
        'DESCONECTADO': '❌ Desconectado'
    };
    return translations[state] || state;
}

// Funções de API
async function loadPorts() {
    try {
        const response = await fetch('/api/ports');
        const ports = await response.json();
        
        portSelect.innerHTML = '<option value="">Selecione uma porta...</option>';
        
        if (ports.length === 0) {
            const option = document.createElement('option');
            option.textContent = 'Nenhuma porta encontrada';
            option.disabled = true;
            portSelect.appendChild(option);
            log('Nenhuma porta COM encontrada', 'warning');
        } else {
            ports.forEach(port => {
                const option = document.createElement('option');
                option.value = port.path;
                option.textContent = `${port.path} (${port.manufacturer || 'Desconhecido'})`;
                portSelect.appendChild(option);
            });
            log(`${ports.length} porta(s) COM encontrada(s)`, 'info');
        }
    } catch (err) {
        log(`Erro ao carregar portas: ${err.message}`, 'error');
    }
}

async function connectToArduino() {
    const port = portSelect.value;
    
    if (!port) {
        log('Por favor, selecione uma porta', 'warning');
        return;
    }

    try {
        connectBtn.disabled = true;
        log(`Conectando a ${port}...`, 'info');
        
        const response = await fetch('/api/connect', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ port })
        });

        const data = await response.json();

        if (response.ok) {
            appState.isConnected = true;
            appState.selectedPort = port;
            connectedPort.textContent = port;
            connectedPortInfo.style.display = 'block';
            log(`✓ Conectado com sucesso em ${port}`, 'success');
            updateConnectionStatus();
            startStatusPolling();
        } else {
            log(`✗ Erro ao conectar: ${data.error}`, 'error');
            connectBtn.disabled = false;
        }
    } catch (err) {
        log(`✗ Erro de conexão: ${err.message}`, 'error');
        connectBtn.disabled = false;
    }
}

async function disconnectFromArduino() {
    try {
        disconnectBtn.disabled = true;
        log('Desconectando...', 'info');
        
        const response = await fetch('/api/disconnect', {
            method: 'POST'
        });

        const data = await response.json();

        if (response.ok) {
            appState.isConnected = false;
            appState.selectedPort = null;
            log('✓ Desconectado com sucesso', 'success');
            updateConnectionStatus();
            updateTrafficLights('DESCONECTADO');
            stopStatusPolling();
        } else {
            log(`✗ Erro ao desconectar: ${data.error}`, 'error');
            disconnectBtn.disabled = false;
        }
    } catch (err) {
        log(`✗ Erro: ${err.message}`, 'error');
        disconnectBtn.disabled = false;
    }
}

async function getStatus() {
    try {
        const response = await fetch('/api/status');
        const status = await response.json();

        if (status.isConnected) {
            updateTrafficLights(status.state);
        }
    } catch (err) {
        console.error('Erro ao obter status:', err);
    }
}

async function requestCrossing() {
    try {
        requestCrossingBtn.disabled = true;
        log('Solicitando travessia de pedestres...', 'info');
        
        const response = await fetch('/api/request-crossing', {
            method: 'POST'
        });

        const data = await response.json();

        if (response.ok) {
            log('✓ Travessia solicitada com sucesso', 'success');
        } else {
            log(`✗ Erro: ${data.error}`, 'error');
        }
    } catch (err) {
        log(`✗ Erro ao solicitar travessia: ${err.message}`, 'error');
    } finally {
        requestCrossingBtn.disabled = !appState.isConnected;
    }
}

async function sendCommand() {
    const command = commandInput.value.trim();

    if (!command) {
        log('Digite um comando', 'warning');
        return;
    }

    try {
        sendCommandBtn.disabled = true;
        log(`Enviando comando: ${command}`, 'info');
        
        const response = await fetch('/api/command', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ command })
        });

        const data = await response.json();

        if (response.ok) {
            log(`✓ Comando enviado: ${command}`, 'success');
            commandInput.value = '';
        } else {
            log(`✗ Erro: ${data.error}`, 'error');
        }
    } catch (err) {
        log(`✗ Erro ao enviar comando: ${err.message}`, 'error');
    } finally {
        sendCommandBtn.disabled = !appState.isConnected;
    }
}

// Sistema de polling para atualizar status
let statusPollingInterval = null;

function startStatusPolling() {
    statusPollingInterval = setInterval(getStatus, 500);
}

function stopStatusPolling() {
    if (statusPollingInterval) {
        clearInterval(statusPollingInterval);
        statusPollingInterval = null;
    }
}

// Event Listeners
connectBtn.addEventListener('click', connectToArduino);
disconnectBtn.addEventListener('click', disconnectFromArduino);
requestCrossingBtn.addEventListener('click', requestCrossing);
sendCommandBtn.addEventListener('click', sendCommand);

commandInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') {
        sendCommand();
    }
});

clearLogBtn.addEventListener('click', () => {
    logContainer.innerHTML = '<p class="log-entry system">Log limpo</p>';
    log('Log limpado pelo usuário', 'system');
});

// Carregar portas ao iniciar
document.addEventListener('DOMContentLoaded', () => {
    log('Interface iniciada', 'system');
    log('Carregando portas COM...', 'info');
    loadPorts();
    updateConnectionStatus();
    updateTrafficLights('DESCONECTADO');
});

// Recarregar portas a cada 5 segundos se desconectado
setInterval(() => {
    if (!appState.isConnected) {
        loadPorts();
    }
}, 5000);

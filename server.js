const express = require('express');
const path = require('path');
const { SerialPort } = require('serialport');
const { ReadlineParser } = require('@serialport/parser-readline');

const app = express();
const PORT = 3000;

// Middleware
app.use(express.json());
app.use(express.static(path.join(__dirname, 'public')));

// Variáveis globais
let port = null;
let parser = null;
let isConnected = false;
let currentState = 'CICLO_CARROS_VERDE';
let stateInfo = {
  state: 'CICLO_CARROS_VERDE',
  pedestrianGreen: false,
  pedestrianRed: true,
  carGreen: true,
  carYellow: false,
  carRed: false,
  connectedPort: null
};

// Função para conectar ao Arduino
function connectToArduino(portName) {
  return new Promise((resolve, reject) => {
    if (port && port.isOpen) {
      port.close(() => {
        setupConnection(portName, resolve, reject);
      });
    } else {
      setupConnection(portName, resolve, reject);
    }
  });
}

function setupConnection(portName, resolve, reject) {
  port = new SerialPort({
    path: portName,
    baudRate: 9600
  });

  parser = port.pipe(new ReadlineParser({ delimiter: '\n' }));

  port.on('open', () => {
    isConnected = true;
    stateInfo.connectedPort = portName;
    console.log(`Conectado ao Arduino em ${portName}`);

    parser.on('data', (data) => {
      const message = data.trim();
      console.log(`Dado recebido: ${message}`);
      updateStateFromArduino(message);
    });

    port.on('error', (err) => {
      console.error('Erro na porta serial:', err);
      isConnected = false;
    });

    port.on('close', () => {
      console.log('Porta serial fechada');
      isConnected = false;
    });

    resolve();
  });

  port.on('error', (err) => {
    isConnected = false;
    reject(err);
  });
}

function updateStateFromArduino(message) {
  // Mapear mensagens do Arduino para o estado
  const stateMap = {
    'CICLO_CARROS_VERDE': { state: 'CICLO_CARROS_VERDE', pedGreen: false, pedRed: true, carGreen: true, carYellow: false, carRed: false },
    'CICLO_CARROS_AMARELO': { state: 'CICLO_CARROS_AMARELO', pedGreen: false, pedRed: true, carGreen: false, carYellow: true, carRed: false },
    'CICLO_CARROS_VERMELHO': { state: 'CICLO_CARROS_VERMELHO', pedGreen: false, pedRed: true, carGreen: false, carYellow: false, carRed: true },
    'TRAVESSIA_PEDESTRES': { state: 'TRAVESSIA_PEDESTRES', pedGreen: true, pedRed: false, carGreen: false, carYellow: false, carRed: true }
  };

  if (stateMap[message]) {
    const mapped = stateMap[message];
    currentState = mapped.state;
    stateInfo.state = mapped.state;
    stateInfo.pedestrianGreen = mapped.pedGreen;
    stateInfo.pedestrianRed = mapped.pedRed;
    stateInfo.carGreen = mapped.carGreen;
    stateInfo.carYellow = mapped.carYellow;
    stateInfo.carRed = mapped.carRed;
  }
}

function sendCommandToArduino(command) {
  if (port && port.isOpen) {
    port.write(command + '\n', (err) => {
      if (err) {
        console.error('Erro ao enviar comando:', err);
      } else {
        console.log(`Comando enviado: ${command}`);
      }
    });
  }
}

// Rotas API

// Lista portas COM disponíveis
app.get('/api/ports', async (req, res) => {
  try {
    const ports = await SerialPort.list();
    res.json(ports);
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});

// Conectar a uma porta COM
app.post('/api/connect', async (req, res) => {
  const { port: portName } = req.body;

  if (!portName) {
    return res.status(400).json({ error: 'Porta não especificada' });
  }

  try {
    await connectToArduino(portName);
    res.json({ success: true, message: `Conectado em ${portName}` });
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});

// Desconectar
app.post('/api/disconnect', (req, res) => {
  if (port && port.isOpen) {
    port.close((err) => {
      if (err) {
        return res.status(500).json({ error: err.message });
      }
      isConnected = false;
      res.json({ success: true, message: 'Desconectado' });
    });
  } else {
    res.json({ success: true, message: 'Não estava conectado' });
  }
});

// Status atual
app.get('/api/status', (req, res) => {
  res.json({
    isConnected,
    ...stateInfo
  });
});

// Enviar comando (solicitar travessia de pedestres)
app.post('/api/request-crossing', (req, res) => {
  if (!isConnected) {
    return res.status(400).json({ error: 'Não conectado ao Arduino' });
  }

  sendCommandToArduino('PEDESTRE');
  res.json({ success: true, message: 'Solicitação de travessia enviada' });
});

// Enviar comando customizado
app.post('/api/command', (req, res) => {
  const { command } = req.body;

  if (!isConnected) {
    return res.status(400).json({ error: 'Não conectado ao Arduino' });
  }

  if (!command) {
    return res.status(400).json({ error: 'Comando não especificado' });
  }

  sendCommandToArduino(command);
  res.json({ success: true, message: `Comando enviado: ${command}` });
});

// Iniciar servidor
app.listen(PORT, () => {
  console.log(`Servidor rodando em http://localhost:${PORT}`);
  console.log('Interface web disponível para controlar o semáforo');
});

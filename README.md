# 🚦 Semáforo Inteligente - Interface Web Arduino

Sistema completo para controlar um semáforo Arduino via interface web usando Node.js e Express.

## 📋 Pré-requisitos

- **Node.js** (v14 ou superior) instalado
- **Arduino IDE** com o código `semafaro.ammm.ino` carregado na placa
- **Cabo USB** para conectar Arduino ao computador
- **Windows/Mac/Linux** com suporte a porta COM/Serial

## 📁 Estrutura do Projeto

```
semafaro.ammm/
├── semafaro.ammm.ino      # Código Arduino (com suporte a serial)
├── server.js              # Servidor Express
├── package.json           # Dependências Node.js
└── public/
    ├── index.html         # Interface web
    ├── style.css          # Estilo da interface
    └── script.js          # Lógica do frontend
```

## 🚀 Como Usar

### 1. Instalar Dependências

Abra o PowerShell na pasta do projeto e execute:

```powershell
npm install
```

Isto vai instalar:
- **express** - Framework web
- **serialport** - Comunicação com Arduino
- **@serialport/parser-readline** - Parser para leitura de dados seriais

### 2. Carregar Código no Arduino

1. Abra `semafaro.ammm.ino` no Arduino IDE
2. Configure: **Ferramentas → Placa** (sua placa Arduino)
3. Configure: **Ferramentas → Porta** (a porta COM do Arduino)
4. Clique em **Upload** (seta para a direita)
5. Aguarde "Upload concluído"

### 3. Iniciar o Servidor

No PowerShell, execute:

```powershell
npm start
```

Você verá:
```
Servidor rodando em http://localhost:3000
Interface web disponível para controlar o semáforo
```

### 4. Acessar a Interface Web

Abra seu navegador e acesse:
```
http://localhost:3000
```

## 🎮 Como Usar a Interface

### 1️⃣ **Conectar ao Arduino**
- Selecione a porta COM do Arduino no dropdown
- Clique em **"Conectar"**
- O indicador de status deve ficar verde

### 2️⃣ **Visualizar Estados**
- O semáforo atualiza em tempo real mostrando:
  - 🟢 Leds verdes/vermelhos/amarelos dos carros
  - 🚶 Sinal de pedestres (✓ ou ✕)
  - Estado atual na tela

### 3️⃣ **Solicitar Travessia**
- Clique no botão **"🚶 Solicitar Travessia"**
- O Arduino receberá o comando e mudará para travessia de pedestres
- Funciona igual ao botão físico do Arduino

### 4️⃣ **Enviar Comandos Customizados**
Digite na caixa de texto:
- `PEDESTRE` - Solicita travessia
- `STATUS` - Obtém status completo
- `RESET` - Reseta para estado inicial

### 5️⃣ **Desconectar**
- Clique em **"Desconectar"** para encerrar comunicação

## 📊 Máquina de Estados

```
CICLO_CARROS_VERDE (8 segundos)
    ↓
CICLO_CARROS_AMARELO (2 segundos)
    ↓
CICLO_CARROS_VERMELHO (2 segundos)
    ↓
CICLO_CARROS_VERDE (volta ao início)

↑ Quando botão/comando é pressionado:
TRAVESSIA_PEDESTRES (10 segundos)
    ↓
CICLO_CARROS_VERDE (retorna)
```

## 🔌 Pinagem do Arduino

```
Pin 2:  LED Pedestre Verde
Pin 3:  LED Pedestre Vermelho
Pin 4:  LED Carro Verde
Pin 5:  LED Carro Amarelo
Pin 6:  LED Carro Vermelho
Pin 7:  Botão (INPUT_PULLUP)
```

## 📱 Protocolo Serial

**Velocidade:** 9600 baud

### Arduino → Computador (Entrada)
```
CICLO_CARROS_VERDE
CICLO_CARROS_AMARELO
CICLO_CARROS_VERMELHO
TRAVESSIA_PEDESTRES
```

### Computador → Arduino (Saída)
```
PEDESTRE          - Solicita travessia
STATUS            - Pede status completo
RESET             - Reseta o sistema
```

## 🐛 Troubleshooting

### Erro: "Nenhuma porta COM encontrada"
- Verifique se o Arduino está conectado
- Verifique se o driver USB do Arduino está instalado
- Reinicie o Arduino (desconecte e reconecte)

### Erro: "Falha ao conectar"
- Feche a Arduino IDE (conflito de porta)
- Desconecte e reconecte o Arduino
- Verifique se a porta correta está selecionada

### Arduino não responde
- Verifique se o código foi carregado corretamente
- Abra Monitor Serial no Arduino IDE a 9600 baud para verificar

### Interface congela ao conectar
- Aguarde 2-3 segundos
- Se persistir, clique em "Desconectar" e reconecte

## 🚀 Para Desenvolvimento

Usar **nodemon** para reiniciar automaticamente:

```powershell
npm run dev
```

## 📝 Notas

- A interface atualiza em tempo real (100ms)
- Suporta múltiplas conexões simultâneas
- Log de todas as ações na interface
- Interface responsiva (funciona em mobile)

## 🆘 Suporte

Se tiver problemas:
1. Verifique o Console do Navegador (F12)
2. Veja o Log de Atividades na interface
3. Abra o Monitor Serial do Arduino IDE
4. Reinicie o servidor (`Ctrl+C` e `npm start`)

---

**Criado para: Semáforo Inteligente Arduino**
**Versão:** 1.0.0

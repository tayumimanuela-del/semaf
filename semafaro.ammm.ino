const int pedVerde = 2;
const int pedVermelho = 3;
const int carVerde = 4;
const int carAmarelo = 5;
const int carVermelho = 6;
const int botaoPin = 7;

const unsigned long debounceDelay = 50;
unsigned long lastDebounceTime = 0;
int lastButtonState = HIGH;
int buttonState = HIGH;
bool botaoPressionadoFlag = false;

// Máquina de estados
enum Estado { CICLO_CARROS_VERDE, CICLO_CARROS_AMARELO, CICLO_CARROS_VERMELHO, TRAVESSIA_PEDESTRES };
Estado estadoAtual = CICLO_CARROS_VERDE;
unsigned long tempoEstado = 0;
unsigned long lastStatusSend = 0;
const unsigned long statusInterval = 100; // Enviar status a cada 100ms

// Buffer para receber comandos via serial
String serialBuffer = "";

void setup() {
  // Inicializar comunicação serial a 9600 baud
  Serial.begin(9600);
  
  pinMode(pedVerde, OUTPUT);
  pinMode(pedVermelho, OUTPUT);
  pinMode(carVerde, OUTPUT);
  pinMode(carAmarelo, OUTPUT);
  pinMode(carVermelho, OUTPUT);
  pinMode(botaoPin, INPUT_PULLUP);

  digitalWrite(pedVerde, LOW);
  digitalWrite(pedVermelho, HIGH);
  digitalWrite(carVerde, HIGH);
  digitalWrite(carAmarelo, LOW);
  digitalWrite(carVermelho, LOW);
  
  tempoEstado = millis();
  
  Serial.println("INICIALIZACAO");
  delay(1000); // Esperar um segundo para estabilizar
}

void loop() {
  lerBotao();
  lerComandosSerial();
  atualizarEstado();
  executarEstado();
  enviarStatus();
}

void lerBotao() {
  int leitura = digitalRead(botaoPin);
  
  if (leitura != lastButtonState) {
    lastDebounceTime = millis();
    lastButtonState = leitura;
  }

  if ((millis() - lastDebounceTime) > debounceDelay) {
    if (leitura != buttonState) {
      buttonState = leitura;
      if (buttonState == LOW) {
        botaoPressionadoFlag = true;
      }
    }
  }
}

void atualizarEstado() {
  unsigned long tempoDecorrido = millis() - tempoEstado;

  if (botaoPressionadoFlag) {
    estadoAtual = TRAVESSIA_PEDESTRES;
    tempoEstado = millis();
    botaoPressionadoFlag = false;
    return;
  }

  switch (estadoAtual) {
    case CICLO_CARROS_VERDE:
      if (tempoDecorrido >= 8000) {
        estadoAtual = CICLO_CARROS_AMARELO;
        tempoEstado = millis();
      }
      break;

    case CICLO_CARROS_AMARELO:
      if (tempoDecorrido >= 2000) {
        estadoAtual = CICLO_CARROS_VERMELHO;
        tempoEstado = millis();
      }
      break;

    case CICLO_CARROS_VERMELHO:
      if (tempoDecorrido >= 2000) {
        estadoAtual = CICLO_CARROS_VERDE;
        tempoEstado = millis();
      }
      break;

    case TRAVESSIA_PEDESTRES:
      if (tempoDecorrido >= 10000) {
        estadoAtual = CICLO_CARROS_VERDE;
        tempoEstado = millis();
      }
      break;
  }
}

void executarEstado() {
  switch (estadoAtual) {
    case CICLO_CARROS_VERDE:
      digitalWrite(carVerde, HIGH);
      digitalWrite(carAmarelo, LOW);
      digitalWrite(carVermelho, LOW);
      digitalWrite(pedVerde, LOW);
      digitalWrite(pedVermelho, HIGH);
      break;

    case CICLO_CARROS_AMARELO:
      digitalWrite(carVerde, LOW);
      digitalWrite(carAmarelo, HIGH);
      digitalWrite(carVermelho, LOW);
      digitalWrite(pedVerde, LOW);
      digitalWrite(pedVermelho, HIGH);
      break;

    case CICLO_CARROS_VERMELHO:
      digitalWrite(carVerde, LOW);
      digitalWrite(carAmarelo, LOW);
      digitalWrite(carVermelho, HIGH);
      digitalWrite(pedVerde, LOW);
      digitalWrite(pedVermelho, HIGH);
      break;

    case TRAVESSIA_PEDESTRES:
      digitalWrite(carVerde, LOW);
      digitalWrite(carAmarelo, LOW);
      digitalWrite(carVermelho, HIGH);
      digitalWrite(pedVermelho, LOW);
      digitalWrite(pedVerde, HIGH);
      break;
  }
}

void lerComandosSerial() {
  while (Serial.available() > 0) {
    char c = Serial.read();
    
    if (c == '\n' || c == '\r') {
      if (serialBuffer.length() > 0) {
        processarComando(serialBuffer);
        serialBuffer = "";
      }
    } else {
      serialBuffer += c;
    }
  }
}

void processarComando(String comando) {
  comando.toUpperCase();
  comando.trim();
  
  Serial.print("COMANDO_RECEBIDO: ");
  Serial.println(comando);
  
  if (comando == "PEDESTRE") {
    botaoPressionadoFlag = true;
    Serial.println("SOLICITACAO_TRAVESSIA_RECEBIDA");
  } 
  else if (comando == "STATUS") {
    enviarStatusCompleto();
  }
  else if (comando == "RESET") {
    estadoAtual = CICLO_CARROS_VERDE;
    tempoEstado = millis();
    Serial.println("RESET_EXECUTADO");
  }
  else {
    Serial.print("COMANDO_DESCONHECIDO: ");
    Serial.println(comando);
  }
}

void enviarStatus() {
  unsigned long tempoAgora = millis();
  
  // Enviar status periodicamente
  if (tempoAgora - lastStatusSend >= statusInterval) {
    lastStatusSend = tempoAgora;
    
    // Enviar estado atual
    switch (estadoAtual) {
      case CICLO_CARROS_VERDE:
        Serial.println("CICLO_CARROS_VERDE");
        break;
      case CICLO_CARROS_AMARELO:
        Serial.println("CICLO_CARROS_AMARELO");
        break;
      case CICLO_CARROS_VERMELHO:
        Serial.println("CICLO_CARROS_VERMELHO");
        break;
      case TRAVESSIA_PEDESTRES:
        Serial.println("TRAVESSIA_PEDESTRES");
        break;
    }
  }
}

void enviarStatusCompleto() {
  Serial.print("ESTADO: ");
  
  switch (estadoAtual) {
    case CICLO_CARROS_VERDE:
      Serial.println("CICLO_CARROS_VERDE");
      break;
    case CICLO_CARROS_AMARELO:
      Serial.println("CICLO_CARROS_AMARELO");
      break;
    case CICLO_CARROS_VERMELHO:
      Serial.println("CICLO_CARROS_VERMELHO");
      break;
    case TRAVESSIA_PEDESTRES:
      Serial.println("TRAVESSIA_PEDESTRES");
      break;
  }
  
  Serial.print("PED_VERDE: ");
  Serial.println(digitalRead(pedVerde));
  Serial.print("PED_VERMELHO: ");
  Serial.println(digitalRead(pedVermelho));
  Serial.print("CAR_VERDE: ");
  Serial.println(digitalRead(carVerde));
  Serial.print("CAR_AMARELO: ");
  Serial.println(digitalRead(carAmarelo));
  Serial.print("CAR_VERMELHO: ");
  Serial.println(digitalRead(carVermelho));
}

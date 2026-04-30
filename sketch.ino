#include <Servo.h>

// LEDs carros
const int CAR_GREEN = 4;
const int CAR_YELLOW = 5;
const int CAR_RED = 6;

// LEDs pedestre
const int PED_GREEN = 2;
const int PED_RED = 3;

// Sensor HC-SR04
const int trigPin = 8;
const int echoPin = 9;

// Botão Físico
const int botaoPin = 7;

// Servo Cancela
const int servoPin = 10;
Servo cancela;

int ANGULO_FECHADO = 10;
int ANGULO_ABERTO = 100;

// Variáveis de Controle
int carState = 0; 
unsigned long lastStateChange = 0;
unsigned long stateTime = 0;

bool pedAtivo = false;
bool pedSolicitado = false;
bool fecharAgora = false;

unsigned long lastTriggerTime = 0;
unsigned long lastSerialUpdate = 0;
const unsigned long cooldown = 3000;
const unsigned long serialInterval = 500;

const unsigned long GREEN_TIME = 5000;
const unsigned long YELLOW_TIME = 2000;
const unsigned long RED_TIME = 5000;
const unsigned long PED_TIME = 4000;

void setup() {
  pinMode(CAR_GREEN, OUTPUT);
  pinMode(CAR_YELLOW, OUTPUT);
  pinMode(CAR_RED, OUTPUT);
  pinMode(PED_GREEN, OUTPUT);
  pinMode(PED_RED, OUTPUT);
  pinMode(trigPin, OUTPUT);
  pinMode(echoPin, INPUT);
  pinMode(botaoPin, INPUT_PULLUP); 

  cancela.attach(servoPin);
  Serial.begin(9600);

  digitalWrite(PED_RED, HIGH);
  digitalWrite(CAR_GREEN, HIGH);
  lastStateChange = millis();
  stateTime = GREEN_TIME;
}

void loop() {
  lerSerial(); 
  lerSensor(); 
  lerBotao();  

  // Lógica da Cancela (Só abre no Verde e se não houver pedestre)
  if (fecharAgora || carState != 0 || pedAtivo) {
    cancela.write(ANGULO_FECHADO);
  } else {
    cancela.write(ANGULO_ABERTO);
  }

  // Inicia travessia se houver pedido
  if (pedSolicitado && !pedAtivo) {
    pedCrossing();
  }

  // Ciclo normal do semáforo (só roda se não estiver no meio de uma travessia)
  if (!pedAtivo) {
    unsigned long currentTime = millis();
    if (currentTime - lastStateChange >= stateTime) {
      lastStateChange = currentTime;
      carState = (carState + 1) % 3;
      
      if (carState == 0) stateTime = GREEN_TIME;
      else if (carState == 1) stateTime = YELLOW_TIME;
      else stateTime = RED_TIME;
    }

    digitalWrite(CAR_GREEN, carState == 0);
    digitalWrite(CAR_YELLOW, carState == 1);
    digitalWrite(CAR_RED, carState == 2);
  }

  // Atualiza a interface Python
  if (millis() - lastSerialUpdate > serialInterval) {
    enviarStatus();
    lastSerialUpdate = millis();
  }
}

void lerSensor() {
  digitalWrite(trigPin, LOW);
  delayMicroseconds(2);
  digitalWrite(trigPin, HIGH);
  delayMicroseconds(10);
  digitalWrite(trigPin, LOW);
  
  long duracao = pulseIn(echoPin, HIGH, 30000);
  int distancia = duracao * 0.034 / 2;

  if (distancia > 0 && distancia < 20 && (millis() - lastTriggerTime > cooldown)) {
    pedSolicitado = true;
    lastTriggerTime = millis();
    Serial.println("EVENT:Sensor detectou objeto!");
  }
}

void lerBotao() {
  if (digitalRead(botaoPin) == LOW && (millis() - lastTriggerTime > cooldown)) {
    pedSolicitado = true;
    lastTriggerTime = millis();
    Serial.println("EVENT:Botao fisico pressionado!");
  }
}

void lerSerial() {
  if (Serial.available() > 0) {
    String cmd = Serial.readStringUntil('\n');
    cmd.trim();
    if (cmd == "PED" || cmd == "SENSOR" || cmd == "BOTAO") {
      pedSolicitado = true;
      Serial.println("EVENT:Comando via Interface!");
    }
  }
}

void pedCrossing() {
  pedAtivo = true;
  pedSolicitado = false;

  // Se estiver verde, passa pelo amarelo antes
  if (carState == 0) {
    digitalWrite(CAR_GREEN, LOW);
    digitalWrite(CAR_YELLOW, HIGH);
    delay(2000);
  }

  // Fecha para carros
  carState = 2; 
  digitalWrite(CAR_YELLOW, LOW);
  digitalWrite(CAR_RED, HIGH);
  cancela.write(ANGULO_FECHADO);
  
  delay(500); // Segurança

  // Abre para pedestres
  digitalWrite(PED_RED, LOW);
  digitalWrite(PED_GREEN, HIGH);
  Serial.println("EVENT:Travessia liberada");
  
  enviarStatus(); // Atualiza interface no momento da abertura
  delay(PED_TIME);

  // Fecha para pedestres
  digitalWrite(PED_GREEN, LOW);
  digitalWrite(PED_RED, HIGH);
  
  pedAtivo = false;
  
  // Reinicia ciclo no Verde
  carState = 0;
  lastStateChange = millis();
  stateTime = GREEN_TIME;
  Serial.println("EVENT:Ciclo reiniciado");
}

void enviarStatus() {
  String carStr = (carState == 0) ? "GREEN" : (carState == 1) ? "YELLOW" : "RED";
  String pedStr = (digitalRead(PED_GREEN)) ? "GREEN" : "RED";
  String gateStr = (cancela.read() < 50) ? "CLOSED" : "OPEN";
  String reqStr = (pedSolicitado) ? "YES" : "NO";
  
  long remain = 0;
  if (!pedAtivo) {
     remain = stateTime - (millis() - lastStateChange);
  } else {
     remain = PED_TIME; // Simplificação para o modo travessia
  }
  if (remain < 0) remain = 0;

  Serial.print("STATE CAR:"); Serial.print(carStr);
  Serial.print(" PED:"); Serial.print(pedStr);
  Serial.print(" GATE:"); Serial.print(gateStr);
  Serial.print(" REQUEST:"); Serial.print(reqStr);
  Serial.print(" REMAIN:"); Serial.println(remain);
}
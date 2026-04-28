// Código Arduino para Semáforo com LEDs
// Carros: Pino 4 (Verde), Pino 5 (Amarelo), Pino 6 (Vermelho)
// Pedestres: Pino 2 (Verde), Pino 3 (Vermelho)

// Definição dos pinos
const int CAR_GREEN = 4;        // Pino do LED verde (carros)
const int CAR_YELLOW = 5;       // Pino do LED amarelo (carros)
const int CAR_RED = 6;          // Pino do LED vermelho (carros)
const int PED_GREEN = 2;        // Pino do LED verde (pedestres)
const int PED_RED = 3;          // Pino do LED vermelho (pedestres)

// Variáveis de estado
int carState = 0;               // 0 = verde, 1 = amarelo, 2 = vermelho
int pedState = 1;               // 0 = verde, 1 = vermelho
unsigned long lastStateChange = 0;
unsigned long stateTime = 0;

// Estados de semáforo (em segundos)
const unsigned long GREEN_TIME = 5000;    // 5 segundos
const unsigned long YELLOW_TIME = 2000;   // 2 segundos
const unsigned long RED_TIME = 5000;      // 5 segundos
const unsigned long PED_CROSSING_TIME = 3000; // 3 segundos para pedestres

void setup() {
  // Configurar pinos como saída
  pinMode(CAR_GREEN, OUTPUT);
  pinMode(CAR_YELLOW, OUTPUT);
  pinMode(CAR_RED, OUTPUT);
  pinMode(PED_GREEN, OUTPUT);
  pinMode(PED_RED, OUTPUT);
  
  // Estado inicial: carros vermelhos, pedestres vermelhos
  digitalWrite(CAR_GREEN, LOW);
  digitalWrite(CAR_YELLOW, LOW);
  digitalWrite(CAR_RED, HIGH);
  digitalWrite(PED_GREEN, LOW);
  digitalWrite(PED_RED, HIGH);
  
  // Inicializar comunicação serial
  Serial.begin(9600);
  Serial.println("SISTEMA INICIADO - Semáforo pronto");
  Serial.println("Carros: VERDE | Pedestres: VERMELHO");
  
  carState = 0;
  pedState = 1;
  lastStateChange = millis();
  stateTime = GREEN_TIME;
}

void loop() {
  // Ler comandos da porta serial
  if (Serial.available() > 0) {
    String command = Serial.readStringUntil('\n');
    command.trim();
    
    if (command == "PED") {
      // Solicitação de passagem de pedestres
      pedCrossing();
    }
  }
  
  // Gerenciar estado do semáforo (apenas durante o loop automático)
  unsigned long currentTime = millis();
  
  if (currentTime - lastStateChange >= stateTime) {
    lastStateChange = currentTime;
    carState = (carState + 1) % 3;
    
    // Definir tempo do próximo estado
    if (carState == 0) {
      stateTime = GREEN_TIME;
      digitalWrite(CAR_GREEN, HIGH);
      digitalWrite(CAR_YELLOW, LOW);
      digitalWrite(CAR_RED, LOW);
      Serial.println("CAR_STATE:GREEN");
    } else if (carState == 1) {
      stateTime = YELLOW_TIME;
      digitalWrite(CAR_GREEN, LOW);
      digitalWrite(CAR_YELLOW, HIGH);
      digitalWrite(CAR_RED, LOW);
      Serial.println("CAR_STATE:YELLOW");
    } else if (carState == 2) {
      stateTime = RED_TIME;
      digitalWrite(CAR_GREEN, LOW);
      digitalWrite(CAR_YELLOW, LOW);
      digitalWrite(CAR_RED, HIGH);
      Serial.println("CAR_STATE:RED");
    }
  }
}

void pedCrossing() {
  // Apagar LED vermelho dos pedestres
  digitalWrite(PED_RED, LOW);
  // Acender LED verde dos pedestres
  digitalWrite(PED_GREEN, HIGH);
  
  Serial.println("PED_STATE:GREEN");
  
  // Aguardar 3 segundos
  delay(PED_CROSSING_TIME);
  
  // Apagar LED verde dos pedestres
  digitalWrite(PED_GREEN, LOW);
  // Acender LED vermelho dos pedestres
  digitalWrite(PED_RED, HIGH);
  
  Serial.println("PED_STATE:RED");
}

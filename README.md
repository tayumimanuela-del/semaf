# Controlador de LED com Botão Toggle

## 📋 Descrição
Programas em **C++ (Arduino)** e **Python** que implementam a funcionalidade de toggle de um LED usando um botão:
- **Primeiro pressionamento**: LED liga
- **Segundo pressionamento**: LED desliga
- E assim sucessivamente...

---

## 🔧 Versão Arduino (C++)

### Arquivo: `sketch.ino`

**Componentes necessários:**
- 1x Arduino (Uno, Nano, etc.)
- 1x Botão (push button)
- 1x LED
- 1x Resistor 220Ω (para o LED)
- 1x Resistor 10kΩ (para o botão - opcional, se não usar PULL_UP interno)
- Jumpers e protoboard

### Esquema de Ligação:

```
Arduino       Botão        LED         Resistor
-----         -----        ----        --------
GND ----+-----|-----(resistor 10k se externo)
        |
      Pino 2
      
LED Positivo (ânodo) ---[Resistor 220Ω]--- Pino 13
LED Negativo (cátodo) --- GND
```

### Características:
✅ **Debounce** implementado (50ms) para evitar leituras incorretas
✅ **PULL_UP interno** do Arduino utilizado
✅ **Serial monitor** com feedback em tempo real
✅ LED digital com HIGH/LOW

### Como usar:
1. Conecte os componentes conforme o esquema acima
2. Abra o Arduino IDE
3. Copie o código de `sketch.ino` ou abra o arquivo
4. Selecione a placa e porta COM correta
5. Faça upload do código
6. Abra o Serial Monitor (Ctrl+Shift+M) em 9600 bauds
7. Pressione o botão para ligar/desligar o LED

---

## 🐍 Versão Python

### Arquivo: `led_controller.py`

**Opções de hardware suportadas:**

### Opção 1: Raspberry Pi (GPIO)
```python
controller = LEDController(button_pin=17, led_pin=27)
controller.run()
```

**Dependências:**
```bash
pip install RPi.GPIO
```

**Ligação Raspberry Pi:**
```
GPIO 17 (Button) ---- Botão ---- GND
GPIO 27 (LED) ----[Resistor 220Ω]---- LED+ ---- GND
```

### Opção 2: Arduino via Serial
```python
controller = LEDController(use_serial=True)
controller.run()
```

**Dependências:**
```bash
pip install pyserial
```

**Nota:** Ajuste a porta COM no código (`COM3` para Windows, `/dev/ttyACM0` para Linux)

### Opção 3: Modo Simulado (teste)
```python
controller = LEDController()
controller.run()
```

### Características:
✅ **Debounce** automático (50ms)
✅ Suporte a múltiplos modos (GPIO, Serial, Simulado)
✅ Feedback em console
✅ Tratamento de erros
✅ Fácil personalização de pinos

---

## 📝 Instalação Python

### 1. Criar ambiente virtual:
```bash
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac
```

### 2. Instalar dependências (conforme necessário):
```bash
# Para Raspberry Pi:
pip install RPi.GPIO

# Para Arduino via Serial:
pip install pyserial
```

### 3. Executar:
```bash
python led_controller.py
```

---

## 🔧 Personalização

### C++ (Arduino)
Altere estas linhas:
```cpp
const int BUTTON_PIN = 2;    // Altere para outro pino
const int LED_PIN = 13;      // Altere para outro pino
const unsigned long debounceDelay = 50;  // Tempo de debounce em ms
```

### Python
Altere os parâmetros na instanciação:
```python
# Para GPIO (Raspberry Pi)
controller = LEDController(button_pin=17, led_pin=27)

# Para Serial (Arduino)
controller = LEDController(use_serial=True)
# Ajuste também a porta no método init_serial()
```

---

## 🐛 Troubleshooting

### Arduino
- **LED não liga:** Verificar polaridade do LED
- **Botão não responde:** Verificar conexão e PULL_UP
- **Comportamento instável:** Aumentar `debounceDelay`

### Python (Raspberry Pi)
- **Erro de permissão:** Executar com `sudo`
- **GPIO não encontrado:** Verificar instalação do RPi.GPIO

### Python (Arduino Serial)
- **Porta não encontrada:** Verificar número de porta no Gerenciador de Dispositivos
- **Sem resposta:** Verificar baud rate (padrão 9600)

---

## 📚 Recursos Adicionais

- [Documentação Arduino](https://www.arduino.cc/)
- [RPi.GPIO Documentation](https://sourceforge.net/projects/raspberry-gpio-python/)
- [PySerial Documentation](https://pythonhosted.org/pyserial/)

---

**Autor:** Sistema de Controle de LED
**Data:** 2026
**Versão:** 1.0

# 📂 GUIA RÁPIDO - Qual arquivo usar?

## 🎯 Por caso de uso:

### ✅ Tenho um Arduino e um botão/LED
**Use:** `sketch.ino`
- Copie o código para Arduino IDE
- Faça upload na placa
- Conecte os componentes

### ✅ Tenho Raspberry Pi com GPIO
**Use:** `led_controller.py`
- Execute: `python led_controller.py`
- Descomente a linha: `controller = LEDController(button_pin=17, led_pin=27)`

### ✅ Quero controlar Arduino via Python
**Use:** `led_controller.py`
- Descomente a linha: `controller = LEDController(use_serial=True)`
- Ajuste a porta COM no código

### ✅ Quero interface gráfica (Raspberry Pi)
**Use:** `led_gui.py`
- Execute: `python led_gui.py`
- Interface visual para ligar/desligar LED

### ✅ Quero aprender com exemplos simples
**Use:** `exemplos_simples.py`
- Contém 6 exemplos progressivos
- Pode rodar sem hardware
- Execute: `python exemplos_simples.py`

### ✅ Quero testar o código
**Use:** `test_led_controller.py`
- Execute: `python -m pytest test_led_controller.py -v`
- Testa toda a lógica de toggle

---

## 📋 Resumo dos arquivos:

| Arquivo | Tipo | Para | Requisitos |
|---------|------|------|-----------|
| `sketch.ino` | C++ Arduino | Arduino Uno/Nano | Arduino IDE + Placa |
| `led_controller.py` | Python | Raspberry Pi ou Arduino Serial | Python 3.6+ |
| `led_gui.py` | Python GUI | Interface gráfica | Python 3.6+ + tkinter |
| `exemplos_simples.py` | Python Exemplos | Aprender o conceito | Python 3.6+ |
| `test_led_controller.py` | Python Testes | Validar lógica | Python 3.6+ + pytest |
| `README.md` | Documentação | Referência completa | Nenhum |
| `requirements.txt` | Dependências | Instalar pacotes | pip |

---

## 🚀 Início rápido:

### Opção 1: Arduino
```
1. Abra Arduino IDE
2. Copie `sketch.ino`
3. Conecte os componentes
4. Faça upload
5. Pronto!
```

### Opção 2: Raspberry Pi com GPIO
```
1. Conecte botão no GPIO 17
2. Conecte LED no GPIO 27
3. Execute: python led_controller.py
4. Pronto!
```

### Opção 3: Teste no PC (sem hardware)
```
1. Execute: python exemplos_simples.py
2. Veja funcionando em tempo real
3. Adapte para seu hardware
```

---

## 💡 Dicas:

- **Não tem a flag -PULL_UP?** Use um resistor 10kΩ externo
- **LED não acende?** Verifique a polaridade (ânodo no +)
- **Comportamento instável?** Aumente o `debounceDelay`
- **Quer rodar tudo?** Use a GUI: `python led_gui.py`
- **Quer aprender?** Leia os exemplos simples e comente as linhas

---

## 🔧 Instalação de dependências:

```bash
# Ativar ambiente virtual (se criou um)
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac

# Instalar dependências
pip install -r requirements.txt

# Ou instalar apenas o necessário:
pip install pyserial  # Para Arduino via Serial
pip install RPi.GPIO  # Para Raspberry Pi
```

---

## 📞 Suporte:

- Verifique as conexões dos fios
- Confirme o número dos pinos
- Teste com o "modo simulado"
- Veja o arquivo `README.md` para troubleshooting

---

**Última atualização:** 2026-04-23
**Versão:** 1.0

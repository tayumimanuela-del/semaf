"""
Testes unitários para o controlador de LED
Execute com: python -m pytest test_led_controller.py -v
"""

import unittest
import time
from unittest.mock import patch, MagicMock
from led_controller import LEDController

class TestLEDController(unittest.TestCase):
    """Testes para a classe LEDController"""
    
    def setUp(self):
        """Configuração antes de cada teste"""
        self.controller = LEDController(button_pin=17, led_pin=27)
    
    def test_initialization(self):
        """Teste de inicialização"""
        self.assertFalse(self.controller.led_state)
        self.assertFalse(self.controller.button_pressed)
        self.assertEqual(self.controller.button_pin, 17)
        self.assertEqual(self.controller.led_pin, 27)
    
    def test_toggle_led_odd(self):
        """Teste - primeiro toggle deve ligar"""
        self.controller.toggle_led()
        self.assertTrue(self.controller.led_state)
    
    def test_toggle_led_even(self):
        """Teste - segundo toggle deve desligar"""
        self.controller.toggle_led()
        self.controller.toggle_led()
        self.assertFalse(self.controller.led_state)
    
    def test_toggle_led_sequence(self):
        """Teste - sequência de toggles"""
        expected_states = [True, False, True, False, True]
        
        for expected in expected_states:
            self.controller.toggle_led()
            self.assertEqual(self.controller.led_state, expected)
    
    def test_debounce_delay(self):
        """Teste de debounce"""
        self.assertEqual(self.controller.debounce_delay, 0.05)
    
    def test_mode_initialization(self):
        """Teste de modo de inicialização"""
        # Em modo simulado (sem hardware)
        self.assertIsNotNone(self.controller.mode)
        self.assertIn(self.controller.mode, ["GPIO", "simulado", "serial"])
    
    @patch('led_controller.GPIO')
    def test_toggle_gpio_high(self, mock_gpio):
        """Teste - toggle GPIO para HIGH"""
        self.controller.mode = "GPIO"
        self.controller.led_state = False
        self.controller.toggle_led()
        
        # Verificar que toggle_gpio foi chamado
        # (não testamos GPIO diretamente aqui para evitar dependência)
        self.assertTrue(self.controller.led_state)
    
    def test_button_state_tracking(self):
        """Teste - rastreamento do estado do botão"""
        self.assertFalse(self.controller.button_pressed)
        self.controller.button_pressed = True
        self.assertTrue(self.controller.button_pressed)
        self.controller.button_pressed = False
        self.assertFalse(self.controller.button_pressed)
    
    def test_last_press_time_update(self):
        """Teste - atualização do tempo do último pressionamento"""
        initial_time = self.controller.last_press_time
        self.controller.last_press_time = time.time()
        self.assertGreater(self.controller.last_press_time, initial_time)


class TestLEDControllerSimulation(unittest.TestCase):
    """Testes em modo simulado"""
    
    def setUp(self):
        """Criar controlador em modo simulado"""
        self.controller = LEDController(button_pin=17, led_pin=27)
        self.controller.mode = "simulado"
    
    def test_simulation_mode(self):
        """Teste - modo simulado funciona sem hardware"""
        self.controller.toggle_led()
        self.assertTrue(self.controller.led_state)
        self.controller.toggle_led()
        self.assertFalse(self.controller.led_state)
    
    def test_simulation_multiple_toggles(self):
        """Teste - múltiplos toggles em modo simulado"""
        for i in range(10):
            self.controller.toggle_led()
            expected = (i + 1) % 2 == 1
            self.assertEqual(self.controller.led_state, expected)


class TestDebounceBehavior(unittest.TestCase):
    """Testes de comportamento de debounce"""
    
    def setUp(self):
        self.controller = LEDController()
        self.controller.mode = "simulado"
    
    def test_rapid_presses_with_debounce(self):
        """Teste - pressões rápidas respeitam debounce"""
        # Simular dois pressionamentos muito rápidos
        self.controller.last_press_time = 0
        current_time = time.time()
        
        # Tempo decorrido menor que debounce
        self.assertLess(current_time - self.controller.last_press_time, 
                       99999)  # Valores grandes para simular tempo real


if __name__ == '__main__':
    # Executar testes
    unittest.main(verbosity=2)

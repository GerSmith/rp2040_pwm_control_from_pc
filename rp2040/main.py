# main.py
# Автоматически запускается при включении питания Raspberry Pi Pico (RP2040)
# с прошивкой MicroPython
#
# Задача: управление ШИМ-сигналом на пине GP2 по командам через UART
# Команды приходят в формате: command,freq,duty
#    command = 1 → включить ШИМ
#    command = 0 → выключить ШИМ
#    freq    — частота в Гц (1–25)
#    duty    — коэффициент заполнения в % (10–90)

from machine import Pin, PWM, UART
import time

# ────────────────────────────────────────────────
# Настройки UART (для связи с компьютером)
# GP0 = TX, GP1 = RX  → стандартный UART0 на Pico
# ────────────────────────────────────────────────
uart = UART(0, baudrate=115200, tx=Pin(0), rx=Pin(1))

# ────────────────────────────────────────────────
# Настройки PWM
# Выходной пин — GP2
# ────────────────────────────────────────────────
pwm_pin = Pin(2, Pin.OUT)
pwm = PWM(pwm_pin)

# Значения по умолчанию
DEFAULT_FREQ = 10       # Гц
DEFAULT_DUTY = 50       # %

# Текущие рабочие значения
current_freq = DEFAULT_FREQ
current_duty = DEFAULT_DUTY
pwm_is_running = False


def clamp(value, min_val, max_val):
    """Ограничивает значение в заданном диапазоне"""
    return max(min_val, min(max_val, value))


def set_pwm_parameters(freq_hz, duty_percent):
    """
    Устанавливает частоту и скважность ШИМ
    Возвращает реально установленные (скорректированные) значения
    """
    global current_freq, current_duty

    # Ограничение допустимых значений
    freq_hz = clamp(freq_hz, 1, 25)
    duty_percent = clamp(duty_percent, 10, 90)

    # Установка частоты
    pwm.freq(freq_hz)

    # Преобразование процентов в 16-битное значение (0–65535)
    duty_u16 = int(duty_percent * 655.35)           # 65535 / 100 = 655.35
    pwm.duty_u16(duty_u16)

    current_freq = freq_hz
    current_duty = duty_percent

    return freq_hz, duty_percent


def stop_pwm():
    """Выключает ШИМ (скважность = 0)"""
    global pwm_is_running
    pwm.duty_u16(0)
    pwm_is_running = False


# ────────────────────────────────────────────────
# Стартовое сообщение (видно в терминале при подключении)
# ────────────────────────────────────────────────
uart.write(b"RP2040 PWM controller started\r\n")
uart.write(b"Default: 10 Hz, 50%\r\n")
uart.write(b"Format: command,freq,duty  (1=ON, 0=OFF)\r\n\r\n")

# ────────────────────────────────────────────────
# Основной цикл
# ────────────────────────────────────────────────
while True:
    if uart.any():
        try:
            # Читаем строку, убираем пробелы и переносы
            line = uart.readline().decode('utf-8').strip()

            # Разбиваем по запятым
            parts = line.split(',')
            if len(parts) != 3:
                uart.write(b"Error: need 3 values: command,freq,duty\r\n")
                continue

            cmd = int(parts[0])
            freq = int(parts[1])
            duty = int(parts[2])

            if cmd == 1:
                # Включаем / обновляем ШИМ
                real_freq, real_duty = set_pwm_parameters(freq, duty)
                pwm_is_running = True
                msg = f"Started: {real_freq} Hz, {real_duty}% duty\r\n"
                uart.write(msg.encode())

            elif cmd == 0:
                # Выключаем
                stop_pwm()
                uart.write(b"Stopped\r\n")

            else:
                uart.write(b"Invalid command (use 0 or 1)\r\n")

        except (ValueError, IndexError):
            uart.write(b"Parse error — use integers: 1,15,60\r\n")

    # Небольшая пауза, чтобы не загружать процессор на 100%
    time.sleep_ms(50)
    
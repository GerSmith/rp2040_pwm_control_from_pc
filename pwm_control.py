# pwm_control.py
# Управление ШИМ на Raspberry Pi Pico (RP2040) через USB-UART
#
# Требования:
#   pip install pyserial
#
# Формат команды:
#   1,15,60   → включить, 15 Гц, 60%
#   0         → выключить (остальные параметры игнорируются)

import serial
import time
import sys


# ────────────────────────────────────────────────
# НАСТРОЙКИ — поменяйте под своё оборудование
# ────────────────────────────────────────────────
PORT = "COM19"  # Windows: COM3, COM4, COM5...
# PORT = "/dev/ttyUSB0"     # Linux
# PORT = "/dev/cu.usbmodem..."  # macOS
BAUDRATE = 115200


def main():
    try:
        ser = serial.Serial(PORT, BAUDRATE, timeout=1.5)
        print(f"Подключено к {PORT} на {BAUDRATE} бод")
        time.sleep(2.0)  # даём время плате на инициализацию

        # Читаем приветственное сообщение от платы
        while ser.in_waiting:
            print("Плата →", ser.readline().decode("utf-8", errors="replace").rstrip())

        print("\nФормат: command,freq,duty")
        print("Примеры:")
        print("  1,10,50     → включить 10 Гц, 50%")
        print("  1,20,75     → 20 Гц, 75%")
        print("  0,20,75     → выключить")
        print("  exit / quit → завершить\n")

        while True:
            user_input = input("> ").strip()
            if user_input.lower() in ("exit", "quit", "q"):
                break

            if not user_input:
                continue

            # Добавляем перевод строки (важно для MicroPython)
            command = user_input + "\r\n"
            ser.write(command.encode())

            # Даём плате время на обработку
            time.sleep(0.15)

            # Читаем ответ
            response = ser.readline().decode("utf-8", errors="replace").rstrip()
            if response:
                print("Плата →", response)

    except serial.SerialException as e:
        print(f"Ошибка порта: {e}", file=sys.stderr)
        print("Проверьте:")
        print("  • правильно ли указан порт")
        print("  • не открыт ли порт в другой программе (Thonny, PuTTY и т.д.)")
        sys.exit(1)

    except KeyboardInterrupt:
        print("\nПрервано пользователем")

    finally:
        if "ser" in locals() and ser.is_open:
            ser.close()
            print("Порт закрыт")


if __name__ == "__main__":
    main()

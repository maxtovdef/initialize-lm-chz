import requests
from requests.auth import HTTPBasicAuth
import json
import sys
import getpass

def initialize_lm_chz():
    """
    Инициализация локального модуля LM ЧЗ через API
    """
    print("=" * 50)
    print("ИНИЦИАЛИЗАЦИЯ ЛМ ЧЗ")
    print("=" * 50)

    # Настройки подключения
    URL = "http://localhost:5995/api/v1/init"

    # Безопасный ввод учетных данных
    print("\nВведите учетные данные для подключения к сервису:")
    username = input("Имя пользователя: ")

    # Используем getpass для скрытого ввода пароля
    try:
        password = getpass.getpass("Пароль: ")
    except:
        # fallback если getpass недоступен
        password = input("Пароль: ")

    # Выбор метода аутентификации
    print("\nВыберите метод аутентификации:")
    print("1. Токен (из личного кабинета Честного знака)")
    print("2. Ключ активации")
    auth_choice = input("Ваш выбор (1 или 2): ").strip()

    if auth_choice == "1":
        token = input("Введите ваш токен: ").strip()
        auth_data = {"token": token}
    elif auth_choice == "2":
        activation_key = input("Введите ключ активации: ").strip()
        auth_data = {"activationKey": activation_key}
    else:
        print("[ОШИБКА] Неверный выбор. Выход.")
        return False

    # Опциональные параметры (из документации)
    print("\nОпциональные параметры (оставьте пустым для пропуска):")
    kpp = input("КПП (если требуется): ").strip()
    fias_id = input("ИД FIAS (если требуется): ").strip()
    enable_grey_list = input("Включить серый список? (y/N): ").strip().lower()
    clear_sold = input("Очистить проданные товары? (y/N): ").strip().lower()
    clear_tokens = input("Очистить токены? (y/N): ").strip().lower()

    # Добавляем опциональные параметры только если они указаны
    if kpp:
        auth_data["kpp"] = kpp
    if fias_id:
        auth_data["fiasId"] = fias_id
    if enable_grey_list == 'y':
        auth_data["enableGreyList"] = True
    if clear_sold == 'y':
        auth_data["clearSold"] = True
    if clear_tokens == 'y':
        auth_data["clearTokens"] = True

    try:
        # Отправляем запрос инициализации
        print("\nОтправка запроса инициализации...")
        response = requests.post(
            URL,
            auth=HTTPBasicAuth(username, password),
            headers={"Accept": "application/json"},
            json=auth_data,
            timeout=30
        )

        # Обрабатываем ответ
        if response.status_code == 200:
            result = response.json()
            status = result.get("status", "неизвестно")

            if status == "ready":
                print("[УСПЕХ] Инициализация завершена успешно!")
                print(f"Статус: {status}")
                if "message" in result:
                    print(f"Сообщение: {result['message']}")
                return True
            else:
                print(f"[ОШИБКА] Инициализация не удалась. Статус: {status}")
                if "message" in result:
                    print(f"Сообщение: {result['message']}")
                # Выводим дополнительную отладочную информацию
                for key, value in result.items():
                    if key not in ["status", "message"]:
                        print(f"  {key}: {value}")
                return False
        else:
            print(f"[ОШИБКА] Запрос завершился с кодом HTTP {response.status_code}")
            try:
                error_detail = response.json()
                print(f"Ответ сервера: {json.dumps(error_detail, indent=2, ensure_ascii=False)}")
            except:
                print(f"Текст ответа: {response.text}")
            return False

    except requests.exceptions.ConnectionError:
        print("[ОШИБКА] Не удалось подключиться к сервису. Убедитесь, что он запущен на localhost:5995")
        return False
    except requests.exceptions.Timeout:
        print("[ОШИБКА] Превышено время ожидания запроса (30 секунд)")
        return False
    except Exception as e:
        print(f"[ОШИБКА] Непредвиденная ошибка: {str(e)}")
        return False

def check_status():
    """
    Проверка текущего статуса модуля LM ЧЗ
    """
    URL = "http://localhost:5995/api/v1/status"

    print("\nПроверка текущего статуса...")
    print("Введите учетные данные:")
    username = input("Имя пользователя: ")
    try:
        password = getpass.getpass("Пароль: ")
    except:
        password = input("Пароль: ")

    try:
        response = requests.get(
            URL,
            auth=HTTPBasicAuth(username, password),
            headers={"Accept": "application/json"},
            timeout=10
        )

        if response.status_code == 200:
            result = response.json()
            print("\n[ТЕКУЩИЙ СТАТУС]")
            print(json.dumps(result, indent=2, ensure_ascii=False))

            status = result.get("status", "неизвестно")
            if status == "ready":
                print("\n[СТАТУС СЕРВИСА: ГОТОВ]")
            elif status == "not_configured":
                print("\n[СТАТУС СЕРВИСА: НЕ НАСТРОЕН] - Требуется инициализация")
            elif status == "initialization":
                print("\n[СТАТУС СЕРВИСА: ИНИЦИАЛИЗАЦИЯ В ПРОЦЕССЕ]")
            else:
                print(f"\n[СТАТУС СЕРВИСА: {status.upper()}]")

            return result
        else:
            print(f"[ОШИБКА] Проверка статуса не удалась: {response.status_code}")
            print(response.text)
            return None

    except Exception as e:
        print(f"[ОШИБКА] Ошибка при проверке статуса: {str(e)}")
        return None

if __name__ == "__main__":
    # Сначала проверяем текущий статус
    print("\n1. Проверка текущего статуса сервиса...")
    check_status()

    # Спрашиваем, хочет ли пользователь продолжить с инициализацией
    proceed = input("\nПродолжить с инициализацией? (y/N): ").strip().lower()
    if proceed == 'y':
        print("\n2. Выполнение инициализации...")
        success = initialize_lm_chz()

        if success:
            print("\n3. Проверка результата инициализации...")
            check_status()
        else:
            print("\nИнициализация завершилась ошибкой. Проверьте сообщения выше.")
            sys.exit(1)
    else:
        print("Инициализация отменена пользователем.")
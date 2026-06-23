"""HTTP сервисы для получения погоды и курсов валют.

Внимание: внешний HTTP-код использует синхронную библиотеку `requests`.
Чтобы не блокировать asyncio loop, мы оставляем синхронные реализации
и предоставляем асинхронные обёртки, которые выполняют вызовы в пуле потоков
через `asyncio.to_thread`.
"""

import asyncio
import requests
from config import OPENWEATHER_API_KEY


def _get_weather_sync(city: str) -> str:
    """Синхронный запрос к OpenWeatherMap API и формирование строки-ответа."""
    if not OPENWEATHER_API_KEY:
        raise RuntimeError('OPENWEATHER_API_KEY not set in .env')

    url = 'http://api.openweathermap.org/data/2.5/weather'
    params = {
        'q': city,
        'units': 'metric',
        'appid': OPENWEATHER_API_KEY,
        'lang': 'ru'
    }

    try:
        resp = requests.get(url, params=params, timeout=10)
        resp.raise_for_status()
        data = resp.json()

        temp = data.get('main', {}).get('temp')
        humidity = data.get('main', {}).get('humidity')
        wind_speed = data.get('wind', {}).get('speed')
        desc = None
        weather = data.get('weather')
        if weather and isinstance(weather, list) and len(weather) > 0:
            desc = weather[0].get('description')

        if temp is None or desc is None:
            raise RuntimeError('Неполный ответ от OpenWeather API')

        # Формируем читаемый отчёт
        parts = [f"Погода в {city}:", f"Температура: {temp}°C", f"{desc.capitalize()}"]
        if humidity is not None:
            parts.append(f"Влажность: {humidity}%")
        if wind_speed is not None:
            parts.append(f"Ветер: {wind_speed} м/с")

        return '\n'.join(parts)

    except requests.RequestException as e:

        raise RuntimeError(f'Ошибка соединения с OpenWeather API: {e}')
    except ValueError as e:

        raise RuntimeError(f'Неправильный ответ от OpenWeather API: {e}')


def _get_rates_sync() -> str:
    """Синхронный запрос к бесплатному API для получения курсов USD/EUR/RUB -> KZT.

    Возвращает отформатированную строку с курсами. Поднимает RuntimeError при ошибках.
    """
    bases = ('USD', 'EUR', 'RUB')
    target = 'KZT'
    base_url = 'https://open.er-api.com/v6/latest'
    lines = []

    try:
        for base in bases:
            url = f"{base_url}/{base}"
            resp = requests.get(url, timeout=10)
            resp.raise_for_status()
            data = resp.json()
            if data.get('result') != 'success':
                raise RuntimeError(f"API ответ не успешен для {base}: {data.get('error-type')}")

            rate = data.get('rates', {}).get(target)
            if rate is None:
                raise RuntimeError(f'Курс для {base} не найден в ответе API')

            # Выбор эмодзи для валют
            emoji = '💵' if base == 'USD' else ('💶' if base == 'EUR' else '🇷🇺')
            lines.append(f"{emoji} 1 {base} → {rate:,.2f} {target}")

        return '\n'.join(lines)

    except requests.RequestException as e:
        raise RuntimeError(f'Ошибка при запросе курсов валют: {e}')
    except ValueError as e:
        raise RuntimeError(f'Некорректный ответ API курсов: {e}')


async def get_weather_async(city: str) -> str:
    """Асинхронная обёртка для получения погоды (выполняет sync вызов в threadpool)."""
    return await asyncio.to_thread(_get_weather_sync, city)


async def get_rates_async() -> str:
    """Асинхронная обёртка для получения курсов (выполняет sync вызов в threadpool)."""
    return await asyncio.to_thread(_get_rates_sync)


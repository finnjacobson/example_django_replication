import os
import json
import logging
import warnings
from datetime import datetime, UTC

# 1) Django сначала настраиваем, потом импортируем settings/модели
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "core.settings")
import django
django.setup()

from django.conf import settings
from django.db import close_old_connections
from django.utils.timezone import now

import paho.mqtt.client as mqtt
from urllib3.exceptions import InsecureRequestWarning
from exchangelib.errors import UnauthorizedError, ErrorServerBusy, MultipleObjectsReturned, DoesNotExist
from exchangelib.protocol import BaseProtocol, NoVerifyHTTPAdapter

from core.models import Mqtt_Log  # импорт после django.setup()

# 2) Предупреждения TLS и отключение verify в exchangelib (как у тебя)
warnings.simplefilter("ignore", InsecureRequestWarning)
BaseProtocol.HTTP_ADAPTER_CLS = NoVerifyHTTPAdapter

logger = logging.getLogger("my_mqtt")

mqtt_host = settings.MQTT_HOST
mqtt_user = settings.MQTT_USER
mqtt_pass = settings.MQTT_PASS

def _to_dt(ts):
    """ts может быть сек или мс; вернём aware UTC datetime."""
    if ts is None:
        return None
    try:
        ts = float(ts)
        if ts > 1e12:  # миллисекунды
            ts = ts / 1000.0
        return datetime.fromtimestamp(ts, UTC)
    except Exception as e:
        logger.warning(f"Invalid timestamp: {ts} | {e}")
        return None

# 3) Коллбеки MQTT (оставляем старую сигнатуру, включим совместимость API v1)
def on_connect(client, userdata, flags, rc):
    logger.info(f"Connected to MQTT with code={rc}")
    client.subscribe("#")

def on_disconnect(client, userdata, rc):
    logger.warning(f"Disconnected from MQTT broker. Code: {rc}")

def on_message(client, userdata, msg):
    # защищаемся от «застывших» коннектов к БД
    close_old_connections()
    try:
        payload = msg.payload.decode(errors="replace")
        logger.debug(f"{now()} | Topic: {msg.topic} | Data: {payload}")

        try:
            parsed = json.loads(payload)
        except json.JSONDecodeError:
            parsed = None

        condition = parsed.get("conditionContent") if parsed else None
        raw_timestamp = parsed.get("currentTimestamp") if parsed else None
        device_name = parsed.get("deviceName") if parsed else None

        dt = _to_dt(raw_timestamp)

        if isinstance(condition, list):
            for beacon in condition:
                Mqtt_Log.objects.create(
                    topic=msg.topic,
                    raw_data=payload,
                    parsed_data=parsed,
                    timestamp=dt,
                    raw_timestamp=raw_timestamp,
                    phone=device_name,
                    beacon=beacon,
                )
        else:
            Mqtt_Log.objects.create(
                topic=msg.topic,
                raw_data=payload,
                parsed_data=parsed,
                timestamp=dt,
                raw_timestamp=raw_timestamp,
                phone=device_name,
                beacon=None,
            )

    except Exception as e:
        logger.error(f"Unhandled error in on_message: {e}", exc_info=True)

# 4) Клиент MQTT: фикс для paho-mqtt v2 — включаем API v1, чтобы не менять сигнатуры
client = mqtt.Client(
    protocol=mqtt.MQTTv311,
    callback_api_version=mqtt.CallbackAPIVersion.VERSION1,
)

if mqtt_user:
    client.username_pw_set(mqtt_user, mqtt_pass)

client.on_connect = on_connect
client.on_message = on_message
client.on_disconnect = on_disconnect

# чуть устойчивости к разрывам
client.reconnect_delay_set(min_delay=1, max_delay=30)

client.connect(mqtt_host, 1883, 60)
client.loop_forever()

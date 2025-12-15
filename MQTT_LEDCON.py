from influxdb import InfluxDBClient
import paho.mqtt.client as mqtt
import time

# ===============================
# InfluxDB 설정 (v1.x)
# ===============================
dbClient = InfluxDBClient(
    host='localhost',
    port=8086,
    username='esptester',
    password='1234',
    database='dbData'
)

# ===============================
# MQTT 설정
# ===============================
MQTT_BROKER = 'localhost'
MQTT_PORT = 1883

TOPIC_LED_STATE = 'state/led/1'
TOPIC_HEARTBEAT = 'status/esp32/led1'

DEVICE_NAME = 'led1'

# ===============================
# MQTT 콜백
# ===============================
def on_connect(client, userdata, flags, rc):
    print('MQTT connected with result code : ' + str(rc))
    client.subscribe([
        (TOPIC_LED_STATE, 1),
        (TOPIC_HEARTBEAT, 0)
    ])

def on_message(client, userdata, msg):
    topic = msg.topic
    payload = msg.payload.decode()
    now = int(time.time())

    print(f'{topic} : {payload}')

    json_body = []

    # ---------------------------
    # ESP32 Heartbeat
    # ---------------------------
    if topic == TOPIC_HEARTBEAT:
        data_point = {
            'measurement': 'esp32_status',
            'tags': {
                'device': DEVICE_NAME
            },
            'fields': {
                'alive': 1
            },
            'time': now
        }
        json_body.append(data_point)

    # ---------------------------
    # LED 상태
    # ---------------------------
    elif topic == TOPIC_LED_STATE:
        data_point = {
            'measurement': 'esp32_status',
            'tags': {
                'device': DEVICE_NAME
            },
            'fields': {
                'led_state': payload
            },
            'time': now
        }
        json_body.append(data_point)

    if json_body:
        dbClient.write_points(json_body)

# ===============================
# MQTT 클라이언트 실행
# ===============================
client = mqtt.Client(client_id='mqtt_to_influx_led1')
client.username_pw_set(username='ship', password='1234')
client.on_connect = on_connect
client.on_message = on_message

client.connect(MQTT_BROKER, MQTT_PORT, 60)
client.loop_forever()

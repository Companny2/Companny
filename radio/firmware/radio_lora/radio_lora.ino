/*
  ============================================================================
   RADIO HÍBRIDA ESP32 + LoRa (REYAX RYLR998)
  ============================================================================
   Cada estación = 1 ESP32 + 1 RYLR998. Tu celular se conecta al WiFi que
   crea el ESP32 y usa un chat en http://192.168.4.1

   - CERCA  (ESP-NOW, ~100-200 m): texto, notas de voz y fotos.
   - LEJOS  (LoRa, varios km):     texto y SOS.
   - El cambio entre CERCA y LEJOS es automático.
   - Al abrir la página aparece un MENÚ:
       · Modo SIN internet: solo radio entre las estaciones.
       · Modo CON internet: la radio se conecta a una red WiFi (elegida desde
         el celular) y publica todo en www.panarepara.com/radio mediante MQTT.
     El modo y la red quedan guardados; se puede cambiar sin perder datos.

   Arduino IDE: placa "ESP32 Dev Module", núcleo ESP32 3.x
   Librerías: "PubSubClient" y "DHT sensor library" (Adafruit)
  ============================================================================
*/

// ---------------------------------------------------------------------------
// 1) CONFIGURACIÓN
// ---------------------------------------------------------------------------
#define EQUIPO   1          // 1 en una placa, 2 en la otra

// WiFi que crea la placa para tu celular
const char* CLAVE_AP = "radio1234";        // mínimo 8 caracteres
#define CANAL_WIFI 1                       // canal inicial; luego se ajusta solo
#define PREFERIR_LORA 1                    // 1 = texto, SOS y sensores SIEMPRE por LoRa (ESP-NOW solo fotos/voz y respaldo)

// Modo CON internet (la red WiFi se elige desde el menú del celular)
const char* MQTT_HOST    = "broker.emqx.io";   // servidor MQTT público (funciona también en Brave)
const int   MQTT_PORT    = 1883;
const char* TOPIC_PREFIX = "panarepara-radio-acbdcce2";  // prefijo MQTT único (igual en la web)

// LoRa (RYLR998): debe ser igual en las dos placas
#define LORA_RX_PIN  16                    // RX2 del ESP32 <- TXD del RYLR998
#define LORA_TX_PIN  17                    // TX2 del ESP32 -> RXD del RYLR998
#define LORA_BAUD    115200
#define LORA_RED     18                    // NETWORKID (0-15 o 18)
#define LORA_BANDA   "915000000"           // Hz (verifica la banda permitida en tu país)
#define LORA_PARAM   "9,7,1,12"            // SF9, 125 kHz, CR 4/5, preámbulo 12
#define LORA_CLAVE   "4F7A21C9"            // cifrado: 8 dígitos hex, igual en ambas

#define LED_PIN   2                        // LED azul de la placa
#define BOTON_SOS 0                         // botón BOOT: pulsación de 2 s = SOS; toque corto = callar la alarma
#define USAR_BUZZER    0                    // 1 = esta estación tiene buzzer (+ -> D25, - -> GND)
#define BUZZER_PIN     25                   // D25 (GPIO25)
#define BUZZER_PASIVO  0                    // 0 = buzzer ACTIVO (suena con solo darle voltaje); 1 = pasivo (necesita tono)

// Sensor de temperatura y humedad DHT11
#define USAR_DHT       1                    // 1 = esta estación tiene DHT11, 0 = no
#define DHT_PIN        4                    // DAT del DHT11 -> D4 (GPIO4)
#define DHT_TIPO       DHT11
#define CLIMA_CADA_MS  2000                 // leer sensores (y actualizar la web) cada 2 s
#define LORA_CLIMA_MS  4000                 // enviar los sensores a la otra radio por LoRa cada 4 s (2000 = cada 2 s)
#define HIST_CADA_MS   30000                // un punto del historial del celular cada 30 s

// Sensor de gas MQ (salida analógica AO con divisor de voltaje 5 V -> 3.3 V)
#define USAR_GAS       1                    // 1 = esta estación tiene sensor MQ, 0 = no
#define GAS_PIN        34                   // punto medio del divisor -> D34 (GPIO34)
#define GAS_ALARMA     40                   // % SOBRE el aire limpio a partir del cual se envía SOS
#define GAS_CALENTAR_MS 60000               // el sensor necesita ~1 min para calentarse

// Sensor de llama (infrarrojo, módulo LM393 de 4 pines: AO, G, +, DO). Funciona a 3.3 V.
#define USAR_FUEGO      1                   // 1 = esta estación tiene sensor de llama, 0 = no
#define FUEGO_AO        35                  // AO -> D35 (GPIO35): intensidad de la llama
#define FUEGO_DO        27                  // DO -> D27 (GPIO27): detección (umbral del tornillo azul)
#define FUEGO_ACTIVO_BAJO 1                 // (ya no se usa: el nivel de reposo de DO se detecta solo al encender)
#define FUEGO_MIN_AO    15                  // % mínimo de AO (sobre su reposo) para confirmar la llama
#define FUEGO_USAR_AO   1                   // 1 = AO conectado (intensidad en %); 0 = solo DO (0 % / 100 %)

// Sensor de nivel de agua (Keyestudio, pines S, +, -). Se alimenta desde un pin del ESP32
// solo al medir, para que las pistas no se corroan por electrólisis.
#define USAR_AGUA       1                   // 1 = esta estación tiene sensor de agua, 0 = no
#define AGUA_PIN        32                  // S -> D32 (GPIO32): nivel
#define AGUA_VCC        33                  // + -> D33 (GPIO33): alimentación encendida solo al medir
#define TEMP_AJUSTE     0.0                 // corrección fija de temperatura en °C (ej. -1.5 si marca de más)
#define AGUA_ALARMA     50                  // % de nivel a partir del cual se envía SOS

// Sensor de presión BME280 / BMP280 (I2C): VIN -> 3V3, GND, SCL -> D22, SDA -> D21.
// Se detecta solo cuál es: BME280 (presión, temperatura y humedad) o BMP280 (presión y temperatura).
#define USAR_PRESION    1                   // 1 = esta estación tiene BME280/BMP280, 0 = no
#define HIST_N         120                  // historial para la gráfica: 120 puntos = 1 hora

// Distancia aproximada a partir de la señal (RSSI), modelo log-distancia:
//   distancia = 10 ^ ((RSSI_a_1m - RSSI) / (10 * N))
#define RSSI_1M_LORA   -20                  // RSSI LoRa medido a 1 m (se puede calibrar)
#define RSSI_1M_ESP    -40                  // RSSI ESP-NOW medido a 1 m (se puede calibrar)
#define N_TRAYECTO     2.7                  // 2.0 campo abierto · 2.7 mixto · 3.5 con edificios

// ---------------------------------------------------------------------------
// 2) LIBRERÍAS
// ---------------------------------------------------------------------------
#include <WiFi.h>
#include <WiFiClientSecure.h>
#include <esp_now.h>
#include <esp_wifi.h>
#include <WebServer.h>
#include <DNSServer.h>
#include <LittleFS.h>
#include <vector>
#include "pagina.h"                        // la página del chat (HTML)
#if USAR_PRESION
#include <Wire.h>
#include <esp_log.h>
#endif
#if USAR_DHT
#include <DHT.h>                            // librería "DHT sensor library" (Adafruit)
#endif
#include <PubSubClient.h>                   // MQTT (modo con internet)
#include <Preferences.h>                    // memoria permanente (modo y red WiFi)

// ---------------------------------------------------------------------------
// 3) CONSTANTES Y TIPOS
// ---------------------------------------------------------------------------
const uint8_t OTRO = (EQUIPO == 1) ? 2 : 1;   // dirección LoRa de la otra placa
const uint8_t BCAST[6] = {0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF};

#define MAX_MSGS        40       // mensajes guardados en memoria
#define MAX_TEXTO       180      // bytes por mensaje de texto
#define MAX_ARCHIVO     400000   // tamaño máximo de foto / nota de voz
#define CHUNK           236      // bytes de archivo por paquete ESP-NOW
#define CERCA_MS        8000     // sin noticias ESP-NOW en 8 s = lejos
#define LORA_VIVO_MS    75000    // sin noticias LoRa en 75 s = sin enlace

enum Tipo   : uint8_t { TEXTO = 0, SOS = 1, AUDIO = 2, FOTO = 3 };
enum Estado : uint8_t { ENVIANDO = 0, ENTREGADO = 1, FALLIDO = 2, RECIBIDO = 3 };

// Clima (DHT11): lectura propia y la recibida de la otra estación
struct Clima { bool okTH = false, okGas = false, okF = false, fuego = false, okW = false, okP = false; float t = 0, h = 0, g = 0, f = 0, w = 0, p = 0; uint32_t cuando = 0; };
// Historial de lecturas para la gráfica (memoria circular)
struct Punto { float t, h, g, f, w, p; bool okTH, okGas, okF, okW, okP; uint32_t ms; };
struct Hist { Punto p[HIST_N]; uint16_t n = 0, ini = 0; };

struct Msg {
  uint16_t id;        // número del mensaje (lo pone quien lo envía)
  uint8_t  de;        // equipo que lo escribió (0 = página web)
  bool     mio;       // true si salió de esta placa
  uint8_t  tipo;      // TEXTO, SOS, AUDIO, FOTO
  uint8_t  estado;    // ENVIANDO, ENTREGADO...
  char     via;       // 'E' ESP-NOW, 'L' LoRa, '-' aún no
  int16_t  rssi;      // señal con la que llegó
  uint8_t  progreso;  // % de envío de archivos
  String   texto;     // texto, o ruta del archivo
  uint32_t ts;        // hora real (epoch) si la base tiene internet; 0 si no se conoce
};
std::vector<Msg> msgs;
uint32_t version = 1;          // cambia cada vez que algo cambia (para la web)

// Mensajes de texto esperando confirmación
struct Pendiente {
  uint16_t id; uint8_t tipo; String texto;
  char via; uint8_t intentos; uint32_t t;
  bool otraVia;       // ya se probó la vía alternativa
};
std::vector<Pendiente> pendientes;

// ---------------------------------------------------------------------------
// 4) VARIABLES GLOBALES
// ---------------------------------------------------------------------------
WebServer server(80);
DNSServer dns;
HardwareSerial& lora = Serial2;

uint16_t siguienteId = 1;
uint32_t ultimoEspNow = 0, ultimoLora = 0;
int espRssi = 0, loraRssi = 0, loraSnr = 0;
bool loraOk = false;
uint8_t sosDe = 0;             // equipo que mandó SOS sin atender (0 = ninguno)
uint32_t sosHasta = 0;

// Cola de recepción ESP-NOW (el callback solo copia, el loop procesa)
struct RxEsp { uint8_t d[250]; int len; int rssi; };
QueueHandle_t colaEsp;

// LoRa: cola de envíos (el módulo atiende un comando a la vez)
std::vector<String> colaLora;
bool loraOcupado = false;
uint32_t loraDesde = 0;
String lineaLora;

WiFiClient net;
WiFiClientSecure netTls;                       // respaldo: MQTT cifrado en el puerto 8883
PubSubClient mqtt(net);
uint8_t wifiRazon = 0;                         // último motivo de desconexión del router
String webDiag = "";                           // por qué no conecta con la web (se ve en el menú)
// Motivo de desconexión del WiFi en palabras (códigos de ESP-IDF)
String razonWifi(uint8_t r) {
  switch (r) {
    case 0: return "";
    case 2: case 15: case 202: case 204: return "clave incorrecta";
    case 201: return "no se encuentra la red (¿es de 5 GHz o está lejos?)";
    case 210: case 211: return "la seguridad de la red no es compatible";
    case 212: return "señal muy débil";
    case 203: case 205: return "el router rechazó la conexión";
    default: return "desconectado (código " + String(r) + ")";
  }
}
String T(const char* s) { return String(TOPIC_PREFIX) + "/" + s; }
// ---- Buzzer: SOS recibido = pitido intermitente 30 s (toque corto en BOOT lo calla);
// mensaje recibido = 1 pitido; SOS enviado = 3 pitidos ----
uint32_t buzAlarmaHasta = 0;   // hasta cuándo suena la alarma intermitente
uint8_t buzPitidos = 0;        // pitidos cortos pendientes
void buzzer(bool on) {
#if USAR_BUZZER
#if BUZZER_PASIVO
  ledcWriteTone(BUZZER_PIN, on ? 2700 : 0);
#else
  digitalWrite(BUZZER_PIN, on ? HIGH : LOW);
#endif
#endif
}
void pitar(uint8_t n) { if (buzPitidos < 6) buzPitidos += n; }
void alarmaBuzzer(uint32_t ms) { buzAlarmaHasta = millis() + ms; }
void callarBuzzer() { buzAlarmaHasta = 0; buzPitidos = 0; buzzer(false); }
void buzzerLoop() {
#if USAR_BUZZER
  static uint32_t t0 = 0; static bool on = false;
  uint32_t ahora = millis();
  if (buzAlarmaHasta && (int32_t)(ahora - buzAlarmaHasta) < 0) {   // alarma: 200 ms sí / 300 ms no
    bool debe = (ahora % 500) < 200;
    if (debe != on) { on = debe; buzzer(on); }
    return;
  }
  if (buzAlarmaHasta) { buzAlarmaHasta = 0; on = false; buzzer(false); }
  if (on && ahora - t0 >= 90) { on = false; buzzer(false); t0 = ahora; }
  else if (!on && buzPitidos && ahora - t0 >= 120) { on = true; buzzer(true); buzPitidos--; t0 = ahora; }
#endif
}

// Modo de funcionamiento (se guarda en la memoria permanente)
Preferences prefs;
bool modoOnline = false;                       // false = sin internet, true = con internet
String redSsid, redClave;                      // red WiFi elegida en el menú
uint8_t canalActual = CANAL_WIFI;
bool online() { return modoOnline && WiFi.status() == WL_CONNECTED; }

bool cerca() { return ultimoEspNow && millis() - ultimoEspNow < CERCA_MS; }
bool loraVivo() { return ultimoLora && millis() - ultimoLora < LORA_VIVO_MS; }

Clima climaYo, climaOtro;
bool climaVigente(const Clima& c) { return (c.okTH || c.okGas || c.okF || c.okW || c.okP) && millis() - c.cuando < 180000; }  // 3 min
Hist histYo, histOtro;
void agregarHist(Hist& hs, const Clima& c) {
  if (hs.n && millis() - hs.p[(hs.ini + hs.n - 1) % HIST_N].ms < HIST_CADA_MS - 1000) return;   // 1 punto cada 30 s
  uint16_t i;
  if (hs.n < HIST_N) { i = (hs.ini + hs.n) % HIST_N; hs.n++; }
  else { i = hs.ini; hs.ini = (hs.ini + 1) % HIST_N; }      // lleno: reemplaza el más viejo
  hs.p[i] = {c.t, c.h, c.g, c.f, c.w, c.p, c.okTH, c.okGas, c.okF, c.okW, c.okP, millis()};
}
// [[segundos atrás, temp, hum, gas], ...]
String histJson(const Hist& hs) {
  String j = "[";
  for (uint16_t k = 0; k < hs.n; k++) {
    const Punto& p = hs.p[(hs.ini + k) % HIST_N];
    if (k) j += ",";
    j += "[" + String((millis() - p.ms) / 1000) + "," + (p.okTH ? String(p.t, 1) : String("null")) + "," +
         (p.okTH ? String(p.h, 0) : String("null")) + "," + (p.okGas ? String(p.g, 0) : String("null")) + "," +
         (p.okF ? String(p.f, 0) : String("null")) + "," + (p.okW ? String(p.w, 0) : String("null")) + "," +
         (p.okP ? String(p.p, 1) : String("null")) + "]";
  }
  return j + "]";
}
// RSSI promediado (suaviza saltos de la señal)
float espProm = 0, loraProm = 0;
void promediar(float& prom, int nuevo) { prom = (prom == 0) ? nuevo : prom * 0.7f + nuevo * 0.3f; }
// Distancia aproximada en metros; -1 si no hay enlace. via: 'E' ESP-NOW, 'L' LoRa
float distanciaM(char& via) {
  float rssi, ref;
  if (cerca())         { via = 'E'; rssi = espProm;  ref = RSSI_1M_ESP; }
  else if (loraVivo()) { via = 'L'; rssi = loraProm; ref = RSSI_1M_LORA; }
  else { via = '-'; return -1; }
  float d = powf(10.0f, (ref - rssi) / (10.0f * N_TRAYECTO));
  return d < 1 ? 1 : d;
}
String distJson() {
  char via; float d = distanciaM(via);
  if (d < 0) return "null";
  return "{\"m\":" + String(d, 0) + ",\"via\":\"" + String(via) + "\"}";
}
String climaJson(const Clima& c) {
  if (!climaVigente(c)) return "null";
  String j = "{\"t\":" + (c.okTH ? String(c.t, 1) : String("null")) +
             ",\"h\":" + (c.okTH ? String(c.h, 0) : String("null")) +
             ",\"g\":" + (c.okGas ? String(c.g, 0) : String("null")) +
             ",\"f\":" + (c.okF ? String(c.f, 0) : String("null")) + ",\"fa\":" + (c.fuego ? "true" : "false") +
             ",\"w\":" + (c.okW ? String(c.w, 0) : String("null")) +
             ",\"p\":" + (c.okP ? String(c.p, 1) : String("null")) + "}";
  return j;
}
#if USAR_DHT
DHT dht(DHT_PIN, DHT_TIPO);
#endif
#if USAR_PRESION
// ---- Sensor de presión: controlador propio (no depende de librerías ni del chip ID) ----
// Funciona con BMP280 (ID 0x56/0x57/0x58), BME280 (0x60) y BMP180/BMP085 (0x55).
// Prueba 0x76 y 0x77, y también SDA/SCL invertidos. Si no lo encuentra, reintenta cada 10 s.
uint8_t tipoBaro = 0;                          // 0 = no encontrado, 1 = BME280, 2 = BMP280, 3 = BMP180
uint8_t baroDir = 0;
String baroDiag = "buscando sensor...";        // se muestra en la web si no hay datos de presión
uint16_t bT1, bP1; int16_t bT2, bT3, bP2, bP3, bP4, bP5, bP6, bP7, bP8, bP9;
uint8_t bH1, bH3; int16_t bH2, bH4, bH5; int8_t bH6;
int16_t c180[11];                              // BMP180: AC1..AC6, B1, B2, MB, MC, MD
bool i2cHay(uint8_t a) { Wire.beginTransmission(a); return Wire.endTransmission() == 0; }
bool i2cLeer(uint8_t reg, uint8_t* b, uint8_t n) {
  Wire.beginTransmission(baroDir); Wire.write(reg);
  if (Wire.endTransmission(false) != 0) return false;
  if (Wire.requestFrom(baroDir, n) != n) return false;
  for (uint8_t i = 0; i < n; i++) b[i] = Wire.read();
  return true;
}
void i2cEscribir(uint8_t reg, uint8_t v) { Wire.beginTransmission(baroDir); Wire.write(reg); Wire.write(v); Wire.endTransmission(); }
bool baroIniciar() {
  const uint8_t pines[2][2] = {{21, 22}, {22, 21}};
  String vistos = "";
  // ¿Las líneas están bien? Sin nada tirando de ellas, con pull-up deben leerse en HIGH
  Wire.end();
  pinMode(21, INPUT_PULLUP); pinMode(22, INPUT_PULLUP); delay(2);
  bool sdaBajo = digitalRead(21) == LOW, sclBajo = digitalRead(22) == LOW;
  if (sdaBajo || sclBajo) {
    Wire.begin(21, 22);
    baroDiag = String("la línea ") + (sdaBajo ? "SDA (D21)" : "SCL (D22)") + " está pegada a GND: revisa los cables del sensor de presión";
    return false;
  }
  for (int k = 0; k < 2; k++) {
    Wire.end(); Wire.begin(pines[k][0], pines[k][1]); Wire.setClock(100000); Wire.setTimeOut(20);
    for (uint8_t a = 0x76; a <= 0x77; a++) {
      if (!i2cHay(a)) continue;
      baroDir = a;
      uint8_t id = 0, id180 = 0;
      i2cLeer(0xD0, &id, 1);
      Serial.printf("[I2C] 0x%02X responde (SDA=D%d SCL=D%d), chip ID = 0x%02X\n", a, pines[k][0], pines[k][1], id);
      String inv = k ? " · SDA/SCL están cruzados, pero funciona" : "";
      if (id == 0x55) {                          // BMP180 / BMP085
        uint8_t b[22];
        if (!i2cLeer(0xAA, b, 22)) continue;
        for (int i = 0; i < 11; i++) c180[i] = (int16_t)(b[2 * i] << 8 | b[2 * i + 1]);
        tipoBaro = 3; baroDiag = "BMP180 en 0x" + String(a, HEX) + inv;
        return true;
      }
      if (id == 0x56 || id == 0x57 || id == 0x58 || id == 0x60) {
        i2cEscribir(0xE0, 0xB6); delay(20);    // reinicio
        uint8_t b[24];
        if (!i2cLeer(0x88, b, 24)) continue;
        auto u = [&](int i) { return (uint16_t)(b[i] | b[i + 1] << 8); };
        bT1 = u(0); bT2 = u(2); bT3 = u(4); bP1 = u(6); bP2 = u(8); bP3 = u(10); bP4 = u(12);
        bP5 = u(14); bP6 = u(16); bP7 = u(18); bP8 = u(20); bP9 = u(22);
        if (id == 0x60) {
          uint8_t h[7];
          i2cLeer(0xA1, &bH1, 1); i2cLeer(0xE1, h, 7);
          bH2 = (int16_t)(h[0] | h[1] << 8); bH3 = h[2];
          bH4 = ((int8_t)h[3] << 4) | (h[4] & 0x0F); bH5 = ((int8_t)h[5] << 4) | (h[4] >> 4); bH6 = (int8_t)h[6];
          i2cEscribir(0xF2, 0x01);               // humedad x1
        }
        i2cEscribir(0xF5, 0x08);                 // filtro x4
        i2cEscribir(0xF4, 0x57);                 // temp x2, presión x16, modo normal
        tipoBaro = id == 0x60 ? 1 : 2;
        baroDiag = String(id == 0x60 ? "BME280" : "BMP280") + " en 0x" + String(a, HEX) + inv;
        delay(50);
        return true;
      }
      vistos += " chip 0x" + String(id, HEX) + " en 0x" + String(a, HEX) + " (no es BMP/BME)";
    }
  }
  Wire.end(); Wire.begin(21, 22);
  baroDiag = vistos.length() ? "no reconocido:" + vistos
                             : "el sensor no responde: revisa VCC→3V3, GND→GND, SDA→D21, SCL→D22 y la soldadura de los pines";
  return false;
}
// Lee temperatura (°C), presión (hPa) y humedad (% o NAN). Devuelve false si falla.
bool baroLeer(float& t, float& p, float& h) {
  h = NAN;
  if (tipoBaro == 3) {                           // BMP180
    uint8_t b[3];
    i2cEscribir(0xF4, 0x2E); delay(6);
    if (!i2cLeer(0xF6, b, 2)) return false;
    int32_t UT = b[0] << 8 | b[1];
    i2cEscribir(0xF4, 0x34); delay(6);
    if (!i2cLeer(0xF6, b, 3)) return false;
    int32_t UP = ((int32_t)b[0] << 16 | b[1] << 8 | b[2]) >> 8;
    int32_t AC1 = c180[0], AC2 = c180[1], AC3 = c180[2], B1 = c180[6], B2 = c180[7], MC = c180[9], MD = c180[10];
    uint32_t AC4 = (uint16_t)c180[3], AC5 = (uint16_t)c180[4], AC6 = (uint16_t)c180[5];
    int32_t X1 = ((UT - (int32_t)AC6) * (int32_t)AC5) >> 15, X2 = (MC << 11) / (X1 + MD), B5 = X1 + X2;
    t = ((B5 + 8) >> 4) / 10.0f;
    int32_t B6 = B5 - 4000; X1 = (B2 * ((B6 * B6) >> 12)) >> 11; X2 = (AC2 * B6) >> 11;
    int32_t X3 = X1 + X2, B3 = ((AC1 * 4 + X3) + 2) / 4;
    X1 = (AC3 * B6) >> 13; X2 = (B1 * ((B6 * B6) >> 12)) >> 16; X3 = ((X1 + X2) + 2) >> 2;
    uint32_t B4 = (AC4 * (uint32_t)(X3 + 32768)) >> 15, B7 = ((uint32_t)UP - B3) * 50000UL;
    if (B4 == 0) return false;
    int32_t pa = B7 < 0x80000000 ? (B7 * 2) / B4 : (B7 / B4) * 2;
    X1 = (pa >> 8) * (pa >> 8); X1 = (X1 * 3038) >> 16; X2 = (-7357 * pa) >> 16;
    pa += (X1 + X2 + 3791) >> 4;
    p = pa / 100.0f;
    return true;
  }
  uint8_t b[8];
  if (!i2cLeer(0xF7, b, tipoBaro == 1 ? 8 : 6)) return false;
  int32_t aP = (int32_t)b[0] << 12 | b[1] << 4 | b[2] >> 4, aT = (int32_t)b[3] << 12 | b[4] << 4 | b[5] >> 4;
  if (aT == 0x80000 || aP == 0x80000) return false;           // sin medición
  double v1 = (aT / 16384.0 - bT1 / 1024.0) * bT2, v2 = (aT / 131072.0 - bT1 / 8192.0);
  v2 = v2 * v2 * bT3;
  double tf = v1 + v2;
  t = tf / 5120.0;
  v1 = tf / 2.0 - 64000.0; v2 = v1 * v1 * bP6 / 32768.0; v2 += v1 * bP5 * 2.0; v2 = v2 / 4.0 + bP4 * 65536.0;
  v1 = (bP3 * v1 * v1 / 524288.0 + bP2 * v1) / 524288.0; v1 = (1.0 + v1 / 32768.0) * bP1;
  if (v1 == 0) return false;
  double pa = 1048576.0 - aP; pa = (pa - v2 / 4096.0) * 6250.0 / v1;
  v1 = bP9 * pa * pa / 2147483648.0; v2 = pa * bP8 / 32768.0; pa += (v1 + v2 + bP7) / 16.0;
  p = pa / 100.0;
  if (tipoBaro == 1) {
    int32_t aH = b[6] << 8 | b[7];
    double x = tf - 76800.0;
    x = (aH - (bH4 * 64.0 + bH5 / 16384.0 * x)) * (bH2 / 65536.0 * (1.0 + bH6 / 67108864.0 * x * (1.0 + bH3 / 67108864.0 * x)));
    x = x * (1.0 - bH1 * x / 524288.0);
    h = constrain(x, 0, 100);
  }
  return true;
}
#endif

// ---------------------------------------------------------------------------
// 5) LISTA DE MENSAJES
// ---------------------------------------------------------------------------
Msg* buscar(uint8_t de, uint16_t id, bool mio) {
  for (auto& m : msgs)
    if (m.id == id && m.de == de && m.mio == mio) return &m;
  return nullptr;
}

Msg& agregar(const Msg& m) {
  if (msgs.size() >= MAX_MSGS) {                 // lleno: borrar el más viejo
    Msg& v = msgs.front();
    if ((v.tipo == AUDIO || v.tipo == FOTO) && v.texto.length())
      LittleFS.remove(v.texto);
    msgs.erase(msgs.begin());
  }
  msgs.push_back(m);
  time_t ahora = time(nullptr);
  msgs.back().ts = (ahora > 1700000000) ? (uint32_t)ahora : 0;   // hora de internet (solo la base)
  version++;
  return msgs.back();
}

void parpadear(int veces) {
  for (int i = 0; i < veces; i++) {
    digitalWrite(LED_PIN, HIGH); delay(40);
    digitalWrite(LED_PIN, LOW);  delay(40);
  }
}

String limpiar(String s) {                        // sin saltos de línea
  s.replace("\r", " "); s.replace("\n", " ");
  while (s.length() > MAX_TEXTO) s.remove(s.length() - 1);
  return s;
}

// ---------------------------------------------------------------------------
// 6) LoRa (RYLR998 con comandos AT)
// ---------------------------------------------------------------------------
// Envía un comando y espera "+OK" (solo se usa al arrancar)
bool loraComando(const String& cmd, uint32_t espera = 1500) {
  while (lora.available()) lora.read();
  lora.print(cmd + "\r\n");
  uint32_t t0 = millis();
  String l;
  while (millis() - t0 < espera) {
    while (lora.available()) {
      char c = lora.read();
      if (c == '\n') {
        l.trim();
        if (l.startsWith("+OK")) return true;
        if (l.startsWith("+ERR")) { Serial.printf("LoRa %s -> %s\n", cmd.c_str(), l.c_str()); return false; }
        l = "";
      } else l += c;
    }
  }
  return false;
}

void loraIniciar() {
  lora.begin(LORA_BAUD, SERIAL_8N1, LORA_RX_PIN, LORA_TX_PIN);
  delay(200);
  loraOk = loraComando("AT");
  if (!loraOk) {
    Serial.println("!! El RYLR998 no responde: revisa TXD->16, RXD->17, 3V3 y GND");
    return;
  }
  loraComando("AT+ADDRESS=" + String(EQUIPO));
  loraComando("AT+NETWORKID=" + String(LORA_RED));
  loraComando("AT+BAND=" + String(LORA_BANDA));
  loraComando("AT+PARAMETER=" + String(LORA_PARAM));
  loraComando("AT+CPIN=" + String(LORA_CLAVE));
  loraComando("AT+CRFOP=22");                     // potencia máxima (22 dBm)
  Serial.println("LoRa listo");
}

// Encola un envío LoRa a la otra placa
void loraEnviar(const String& datos) {
  if (!loraOk) return;
  colaLora.push_back("AT+SEND=" + String(OTRO) + "," + String(datos.length()) + "," + datos);
}

void procesarTramaTexto(const String& s, char via, int rssi);

// Atiende el módulo: manda lo pendiente y lee lo que llega
void loraLoop() {
  if (!loraOk) return;
  if (!loraOcupado && !colaLora.empty()) {
    lora.print(colaLora.front() + "\r\n");
    colaLora.erase(colaLora.begin());
    loraOcupado = true;
    loraDesde = millis();
  }
  if (loraOcupado && millis() - loraDesde > 5000) loraOcupado = false;  // por si acaso

  while (lora.available()) {
    char c = lora.read();
    if (c != '\n') { if (lineaLora.length() < 300) lineaLora += c; continue; }
    lineaLora.trim();
    if (lineaLora.startsWith("+OK") || lineaLora.startsWith("+ERR")) {
      loraOcupado = false;
    } else if (lineaLora.startsWith("+RCV=")) {
      // Formato: +RCV=<dirección>,<largo>,<datos>,<RSSI>,<SNR>
      int p1 = lineaLora.indexOf(',');
      int p2 = lineaLora.indexOf(',', p1 + 1);
      int largo = lineaLora.substring(p1 + 1, p2).toInt();
      int ini = p2 + 1;
      while (ini < (int)lineaLora.length() && lineaLora[ini] == ' ') ini++;  // por si trae espacios
      String datos = lineaLora.substring(ini, ini + largo);
      String resto = lineaLora.substring(ini + largo + 1);
      int p3 = resto.indexOf(',');
      loraRssi = resto.substring(0, p3).toInt();
      promediar(loraProm, loraRssi);
      loraSnr  = resto.substring(p3 + 1).toInt();
      ultimoLora = millis();
      version++;
      procesarTramaTexto(datos, 'L', loraRssi);
    }
    lineaLora = "";
  }
}

// ---------------------------------------------------------------------------
// 7) ESP-NOW (radio directa entre ESP32)
// ---------------------------------------------------------------------------
void onEspNow(const esp_now_recv_info_t* info, const uint8_t* data, int len) {
  if (len <= 0 || len > 250) return;
  RxEsp r;
  memcpy(r.d, data, len);
  r.len = len;
  r.rssi = info->rx_ctrl ? info->rx_ctrl->rssi : 0;
  xQueueSend(colaEsp, &r, 0);                    // el loop lo procesa
}

void espEnviar(const uint8_t* d, size_t n) { esp_now_send(BCAST, d, n); }
void espEnviarTexto(const String& s) { espEnviar((const uint8_t*)s.c_str(), s.length()); }

// ---------------------------------------------------------------------------
// 8) PROTOCOLO DE TEXTO (igual por ESP-NOW y por LoRa)
//    M,<de>,<id>,<tipo>,<texto>   mensaje
//    K,<de>,<id>                  confirmación ("lo recibí")
//    P,<de>                       "estoy aquí" (latido)
// ---------------------------------------------------------------------------
void enviarPorVia(char via, const String& trama) {
  if (via == 'E') espEnviarTexto(trama);
  else loraEnviar(trama);
}

void publicarMsg(const Msg& m);   // (MQTT, más abajo)

void procesarTramaTexto(const String& s, char via, int rssi) {
  if (s.length() < 3 || s[1] != ',') return;
  char tipoTrama = s[0];
  int c1 = s.indexOf(',', 2);
  uint8_t de = s.substring(2, c1 < 0 ? s.length() : c1).toInt();
  if (de == EQUIPO) return;                       // eco de mí mismo

  if (tipoTrama == 'P') {                         // latido: P,<de>,<canal>,<con internet 0/1>
    int c2 = s.indexOf(',', c1 + 1);
    if (c1 > 0 && c2 > 0) {
      bool otroOnline = s.substring(c2 + 1) == "1";
      // Se sigue el canal de la radio con internet; si ninguna tiene, la Radio 2 sigue a la Radio 1
      if (otroOnline || de < EQUIPO) seguirCanal(s.substring(c1 + 1, c2).toInt(), de);
      if (via == 'L' && !cerca()) pedirLatidoLora();       // responder rápido para reenganchar ESP-NOW
    }
    return;
  }

  if (tipoTrama == 'C') {                         // clima: C,<de>,<temp>,<hum>,<gas>  ("x" = sin dato)
    int c2 = s.indexOf(',', c1 + 1);
    int c3 = s.indexOf(',', c2 + 1);
    if (c1 < 0 || c2 < 0 || c3 < 0) return;
    int c4 = s.indexOf(',', c3 + 1);                // 5.º campo (fuego) opcional
    String ts = s.substring(c1 + 1, c2), hs = s.substring(c2 + 1, c3);
    String gs = c4 < 0 ? s.substring(c3 + 1) : s.substring(c3 + 1, c4);
    int c5 = c4 < 0 ? -1 : s.indexOf(',', c4 + 1);  // 6.º campo (agua) opcional
    String fs = c4 < 0 ? String("x") : c5 < 0 ? s.substring(c4 + 1) : s.substring(c4 + 1, c5);   // "37" o "37!" (! = llama)
    int c6 = c5 < 0 ? -1 : s.indexOf(',', c5 + 1);  // 7.º campo (presión) opcional
    String ws = c5 < 0 ? String("x") : c6 < 0 ? s.substring(c5 + 1) : s.substring(c5 + 1, c6);
    String ps = c6 < 0 ? String("x") : s.substring(c6 + 1);
    climaOtro.okP = (ps != "x");
    climaOtro.p = ps.toFloat();
    climaOtro.okW = (ws != "x");
    climaOtro.w = ws.toFloat();
    climaOtro.okF = (fs != "x");
    climaOtro.f = fs.toFloat();
    climaOtro.fuego = fs.endsWith("!");
    climaOtro.okTH = (ts != "x" && hs != "x");
    climaOtro.t = ts.toFloat();
    climaOtro.h = hs.toFloat();
    climaOtro.okGas = (gs != "x");
    climaOtro.g = gs.toFloat();
    climaOtro.cuando = millis();
    agregarHist(histOtro, climaOtro);
    version++;
    Serial.printf("[CLIMA EQUIPO %d] %s C  %s %%  gas %s %%  llama %s  agua %s  %s hPa  (%s)\n", de, ts.c_str(), hs.c_str(),
                  gs.c_str(), fs.c_str(), ws.c_str(), ps.c_str(), via == 'E' ? "cerca" : "LoRa");
    return;
  }

  int c2 = s.indexOf(',', c1 + 1);
  uint16_t id = s.substring(c1 + 1, c2 < 0 ? s.length() : c2).toInt();

  if (tipoTrama == 'K') {                         // confirmación de algo mío
    for (size_t i = 0; i < pendientes.size(); i++)
      if (pendientes[i].id == id) { pendientes.erase(pendientes.begin() + i); break; }
    Msg* m = buscar(EQUIPO, id, true);
    if (!m) m = buscar(0, id, true);
    if (m && m->estado != ENTREGADO) { m->estado = ENTREGADO; m->via = via; version++; }
    return;
  }

  if (tipoTrama == 'M') {
    int c3 = s.indexOf(',', c2 + 1);
    if (c3 < 0) return;
    uint8_t tipo = s.substring(c2 + 1, c3).toInt();
    String texto = s.substring(c3 + 1);
    // Confirmar SIEMPRE por la misma vía (aunque sea repetido)
    enviarPorVia(via, "K," + String(EQUIPO) + "," + String(id));
    if (buscar(de, id, false)) return;            // repetido: ya lo tengo
    Msg m{id, de, false, tipo, RECIBIDO, via, (int16_t)rssi, 100, texto};
    agregar(m);
    publicarMsg(m);
    Serial.printf("[%s %s] %s\n", via == 'E' ? "CERCA" : "LoRa",
                  tipo == SOS ? "SOS" : "MSG", texto.c_str());
    if (tipo == SOS) { sosDe = de; sosHasta = millis() + 120000; alarmaBuzzer(30000); }
    else pitar(1);
    parpadear(3);
  }
}

// Envía un mensaje de texto o SOS, eligiendo la mejor vía
void enviarMensaje(uint8_t tipo, String texto, uint8_t de = EQUIPO) {
  texto = limpiar(texto);
  if (!texto.length()) return;
  uint16_t id = siguienteId++;
  char via = (PREFERIR_LORA && loraOk) ? 'L' : (cerca() ? 'E' : 'L');   // LoRa es la vía principal
  Msg m{id, de, true, tipo, ENVIANDO, via, 0, 0, texto};
  agregar(m);
  publicarMsg(m);
  String trama = "M," + String(EQUIPO) + "," + String(id) + "," + String(tipo) + "," + texto;
  enviarPorVia(via, trama);
  pendientes.push_back({id, tipo, trama, via, 1, millis()});
  Serial.printf("[ENVIADO por %s] %s\n", via == 'E' ? "CERCA" : "LoRa", texto.c_str());
  if (tipo == SOS) pitar(3);
}

// Reintentos: por ESP-NOW espera 1.5 s (2 intentos); si no hay respuesta,
// pasa a LoRa y espera 9 s (3 intentos). Si nada funciona: "no entregado".
void revisarPendientes() {
  for (size_t i = 0; i < pendientes.size(); i++) {
    Pendiente& p = pendientes[i];
    uint32_t espera = (p.via == 'E') ? 1500 : 9000;
    if (millis() - p.t < espera) continue;

    bool reintentar = true;
    if (p.via == 'E') {
      if (p.intentos < 2 && cerca()) p.intentos++;                               // otra vez cerca
      else if (loraOk && !p.otraVia) { p.via = 'L'; p.intentos = 1; p.otraVia = true; }  // pasar a LoRa
      else reintentar = false;
    } else {
      if (p.intentos < 3) p.intentos++;                                          // otro intento LoRa
      else if (cerca() && !p.otraVia) { p.via = 'E'; p.intentos = 1; p.otraVia = true; } // respaldo cercano
      else reintentar = false;
    }

    Msg* m = buscar(EQUIPO, p.id, true);
    if (!m) m = buscar(0, p.id, true);
    if (!reintentar) {
      if (m) { m->estado = FALLIDO; version++; }
      pendientes.erase(pendientes.begin() + i);
      i--;
      continue;
    }
    enviarPorVia(p.via, p.texto);
    p.t = millis();
    if (m && m->via != p.via) { m->via = p.via; version++; }
  }
}

// ---------------------------------------------------------------------------
// 9) ARCHIVOS (fotos y notas de voz) — solo por ESP-NOW, en trozos
//    f <id:2> <tipo:1> <tamaño:4> <ext>   inicio
//    d <id:2> <n:2> <datos>               trozo número n
//    a <id:2> <siguiente:2>               "ya tengo hasta n-1, mándame n"
// ---------------------------------------------------------------------------
struct Envio {
  bool activo = false; uint16_t id; uint8_t tipo; File f; uint32_t tam;
  uint16_t total, n; uint32_t t; uint16_t fallos; String ext;
} tx;
struct Recibo {
  bool activo = false; uint16_t id; uint8_t de; uint8_t tipo; File f;
  uint32_t tam, escritos; uint16_t siguiente; String ruta; uint32_t t; int rssi;
} rx;

void txMandarTrozo() {
  uint8_t b[250];
  if (tx.n == 0xFFFF) {                            // todavía no aceptó el inicio
    b[0] = 'f'; memcpy(b + 1, &tx.id, 2); b[3] = tx.tipo; memcpy(b + 4, &tx.tam, 4);
    size_t e = tx.ext.length();
    memcpy(b + 8, tx.ext.c_str(), e);
    espEnviar(b, 8 + e);
  } else {
    b[0] = 'd'; memcpy(b + 1, &tx.id, 2); memcpy(b + 3, &tx.n, 2);
    tx.f.seek((uint32_t)tx.n * CHUNK);
    size_t r = tx.f.read(b + 5, CHUNK);
    espEnviar(b, 5 + r);
  }
  tx.t = millis();
}

bool empezarEnvioArchivo(const String& ruta, uint8_t tipo, const String& ext) {
  if (tx.activo || !cerca()) return false;
  tx.f = LittleFS.open(ruta, "r");
  if (!tx.f) return false;
  tx.activo = true; tx.id = siguienteId++; tx.tipo = tipo; tx.tam = tx.f.size();
  tx.total = (tx.tam + CHUNK - 1) / CHUNK; tx.n = 0xFFFF; tx.fallos = 0; tx.ext = ext;
  Msg m{tx.id, EQUIPO, true, tipo, ENVIANDO, 'E', 0, 0, ruta};
  agregar(m);
  publicarMsg(m);
  txMandarTrozo();
  return true;
}

void txTerminar(bool ok) {
  tx.f.close();
  tx.activo = false;
  Msg* m = buscar(EQUIPO, tx.id, true);
  if (m) { m->estado = ok ? ENTREGADO : FALLIDO; m->progreso = ok ? 100 : m->progreso; version++; }
}

void txLoop() {
  if (!tx.activo) return;
  if (millis() - tx.t > 80) {                      // sin respuesta: repetir
    if (++tx.fallos > 60) { txTerminar(false); return; }
    txMandarTrozo();
  }
}

void procesarArchivo(const uint8_t* d, int len, int rssi) {
  if (len < 3) return;
  uint16_t id; memcpy(&id, d + 1, 2);
  if (d[0] == 'a' && tx.activo && id == tx.id && len >= 5) {   // soy el que envía
    uint16_t sig; memcpy(&sig, d + 3, 2);
    tx.fallos = 0;
    if (sig >= tx.total) { txTerminar(true); return; }
    if (tx.n == 0xFFFF || sig > tx.n) {
      tx.n = sig;
      Msg* m = buscar(EQUIPO, tx.id, true);
      uint8_t p = (uint32_t)sig * 100 / tx.total;
      if (m && m->progreso != p) { m->progreso = p; version++; }
    }
    txMandarTrozo();
    return;
  }
  uint8_t r[5] = {'a'};
  if (d[0] == 'f' && len >= 8) {                   // soy el que recibe: inicio
    if (!(rx.activo && rx.id == id)) {
      if (rx.activo) { rx.f.close(); LittleFS.remove(rx.ruta); }
      uint32_t tam; memcpy(&tam, d + 4, 4);
      String ext((const char*)(d + 8), len - 8);
      rx.activo = true; rx.id = id; rx.tipo = d[3]; rx.tam = tam; rx.escritos = 0;
      rx.siguiente = 0; rx.rssi = rssi;
      rx.ruta = "/m/r" + String(id) + "_" + String(millis() % 100000) + "." + ext;
      rx.f = LittleFS.open(rx.ruta, "w");
    }
    rx.t = millis();
    memcpy(r + 1, &id, 2); memcpy(r + 3, &rx.siguiente, 2);
    espEnviar(r, 5);
    return;
  }
  // (si ya terminó y el emisor repite el último trozo, solo se vuelve a confirmar)
  if (d[0] == 'd' && len >= 5 && id == rx.id && (rx.activo || rx.siguiente > 0)) {
    uint16_t n; memcpy(&n, d + 3, 2);
    if (rx.activo && n == rx.siguiente) {
      rx.f.write(d + 5, len - 5);
      rx.escritos += len - 5;
      rx.siguiente++;
    }
    rx.t = millis();
    memcpy(r + 1, &id, 2); memcpy(r + 3, &rx.siguiente, 2);
    espEnviar(r, 5);
    if (rx.activo && rx.escritos >= rx.tam) {      // ¡completo!
      rx.f.close();
      rx.activo = false;
      if (!buscar(OTRO, id, false)) {
        Msg m{id, OTRO, false, rx.tipo, RECIBIDO, 'E', (int16_t)rx.rssi, 100, rx.ruta};
        agregar(m);
        publicarMsg(m);
        parpadear(3);
        Serial.printf("[CERCA] %s recibida (%u bytes)\n", rx.tipo == FOTO ? "Foto" : "Nota de voz", rx.tam);
      }
    }
  }
}

void rxLoop() {                                    // recepción abandonada
  if (rx.activo && millis() - rx.t > 8000) {
    rx.f.close(); LittleFS.remove(rx.ruta); rx.activo = false;
  }
}

// ---------------------------------------------------------------------------
// 10) PÁGINA WEB DEL CELULAR
// ---------------------------------------------------------------------------
String jsonEsc(const String& s) {
  String o; o.reserve(s.length() + 8);
  for (size_t i = 0; i < s.length(); i++) {
    char c = s[i];
    if (c == '"' || c == '\\') { o += '\\'; o += c; }
    else if ((uint8_t)c < 0x20) o += ' ';
    else o += c;
  }
  return o;
}

void apiEstado() {
  String j; j.reserve(4096);
  j = "{\"v\":" + String(version) + ",\"yo\":" + String(EQUIPO) + ",\"otro\":" + String(OTRO);
  j += ",\"cerca\":{\"on\":" + String(cerca() ? "true" : "false") + ",\"rssi\":" + String(espRssi) + "}";
  j += ",\"lora\":{\"ok\":" + String(loraOk ? "true" : "false") + ",\"on\":" + String(loraVivo() ? "true" : "false") +
       ",\"rssi\":" + String(loraRssi) + ",\"snr\":" + String(loraSnr) + "}";
  j += ",\"ocupado\":" + String(tx.activo ? "true" : "false");
  j += ",\"sos\":" + String(sosDe);
  j += ",\"clima\":{\"yo\":" + climaJson(climaYo) + ",\"otro\":" + climaJson(climaOtro) + "}";
  j += ",\"dist\":" + distJson();
  if (modoOnline) j += ",\"web\":" + String(mqtt.connected() ? "true" : "false");
  j += ",\"msgs\":[";
  for (size_t i = 0; i < msgs.size(); i++) {
    const Msg& m = msgs[i];
    if (i) j += ",";
    j += "{\"id\":" + String(m.id) + ",\"de\":" + String(m.de) + ",\"mio\":" + (m.mio ? "true" : "false") +
         ",\"t\":" + String(m.tipo) + ",\"e\":" + String(m.estado) + ",\"via\":\"" + String(m.via) +
         "\",\"rssi\":" + String(m.rssi) + ",\"p\":" + String(m.progreso) +
         ",\"x\":\"" + jsonEsc((m.tipo == AUDIO || m.tipo == FOTO) ? String("/f") + m.texto : m.texto) + "\"}";
  }
  j += "]}";
  server.sendHeader("Cache-Control", "no-store");
  server.send(200, "application/json", j);
}

void apiEnviar() {
  String t = server.arg("t");
  uint8_t tipo = server.arg("sos") == "1" ? SOS : TEXTO;
  if (tipo == SOS && !t.length()) t = "SOS: necesito ayuda";
  enviarMensaje(tipo, t);
  server.send(200, "text/plain", "ok");
}

void apiSosVisto() { sosDe = 0; version++; server.send(200, "text/plain", "ok"); }

// --- Menú: modo sin internet / con internet ---
// Estado de la red: {"modo":"online|offline","ssid":"...","estado":"...","ip":"...","canal":6,"web":true}
void apiRed() {
  String rz = razonWifi(wifiRazon);
  String est = !modoOnline ? "offline" : WiFi.status() == WL_CONNECTED ? "conectado" :
               rz.startsWith("clave") ? "clave" : rz.startsWith("no se encuentra") ? "noRed" : "conectando";
  String j = "{\"modo\":\"" + String(modoOnline ? "online" : "offline") + "\",\"ssid\":\"" + jsonEsc(redSsid) +
             "\",\"estado\":\"" + est + "\",\"ip\":\"" + (online() ? WiFi.localIP().toString() : String("")) +
             "\",\"canal\":" + String(canalActual) + ",\"web\":" + String(mqtt.connected() ? "true" : "false") +
             ",\"razon\":\"" + jsonEsc(rz) + "\",\"webDiag\":\"" + jsonEsc(webDiag) + "\"}";
  server.sendHeader("Cache-Control", "no-store");
  server.send(200, "application/json", j);
}
// Busca redes WiFi (en segundo plano): {"listo":false} o {"listo":true,"redes":[...]}
void apiEscanear() {
  // Mientras intenta conectarse a una red que no encuentra, el ESP32 no puede buscar redes:
  // se pausa ese intento durante la búsqueda y se retoma al terminar.
  static bool pausado = false;
  static uint32_t inicio = 0;
  int n = WiFi.scanComplete();
  bool nuevo = server.arg("nuevo") == "1";
  if (n == WIFI_SCAN_FAILED || (n >= 0 && nuevo) || (n == WIFI_SCAN_RUNNING && millis() - inicio > 12000)) {
    if (modoOnline && !online()) {
      WiFi.setAutoReconnect(false);
      WiFi.disconnect(false, false);
      pausado = true;
      delay(150);
    }
    WiFi.scanDelete();
    WiFi.scanNetworks(true, true);                 // en segundo plano, incluye redes ocultas
    inicio = millis();
    n = WIFI_SCAN_RUNNING;
  }
  if (n < 0) { server.send(200, "application/json", "{\"listo\":false}"); return; }
  String j = "{\"listo\":true,\"redes\":[";
  int k = 0;
  for (int i = 0; i < n && k < 25; i++) {
    String nombre = WiFi.SSID(i);
    if (nombre.isEmpty()) nombre = "(red oculta)";
    if (k++) j += ",";
    j += "{\"s\":\"" + jsonEsc(nombre) + "\",\"r\":" + String(WiFi.RSSI(i)) +
         ",\"seg\":" + String(WiFi.encryptionType(i) != WIFI_AUTH_OPEN ? "true" : "false") + "}";
  }
  server.send(200, "application/json", j + "]}");
  Serial.printf("[WIFI] Búsqueda: %d redes de 2.4 GHz encontradas\n", n);
  for (int i = 0; i < n && i < 25; i++) Serial.printf("   %s  (%d dBm)\n", WiFi.SSID(i).c_str(), WiFi.RSSI(i));
  if (pausado) {                                   // retomar la conexión guardada
    pausado = false;
    if (modoOnline && redSsid.length()) { WiFi.setAutoReconnect(true); WiFi.begin(redSsid.c_str(), redClave.c_str()); }
  }
}
void apiModo() {
  if (server.arg("m") == "offline") ponerOffline();
  else if (redSsid.length()) ponerOnline(redSsid, redClave);   // reconectar a la red guardada
  else { server.send(400, "text/plain", "Primero elige una red"); return; }
  server.send(200, "text/plain", "ok");
}
void apiConectar() {
  String ssid = server.arg("ssid");
  if (!ssid.length()) { server.send(400, "text/plain", "Falta la red"); return; }
  server.send(200, "text/plain", "ok");           // responder antes: el celular puede desconectarse un momento
  delay(100);
  ponerOnline(ssid, server.arg("clave"));
}

// Subida de foto / audio desde el celular
File subida; String subidaRuta; bool subidaMal = false;
void apiSubidaDatos() {
  HTTPUpload& u = server.upload();
  if (u.status == UPLOAD_FILE_START) {
    String ext = server.arg("ext");
    if (ext.length() < 2 || ext.length() > 5) ext = "bin";
    subidaRuta = "/m/t" + String(millis() % 100000) + "." + ext;
    subida = LittleFS.open(subidaRuta, "w");
    subidaMal = !subida;
  } else if (u.status == UPLOAD_FILE_WRITE) {
    if (!subidaMal) {
      if (subida.size() + u.currentSize > MAX_ARCHIVO) subidaMal = true;
      else subida.write(u.buf, u.currentSize);
    }
  } else if (u.status == UPLOAD_FILE_END || u.status == UPLOAD_FILE_ABORTED) {
    if (subida) subida.close();
    if (u.status == UPLOAD_FILE_ABORTED) subidaMal = true;
  }
}
void apiSubidaFin() {
  uint8_t tipo = server.arg("tipo") == "foto" ? FOTO : AUDIO;
  String ext = server.arg("ext");
  if (subidaMal) { LittleFS.remove(subidaRuta); server.send(413, "text/plain", "Archivo muy grande (máx. 400 KB)"); return; }
  if (!empezarEnvioArchivo(subidaRuta, tipo, ext)) {
    LittleFS.remove(subidaRuta);
    server.send(409, "text/plain", "La otra estación está lejos u ocupada: fotos y audios solo viajan CERCA");
    return;
  }
  server.send(200, "text/plain", "ok");
}

void apiArchivo() {
  String ruta = server.uri().substring(2);         // quita "/f"
  if (!ruta.startsWith("/m/") || !LittleFS.exists(ruta)) { server.send(404, "text/plain", "no"); return; }
  String ct = "application/octet-stream";
  if (ruta.endsWith(".jpg")) ct = "image/jpeg";
  else if (ruta.endsWith(".m4a") || ruta.endsWith(".mp4")) ct = "audio/mp4";
  else if (ruta.endsWith(".aac")) ct = "audio/aac";
  else if (ruta.endsWith(".amr")) ct = "audio/amr";
  else if (ruta.endsWith(".3gp")) ct = "audio/3gpp";
  else if (ruta.endsWith(".ogg") || ruta.endsWith(".opus")) ct = "audio/ogg";
  else if (ruta.endsWith(".webm")) ct = "audio/webm";
  else if (ruta.endsWith(".mp3")) ct = "audio/mpeg";
  else if (ruta.endsWith(".wav")) ct = "audio/wav";
  File f = LittleFS.open(ruta, "r");
  server.streamFile(f, ct);
  f.close();
}

void iniciarWeb() {
  server.on("/", []() { server.send_P(200, "text/html", PAGINA); });
  server.on("/api", apiEstado);
  server.on("/hist", []() {                       // historial para la gráfica
    String j = "{\"yo\":" + histJson(histYo) + ",\"otro\":" + histJson(histOtro) + "}";
    server.sendHeader("Cache-Control", "no-store");
    server.send(200, "application/json", j);
  });
  server.on("/enviar", HTTP_POST, apiEnviar);
  server.on("/sosvisto", HTTP_POST, apiSosVisto);
  server.on("/red", apiRed);
  server.on("/escanear", apiEscanear);
  server.on("/modo", HTTP_POST, apiModo);
  server.on("/conectar", HTTP_POST, apiConectar);
  server.on("/subir", HTTP_POST, apiSubidaFin, apiSubidaDatos);
  // Respuestas para que el celular no crea que "no hay internet" y se desconecte
  server.on("/generate_204", []() { server.send(204); });
  server.on("/hotspot-detect.html", []() { server.send(200, "text/html", "Success"); });
  server.onNotFound([]() {
    if (server.uri().startsWith("/f/")) { apiArchivo(); return; }
    server.sendHeader("Location", "http://192.168.4.1/");
    server.send(302);
  });
  server.begin();
  dns.start(53, "*", WiFi.softAPIP());             // cualquier dirección -> esta placa
}

// ---------------------------------------------------------------------------
// 11) MODO CON INTERNET: red WiFi + MQTT (puente con www.panarepara.com/radio)
// ---------------------------------------------------------------------------
void onMqtt(char* topic, byte* payload, unsigned int len) {
  String s; for (unsigned i = 0; i < len; i++) s += (char)payload[i];
  bool sos = String(topic).endsWith("/web/sos");
  if (!s.length()) s = "SOS";
  enviarMensaje(sos ? SOS : TEXTO, "🌐 " + s, 0);   // 🌐 = escrito en la web
}

void mqttLoop() {
  static uint32_t firmaAnt = 0, ultimoHist = 0;   // para publicar el historial solo si cambió
  if (!online()) return;
  if (!mqtt.connected()) {
    static uint32_t intento = 0;
    static uint8_t fallos = 0;
    if (millis() - intento < 5000) return;
    intento = millis();
    // 1) ¿Hay internet de verdad? (redes de universidad/hotel piden iniciar sesión antes)
    IPAddress ipBroker;
    if (!WiFi.hostByName(MQTT_HOST, ipBroker)) {
      webDiag = "conectada al WiFi pero sin internet (la red puede pedir iniciar sesión)";
      Serial.println("!! WEB: " + webDiag);
      return;
    }
    // 2) Alterna puerto 1883 (normal) y 8883 (cifrado) por si la red bloquea uno de los dos
    bool tls = (fallos / 2) % 2 == 1;
    int puerto = tls ? 8883 : MQTT_PORT;
    if (tls) { netTls.setInsecure(); mqtt.setClient(netTls); } else mqtt.setClient(net);
    mqtt.setServer(MQTT_HOST, puerto);
    String id = "radio-" + String((uint32_t)ESP.getEfuseMac(), HEX) + "-" + String(EQUIPO);
    if (!mqtt.connect(id.c_str(), T("estado").c_str(), 0, true, "{\"base\":false}")) {
      fallos++;
      webDiag = fallos >= 4 ? "la red bloquea el servidor MQTT (puertos 1883 y 8883); prueba con los datos del celular"
                            : "no responde el servidor MQTT (puerto " + String(puerto) + ", código " + String(mqtt.state()) + ")";
      Serial.println("!! WEB: " + webDiag);
      return;
    }
    fallos = 0; webDiag = "";
    Serial.printf("MQTT conectado (puerto %d)\n", puerto);
    mqtt.subscribe(T("web/msg").c_str());
    mqtt.subscribe(T("web/sos").c_str());
    firmaAnt = 0;                                  // recién conectado: publicar el historial
  }
  mqtt.loop();
  // Historial del chat (últimos 20 mensajes), retenido: quien abre la web ve la conversación
  if (millis() - ultimoHist > 2000) {
    ultimoHist = millis();
    uint32_t firma = msgs.size();
    for (auto& m : msgs) firma = firma * 31 + m.id * 7 + m.estado * 3 + m.progreso;
    if (firma != firmaAnt) {
      firmaAnt = firma;
      String j = "[";
      size_t desde = msgs.size() > 20 ? msgs.size() - 20 : 0;
      for (size_t i = desde; i < msgs.size(); i++) { if (i > desde) j += ","; j += msgJson(msgs[i]); }
      j += "]";
      mqtt.publish(T("radio/historial").c_str(), j.c_str(), true);
    }
  }
  static uint32_t ultimo = 0;
  if (millis() - ultimo > 2000) {
    ultimo = millis();
    String j = "{\"base\":true,\"equipo\":" + String(EQUIPO) + ",\"otro\":" + String(OTRO) + ",\"cerca\":{\"on\":" + String(cerca() ? "true" : "false") + ",\"rssi\":" + String(espRssi) +
               "},\"lora\":{\"on\":" + String(loraVivo() ? "true" : "false") + ",\"rssi\":" + String(loraRssi) +
               ",\"snr\":" + String(loraSnr) + "},\"dist\":" + distJson() + ",\"clima\":{\"" + String(EQUIPO) + "\":" + climaJson(climaYo) +
               ",\"" + String(OTRO) + "\":" + climaJson(climaOtro) + "}"
#if USAR_PRESION
               + ",\"diag\":{\"" + String(EQUIPO) + "\":{\"p\":\"" + baroDiag + "\"}}"
#endif
               + "}";
    mqtt.publish(T("estado").c_str(), j.c_str(), true);
  }
}

// Latido: P,<equipo>,<canal>,<con internet>. La otra radio usa el canal para seguirnos.
String tramaLatido() { return "P," + String(EQUIPO) + "," + String(canalActual) + "," + (online() ? "1" : "0"); }
uint32_t latidoLoraForzado = 0;                // para avisar enseguida un cambio de canal
void pedirLatidoLora() { latidoLoraForzado = 1; }

// Cambia el canal WiFi para coincidir con la otra radio cuando ella tiene internet
void seguirCanal(int canal, uint8_t de) {
  if (online() || canal < 1 || canal > 13 || canal == canalActual) return;
  canalActual = canal;
  prefs.putUChar("canal", canal);
  String nombre = "Radio-" + String(EQUIPO);
  WiFi.softAP(nombre.c_str(), CLAVE_AP, canal);
  Serial.printf("[WIFI] Canal cambiado a %d para seguir a Radio %d\n", canal, de);
  version++;
}

// Pasa a modo SIN internet (no borra mensajes ni historial)
void ponerOffline() {
  modoOnline = false;
  prefs.putBool("online", false);
  mqtt.disconnect();
  WiFi.setAutoReconnect(false);
  WiFi.disconnect(false, false);                // desconecta del router, mantiene la red Radio-N
  Serial.println("[MODO] Sin internet");
  version++;
}

// Pasa a modo CON internet con la red indicada
void ponerOnline(const String& ssid, const String& clave) {
  redSsid = ssid; redClave = clave; modoOnline = true; wifiRazon = 0; webDiag = "";
  prefs.putString("ssid", ssid); prefs.putString("clave", clave); prefs.putBool("online", true);
  WiFi.setAutoReconnect(true);
  WiFi.disconnect(false, false);
  WiFi.begin(ssid.c_str(), clave.c_str());
  Serial.printf("[MODO] Con internet: conectando a \"%s\"...\n", ssid.c_str());
  version++;
}

// Detecta cuándo se conecta o desconecta del router
void revisarRed() {
  static bool antes = false;
  bool ahora = online();
  if (ahora == antes) return;
  antes = ahora;
  if (ahora) {
    canalActual = WiFi.channel();
    prefs.putUChar("canal", canalActual);
    configTime(0, 0, "pool.ntp.org", "time.google.com");   // hora real para los mensajes
    Serial.printf("[WIFI] Conectado a \"%s\"  IP=%s  canal %d\n", redSsid.c_str(),
                  WiFi.localIP().toString().c_str(), canalActual);
    latidoLoraForzado = 1;                       // avisar el canal a la otra radio
  } else if (modoOnline) {
    Serial.println("[WIFI] Sin conexión con el router (reintentando...)");
  }
  version++;
}

// Un mensaje en JSON para la página web
String msgJson(const Msg& m) {
  String x = (m.tipo == AUDIO) ? "🎤 Nota de voz" : (m.tipo == FOTO) ? "📷 Foto" : m.texto;
  return "{\"de\":" + String(m.de) + ",\"id\":" + String(m.id) + ",\"t\":" + String(m.tipo) +
         ",\"e\":" + String(m.estado) + ",\"via\":\"" + String(m.via) + "\",\"ts\":" + String(m.ts) +
         ",\"x\":\"" + jsonEsc(x) + "\"}";
}

void publicarMsg(const Msg& m) {
  if (!online() || !mqtt.connected()) return;
  mqtt.publish(T("radio/msg").c_str(), msgJson(m).c_str());
}

// Lee el DHT11 cada 30 s y lo envía a la otra estación (cerca: ESP-NOW, lejos: LoRa)
// ---------- Calibración automática ----------
// GAS: el MQ da una tensión distinta en cada módulo y en cada ambiente. Al terminar de
// calentarse se toma el aire actual como "aire limpio" (0 %). Esa base baja enseguida si la
// lectura baja y sube muy despacio (solo con lecturas casi limpias), así el gas real no se
// "absorbe". El % es cuánto sube la lectura sobre el aire limpio.
float gasBase = -1;                               // lectura cruda del aire limpio (0-4095)
float gasCrudo() {
  uint32_t suma = 0;
  for (int i = 0; i < 32; i++) { suma += analogRead(GAS_PIN); delay(2); }
  return suma / 32.0f;
}
float leerGas() {
  float r = gasCrudo();
  if (millis() < GAS_CALENTAR_MS) return 0;       // calentando: todavía no es fiable
  if (gasBase < 0 || r < gasBase) gasBase = r;    // primera lectura o el aire está más limpio
  float g = (r - gasBase) * 100.0f / max(4095.0f - gasBase, 400.0f);
  if (g < 5) gasBase += (r - gasBase) * 0.0015f;  // seguimiento lento del aire limpio (lecturas cada 2 s)
  if (g < 2) g = 0;                               // ruido del ADC
  static uint32_t ultLog = 0;
  if (millis() - ultLog > 30000) { ultLog = millis(); Serial.printf("[GAS] crudo %.0f  base %.0f  ->  %.0f %%\n", r, gasBase, g); }
  return constrain(g, 0, 100);
}

// LLAMA: al encender se mide cómo está DO y AO SIN llama (reposo). Llama = DO cambia de su
// nivel de reposo Y (si AO está conectado) AO se aleja al menos FUEGO_MIN_AO % de su reposo.
int fuegoReposoDO = HIGH;                         // nivel de DO sin llama (se detecta al encender)
float fuegoBaseAO = -1;                           // AO sin llama (0-4095)
float fuegoCrudo() {
  uint32_t suma = 0;
  for (int i = 0; i < 8; i++) { suma += analogRead(FUEGO_AO); delay(1); }
  return suma / 8.0f;
}
void calibrarFuego() {
  int altos = 0; float sumaAO = 0;
  for (int i = 0; i < 50; i++) { altos += digitalRead(FUEGO_DO); sumaAO += fuegoCrudo(); delay(20); }
  fuegoReposoDO = altos >= 25 ? HIGH : LOW;
  fuegoBaseAO = sumaAO / 50;
  Serial.printf("[FUEGO] calibrado: DO en reposo = %s, AO en reposo = %.0f\n",
                fuegoReposoDO ? "HIGH" : "LOW", fuegoBaseAO);
}
// Intensidad de la llama en % (0 = nada, 100 = muy cerca), relativa al reposo
float leerFuego() {
  if (!FUEGO_USAR_AO) return climaYo.fuego ? 100 : 0;   // solo DO: hay llama o no
  float r = fuegoCrudo();
  float d = fabsf(fuegoBaseAO - r);
  float f = d * 100.0f / max(max(fuegoBaseAO, 4095.0f - fuegoBaseAO), 400.0f);
  if (f < 5 && !climaYo.fuego) fuegoBaseAO += (r - fuegoBaseAO) * 0.05f;   // sigue la luz ambiente
  if (f < 3) f = 0;
  return constrain(f, 0, 100);
}
bool llamaDetectada() {
  if (digitalRead(FUEGO_DO) == fuegoReposoDO) return false;
  return !FUEGO_USAR_AO || leerFuego() >= FUEGO_MIN_AO;
}

uint32_t proximoClima = 3000;                     // próxima lectura de sensores (primera a los 3 s)

// Nivel de agua en % (0 = seco, 100 = pistas cubiertas). Enciende el sensor solo 15 ms.
float leerAgua() {
  digitalWrite(AGUA_VCC, HIGH);
  delay(15);
  uint32_t suma = 0;
  for (int i = 0; i < 8; i++) { suma += analogRead(AGUA_PIN); delay(1); }
  digitalWrite(AGUA_VCC, LOW);
  return (suma / 8.0f) * 100.0f / 4095.0f;
}

// Vigila el sensor de llama 5 veces por segundo: al detectar llama durante ~0.6 s envía
// SOS de inmediato y adelanta el envío de datos; se rearma tras 10 s sin llama.
void manejarFuego() {
#if USAR_FUEGO
  static uint32_t ultimo = 0, sinLlamaDesde = 0;
  static uint8_t seguidas = 0;
  if (millis() - ultimo < 200) return;
  ultimo = millis();
  if (llamaDetectada()) {
    sinLlamaDesde = millis();
    if (seguidas < 255) seguidas++;
    if (seguidas == 3 && !climaYo.fuego) {
      climaYo.fuego = true;
      Serial.println("[FUEGO] ¡Llama detectada!");
      enviarMensaje(SOS, "SOS: ¡fuego detectado!");
      alarmaBuzzer(30000);                        // alarma local en esta estación
      proximoClima = millis();                    // enviar los datos ya
      version++;
    }
  } else {
    seguidas = 0;
    if (climaYo.fuego && millis() - sinLlamaDesde > 10000) {
      climaYo.fuego = false;                      // 10 s sin llama: se rearma la alarma
      Serial.println("[FUEGO] Sin llama");
      proximoClima = millis();
      version++;
    }
  }
#endif
}

// Lee los sensores cada 30 s y envía los datos a la otra estación por LoRa.
// Si el gas supera GAS_ALARMA, envía SOS.
void manejarClima() {
#if USAR_DHT || USAR_GAS || USAR_FUEGO || USAR_AGUA || USAR_PRESION
  if ((int32_t)(millis() - proximoClima) < 0) return;
  proximoClima = millis() + CLIMA_CADA_MS;
  String ts = "x", hs = "x", gs = "x", fs = "x", ws = "x", ps = "x";
#if USAR_DHT
  float t = dht.readTemperature();
  float h = dht.readHumidity();
  if (isnan(t) || isnan(h)) {
    static uint32_t ultAviso = 0;
    if (millis() - ultAviso > 15000) { ultAviso = millis(); Serial.println("!! DHT11 sin lectura: revisa VCC->3V3, DAT->D4 (GPIO4) y GND"); }
    climaYo.okTH = false;
  } else {
    t += TEMP_AJUSTE;
    climaYo.okTH = true; climaYo.t = t; climaYo.h = h;
    ts = String(t, 1); hs = String(h, 0);
  }
#endif
#if USAR_GAS
  float g = leerGas();
  climaYo.okGas = true; climaYo.g = g;
  gs = String(g, 0);
  static bool alarmaGas = false;
  if (millis() < GAS_CALENTAR_MS) {
    climaYo.okGas = false; gs = "x";              // sin dato hasta que se caliente
    static uint32_t ultAviso = 0;
    if (millis() - ultAviso > 15000) { ultAviso = millis(); Serial.println("[GAS] calentando el sensor (1 min)..."); }
  } else if (!alarmaGas && g >= GAS_ALARMA) {
    alarmaGas = true;
    enviarMensaje(SOS, "SOS: gas detectado (" + gs + " %)");
    alarmaBuzzer(30000);                        // alarma local en esta estación
  } else if (alarmaGas && g < GAS_ALARMA - 10) {
    alarmaGas = false;                            // se rearma al bajar del umbral
  }
#endif
#if USAR_FUEGO
  float f = leerFuego();
  climaYo.okF = true; climaYo.f = f;
  fs = String(f, 0) + (climaYo.fuego ? "!" : "");
#endif
#if USAR_PRESION
  static uint32_t reintento = 0;
  static uint8_t fallos = 0;
  static uint8_t busquedas = 1;                    // la primera fue al encender
  if (!tipoBaro && busquedas < 6 && millis() - reintento > 60000) {   // sin sensor: lo busca cada 60 s, 5 veces
    reintento = millis(); busquedas++;
    if (baroIniciar()) Serial.println("[PRESION] " + baroDiag);
    else Serial.println("!! Presión: " + baroDiag);
  }
  float bt, bp, bh;
  if (tipoBaro && baroLeer(bt, bp, bh) && bp > 300 && bp < 1200) {
    fallos = 0;
    climaYo.okP = true; climaYo.p = bp; ps = String(bp, 1);
    // La temperatura del BMP/BME (±1 °C) es más exacta que la del DHT11 (±2 °C): se usa esa.
    bt += TEMP_AJUSTE;
    if (bt > -20 && bt < 70) {
      climaYo.t = bt; ts = String(bt, 1);
      if (!climaYo.okTH) { climaYo.okTH = true; climaYo.h = isnan(bh) ? 0 : bh; hs = isnan(bh) ? "0" : String(bh, 0); }
    }
  } else {
    climaYo.okP = false;
    if (tipoBaro && ++fallos >= 5) { tipoBaro = 0; baroDiag = "se perdió la conexión con el sensor"; Serial.println("!! Presión: " + baroDiag); }
  }
#endif
#if USAR_AGUA
  float w = leerAgua();
  climaYo.okW = true; climaYo.w = w;
  ws = String(w, 0);
  static bool alarmaAgua = false;
  if (!alarmaAgua && w >= AGUA_ALARMA) {
    alarmaAgua = true;
    enviarMensaje(SOS, "SOS: nivel de agua alto (" + ws + " %)");
    alarmaBuzzer(30000);                        // alarma local en esta estación
  } else if (alarmaAgua && w < AGUA_ALARMA - 10) {
    alarmaAgua = false;                           // se rearma al bajar el nivel
  }
#endif
  if (!climaYo.okTH && !climaYo.okGas && !climaYo.okF && !climaYo.okW && !climaYo.okP) { version++; return; }
  climaYo.cuando = millis();
  agregarHist(histYo, climaYo);
  version++;
  static uint32_t ultLora = 0, ultLog = 0;
  bool alarma = climaYo.fuego;
  if (millis() - ultLog > 10000) { ultLog = millis();
  Serial.printf("[CLIMA] %s C  %s %%  gas %s %%  llama %s  agua %s %%  %s hPa\n", ts.c_str(), hs.c_str(), gs.c_str(),
                fs.c_str(), ws.c_str(), ps.c_str()); }
  if (!alarma && millis() - ultLora < LORA_CLIMA_MS - 100) return;   // a la otra radio: cada 4 s
  ultLora = millis();
  String trama = "C," + String(EQUIPO) + "," + ts + "," + hs + "," + gs + "," + fs + "," + ws + "," + ps;
  if ((PREFERIR_LORA && loraOk) || !cerca()) loraEnviar(trama);   // sensores: por LoRa
  else espEnviarTexto(trama);
#endif
}

// ---------------------------------------------------------------------------
// 12) SETUP
// ---------------------------------------------------------------------------
void setup() {
  Serial.begin(115200);
  delay(300);
  Serial.printf("\n=== RADIO EQUIPO %d ===\n", EQUIPO);
  pinMode(LED_PIN, OUTPUT);
#if USAR_BUZZER
#if BUZZER_PASIVO
  ledcAttach(BUZZER_PIN, 2700, 8);
#else
  pinMode(BUZZER_PIN, OUTPUT);
#endif
  buzzer(false);
  pitar(2);                                       // 2 pitidos al encender: el buzzer funciona
#endif
  pinMode(BOTON_SOS, INPUT_PULLUP);
  siguienteId = esp_random() % 50000 + 1;         // al azar: evita repetidos tras reiniciar
#if USAR_DHT
  dht.begin();
#endif
#if USAR_GAS
  analogSetPinAttenuation(GAS_PIN, ADC_11db);     // rango completo 0-3.3 V
#endif
#if USAR_FUEGO
  pinMode(FUEGO_DO, INPUT_PULLUP);
  analogSetPinAttenuation(FUEGO_AO, ADC_11db);
  calibrarFuego();                                // ¡encender SIN llama cerca!
#endif
#if USAR_PRESION
  esp_log_level_set("i2c.master", ESP_LOG_NONE);  // sin la lluvia de errores I2C en el Monitor
  esp_log_level_set("i2c", ESP_LOG_NONE);
  Wire.begin(21, 22);                             // SDA = D21, SCL = D22
  Wire.setTimeOut(20);
  if (baroIniciar()) Serial.println("Sensor de presión listo: " + baroDiag);
  else Serial.println("!! Presión: " + baroDiag);
#endif
#if USAR_AGUA
  pinMode(AGUA_VCC, OUTPUT);
  digitalWrite(AGUA_VCC, LOW);
  analogSetPinAttenuation(AGUA_PIN, ADC_11db);
#endif

  // Memoria para fotos y audios (se borra al encender)
  if (!LittleFS.begin(true)) Serial.println("!! Error de memoria LittleFS");
  File dir = LittleFS.open("/m");
  if (dir) {
    std::vector<String> borrar;
    for (File f = dir.openNextFile(); f; f = dir.openNextFile()) borrar.push_back(String("/m/") + f.name());
    for (auto& r : borrar) LittleFS.remove(r);
  } else LittleFS.mkdir("/m");

  loraIniciar();

  // Modo guardado (sin internet / con internet) y red WiFi elegida en el menú
  prefs.begin("radio", false);
  modoOnline  = prefs.getBool("online", false);
  redSsid     = prefs.getString("ssid", "");
  redClave    = prefs.getString("clave", "");
  canalActual = prefs.getUChar("canal", CANAL_WIFI);
  mqtt.setServer(MQTT_HOST, MQTT_PORT);
  mqtt.setSocketTimeout(5);                       // no bloquear mucho si el servidor no responde
  netTls.setTimeout(5);
  mqtt.setCallback(onMqtt);
  mqtt.setBufferSize(8192);                       // espacio para el historial del chat

  // WiFi: red propia para el celular (+ conexión al router en modo con internet)
  WiFi.mode(WIFI_AP_STA);
  WiFi.persistent(false);
  WiFi.setMinSecurity(WIFI_AUTH_OPEN);            // acepta redes WPA/WPA2/WPA3 y abiertas
  WiFi.onEvent([](WiFiEvent_t e, WiFiEventInfo_t info) {
    if (e == ARDUINO_EVENT_WIFI_STA_DISCONNECTED) wifiRazon = info.wifi_sta_disconnected.reason;
    else if (e == ARDUINO_EVENT_WIFI_STA_GOT_IP) wifiRazon = 0;
  });                         // la red la guardamos nosotros (Preferences)
  String nombre = "Radio-" + String(EQUIPO);
  WiFi.softAP(nombre.c_str(), CLAVE_AP, canalActual);
  if (modoOnline && redSsid.length()) {
    WiFi.setAutoReconnect(true);
    WiFi.begin(redSsid.c_str(), redClave.c_str()); // no bloquea: la conexión sigue en segundo plano
    Serial.printf("[MODO] Con internet: conectando a \"%s\"...\n", redSsid.c_str());
  } else {
    modoOnline = false;
    Serial.println("[MODO] Sin internet");
  }
  esp_wifi_set_ps(WIFI_PS_NONE);
  Serial.printf("WiFi para el celular: %s / %s -> abre http://192.168.4.1\n", nombre.c_str(), CLAVE_AP);

  // ESP-NOW
  colaEsp = xQueueCreate(24, sizeof(RxEsp));
  if (esp_now_init() == ESP_OK) {
    esp_now_register_recv_cb(onEspNow);
    esp_now_peer_info_t peer = {};
    memcpy(peer.peer_addr, BCAST, 6);
    peer.channel = 0;
    peer.ifidx = WIFI_IF_AP;
    peer.encrypt = false;
    esp_now_add_peer(&peer);
  } else Serial.println("!! Error iniciando ESP-NOW");

  iniciarWeb();
  latidoLoraForzado = 1;                         // anunciarse por LoRa al encender
  Serial.println("Listo.");
}

// ---------------------------------------------------------------------------
// 13) LOOP
// ---------------------------------------------------------------------------
void loop() {
  dns.processNextRequest();
  server.handleClient();

  // Lo que llegó por ESP-NOW
  RxEsp r;
  while (xQueueReceive(colaEsp, &r, 0) == pdTRUE) {
    bool antes = cerca();
    ultimoEspNow = millis();
    espRssi = r.rssi;
    promediar(espProm, r.rssi);
    if (!antes) version++;
    char c = r.d[0];
    if (c == 'f' || c == 'd' || c == 'a') procesarArchivo(r.d, r.len, r.rssi);
    else procesarTramaTexto(String((const char*)r.d, r.len), 'E', r.rssi);
  }

  loraLoop();
  manejarFuego();
  manejarClima();
  revisarPendientes();
  txLoop();
  rxLoop();

  // Latidos: "estoy aquí"
  // LoRa: cada 30 s; cada 10 s si no hay enlace cercano (para reenganchar el canal);
  // un latido pedido se envía como máximo cada 8 s (evita rebotes entre las radios)
  static uint32_t latidoEsp = 0, latidoLora = 0;
  if (millis() - latidoEsp > 2000) { latidoEsp = millis(); espEnviarTexto(tramaLatido()); }
  uint32_t periodo = (cerca() ? 30000 : 10000) + EQUIPO * 1500;
  if ((latidoLoraForzado && millis() - latidoLora > 8000) || millis() - latidoLora > periodo) {
    latidoLoraForzado = 0; latidoLora = millis(); loraEnviar(tramaLatido());
  }

  // Estado de los enlaces en el Monitor serie cada 30 s
  static uint32_t ultimoInforme = 0;
  if (millis() - ultimoInforme > 30000) {
    ultimoInforme = millis();
    Serial.printf("[ENLACE] canal %d · LoRa: %s (%d dBm) · cercano: %s · internet: %s\n", canalActual,
                  loraVivo() ? "OK" : "sin señal", loraRssi, cerca() ? "OK" : "no", online() ? "sí" : "no");
    if (modoOnline && !online())
      Serial.printf("[WIFI] No conecta a \"%s\": %s\n", redSsid.c_str(), wifiRazon ? razonWifi(wifiRazon).c_str() : "buscando la red...");
    else if (online() && !mqtt.connected() && webDiag.length()) Serial.println("[WEB] " + webDiag);
  }

  // ¿Se perdió el enlace cercano? avisar a la web
  static bool cercaAntes = false;
  if (cerca() != cercaAntes) { cercaAntes = cerca(); version++; }

  // Botón BOOT: pulsación de 2 s = SOS
  static uint32_t pulsado = 0;
  if (digitalRead(BOTON_SOS) == LOW) {
    if (!pulsado) pulsado = millis();
    else if (pulsado != 1 && millis() - pulsado > 2000) {
      enviarMensaje(SOS, "SOS: botón de emergencia");
      pulsado = 1;                                 // no repetir hasta soltar
    }
  } else {
    if (pulsado > 1 && millis() - pulsado > 50) {   // toque corto: callar la alarma
      callarBuzzer();
      if (sosDe) { sosDe = 0; digitalWrite(LED_PIN, LOW); version++; }
    }
    pulsado = 0;
  }
  buzzerLoop();

  // LED: parpadeo rápido si hay un SOS sin atender
  if (sosDe && millis() < sosHasta) digitalWrite(LED_PIN, (millis() / 120) % 2);
  else if (sosDe) { sosDe = 0; digitalWrite(LED_PIN, LOW); }

  // Mensajes escritos en el Monitor Serie
  static String linea;
  while (Serial.available()) {
    char c = Serial.read();
    if (c == '\n' || c == '\r') { if (linea.length()) enviarMensaje(TEXTO, linea); linea = ""; }
    else linea += c;
  }

  revisarRed();
  mqttLoop();
}

/*
 * ============================================================================
 *  AGVC_ESP32_GiaLap.ino
 *  ESP32 GIẢ LẬP DỮ LIỆU CẢM BIẾN HỆ THỐNG LẠNH – GỬI LÊN HiveMQ Cloud (MQTT/TLS)
 *  Dùng cho 4 phần mềm vẽ đồ thị lgP-h của Bộ môn Điện lạnh – Khoa Điện
 *  Trường Cao đẳng nghề An Giang. Tác giả: ThS. Lê Vĩnh Triều
 * ----------------------------------------------------------------------------
 *  Ứng dụng | Phần mềm        | Topic             | Áp suất gửi
 *  ---------+-----------------+-------------------+-------------------------
 *     1     | AGVC_Motcap       | AGVC/HTL1C/data   | bar DƯ (đồng hồ)
 *     2     | AGVC_KhoLanh    | AGVC/HTL/data     | bar tuyệt đối
 *     3     | AGVC_HaiCap     | AGVC/HTL2C/data   | bar tuyệt đối
 *     4     | AGVC_GhepTang   | AGVC/HTLGT/data   | bar tuyệt đối
 *  (Đơn vị áp suất khớp với mục "pressure_unit" trong config.json của từng phần mềm.)
 * ----------------------------------------------------------------------------
 *  Phần cứng : ESP32 DevKit bất kỳ (không cần cảm biến).
 *  Thư viện  : PubSubClient (Nick O'Leary) – cài trong Library Manager.
 *  Board     : esp32 by Espressif Systems (Board Manager), chọn "ESP32 Dev Module".
 *
 *  ĐIỀU KHIỂN QUA SERIAL MONITOR (115200 baud, chọn "No line ending" hoặc "Newline"):
 *    n : bình thường            t : thiếu gas          x : thừa gas
 *    c : dàn ngưng bẩn/thiếu gió    l : dàn lạnh bẩn/thiếu gió
 *    1..4 : bật/tắt gửi dữ liệu ứng dụng 1..4
 *    s : xem trạng thái         h : trợ giúp
 *  Nút BOOT (GPIO0): nhấn để chuyển lần lượt các chế độ sự cố.
 *  Chế độ sự cố áp dụng cho ỨNG DỤNG 1 (hệ thống một cấp nén) – dùng để luyện chẩn đoán.
 *  Thông số thay đổi từ từ (quán tính ~30 s) như hệ thống thật.
 * ============================================================================
 */
#include <WiFi.h>
#include <WiFiClientSecure.h>
#include <PubSubClient.h>
#include <math.h>
#include <time.h>

// ============================================================================
// 1. CẤU HÌNH – SỬA CHO PHÙ HỢP
// ============================================================================
const char* WIFI_SSID = "TEN_WIFI";
const char* WIFI_PASS = "MAT_KHAU_WIFI";

const char* MQTT_HOST = "fb5e114b6d0e4cdea8e9794b12812a17.s1.eu.hivemq.cloud";  // Cluster URL HiveMQ
const uint16_t MQTT_PORT = 8883;                                                  // TLS
const char* MQTT_USER = "agvchtlkho";                                             // Access Management
const char* MQTT_PASS = "MAT_KHAU_HIVEMQ";                                        // điền mật khẩu HiveMQ

// Bật (true) / tắt (false) gửi dữ liệu cho từng ứng dụng khi khởi động
bool BAT_UNG_DUNG[5] = {false, true, true, true, true};   // chỉ số 1..4

const uint32_t CHU_KY_GUI_MS = 3000;      // chu kỳ gửi mỗi ứng dụng (ms) – trùng "refresh_s" = 3 s
const float    CHU_KY_DAO_DONG_S = 360.0; // dao động chậm của tải (s) – giống trình giả lập Python
const float    QUAN_TINH_S = 30.0;        // hằng số thời gian khi chuyển chế độ sự cố (s)
const int      LED_PIN = 2;               // LED trên board (nháy khi gửi)
const int      BUTTON_PIN = 0;            // nút BOOT

// Chứng chỉ gốc của HiveMQ Cloud (Let's Encrypt – ISRG Root X1).
// Để nullptr: kết nối vẫn MÃ HÓA TLS nhưng không xác thực máy chủ (đủ cho giả lập/phòng thí nghiệm).
// Muốn xác thực: dán nội dung PEM của ISRG Root X1 (https://letsencrypt.org/certs/isrgrootx1.pem).
const char* ROOT_CA = nullptr;

// ============================================================================
// 2. TOPIC
// ============================================================================
const char* TOPIC[5] = {"", "AGVC/HTL1C/data", "AGVC/HTL/data", "AGVC/HTL2C/data", "AGVC/HTLGT/data"};
const char* TOPIC_STATUS = "AGVC/esp32_gialap/status";
const char* TEN_UD[5] = {"", "Mot cap nen", "Kho dong - kho mat", "Hai cap nen", "Ghep tang"};

// ============================================================================
// 3. KỊCH BẢN ỨNG DỤNG 1 (R134a, áp suất bar dư) – đã kiểm tra bằng CoolProp
//    P_low, P_high, T1, T2, T3, T_air_evap, T_air_cond
//    Bình thường   : t0≈-8.7 °C  tk≈43 °C  SH≈6.7 K  SC≈5 K
//    Thiếu gas     : P thấp cả hai phía, SH≈23 K, SC≈0.6 K, T2 cao
//    Thừa gas      : tk≈51 °C, SC≈13 K, SH≈1.8 K
//    Dàn ngưng bẩn : tk≈54 °C, T2 cao, ε giảm mạnh
//    Dàn lạnh bẩn  : t0≈-14 °C, SH≈0.9 K (nguy cơ lỏng về máy nén)
// ============================================================================
enum CheDo { BINH_THUONG = 0, THIEU_GAS, THUA_GAS, NGUNG_BAN, LANH_THIEU_GIO, SO_CHE_DO };
const char* TEN_CHE_DO[SO_CHE_DO] = {"Binh thuong", "Thieu gas", "Thua gas",
                                    "Dan ngung ban/thieu gio", "Dan lanh ban/thieu gio"};
const float KICH_BAN_1[SO_CHE_DO][7] = {
  // P_low  P_high  T1     T2    T3    T_air_evap  T_air_cond
  {1.10,  10.0,  -2.0,  67.0, 38.0, 26.0, 34.0},   // bình thường
  {0.60,   8.0,   8.0,  85.0, 35.0, 26.0, 34.0},   // thiếu gas
  {1.30,  12.5,  -4.5,  70.0, 38.0, 26.0, 34.0},   // thừa gas
  {1.30,  13.5,  -1.0,  82.0, 50.0, 26.0, 34.0},   // dàn ngưng bẩn/thiếu gió
  {0.70,   9.2, -13.0,  60.0, 36.0, 22.0, 34.0},   // dàn lạnh bẩn/thiếu gió
};

CheDo cheDo = BINH_THUONG;
float ud1[7];                       // giá trị hiện tại ứng dụng 1 (tiến dần về kịch bản)

WiFiClientSecure net;
PubSubClient mqtt(net);
char clientId[40];
char buf[512];
uint32_t tGui[5] = {0, 0, 0, 0, 0};
uint32_t tKetNoi = 0, tCapNhat = 0, tNut = 0;
uint32_t soBanTin = 0;

// ============================================================================
// 4. HÀM TIỆN ÍCH
// ============================================================================
float nhieu(float bienDo) {                     // nhiễu đều trong [-bienDo, +bienDo]
  return bienDo * (random(-1000, 1001) / 1000.0f);
}

float song() {                                  // dao động hình sin chậm của tải lạnh
  return sinf(2.0f * PI * (millis() / 1000.0f) / CHU_KY_DAO_DONG_S);
}

void inTroGiup() {
  Serial.println(F("\n--- LENH SERIAL ---"));
  Serial.println(F(" n: binh thuong | t: thieu gas | x: thua gas"));
  Serial.println(F(" c: dan ngung ban | l: dan lanh ban/thieu gio"));
  Serial.println(F(" 1..4: bat/tat ung dung | s: trang thai | h: tro giup"));
  Serial.println(F(" Nut BOOT: chuyen che do su co\n"));
}

void inTrangThai() {
  Serial.printf("WiFi: %s  IP: %s  RSSI: %d dBm\n", WiFi.isConnected() ? "OK" : "MAT",
                WiFi.localIP().toString().c_str(), WiFi.RSSI());
  Serial.printf("MQTT: %s (state %d)  Client ID: %s  Da gui: %lu ban tin\n",
                mqtt.connected() ? "OK" : "MAT", mqtt.state(), clientId, (unsigned long)soBanTin);
  Serial.printf("Che do su co (UD1): %s\n", TEN_CHE_DO[cheDo]);
  for (int i = 1; i <= 4; i++)
    Serial.printf("  UD%d %-20s %-18s %s\n", i, TEN_UD[i], TOPIC[i], BAT_UNG_DUNG[i] ? "BAT" : "tat");
}

void datCheDo(CheDo m) {
  cheDo = m;
  Serial.printf(">> Che do su co ung dung 1: %s (thong so thay doi tu tu ~%.0f s)\n",
                TEN_CHE_DO[cheDo], QUAN_TINH_S);
}

void xuLySerial() {
  while (Serial.available()) {
    char c = Serial.read();
    switch (c) {
      case 'n': datCheDo(BINH_THUONG); break;
      case 't': datCheDo(THIEU_GAS); break;
      case 'x': datCheDo(THUA_GAS); break;
      case 'c': datCheDo(NGUNG_BAN); break;
      case 'l': datCheDo(LANH_THIEU_GIO); break;
      case '1': case '2': case '3': case '4': {
        int i = c - '0';
        BAT_UNG_DUNG[i] = !BAT_UNG_DUNG[i];
        Serial.printf(">> Ung dung %d (%s): %s\n", i, TEN_UD[i], BAT_UNG_DUNG[i] ? "BAT" : "TAT");
        break;
      }
      case 's': inTrangThai(); break;
      case 'h': case '?': inTroGiup(); break;
      default: break;   // bỏ qua \r \n
    }
  }
}

void xuLyNut() {
  static bool truoc = HIGH;
  bool nay = digitalRead(BUTTON_PIN);
  if (truoc == HIGH && nay == LOW && millis() - tNut > 300) {
    tNut = millis();
    datCheDo((CheDo)((cheDo + 1) % SO_CHE_DO));
  }
  truoc = nay;
}

// ============================================================================
// 5. KẾT NỐI WiFi / MQTT
// ============================================================================
void ketNoiWiFi() {
  WiFi.mode(WIFI_STA);
  WiFi.setAutoReconnect(true);
  WiFi.begin(WIFI_SSID, WIFI_PASS);
  Serial.printf("Dang ket noi WiFi \"%s\"", WIFI_SSID);
  uint32_t t = millis();
  while (WiFi.status() != WL_CONNECTED && millis() - t < 20000) {
    delay(500);
    Serial.print('.');
  }
  if (WiFi.isConnected())
    Serial.printf("\nWiFi OK – IP %s\n", WiFi.localIP().toString().c_str());
  else
    Serial.println(F("\nChua ket noi duoc WiFi – se tu thu lai. Kiem tra SSID/mat khau (ESP32 chi dung WiFi 2.4 GHz)."));
}

void dongBoThoiGian() {                      // cần khi xác thực chứng chỉ
  configTime(7 * 3600, 0, "pool.ntp.org", "time.google.com");
  Serial.print(F("Dong bo thoi gian NTP"));
  time_t now = time(nullptr);
  uint32_t t = millis();
  while (now < 1700000000 && millis() - t < 15000) {
    delay(500);
    Serial.print('.');
    now = time(nullptr);
  }
  Serial.println(now >= 1700000000 ? F(" OK") : F(" that bai (bo qua)"));
}

bool ketNoiMQTT() {
  Serial.printf("Ket noi MQTT %s:%u ... ", MQTT_HOST, MQTT_PORT);
  // LWT: khi ESP32 mất kết nối, broker tự gửi "offline" lên topic trạng thái
  bool ok = mqtt.connect(clientId, MQTT_USER, MQTT_PASS, TOPIC_STATUS, 1, true, "offline");
  if (ok) {
    Serial.println(F("OK"));
    mqtt.publish(TOPIC_STATUS, "online", true);
  } else {
    int s = mqtt.state();
    Serial.printf("THAT BAI (state %d)", s);
    if (s == 4 || s == 5) Serial.print(F(" – sai username/password hoac chua cap quyen Publish"));
    if (s == -2) Serial.print(F(" – khong toi duoc broker: kiem tra Cluster URL, cong 8883, mang"));
    Serial.println();
  }
  return ok;
}

// ============================================================================
// 6. TẠO BẢN TIN JSON CHO TỪNG ỨNG DỤNG
// ============================================================================
void capNhatUD1(float dt) {                  // quán tính bậc 1 tiến về kịch bản
  float k = dt / QUAN_TINH_S;
  if (k > 1) k = 1;
  for (int i = 0; i < 7; i++) ud1[i] += (KICH_BAN_1[cheDo][i] - ud1[i]) * k;
}

int taoBanTin(int ud, char* out, size_t n) {
  float w = song();
  switch (ud) {
    case 1:   // Một cấp nén – R134a – bar dư
      return snprintf(out, n,
        "{\"P_low\":%.2f,\"P_high\":%.2f,\"T1\":%.1f,\"T2\":%.1f,\"T3\":%.1f,"
        "\"T_air_evap\":%.1f,\"T_air_cond\":%.1f}",
        ud1[0] + 0.08f * w + nhieu(0.02f), ud1[1] + 0.4f * w + nhieu(0.05f),
        ud1[2] + 1.0f * w + nhieu(0.2f), ud1[3] + 3.0f * w + nhieu(0.3f),
        ud1[4] + 1.0f * w + nhieu(0.2f), ud1[5] + nhieu(0.2f), ud1[6] + nhieu(0.2f));
    case 2:   // Kho đông – kho mát – R404A – bar tuyệt đối
      return snprintf(out, n,
        "{\"P_bayhoi\":%.2f,\"P_duong\":%.2f,\"P_ngungtu\":%.2f,"
        "\"T_hut\":%.1f,\"T_nen\":%.1f,\"T_ngungtu\":%.1f}",
        2.0f + 0.15f * w + nhieu(0.02f), 5.0f + 0.30f * w + nhieu(0.03f), 17.5f + 0.8f * w + nhieu(0.08f),
        -5.0f + 2.0f * w + nhieu(0.2f), 75.0f + 4.0f * w + nhieu(0.3f), 30.0f + 1.5f * w + nhieu(0.2f));
    case 3:   // Hai cấp nén, bình trung gian có ống xoắn – R717 – bar tuyệt đối
      return snprintf(out, n,
        "{\"P_bayhoi\":%.3f,\"P_trunggian\":%.2f,\"P_ngungtu\":%.2f,\"T_hut_ha\":%.1f,"
        "\"T_day_ha\":%.1f,\"T_day_cao\":%.1f,\"T_long_ngung\":%.1f,\"T_long_xoan\":%.1f}",
        0.72f + 0.04f * w + nhieu(0.005f), 3.34f + 0.12f * w + nhieu(0.02f), 15.5f + 0.6f * w + nhieu(0.05f),
        -35.0f + 1.5f * w + nhieu(0.2f), 80.0f + 3.0f * w + nhieu(0.3f), 120.0f + 4.0f * w + nhieu(0.4f),
        36.0f + 1.0f * w + nhieu(0.2f), -2.5f + 0.8f * w + nhieu(0.2f));
    case 4:   // Ghép tầng – R23 / R404A – bar tuyệt đối
      return snprintf(out, n,
        "{\"P_bayhoi_thap\":%.3f,\"P_ngung_thap\":%.2f,\"T_hut_thap\":%.1f,\"T_day_thap\":%.1f,"
        "\"T_long_thap\":%.1f,\"P_bayhoi_cao\":%.3f,\"P_ngung_cao\":%.2f,\"T_hut_cao\":%.1f,"
        "\"T_day_cao\":%.1f,\"T_long_cao\":%.1f}",
        1.14f + 0.05f * w + nhieu(0.01f), 10.1f + 0.3f * w + nhieu(0.03f), -70.0f + 2.0f * w + nhieu(0.2f),
        55.0f + 3.0f * w + nhieu(0.3f), -33.0f + 0.8f * w + nhieu(0.2f), 1.64f + 0.06f * w + nhieu(0.01f),
        18.3f + 0.6f * w + nhieu(0.05f), -27.0f + 1.5f * w + nhieu(0.2f), 75.0f + 3.0f * w + nhieu(0.3f),
        36.0f + 1.0f * w + nhieu(0.2f));
  }
  return 0;
}

// ============================================================================
// 7. SETUP / LOOP
// ============================================================================
void setup() {
  Serial.begin(115200);
  delay(300);
  pinMode(LED_PIN, OUTPUT);
  pinMode(BUTTON_PIN, INPUT_PULLUP);
  randomSeed(esp_random());
  for (int i = 0; i < 7; i++) ud1[i] = KICH_BAN_1[BINH_THUONG][i];

  Serial.println(F("\n=== AGVC – ESP32 GIA LAP DU LIEU HE THONG LANH -> HiveMQ ==="));
  uint8_t mac[6];
  WiFi.macAddress(mac);
  snprintf(clientId, sizeof(clientId), "AGVC-ESP32-GiaLap-%02X%02X%02X", mac[3], mac[4], mac[5]);

  ketNoiWiFi();
  if (ROOT_CA) {
    if (WiFi.isConnected()) dongBoThoiGian();
    net.setCACert(ROOT_CA);
  } else {
    net.setInsecure();
  }
  mqtt.setServer(MQTT_HOST, MQTT_PORT);
  mqtt.setBufferSize(512);           // bản tin ứng dụng 4 dài ~330 byte (> 256 mặc định)
  mqtt.setKeepAlive(30);
  mqtt.setSocketTimeout(10);
  inTroGiup();
  inTrangThai();
  tCapNhat = millis();
  for (int ud = 1; ud <= 4; ud++)                       // lệch pha 0,4 s giữa các ứng dụng
    tGui[ud] = tCapNhat - CHU_KY_GUI_MS + ud * 400;
}

void loop() {
  xuLySerial();
  xuLyNut();

  uint32_t now = millis();
  float dt = (now - tCapNhat) / 1000.0f;
  if (dt >= 0.5f) { capNhatUD1(dt); tCapNhat = now; }

  if (!WiFi.isConnected()) {
    digitalWrite(LED_PIN, (now / 1000) % 2);           // nháy chậm: mất WiFi
    if (now - tKetNoi > 10000) { tKetNoi = now; WiFi.reconnect(); }
    return;
  }
  if (!mqtt.connected()) {
    digitalWrite(LED_PIN, (now / 200) % 2);            // nháy nhanh: mất MQTT
    if (now - tKetNoi > 5000) { tKetNoi = now; ketNoiMQTT(); }
    return;
  }
  mqtt.loop();

  for (int ud = 1; ud <= 4; ud++) {
    if (!BAT_UNG_DUNG[ud] || now - tGui[ud] < CHU_KY_GUI_MS) continue;
    tGui[ud] = now;
    int len = taoBanTin(ud, buf, sizeof(buf));
    if (len <= 0 || len >= (int)sizeof(buf)) continue;
    digitalWrite(LED_PIN, HIGH);
    bool ok = mqtt.publish(TOPIC[ud], buf);
    digitalWrite(LED_PIN, LOW);
    if (ok) soBanTin++;
    Serial.printf("[UD%d %s] %s %s\n", ud, ok ? "OK" : "LOI", TOPIC[ud], buf);
  }
}

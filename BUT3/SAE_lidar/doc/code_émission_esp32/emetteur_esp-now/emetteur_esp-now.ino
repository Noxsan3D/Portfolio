/*
  ÉMETTEUR - SPÉCIAL ESP32-C3 SUPER MINI
  LiDAR : LD19 (230400 bauds)
  Pinout : Basé sur votre image (RX=20, TX=21)
*/
#include <esp_now.h>
#include <WiFi.h>
#include <esp_wifi.h>

// ADRESSE MAC DE VOTRE RÉCEPTEUR
uint8_t broadcastAddress[] = {0xE8, 0x06, 0x90, 0xA0, 0xDC, 0x2C}; 

#define WIFI_CHANNEL 1

// --- PINS SELON VOTRE IMAGE "SUPER MINI" ---
// Le LiDAR envoie sur son TX, donc l'ESP32 doit recevoir sur son RX.
#define LIDAR_RX_PIN 10  // Connecter le fil TX du LiDAR ici
#define LIDAR_TX_PIN 21  // Connecter le fil RX du LiDAR ici

// Le LD19 communique à cette vitesse
#define LIDAR_BAUD_RATE 230400 

esp_now_peer_info_t peerInfo;

// Callback vide pour éviter les erreurs de compilation
void OnDataSent(const uint8_t *mac_addr, esp_now_send_status_t status) {}

void setup() {
  // Optionnel : Debug USB si besoin, mais attention car USB est natif sur le C3
  // Serial.begin(115200);

  // Initialisation du Serial1 sur les pins 10 et 21
  Serial1.begin(LIDAR_BAUD_RATE, SERIAL_8N1, LIDAR_RX_PIN, LIDAR_TX_PIN);

  WiFi.mode(WIFI_STA);
  
  // Forçage du canal WiFi
  esp_wifi_set_promiscuous(true);
  esp_wifi_set_channel(WIFI_CHANNEL, WIFI_SECOND_CHAN_NONE);
  esp_wifi_set_promiscuous(false);

  if (esp_now_init() != ESP_OK) {
    return;
  }

  // Enregistrement du callback (avec le cast pour éviter l'erreur de compilation C3)
  esp_now_register_send_cb((esp_now_send_cb_t)OnDataSent);

  // Appairage
  memcpy(peerInfo.peer_addr, broadcastAddress, 6);
  peerInfo.channel = WIFI_CHANNEL;  
  peerInfo.encrypt = false;
  
  if (esp_now_add_peer(&peerInfo) != ESP_OK) {
    return;
  }
}

void loop() {
  // Vérification si des données arrivent du LiDAR sur le pin 20
  int availableBytes = Serial1.available();
  
  if (availableBytes > 0) {
    // Lecture des données
    int len = min(availableBytes, 250);
    uint8_t buffer[250];
    Serial1.readBytes(buffer, len);

    // Envoi via ESP-NOW vers le récepteur
    esp_now_send(broadcastAddress, buffer, len);
  }
}
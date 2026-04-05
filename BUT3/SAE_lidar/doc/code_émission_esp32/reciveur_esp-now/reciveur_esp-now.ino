/*
  RÉCEPTEUR - MODE "TRANSPARENT" PUR
  Vitesse : 230400 bauds (Requis pour LD19)
*/
#include <esp_now.h>
#include <WiFi.h>
#include <esp_wifi.h>

#define WIFI_CHANNEL 1

// Callback de réception
void OnDataRecv(const esp_now_recv_info_t * info, const uint8_t *incomingData, int len) {
  // Envoi direct des données binaires au PC
  Serial.write(incomingData, len);
}

void setup() {
  // *** VITESSE CRITIQUE : Doit correspondre au logiciel PC ***
  Serial.begin(230400);
  
  WiFi.mode(WIFI_STA);

  // Forçage canal silencieux
  esp_wifi_set_promiscuous(true);
  esp_wifi_set_channel(WIFI_CHANNEL, WIFI_SECOND_CHAN_NONE);
  esp_wifi_set_promiscuous(false);

  // Init ESP-NOW sans message d'erreur texte (pour ne pas perturber le logiciel)
  if (esp_now_init() != ESP_OK) {
    return; 
  }

  esp_now_register_recv_cb(OnDataRecv);
}

void loop() {
  delay(1); 
}
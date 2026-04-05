#include <WiFi.h>
#include <WebServer.h>
#include "driver/mcpwm_prelude.h"

// ==========================================
// CONFIGURATION UTILISATEUR
// ==========================================

// 1. Réseau Maison (Prioritaire)
const char* ssid_sta = "Nox";
const char* password_sta = "123456789";

// 2. Réseau de Secours (Généré par l'ESP32)
const char* ssid_ap = "Labo_Secours";
const char* password_ap = "oscilloscope";

// 3. Mappage des Pins (XIAO ESP32S3)
const int PIN_S1 = 2; // D0
const int PIN_S2 = 3; // D1
const int PIN_S3 = 4; // D2
const int PIN_S4 = 5; // D3

// ==========================================
// VARIABLES GLOBALES
// ==========================================

volatile double freq_S1 = 1000.0;
volatile int duty_S1 = 50;
volatile int phase_S2 = 0;
volatile int n_factor = 0;
volatile int phase_S4 = 0;

// États d'activation (ON/OFF)
bool en_S1 = true;
bool en_S2 = true;
bool en_S3 = true;
bool en_S4 = true;

// Gestion Reconnexion WiFi
unsigned long lastWifiCheck = 0;
const unsigned long wifiInterval = 60000; // Vérifier toutes les 60s

WebServer server(80);

// Objets du moteur MCPWM
// --- NOUVEAU : Traçage des fréquences et Double Sync ---
double last_freq_S1 = -1.0;
int last_n_factor = -1;
mcpwm_sync_handle_t soft_sync0 = NULL; // Pour Groupe 0 (S1/S2)
mcpwm_sync_handle_t soft_sync1 = NULL; // Pour Groupe 1 (S3/S4)

mcpwm_timer_handle_t timer0 = NULL; // Pour S1 & S2
mcpwm_timer_handle_t timer1 = NULL; // Pour S3 & S4
mcpwm_cmpr_handle_t comparator_s1 = NULL;
mcpwm_cmpr_handle_t comparator_s2_start = NULL;
mcpwm_cmpr_handle_t comparator_s2_end = NULL;
mcpwm_cmpr_handle_t comparator_s3 = NULL;
mcpwm_cmpr_handle_t comparator_s4_start = NULL;
mcpwm_cmpr_handle_t comparator_s4_end = NULL;
mcpwm_gen_handle_t generator_s1 = NULL;
mcpwm_gen_handle_t generator_s2 = NULL;
mcpwm_gen_handle_t generator_s3 = NULL;
mcpwm_gen_handle_t generator_s4 = NULL;

// ==========================================
// INTERFACE WEB (HTML/CSS/JS)
// ==========================================
const char index_html[] PROGMEM = R"rawliteral(
<!DOCTYPE HTML>
<html lang="fr">
<head>
<meta charset="UTF-8">
<title>Labo Generator</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
:root { --primary: #7c3aed; --bg: #f8fafc; --card: #ffffff; --text: #1e293b; --success: #10b981; }
body { font-family: 'Segoe UI', sans-serif; background: var(--bg); color: var(--text); margin: 0; padding-bottom: 50px; }
.navbar { background: var(--primary); color: white; padding: 15px; display: flex; align-items: center; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.1); position: sticky; top: 0; z-index: 100; }
h1 { margin: 0; font-size: 1.1rem; flex-grow: 1; }
.activity-led { width: 12px; height: 12px; background-color: #cbd5e1; border-radius: 50%; margin-left: 10px; transition: 0.3s; border: 2px solid rgba(255,255,255,0.3); }
.led-active { background-color: #fbbf24; box-shadow: 0 0 8px #fbbf24; }
.led-ok { background-color: #4ade80; box-shadow: 0 0 8px #4ade80; }
.container { max-width: 600px; margin: 20px auto; padding: 0 15px; }

/* Cartes */
.card { background: var(--card); border-radius: 12px; padding: 20px; margin-bottom: 15px; box-shadow: 0 2px 4px rgba(0,0,0,0.05); border: 1px solid #e2e8f0; }
.card-header { display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid #e2e8f0; padding-bottom: 10px; margin-bottom: 15px; }
.header-left { display: flex; align-items: center; gap: 10px; }
.card-title { font-weight: bold; color: #334155; }
.badge { background: #e0f2fe; color: #0369a1; padding: 4px 8px; border-radius: 4px; font-size: 0.75em; font-weight: bold; }

/* Switch ON/OFF */
.switch { position: relative; display: inline-block; width: 44px; height: 24px; }
.switch input { opacity: 0; width: 0; height: 0; }
.slider { position: absolute; cursor: pointer; top: 0; left: 0; right: 0; bottom: 0; background-color: #ccc; transition: .4s; border-radius: 34px; }
.slider:before { position: absolute; content: ""; height: 18px; width: 18px; left: 3px; bottom: 3px; background-color: white; transition: .4s; border-radius: 50%; }
input:checked + .slider { background-color: var(--success); }
input:checked + .slider:before { transform: translateX(20px); }

/* Inputs */
label { display: block; margin-bottom: 5px; font-weight: 500; font-size: 0.9em; }
.input-row { display: flex; align-items: center; gap: 10px; margin-bottom: 15px; }
input[type=range] { flex-grow: 1; accent-color: var(--primary); height: 8px; cursor: pointer; }
input[type=number] { width: 75px; padding: 8px; border: 1px solid #cbd5e1; border-radius: 6px; text-align: center; font-weight: bold; font-size: 1rem; }
.footer-info { text-align: center; color: #94a3b8; font-size: 0.8em; margin-top: 30px; }
</style>
</head>
<body>

<div class="navbar">
<h1>🎛️ Labo Generator</h1>
<div id="led" class="activity-led"></div>
</div>

<div class="container">
<div class="card">
<div class="card-header">
<div class="header-left"><span class="card-title">S1 (Maître)</span><span class="badge">D2</span></div>
<label class="switch"><input type="checkbox" id="en_s1" checked onchange="liveUpdate('en_s1', this.checked)"><span class="slider"></span></label>
</div>
<label>Fréquence (Hz) [200 - 20k]</label>
<div class="input-row">
<input type="range" id="freq_slider" min="200" max="20000" value="1000" oninput="liveUpdate('freq', this.value); calcF3()">
<input type="number" id="freq" value="1000" min="200" max="20000" oninput="liveUpdate('freq', this.value); calcF3()">
</div>
<label>Duty Cycle (%)</label>
<div class="input-row">
<input type="range" id="duty_slider" min="1" max="99" value="50" oninput="liveUpdate('duty', this.value)">
<input type="number" id="duty" value="50" oninput="liveUpdate('duty', this.value)">
</div>
</div>

<div class="card">
<div class="card-header">
<div class="header-left"><span class="card-title">S2 (Déphasé)</span><span class="badge">D3</span></div>
<label class="switch"><input type="checkbox" id="en_s2" checked onchange="liveUpdate('en_s2', this.checked)"><span class="slider"></span></label>
</div>
<label>Phase (°)</label>
<div class="input-row">
<input type="range" id="ph2_slider" min="0" max="360" value="0" oninput="liveUpdate('ph2', this.value)">
<input type="number" id="ph2" value="0" oninput="liveUpdate('ph2', this.value)">
</div>
</div>

<div class="card">
<div class="card-header">
<div class="header-left"><span class="card-title">S3 & S4 (Harmoniques)</span><span class="badge">D4/D5</span></div>
<div style="display:flex; gap:10px;">
<label class="switch" title="Activer S3"><input type="checkbox" id="en_s3" checked onchange="liveUpdate('en_s3', this.checked)"><span class="slider"></span></label>
<label class="switch" title="Activer S4"><input type="checkbox" id="en_s4" checked onchange="liveUpdate('en_s4', this.checked)"><span class="slider"></span></label>
</div>
</div>
<label>Facteur n (0-10)</label>
<div class="input-row">
<input type="range" id="n_val_slider" min="0" max="10" value="0" oninput="liveUpdate('n_val', this.value); calcF3()">
<input type="number" id="n_val" value="0" min="0" max="10" oninput="liveUpdate('n_val', this.value); calcF3()">
</div>
<p style="font-size:0.8em; color:#64748b; margin-top:-10px;">Fréquence S3 : <strong id="f3_display">1000</strong> Hz</p>
<label>Phase S4 (°)</label>
<div class="input-row">
<input type="range" id="ph4_slider" min="0" max="360" value="0" oninput="liveUpdate('ph4', this.value)">
<input type="number" id="ph4" value="0" oninput="liveUpdate('ph4', this.value)">
</div>
</div>
<div class="footer-info">Mode Hybride Auto • XIAO S3</div>
</div>

<script>
let debounceTimer;
const led = document.getElementById("led");

function liveUpdate(id, val) {
var numBox = document.getElementById(id);
var slider = document.getElementById(id + "_slider");
if (numBox && slider) { numBox.value = val; slider.value = val; }
led.className = "activity-led led-active";
clearTimeout(debounceTimer);
debounceTimer = setTimeout(() => { sendData(); }, 100);
}

function calcF3() {
let f1 = parseFloat(document.getElementById('freq').value);
let n = parseInt(document.getElementById('n_val').value);
document.getElementById('f3_display').innerText = (f1 * (0.5 * n + 1)).toFixed(0);
}

function sendData() {
var params = [
"f=" + document.getElementById('freq').value,
"d=" + document.getElementById('duty').value,
"p2=" + document.getElementById('ph2').value,
"n=" + document.getElementById('n_val').value,
"p4=" + document.getElementById('ph4').value,
"e1=" + (document.getElementById('en_s1').checked ? 1 : 0),
"e2=" + (document.getElementById('en_s2').checked ? 1 : 0),
"e3=" + (document.getElementById('en_s3').checked ? 1 : 0),
"e4=" + (document.getElementById('en_s4').checked ? 1 : 0)
].join("&");
var xhr = new XMLHttpRequest();
xhr.open("GET", "/set?" + params, true);
xhr.send();
xhr.onload = function() {
if (xhr.status == 200) { led.className = "activity-led led-ok"; setTimeout(() => { led.className = "activity-led"; }, 500); }
else { led.style.backgroundColor = "red"; }
}
}
</script>
</body>
</html>
)rawliteral";

// ==========================================
// FONCTIONS HARDWARE (MCPWM)
// ==========================================

void initPWM() {
  // --- 1. TIMERS ---
  mcpwm_timer_config_t timer_config0 = { .group_id = 0, .clk_src = MCPWM_TIMER_CLK_SRC_DEFAULT, .resolution_hz = 10000000, .count_mode = MCPWM_TIMER_COUNT_MODE_UP, .period_ticks = 10000 };
  mcpwm_new_timer(&timer_config0, &timer0);
  
  mcpwm_timer_config_t timer_config1 = { .group_id = 1, .clk_src = MCPWM_TIMER_CLK_SRC_DEFAULT, .resolution_hz = 10000000, .count_mode = MCPWM_TIMER_COUNT_MODE_UP, .period_ticks = 10000 };
  mcpwm_new_timer(&timer_config1, &timer1);

  // --- NOUVEAU : DOUBLE SOFT SYNC POUR LES DEUX GROUPES ---
  mcpwm_soft_sync_config_t soft_sync_cfg = {};
  mcpwm_new_soft_sync_src(&soft_sync_cfg, &soft_sync0);
  mcpwm_new_soft_sync_src(&soft_sync_cfg, &soft_sync1);

  mcpwm_timer_sync_phase_config_t sync_phase_cfg0 = { .sync_src = soft_sync0, .count_value = 0, .direction = MCPWM_TIMER_DIRECTION_UP };
  mcpwm_timer_set_phase_on_sync(timer0, &sync_phase_cfg0);
  
  mcpwm_timer_sync_phase_config_t sync_phase_cfg1 = { .sync_src = soft_sync1, .count_value = 0, .direction = MCPWM_TIMER_DIRECTION_UP };
  mcpwm_timer_set_phase_on_sync(timer1, &sync_phase_cfg1);

  // --- 2. OPERATORS ---
  mcpwm_operator_config_t op_config = { .group_id = 0 };
  mcpwm_oper_handle_t op0 = NULL, op1 = NULL;
  mcpwm_new_operator(&op_config, &op0); mcpwm_new_operator(&op_config, &op1);
  mcpwm_operator_connect_timer(op0, timer0); mcpwm_operator_connect_timer(op1, timer0);

  mcpwm_operator_config_t op_config2 = { .group_id = 1 };
  mcpwm_oper_handle_t op2 = NULL, op3 = NULL;
  mcpwm_new_operator(&op_config2, &op2); mcpwm_new_operator(&op_config2, &op3);
  mcpwm_operator_connect_timer(op2, timer1); mcpwm_operator_connect_timer(op3, timer1);

  // --- 3. COMPARATORS ---
  mcpwm_comparator_config_t cmpr_cfg = { .flags = {0} };
  mcpwm_new_comparator(op0, &cmpr_cfg, &comparator_s1);
  mcpwm_new_comparator(op1, &cmpr_cfg, &comparator_s2_start); mcpwm_new_comparator(op1, &cmpr_cfg, &comparator_s2_end);
  mcpwm_new_comparator(op2, &cmpr_cfg, &comparator_s3);
  mcpwm_new_comparator(op3, &cmpr_cfg, &comparator_s4_start); mcpwm_new_comparator(op3, &cmpr_cfg, &comparator_s4_end);

  // --- 4. GENERATORS ---
  mcpwm_generator_config_t gen_cfg = { .gen_gpio_num = PIN_S1 };
  mcpwm_new_generator(op0, &gen_cfg, &generator_s1);
  gen_cfg.gen_gpio_num = PIN_S2; mcpwm_new_generator(op1, &gen_cfg, &generator_s2);
  gen_cfg.gen_gpio_num = PIN_S3; mcpwm_new_generator(op2, &gen_cfg, &generator_s3);
  gen_cfg.gen_gpio_num = PIN_S4; mcpwm_new_generator(op3, &gen_cfg, &generator_s4);

  // Configuration statique S1 & S3
  mcpwm_generator_set_action_on_timer_event(generator_s1, MCPWM_GEN_TIMER_EVENT_ACTION(MCPWM_TIMER_DIRECTION_UP, MCPWM_TIMER_EVENT_EMPTY, MCPWM_GEN_ACTION_HIGH));
  mcpwm_generator_set_action_on_compare_event(generator_s1, MCPWM_GEN_COMPARE_EVENT_ACTION(MCPWM_TIMER_DIRECTION_UP, comparator_s1, MCPWM_GEN_ACTION_LOW));
  
  mcpwm_generator_set_action_on_timer_event(generator_s3, MCPWM_GEN_TIMER_EVENT_ACTION(MCPWM_TIMER_DIRECTION_UP, MCPWM_TIMER_EVENT_EMPTY, MCPWM_GEN_ACTION_HIGH));
  mcpwm_generator_set_action_on_compare_event(generator_s3, MCPWM_GEN_COMPARE_EVENT_ACTION(MCPWM_TIMER_DIRECTION_UP, comparator_s3, MCPWM_GEN_ACTION_LOW));

  // --- 5. START TIMERS ---
  mcpwm_timer_enable(timer0); 
  mcpwm_timer_enable(timer1);
  
  mcpwm_timer_start_stop(timer0, MCPWM_TIMER_START_NO_STOP);
  mcpwm_timer_start_stop(timer1, MCPWM_TIMER_START_NO_STOP);
}

void updateSignals() {
  if (timer0 == NULL) initPWM();

  if(freq_S1 < 200.0) freq_S1 = 200.0;
  
  uint32_t resolution = 10000000;
  uint32_t period_ticks_s1 = resolution / freq_S1;
  double freq_S3 = freq_S1 * ((0.5 * n_factor) + 1.0);
  uint32_t period_ticks_s3 = resolution / freq_S3;

  // --- NOUVEAU : ISOLATION DES CHANGEMENTS ---
  bool freq_changed = (freq_S1 != last_freq_S1) || (n_factor != last_n_factor);

  if (freq_changed) {
      mcpwm_timer_set_period(timer0, period_ticks_s1);
      mcpwm_timer_set_period(timer1, period_ticks_s3);
      last_freq_S1 = freq_S1;
      last_n_factor = n_factor;
  }

  // --- CALCULS DES TICKS (Toujours exécuté pour mettre à jour la phase) ---
  uint32_t duty_ticks_s1 = (uint32_t)(period_ticks_s1 * (duty_S1 / 100.0));
  uint32_t phase_ticks_s2 = (uint32_t)(period_ticks_s1 * (phase_S2 / 360.0));
  uint32_t duty_end_s2 = (phase_ticks_s2 + duty_ticks_s1) % period_ticks_s1;

  uint32_t duty_ticks_s3 = (uint32_t)(period_ticks_s3 * (duty_S1 / 100.0));
  uint32_t phase_ticks_s4 = (uint32_t)(period_ticks_s3 * (phase_S4 / 360.0));
  uint32_t duty_end_s4 = (phase_ticks_s4 + duty_ticks_s3) % period_ticks_s3;

  mcpwm_comparator_set_compare_value(comparator_s1, duty_ticks_s1);
  mcpwm_comparator_set_compare_value(comparator_s3, duty_ticks_s3);

  // --- LOGIQUE ANTI-WRAP-AROUND POUR S2 ---
  mcpwm_comparator_set_compare_value(comparator_s2_start, phase_ticks_s2);
  mcpwm_comparator_set_compare_value(comparator_s2_end, duty_end_s2);

  if (duty_end_s2 > phase_ticks_s2) {
      mcpwm_generator_set_action_on_timer_event(generator_s2, MCPWM_GEN_TIMER_EVENT_ACTION(MCPWM_TIMER_DIRECTION_UP, MCPWM_TIMER_EVENT_EMPTY, MCPWM_GEN_ACTION_LOW));
      mcpwm_generator_set_action_on_compare_event(generator_s2, MCPWM_GEN_COMPARE_EVENT_ACTION(MCPWM_TIMER_DIRECTION_UP, comparator_s2_start, MCPWM_GEN_ACTION_HIGH));
      mcpwm_generator_set_action_on_compare_event(generator_s2, MCPWM_GEN_COMPARE_EVENT_ACTION(MCPWM_TIMER_DIRECTION_UP, comparator_s2_end, MCPWM_GEN_ACTION_LOW));
  } else {
      mcpwm_generator_set_action_on_timer_event(generator_s2, MCPWM_GEN_TIMER_EVENT_ACTION(MCPWM_TIMER_DIRECTION_UP, MCPWM_TIMER_EVENT_EMPTY, MCPWM_GEN_ACTION_HIGH));
      mcpwm_generator_set_action_on_compare_event(generator_s2, MCPWM_GEN_COMPARE_EVENT_ACTION(MCPWM_TIMER_DIRECTION_UP, comparator_s2_end, MCPWM_GEN_ACTION_LOW));
      mcpwm_generator_set_action_on_compare_event(generator_s2, MCPWM_GEN_COMPARE_EVENT_ACTION(MCPWM_TIMER_DIRECTION_UP, comparator_s2_start, MCPWM_GEN_ACTION_HIGH));
  }

  // --- LOGIQUE ANTI-WRAP-AROUND POUR S4 ---
  mcpwm_comparator_set_compare_value(comparator_s4_start, phase_ticks_s4);
  mcpwm_comparator_set_compare_value(comparator_s4_end, duty_end_s4);

  if (duty_end_s4 > phase_ticks_s4) {
      mcpwm_generator_set_action_on_timer_event(generator_s4, MCPWM_GEN_TIMER_EVENT_ACTION(MCPWM_TIMER_DIRECTION_UP, MCPWM_TIMER_EVENT_EMPTY, MCPWM_GEN_ACTION_LOW));
      mcpwm_generator_set_action_on_compare_event(generator_s4, MCPWM_GEN_COMPARE_EVENT_ACTION(MCPWM_TIMER_DIRECTION_UP, comparator_s4_start, MCPWM_GEN_ACTION_HIGH));
      mcpwm_generator_set_action_on_compare_event(generator_s4, MCPWM_GEN_COMPARE_EVENT_ACTION(MCPWM_TIMER_DIRECTION_UP, comparator_s4_end, MCPWM_GEN_ACTION_LOW));
  } else {
      mcpwm_generator_set_action_on_timer_event(generator_s4, MCPWM_GEN_TIMER_EVENT_ACTION(MCPWM_TIMER_DIRECTION_UP, MCPWM_TIMER_EVENT_EMPTY, MCPWM_GEN_ACTION_HIGH));
      mcpwm_generator_set_action_on_compare_event(generator_s4, MCPWM_GEN_COMPARE_EVENT_ACTION(MCPWM_TIMER_DIRECTION_UP, comparator_s4_end, MCPWM_GEN_ACTION_LOW));
      mcpwm_generator_set_action_on_compare_event(generator_s4, MCPWM_GEN_COMPARE_EVENT_ACTION(MCPWM_TIMER_DIRECTION_UP, comparator_s4_start, MCPWM_GEN_ACTION_HIGH));
  }

  mcpwm_generator_set_force_level(generator_s1, en_S1 ? -1 : 0, true);
  mcpwm_generator_set_force_level(generator_s2, en_S2 ? -1 : 0, true);
  mcpwm_generator_set_force_level(generator_s3, en_S3 ? -1 : 0, true);
  mcpwm_generator_set_force_level(generator_s4, en_S4 ? -1 : 0, true);

  // --- NOUVEAU : ALIGNEMENT PARFAIT SEULEMENT SI LA FREQUENCE CHANGE ---
  if (freq_changed) {
      mcpwm_soft_sync_activate(soft_sync0);
      mcpwm_soft_sync_activate(soft_sync1);
  }

  Serial.printf("UPDATE -> F:%.0fHz | S1:%d S2:%d S3:%d S4:%d\n", freq_S1, en_S1, en_S2, en_S3, en_S4);
}

void handleSet() {
if (server.hasArg("f")) freq_S1 = server.arg("f").toDouble();
if (server.hasArg("d")) duty_S1 = server.arg("d").toInt();
if (server.hasArg("p2")) phase_S2 = server.arg("p2").toInt();
if (server.hasArg("n")) n_factor = server.arg("n").toInt();
if (server.hasArg("p4")) phase_S4 = server.arg("p4").toInt();
if (server.hasArg("e1")) en_S1 = server.arg("e1").toInt();
if (server.hasArg("e2")) en_S2 = server.arg("e2").toInt();
if (server.hasArg("e3")) en_S3 = server.arg("e3").toInt();
if (server.hasArg("e4")) en_S4 = server.arg("e4").toInt();

updateSignals();
server.send(200, "text/plain", "OK");
}

// ==========================================
// SETUP & LOOP (Mode Double Réseau)
// ==========================================

void setup() {
Serial.begin(115200);
// 1. Initialiser le mode Double (AP + STA)
WiFi.mode(WIFI_AP_STA);
// 2. Lancer le Point d'Accès de secours (Toujours actif)
WiFi.softAP(ssid_ap, password_ap);
Serial.print("\n[AP Secours] Actif: "); Serial.println(ssid_ap);
Serial.print("[AP IP] "); Serial.println(WiFi.softAPIP());

// 3. Tenter la connexion Maison (Non-bloquant pour le code, bloquant 5s ici)
Serial.print("[STA] Tentative connexion a "); Serial.println(ssid_sta);
WiFi.begin(ssid_sta, password_sta);
unsigned long startAttempt = millis();
while (WiFi.status() != WL_CONNECTED && millis() - startAttempt < 5000) {
delay(200);
Serial.print(".");
}
Serial.println();

if (WiFi.status() == WL_CONNECTED) {
Serial.println("[STA] CONNECTE A NOX !");
Serial.print("[STA IP] "); Serial.println(WiFi.localIP());
} else {
Serial.println("[STA] Echec. Reessaye en arriere-plan...");
}

// 4. Serveur Web et Signaux
server.on("/", []() { server.send(200, "text/html", index_html); });
server.on("/set", handleSet);
server.begin();

initPWM();
updateSignals();
}

void loop() {
server.handleClient();
// Tâche de fond : Reconnexion automatique si perte réseau
if (WiFi.status() != WL_CONNECTED) {
unsigned long currentMillis = millis();
if (currentMillis - lastWifiCheck >= wifiInterval) {
lastWifiCheck = currentMillis;
Serial.println("[Background] Tentative reconnexion Nox...");
WiFi.disconnect();
WiFi.reconnect(); // Reconnect est mieux adapté pour le background
}
} else {
lastWifiCheck = millis(); // Reset timer si connecté
}
delay(2);
}
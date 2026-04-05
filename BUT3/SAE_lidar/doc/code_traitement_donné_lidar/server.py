import time
import threading
from threading import Lock
import serial
import serial.tools.list_ports
import numpy as np
import socket
import qrcode
import tkinter as tk
import math
import json
import os
import struct
from PIL import Image, ImageTk 
from flask import Flask, render_template
from flask_socketio import SocketIO

# Gestion sécurisée de keyboard (nécessite souvent root/admin)
try:
    import keyboard
    KEYBOARD_AVAILABLE = True
except ImportError:
    print("Module 'keyboard' non trouvé ou erreur de permissions. Les raccourcis clavier sont désactivés.")
    KEYBOARD_AVAILABLE = False

# --- Configuration Web ---
app = Flask(__name__)
socketio = SocketIO(app, cors_allowed_origins='*', async_mode='threading')

# ==========================================
# 1. OUTILS MATHÉMATIQUES & ALGORITHMES
# ==========================================

def find_intersection(p1_list, p2_list):
    if len(p1_list) < 2 or len(p2_list) < 2: return None

    # Mur A
    ax, ay = np.mean(p1_list, axis=0)
    vx_a, vy_a = p1_list[-1] - p1_list[0]
    
    # Mur B
    bx, by = np.mean(p2_list, axis=0)
    vx_b, vy_b = p2_list[-1] - p2_list[0]

    # Normalisation
    norm_a = math.hypot(vx_a, vy_a)
    norm_b = math.hypot(vx_b, vy_b)
    if norm_a < 1 or norm_b < 1: return None
    vx_a /= norm_a; vy_a /= norm_a
    vx_b /= norm_b; vy_b /= norm_b

    # Si les murs sont parallèles
    dot = vx_a * vx_b + vy_a * vy_b
    if abs(dot) > 0.95: return None 

    # Calcul d'intersection
    det = vx_a * -vy_b - vy_a * -vx_b
    if abs(det) < 1e-6: return None

    dx = bx - ax
    dy = by - ay
    t = (dx * -vy_b - dy * -vx_b) / det

    ix = ax + t * vx_a
    iy = ay + t * vy_a
    
    if math.hypot(ix, iy) > 10000: return None
    
    return {'x': ix, 'y': iy}

def smooth_contours(points, iterations=2):
    if len(points) < 3: return points
    
    smoothed = list(points)
    n = len(smoothed)
    
    for _ in range(iterations):
        new_pass = []
        for i in range(n):
            prev_p = smoothed[(i - 1) % n]
            curr_p = smoothed[i]
            next_p = smoothed[(i + 1) % n]
            
            avg_x = 0.25 * prev_p['x'] + 0.5 * curr_p['x'] + 0.25 * next_p['x']
            avg_y = 0.25 * prev_p['y'] + 0.5 * curr_p['y'] + 0.25 * next_p['y']
            
            new_pass.append({'x': avg_x, 'y': avg_y})
        smoothed = new_pass
        
    return smoothed

class SimpleTracker:
    def __init__(self, obj_id, x, y):
        self.id = obj_id
        self.x = x
        self.y = y
        self.vx = 0
        self.vy = 0
        self.last_seen = time.time()

    def update(self, mx, my, dt):
        alpha = 0.7 
        self.x = self.x * (1 - alpha) + mx * alpha
        self.y = self.y * (1 - alpha) + my * alpha
        self.last_seen = time.time()

# ==========================================
# 2. CŒUR DU SYSTÈME (LiDAR)
# ==========================================

class HeadlessLiDAR:
    def __init__(self):
        self.serial_port = None
        self.is_reading = False
        self.simulation_mode = False
        self.buffer = bytearray()
        self.lock = Lock()
        
        self.lidar_data_angle = []
        self.lidar_data_dist = []
        
        # Calibration
        self.is_calibrating = False
        self.calibration_end_time = 0
        self.reference_map = np.full(360, np.nan) 
        self.calibration_buffer = [[] for _ in range(360)]
        self.detection_active = False
        self.detection_threshold = 200 
        self.calibration_min_dist = 400 
        self.last_walls_coords = [] 
        
        # Tracking
        self.trackers = []
        self.next_id = 1
        
        self.load_map()

    def connect(self, auto_sim=False):
        ports = serial.tools.list_ports.comports()
        port_names = [p.device for p in ports]
        # Priorité à COM6, sinon le premier dispo
        target_port = "COM6" if "COM6" in port_names else (port_names[0] if port_names else None)

        if target_port:
            try:
                self.serial_port = serial.Serial(target_port, 230400, timeout=0.1)
                self.is_reading = True
                self.simulation_mode = False
                print(f"--- LiDAR Connecté sur {target_port} (Simulation OFF) ---")
                
                if threading.active_count() < 3: 
                    threading.Thread(target=self.read_loop, daemon=True).start()
                    threading.Thread(target=self.process_loop, daemon=True).start()
                return True
            except Exception as e:
                print(f"Erreur connexion: {e}")
                if auto_sim: self.start_simulation()
                return False
        else:
            print("Aucun port COM trouvé.")
            if auto_sim: self.start_simulation()
            return False

    def start_simulation(self):
        self.is_reading = True
        self.simulation_mode = True
        print("--- MODE SIMULATION ACTIVÉ ---")
        if threading.active_count() < 3:
             threading.Thread(target=self.read_loop, daemon=True).start()
             threading.Thread(target=self.process_loop, daemon=True).start()

    def simulate_scan(self):
        sim_angles = []
        sim_dists = []
        for deg in range(0, 360, 1):
            rad = np.deg2rad(deg)
            w_x = 2000; w_y = 1500
            dist_x = abs(w_x / math.cos(rad)) if abs(math.cos(rad)) > 0.01 else 99999
            dist_y = abs(w_y / math.sin(rad)) if abs(math.sin(rad)) > 0.01 else 99999
            dist = min(dist_x, dist_y) + np.random.randint(-20, 20)
            sim_angles.append(rad)
            sim_dists.append(dist)
        return sim_angles, sim_dists

    def read_loop(self):
        while self.is_reading:
            if self.simulation_mode:
                angles, dists = self.simulate_scan()
                with self.lock:
                    self.lidar_data_angle.extend(angles)
                    self.lidar_data_dist.extend(dists)
                if self.is_calibrating:
                    for a, d in zip(angles, dists):
                         if d > self.calibration_min_dist:
                            self.calibration_buffer[int(np.rad2deg(a)) % 360].append(d)
                time.sleep(0.1) 
            else:
                try:
                    if self.serial_port and self.serial_port.in_waiting:
                        raw = self.serial_port.read(self.serial_port.in_waiting)
                        self.buffer.extend(raw)
                        
                        # --- OPTIMISATION BUFFER ---
                        # On traite tant qu'on a assez de données
                        while len(self.buffer) >= 47:
                            # Vérification Header (0x54, 0x2C)
                            if self.buffer[0] != 0x54 or self.buffer[1] != 0x2C:
                                # Au lieu de pop(0) qui est lent, on cherche le prochain 0x54
                                # ou on supprime le premier octet si non trouvé
                                found_idx = self.buffer.find(b'\x54', 1)
                                if found_idx != -1:
                                    del self.buffer[:found_idx]
                                else:
                                    self.buffer.clear()
                                continue
                                
                            # Packet valide potentiel
                            packet = self.buffer[:47]
                            with self.lock:
                                self.parse_packet(packet)
                            del self.buffer[:47] # Suppression rapide par slice
                    else: 
                        time.sleep(0.005)
                except Exception as e:
                    print(f"⚠️ PERTE DE CONNEXION : {e}")
                    print("➡️ Passage automatique en SIMULATION")
                    try: self.serial_port.close()
                    except: pass
                    self.serial_port = None
                    self.simulation_mode = True

    def parse_packet(self, data):
        # Vérification basique de l'intégrité (optionnel selon protocole)
        # Ici on suppose que le protocole est correct si le header match
        start = (data[5] << 8 | data[4]) / 100.0
        end = (data[43] << 8 | data[42]) / 100.0
        if end < start: end += 360
        step = (end - start) / 11.0

        for i in range(12):
            dist = data[6 + i*3] | (data[7 + i*3] << 8)
            if dist > 100:
                angle = start + step * i
                if angle >= 360: angle -= 360
                self.lidar_data_angle.append(np.deg2rad(angle))
                self.lidar_data_dist.append(dist)
                if self.is_calibrating and dist > self.calibration_min_dist:
                    self.calibration_buffer[int(angle) % 360].append(dist)

    def start_calibration(self):
        print("Commande reçue : Calibration")
        self.is_calibrating = True
        self.detection_active = False
        self.calibration_buffer = [[] for _ in range(360)]
        self.calibration_end_time = time.time() + 3 
        socketio.emit('status', {'msg': 'Calibration en cours...'})

    def save_map(self):
        try:
            # Convert NaN to None for JSON
            ref_list = [None if np.isnan(x) else x for x in self.reference_map]
            data = {"walls": self.last_walls_coords, "ref": ref_list}
            with open("map.json", "w") as f: json.dump(data, f)
            print("Map sauvegardée")
        except Exception as e: print(f"Erreur save: {e}")

    def load_map(self):
        if os.path.exists("map.json"):
            try:
                with open("map.json", "r") as f:
                    d = json.load(f)
                    self.last_walls_coords = d.get("walls", [])
                    ref_data = d.get("ref", [])
                    # Convert None back to NaN
                    self.reference_map = np.array([np.nan if x is None else x for x in ref_data])
                    
                    if len(self.reference_map) == 360:
                        self.detection_active = True
                        print("Map chargée avec succès")
            except Exception as e: print(f"Erreur load: {e}")

    def finish_calibration(self):
        self.is_calibrating = False
        
        # ETAPE 1 : WALL HUGGER
        full_scan = np.full(360, np.nan)
        for deg in range(360):
            ms = self.calibration_buffer[deg]
            if len(ms) > 0:
                dist = np.median(ms)
                if dist > self.calibration_min_dist:
                    full_scan[deg] = dist

        WINDOW_SIZE = 6
        DEPTH_TOLERANCE = 150
        cleaned_scan = np.full(360, np.nan)

        for i in range(360):
            current_dist = full_scan[i]
            if np.isnan(current_dist): continue
            
            indices = np.arange(i - WINDOW_SIZE, i + WINDOW_SIZE + 1) % 360
            neighbors = full_scan[indices]
            local_max = np.nanmax(neighbors)
            
            if current_dist >= (local_max - DEPTH_TOLERANCE):
                cleaned_scan[i] = current_dist

        # ETAPE 2 : GAP REPAIR
        final_points = []
        last_valid_idx = -1
        scan_indices = list(range(360)) + list(range(360))
        processed_indices = set()
        
        i = 0
        while i < 360: 
            if i in processed_indices: i+=1; continue
            
            if not np.isnan(cleaned_scan[i]):
                rad = np.deg2rad(i)
                dist = cleaned_scan[i]
                final_points.append({'x': dist * np.cos(rad), 'y': dist * np.sin(rad)})
                last_valid_idx = i
                processed_indices.add(i)
                i += 1
            else:
                gap_start = i
                gap_end = i
                while gap_end < len(scan_indices) and np.isnan(cleaned_scan[scan_indices[gap_end] % 360]):
                    gap_end += 1
                
                gap_size = gap_end - gap_start
                
                if 3 < gap_size < 40 and last_valid_idx != -1:
                    pts_before = []
                    for k in range(5): 
                        idx = (gap_start - 1 - k) % 360
                        d = cleaned_scan[idx]
                        if not np.isnan(d):
                            r = np.deg2rad(idx)
                            pts_before.append([d * np.cos(r), d * np.sin(r)])
                    
                    pts_after = []
                    real_end_idx = scan_indices[gap_end] % 360
                    for k in range(5):
                        idx = (real_end_idx + k) % 360
                        d = cleaned_scan[idx]
                        if not np.isnan(d):
                            r = np.deg2rad(idx)
                            pts_after.append([d * np.cos(r), d * np.sin(r)])

                    intersection = find_intersection(np.array(pts_before), np.array(pts_after))
                    if intersection:
                        final_points.append(intersection)
                
                i = gap_end

        # ETAPE 3 : REMPLISSAGE
        final_ref_map = cleaned_scan.copy()
        valid_indices = np.where(~np.isnan(final_ref_map))[0]
        
        if len(valid_indices) > 0:
            for k in range(len(valid_indices)):
                idx_a = valid_indices[k]
                idx_b = valid_indices[(k + 1) % len(valid_indices)]
                
                if idx_b > idx_a: gap_len = idx_b - idx_a
                else: gap_len = (360 - idx_a) + idx_b
                
                if 1 < gap_len < 60:
                    val_a = final_ref_map[idx_a]
                    val_b = final_ref_map[idx_b]
                    for step in range(1, gap_len):
                        current_idx = (idx_a + step) % 360
                        ratio = step / gap_len
                        final_ref_map[current_idx] = val_a * (1 - ratio) + val_b * ratio

        # ETAPE 4 : FINITION
        if len(final_points) < 10:
             socketio.emit('status', {'msg': 'Échec calibration: Pas assez de points'})
             return

        self.last_walls_coords = smooth_contours(final_points, iterations=3)
        self.reference_map = final_ref_map 
        self.detection_active = True
        self.save_map()
        socketio.emit('status', {'msg': f'Calibré: Contour fermé ({len(final_points)} pts)'})

    def process_loop(self):
        frame_count = 0 
        
        while self.is_reading:
            start_time = time.time()
            
            if self.is_calibrating:
                rem = int(self.calibration_end_time - time.time())
                if rem <= 0: self.finish_calibration()
            
            with self.lock:
                current_angles = list(self.lidar_data_angle)
                current_dists = list(self.lidar_data_dist)
                self.lidar_data_angle.clear()
                self.lidar_data_dist.clear()

            scan_binary = b''
            current_obstacles = []

            if len(current_angles) > 0:
                cur_ang = np.array(current_angles)
                cur_dist = np.array(current_dists)
                
                sx = cur_dist * np.cos(cur_ang)
                sy = cur_dist * np.sin(cur_ang)
                pts = np.empty((sx.size + sy.size,), dtype=np.float32)
                pts[0::2] = sx
                pts[1::2] = sy
                scan_binary = pts.tobytes()

                if self.detection_active:
                    deg_idx = (np.rad2deg(cur_ang).astype(int) % 360)
                    ref = self.reference_map[deg_idx]
                    # Utilisation de np.less pour éviter les warnings sur NaN
                    mask = np.less(cur_dist, (ref - self.detection_threshold), where=~np.isnan(ref)) & (~np.isnan(ref))
                    
                    if np.any(mask):
                        ox = cur_dist[mask] * np.cos(cur_ang[mask])
                        oy = cur_dist[mask] * np.sin(cur_ang[mask])
                        for i in range(len(ox)): current_obstacles.append((ox[i], oy[i]))
            
            # --- TRACKING ---
            matched = [False] * len(current_obstacles)
            active_trackers = []
            
            for t in self.trackers:
                best_dist = 500
                best_idx = -1
                for i, (ox, oy) in enumerate(current_obstacles):
                    if matched[i]: continue
                    d = math.hypot(t.x - ox, t.y - oy)
                    if d < best_dist:
                        best_dist = d
                        best_idx = i
                
                if best_idx != -1:
                    t.update(current_obstacles[best_idx][0], current_obstacles[best_idx][1], 0.1)
                    matched[best_idx] = True
                    active_trackers.append(t)
                elif (time.time() - t.last_seen) < 0.2:
                    active_trackers.append(t)
            
            for i, (ox, oy) in enumerate(current_obstacles):
                if not matched[i]:
                    new_t = SimpleTracker(self.next_id, ox, oy)
                    self.next_id += 1
                    active_trackers.append(new_t)
            self.trackers = active_trackers

            tracker_data = [{'id': t.id, 'x': int(t.x), 'y': int(t.y), 'vx':int(t.vx)} for t in self.trackers]
            
            payload = {
                'scan_binary': scan_binary,
                'trackers': tracker_data
            }
            # Envoi des murs moins fréquent pour économiser la bande passante
            if frame_count % 60 == 0 or self.is_calibrating:
                payload['walls'] = self.last_walls_coords

            socketio.emit('lidar_update', payload)
            frame_count += 1

            process_duration = time.time() - start_time
            sleep_time = max(0.0, 0.066 - process_duration)
            time.sleep(sleep_time)

# ==========================================
# 3. INTERFACE & SERVEUR
# ==========================================

def get_local_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(('8.8.8.8', 80))
        IP = s.getsockname()[0]
    except Exception: IP = '127.0.0.1'
    finally: s.close()
    return IP

def show_qr_window(url):
    try:
        root = tk.Tk()
        root.title("Serveur LiDAR")
        root.geometry("350x450")
        root.configure(bg="white")
        
        tk.Label(root, text="Scannez pour rejoindre", font=("Arial", 14, "bold"), bg="white").pack(pady=10)
        tk.Label(root, text=url, font=("Consolas", 10), bg="white", fg="blue").pack(pady=5)
        
        qr = qrcode.QRCode(box_size=8, border=2)
        qr.add_data(url)
        qr.make(fit=True)
        img_qr = qr.make_image(fill="black", back_color="white")
        img_tk = ImageTk.PhotoImage(img_qr)
        label_img = tk.Label(root, image=img_tk, bg="white")
        label_img.pack(pady=10)

        status_var = tk.StringVar()
        status_var.set("État: Démarré")
        lbl_status = tk.Label(root, textvariable=status_var, font=("Arial", 10, "bold"), bg="white", fg="gray")
        lbl_status.pack(pady=5)

        btn = tk.Button(root, text="🔄 Reconnecter LiDAR", bg="#f0f0f0", font=("Arial", 11), padx=10, pady=5)
        
        def reconnect_thread():
            if lidar.serial_port:
                try: lidar.serial_port.close()
                except: pass
            
            time.sleep(0.1)
            success = lidar.connect(auto_sim=False)
            
            def update_ui():
                if success:
                    status_var.set("✅ Connecté (Sim OFF)")
                    lbl_status.config(fg="green")
                else:
                    status_var.set("❌ Échec (Reste en Sim)")
                    lbl_status.config(fg="red")
                btn.config(state="normal", text="🔄 Reconnecter LiDAR")
            
            root.after(0, update_ui)

        def on_click_reconnect():
            status_var.set("⏳ Connexion...")
            lbl_status.config(fg="orange")
            btn.config(state="disabled", text="⏳ Patientez...")
            threading.Thread(target=reconnect_thread, daemon=True).start()

        btn.config(command=on_click_reconnect)
        btn.pack(pady=10)

        def on_closing(): 
            root.destroy()
            # On laisse le serveur tourner, mais on peut ajouter os._exit(0) si on veut tout tuer
            
        root.protocol("WM_DELETE_WINDOW", on_closing)
        root.mainloop()
    except Exception as e: 
        print(f"Impossible d'afficher la fenêtre Tkinter (mode headless ?) : {e}")

# --- LANCEMENT ---
lidar = HeadlessLiDAR()
# Démarrage auto
lidar.connect(auto_sim=True)

@app.route('/')
def index():
    return render_template('index.html', host_ip=get_local_ip())

@socketio.on('command')
def handle_command(data):
    if data['cmd'] == 'calibrate': lidar.start_calibration()

def run_server():
    socketio.run(app, host='0.0.0.0', port=5000, allow_unsafe_werkzeug=True)

if __name__ == '__main__':
    ip = get_local_ip()
    port = 5000
    url = f"http://{ip}:{port}"
    print(f"--- SERVEUR LANCÉ SUR {url} ---")
    
    # Lancement du serveur Web dans un thread séparé
    server_thread = threading.Thread(target=run_server, daemon=True)
    server_thread.start()
    
    # Interface graphique (Bloquant pour le main thread)
    show_qr_window(url)
    
    # Si la fenêtre est fermée, le programme continue ici
    print("Fenêtre fermée. Serveur actif (CTRL+C pour quitter).")
    try:
        while True:
            if KEYBOARD_AVAILABLE and keyboard.is_pressed('+'):
                 print("Demande de QR via clavier...")
                 # Note: On ne peut pas facilement rouvrir Tkinter une fois mainloop fini
            time.sleep(1)
    except KeyboardInterrupt:
        print("Arrêt...")
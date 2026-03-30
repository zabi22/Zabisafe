# ZabiSafe - The World's Best Interactive Cybersecurity Simulator
# "Experience, Learn, and Protect Yourself in a Safe Cyber World"
# Version: 2.0 - Professional Edition

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, simpledialog, filedialog
import sqlite3
import random
import threading
import time
import hashlib
import base64
import json
import os
import re
from datetime import datetime, timedelta
from collections import defaultdict
import math

# Optional imports for advanced features
try:
    import requests
    REQUESTS_AVAILABLE = True
except ImportError:
    REQUESTS_AVAILABLE = False

try:
    import openai
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

try:
    from cryptography.fernet import Fernet
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
    CRYPTO_AVAILABLE = True
except ImportError:
    CRYPTO_AVAILABLE = False


class ZabiSafe:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("ZabiSafe Pro - World's Best Cybersecurity Simulator")
        self.root.geometry("1600x1000")
        self.root.configure(bg="#0a0a0a")
        
        # Professional color scheme
        self.colors = {
            "bg": "#0a0a0a",
            "bg_secondary": "#1a1a1a",
            "accent": "#00ff88",
            "warning": "#ff4444",
            "info": "#4444ff",
            "gold": "#ffd700",
            "purple": "#aa00ff",
            "cyan": "#00ffff",
            "white": "#ffffff",
            "black": "#000000",
            "gray": "#888888"
        }

        # Multi-language support (12 languages)
        self.language = "en"
        self.languages = {
            "en": "English",
            "sv": "Swedish",
            "es": "Spanish",
            "de": "German",
            "fr": "French",
            "zh": "Chinese",
            "ja": "Japanese",
            "ar": "Arabic",
            "hi": "Hindi",
            "pt": "Portuguese",
            "ru": "Russian",
            "ko": "Korean"
        }
        
        self.translations = self.load_translations()

        # Initialize database
        self.init_db()

        # Game state
        self.score = 0
        self.level = 1
        self.xp = 0
        self.current_simulation = None
        self.animation_running = False
        self.animation_paused = False
        self.animation_stage = 0
        self.view_mode = "user"
        self.user_interactions = []
        self.current_user = "Guest"
        self.achievements = set()
        self.skill_tree = defaultdict(int)
        
        # Advanced settings
        self.ai_guidance_level = tk.DoubleVar(value=1.0)
        self.simulation_speed = tk.DoubleVar(value=1.0)
        self.complexity_var = tk.IntVar(value=1)
        self.threat_count_var = tk.IntVar(value=3)
        self.difficulty_adaptive = tk.BooleanVar(value=True)
        
        # Real-time threat feed
        self.threat_feed = []
        self.last_threat_update = None
        
        # Certification progress
        self.cert_progress = {
            "Security+": 0,
            "CISSP": 0,
            "CEH": 0,
            "CySA+": 0,
            "GCIH": 0
        }
        
        # Network simulation state
        self.network_nodes = []
        self.active_attacks = []
        
        self.setup_ui()
        self.load_user_progress()
        self.show_main_menu()
        
        # Start background threads
        self.start_background_tasks()

    def load_translations(self):
        """Load comprehensive translations"""
        return {
            "en": {
                "title": "ZabiSafe Pro - World's Best Cybersecurity Simulator",
                "simulation": "Attack Simulations",
                "phishing": "Phishing Attack",
                "malware": "Malware/Ransomware",
                "wifi": "Wi-Fi MITM",
                "login": "Fake Login Pages",
                "social": "Social Engineering",
                "apt": "APT Simulation",
                "supply_chain": "Supply Chain Attack",
                "zero_day": "Zero-Day Exploit",
                "dark_web": "Dark Web Marketplace",
                "crypto": "Cryptography Lab",
                "forensics": "Digital Forensics",
                "soc": "SOC Analyst Center",
                "score": "Score: {}",
                "level": "Level: {}",
                "xp": "XP: {}",
                "protection": "Protection & Defense",
                "spot_phishing": "Spot Phishing Clues",
                "safe_website": "Safe/Unsafe Websites",
                "prevent_breach": "Prevent the Breach",
                "ctf": "Capture The Flag",
                "certifications": "Certification Prep",
                "skill_tree": "Skill Tree",
                "achievements": "Achievements",
                "warning": "SIMULATION ONLY - NO REAL ATTACK",
                "user_view": "USER VIEW",
                "attacker_view": "ATTACKER VIEW",
                "news": "Threat Intelligence",
                "community": "Community",
                "leaderboard": "Global Leaderboard",
                "network_range": "Cyber Range",
                "incident_response": "Incident Response",
                "settings": "Settings"
            },
            "sv": {
                "title": "ZabiSafe Pro - Varldens Basta Cybersakerhetssimulator",
                "simulation": "Attack Simuleringar",
                "phishing": "Phishing Attack",
                "malware": "Malware/Ransomware",
                "warning": "BARA SIMULERING - INGEN VERKLIG ATTACK"
            }
        }

    def init_db(self):
        """Initialize comprehensive database"""
        self.conn = sqlite3.connect('zabisafe_pro.db')
        
        tables = [
            '''CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY,
                username TEXT UNIQUE,
                score INTEGER DEFAULT 0,
                xp INTEGER DEFAULT 0,
                level INTEGER DEFAULT 1,
                streaks INTEGER DEFAULT 0,
                achievements TEXT DEFAULT '[]',
                skill_tree TEXT DEFAULT '{}',
                cert_progress TEXT DEFAULT '{}',
                last_played TIMESTAMP,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )''',
            '''CREATE TABLE IF NOT EXISTS scenarios (
                id INTEGER PRIMARY KEY,
                username TEXT,
                title TEXT,
                description TEXT,
                type TEXT,
                difficulty INTEGER,
                approved BOOLEAN DEFAULT 0,
                votes INTEGER DEFAULT 0,
                created_at TIMESTAMP
            )''',
            '''CREATE TABLE IF NOT EXISTS interactions (
                id INTEGER PRIMARY KEY,
                username TEXT,
                action_type TEXT,
                action_detail TEXT,
                success BOOLEAN,
                timestamp TIMESTAMP
            )''',
            '''CREATE TABLE IF NOT EXISTS ctf_challenges (
                id INTEGER PRIMARY KEY,
                title TEXT,
                category TEXT,
                difficulty TEXT,
                description TEXT,
                flag_hash TEXT,
                hints TEXT,
                points INTEGER,
                solved_by INTEGER DEFAULT 0
            )''',
            '''CREATE TABLE IF NOT EXISTS user_ctf_solves (
                id INTEGER PRIMARY KEY,
                username TEXT,
                challenge_id INTEGER,
                solved_at TIMESTAMP,
                attempts INTEGER DEFAULT 0
            )''',
            '''CREATE TABLE IF NOT EXISTS achievements (
                id INTEGER PRIMARY KEY,
                username TEXT,
                achievement_id TEXT,
                unlocked_at TIMESTAMP
            )''',
            '''CREATE TABLE IF NOT EXISTS threat_intel (
                id INTEGER PRIMARY KEY,
                threat_type TEXT,
                severity TEXT,
                description TEXT,
                indicators TEXT,
                mitigation TEXT,
                source TEXT,
                discovered_at TIMESTAMP
            )'''
        ]
        
        for table_sql in tables:
            self.conn.execute(table_sql)
        
        self.conn.commit()
        self.init_ctf_challenges()
        self.init_threat_intel()

    def init_ctf_challenges(self):
        """Initialize CTF challenges"""
        challenges = [
            ("Crypto Basics", "Cryptography", "Easy", "Decode this Base64: SGVsbG8gV29ybGQ=", 
             hashlib.sha256(b"Hello World").hexdigest(), "[1] Base64 is not encryption", 100),
            ("Hash Crack", "Cryptography", "Medium", "Crack this MD5: 5f4dcc3b5aa765d61d8327deb882cf99",
             hashlib.sha256(b"password").hexdigest(), "[1] Common password [2] Try rockyou.txt", 250),
            ("Web Exploit", "Web Security", "Hard", "Find the hidden flag in the login form",
             hashlib.sha256(b"ZabiSafe{h1dd3n_f13ld}").hexdigest(), "[1] Check source code [2] Look for hidden inputs", 500),
            ("Forensics 101", "Forensics", "Medium", "Analyze this packet capture for suspicious traffic",
             hashlib.sha256(b"ZabiSafe{malware_c2}").hexdigest(), "[1] Check DNS queries [2] Look for beaconing", 350),
            ("Reverse Eng", "Reverse Engineering", "Expert", "What does this Python code do? exec(__import__('base64').b64decode(...))",
             hashlib.sha256(b"ZabiSafe{4n4lyz3_c0d3}").hexdigest(), "[1] Decode the base64 [2] Analyze the payload", 750)
        ]
        
        for challenge in challenges:
            self.conn.execute('''INSERT OR IGNORE INTO ctf_challenges 
                (title, category, difficulty, description, flag_hash, hints, points) 
                VALUES (?, ?, ?, ?, ?, ?, ?)''', challenge)
        self.conn.commit()

    def init_threat_intel(self):
        """Initialize threat intelligence database"""
        threats = [
            ("Ransomware", "Critical", "LockBit 3.0 targeting healthcare sector", 
             "IOC: 192.168.1.100, domain: lockbit-blog.xyz", 
             "Isolate infected systems, restore from backups, report to authorities",
             "CISA Alert AA24-060A", datetime.now()),
            ("Phishing", "High", "Fake Microsoft 365 login pages", 
             "IOC: micros0ft-login.com, support@microsoft-365-support.net",
             "Enable MFA, educate users, use email filtering",
             "SANS Internet Storm Center", datetime.now()),
            ("Supply Chain", "Critical", "Compromised software update mechanism",
             "IOC: SolarWinds.Orion.Core.BusinessLayer.dll",
             "Verify software signatures, monitor network traffic, segment networks",
             "CISA Emergency Directive 21-01", datetime.now())
        ]
        
        for threat in threats:
            self.conn.execute('''INSERT OR IGNORE INTO threat_intel 
                (threat_type, severity, description, indicators, mitigation, source, discovered_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)''', threat)
        self.conn.commit()

    def start_background_tasks(self):
        """Start background update threads"""
        def update_threat_feed():
            while True:
                time.sleep(300)  # Update every 5 minutes
                self.fetch_latest_threats()
        
        thread = threading.Thread(target=update_threat_feed, daemon=True)
        thread.start()

    def fetch_latest_threats(self):
        """Fetch latest threat intelligence"""
        # In production, this would connect to real threat feeds
        # For simulation, generate realistic threat data
        new_threats = [
            {
                "type": random.choice(["Ransomware", "Phishing", "Malware", "APT", "DDoS"]),
                "severity": random.choice(["Low", "Medium", "High", "Critical"]),
                "timestamp": datetime.now()
            }
        ]
        self.threat_feed.extend(new_threats)

    def setup_ui(self):
        """Setup professional UI"""
        main_frame = tk.Frame(self.root, bg=self.colors["bg"])
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Header
        header_frame = tk.Frame(main_frame, bg=self.colors["bg"], height=80)
        header_frame.pack(fill=tk.X, pady=(0, 10))
        header_frame.pack_propagate(False)

        self.title_label = tk.Label(
            header_frame,
            text=self.t("title"),
            font=("Consolas", 20, "bold"),
            fg=self.colors["accent"],
            bg=self.colors["bg"]
        )
        self.title_label.pack(side=tk.LEFT, padx=20, pady=20)

        # Stats display
        stats_frame = tk.Frame(header_frame, bg=self.colors["bg"])
        stats_frame.pack(side=tk.RIGHT, padx=20)

        self.score_label = tk.Label(stats_frame, text=f"Score: {self.score}", 
                                     font=("Consolas", 12), fg=self.colors["gold"], bg=self.colors["bg"])
        self.score_label.pack(side=tk.LEFT, padx=10)
        
        self.level_label = tk.Label(stats_frame, text=f"Level: {self.level}", 
                                     font=("Consolas", 12), fg=self.colors["cyan"], bg=self.colors["bg"])
        self.level_label.pack(side=tk.LEFT, padx=10)
        
        self.xp_label = tk.Label(stats_frame, text=f"XP: {self.xp}", 
                                  font=("Consolas", 12), fg=self.colors["purple"], bg=self.colors["bg"])
        self.xp_label.pack(side=tk.LEFT, padx=10)

        # Warning banner
        warning_frame = tk.Frame(main_frame, bg=self.colors["warning"], height=30)
        warning_frame.pack(fill=tk.X, pady=(0, 10))
        warning_label = tk.Label(warning_frame, text=self.t("warning"), 
                                  font=("Arial", 12, "bold"), fg="white", bg=self.colors["warning"])
        warning_label.pack()

        # Main notebook
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True)

        # Create all tabs
        self.create_simulation_tab()
        self.create_cyber_range_tab()
        self.create_games_tab()
        self.create_ctf_tab()
        self.create_certification_tab()
        self.create_skill_tree_tab()
        self.create_protection_tab()
        self.create_threat_intel_tab()
        self.create_community_tab()
        self.create_leaderboard_tab()
        self.create_achievements_tab()

        # Control panel
        self.create_control_panel(main_frame)

    def t(self, key):
        """Translation helper"""
        return self.translations.get(self.language, {}).get(key, key)

    def create_simulation_tab(self):
        """Advanced simulation tab"""
        self.sim_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.sim_frame, text="[S] " + self.t("simulation"))

        # Left panel - simulation list
        left_panel = tk.Frame(self.sim_frame, bg=self.colors["bg_secondary"], width=300)
        left_panel.pack(side=tk.LEFT, fill=tk.Y, padx=5, pady=5)
        left_panel.pack_propagate(False)

        tk.Label(left_panel, text="ATTACK SIMULATIONS", font=("Consolas", 14, "bold"),
                fg=self.colors["accent"], bg=self.colors["bg_secondary"]).pack(pady=10)

        simulations = [
            ("[E] Phishing Email", self.start_phishing_sim, "#ff4444"),
            ("[L] Fake Login Page", self.start_login_sim, "#ff8800"),
            ("[M] Malware/Ransomware", self.start_malware_sim, "#ff0088"),
            ("[W] Wi-Fi MITM", self.start_wifi_sim, "#4444ff"),
            ("[SE] Social Engineering", self.start_social_sim, "#aa00ff"),
            ("[APT] APT Simulation", self.start_apt_sim, "#ff0000"),
            ("[SC] Supply Chain", self.start_supply_chain_sim, "#ff4444"),
            ("[0D] Zero-Day", self.start_zero_day_sim, "#ff0000"),
            ("[DW] Dark Web", self.start_dark_web_sim, "#6600cc"),
        ]

        for text, command, color in simulations:
            btn = tk.Button(left_panel, text=text, command=command,
                           bg=color, fg="white", font=("Consolas", 11), height=2)
            btn.pack(fill=tk.X, padx=10, pady=3)

        # View mode toggle
        self.view_button = tk.Button(left_panel, text=self.t("user_view"),
                                     command=self.toggle_view_mode, bg=self.colors["accent"], fg="black",
                                     font=("Consolas", 12, "bold"), height=2)
        self.view_button.pack(fill=tk.X, padx=10, pady=10)

        # Center - simulation display
        center_panel = tk.Frame(self.sim_frame, bg=self.colors["bg"])
        center_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)

        self.sim_display = scrolledtext.ScrolledText(center_panel, bg=self.colors["bg_secondary"], 
                                                      fg=self.colors["accent"], font=("Consolas", 11),
                                                      wrap=tk.WORD)
        self.sim_display.pack(fill=tk.BOTH, expand=True)

        # Right panel - controls
        right_panel = tk.Frame(self.sim_frame, bg=self.colors["bg_secondary"], width=250)
        right_panel.pack(side=tk.RIGHT, fill=tk.Y, padx=5, pady=5)
        right_panel.pack_propagate(False)

        tk.Label(right_panel, text="CONTROLS", font=("Consolas", 14, "bold"),
                fg=self.colors["accent"], bg=self.colors["bg_secondary"]).pack(pady=10)

        # Animation controls
        ctrl_frame = tk.LabelFrame(right_panel, text="Playback", bg=self.colors["bg_secondary"], 
                                   fg="white", font=("Consolas", 10))
        ctrl_frame.pack(fill=tk.X, padx=10, pady=5)

        tk.Button(ctrl_frame, text="Pause", command=self.pause_animation, bg="#ffaa00", fg="black").pack(fill=tk.X, pady=2)
        tk.Button(ctrl_frame, text="Rewind", command=self.rewind_animation, bg="#ffaa00", fg="black").pack(fill=tk.X, pady=2)
        tk.Button(ctrl_frame, text="Replay", command=self.replay_animation, bg="#ffaa00", fg="black").pack(fill=tk.X, pady=2)

        # Settings
        settings_frame = tk.LabelFrame(right_panel, text="Settings", bg=self.colors["bg_secondary"],
                                       fg="white", font=("Consolas", 10))
        settings_frame.pack(fill=tk.X, padx=10, pady=5)

        tk.Label(settings_frame, text="Speed:", bg=self.colors["bg_secondary"], fg="white").pack(anchor="w")
        tk.Scale(settings_frame, from_=0.1, to=3.0, variable=self.simulation_speed, 
                orient=tk.HORIZONTAL, bg=self.colors["bg_secondary"], fg="white",
                highlightthickness=0).pack(fill=tk.X)

        tk.Label(settings_frame, text="Complexity:", bg=self.colors["bg_secondary"], fg="white").pack(anchor="w")
        tk.Scale(settings_frame, from_=1, to=3, variable=self.complexity_var,
                orient=tk.HORIZONTAL, bg=self.colors["bg_secondary"], fg="white",
                highlightthickness=0).pack(fill=tk.X)

        tk.Label(settings_frame, text="AI Guidance:", bg=self.colors["bg_secondary"], fg="white").pack(anchor="w")
        tk.Scale(settings_frame, from_=0, to=2, variable=self.ai_guidance_level,
                orient=tk.HORIZONTAL, bg=self.colors["bg_secondary"], fg="white",
                highlightthickness=0).pack(fill=tk.X)

        tk.Checkbutton(settings_frame, text="Adaptive Difficulty", variable=self.difficulty_adaptive,
                      bg=self.colors["bg_secondary"], fg="white", selectcolor=self.colors["bg"]).pack(anchor="w", pady=5)

    def create_cyber_range_tab(self):
        """Virtual cyber range with network topology"""
        self.range_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.range_frame, text="[R] " + self.t("network_range"))

        # Network canvas
        self.network_canvas = tk.Canvas(self.range_frame, bg=self.colors["bg"], highlightthickness=0)
        self.network_canvas.pack(fill=tk.BOTH, expand=True)

        # Initialize network nodes
        self.init_network_topology()

        # Controls
        ctrl_frame = tk.Frame(self.range_frame, bg=self.colors["bg_secondary"], height=50)
        ctrl_frame.pack(fill=tk.X, side=tk.BOTTOM)

        tk.Button(ctrl_frame, text="Start Attack", command=self.start_network_attack,
                 bg=self.colors["warning"], fg="white", font=("Consolas", 10)).pack(side=tk.LEFT, padx=5, pady=5)
        tk.Button(ctrl_frame, text="Deploy Defense", command=self.deploy_defense,
                 bg=self.colors["accent"], fg="black", font=("Consolas", 10)).pack(side=tk.LEFT, padx=5, pady=5)
        tk.Button(ctrl_frame, text="Monitor Traffic", command=self.monitor_traffic,
                 bg=self.colors["info"], fg="white", font=("Consolas", 10)).pack(side=tk.LEFT, padx=5, pady=5)
        tk.Button(ctrl_frame, text="Reset Network", command=self.reset_network,
                 bg="#888888", fg="white", font=("Consolas", 10)).pack(side=tk.LEFT, padx=5, pady=5)

    def init_network_topology(self):
        """Initialize network visualization"""
        self.network_nodes = [
            {"id": "internet", "x": 400, "y": 50, "type": "cloud", "label": "Internet", "color": "#4444ff"},
            {"id": "firewall", "x": 400, "y": 150, "type": "firewall", "label": "Firewall", "color": "#ff8800"},
            {"id": "dmz", "x": 400, "y": 250, "type": "network", "label": "DMZ", "color": "#ffaa00"},
            {"id": "web_server", "x": 300, "y": 350, "type": "server", "label": "Web Server", "color": "#00ff88"},
            {"id": "db_server", "x": 500, "y": 350, "type": "server", "label": "DB Server", "color": "#00ff88"},
            {"id": "internal", "x": 400, "y": 450, "type": "network", "label": "Internal LAN", "color": "#00aa88"},
            {"id": "workstation1", "x": 250, "y": 550, "type": "workstation", "label": "Workstation 1", "color": "#00ff88"},
            {"id": "workstation2", "x": 400, "y": 550, "type": "workstation", "label": "Workstation 2", "color": "#00ff88"},
            {"id": "workstation3", "x": 550, "y": 550, "type": "workstation", "label": "Workstation 3", "color": "#00ff88"},
        ]
        self.draw_network()

    def draw_network(self):
        """Draw network topology"""
        self.network_canvas.delete("all")
        
        # Draw connections
        connections = [
            ("internet", "firewall"),
            ("firewall", "dmz"),
            ("dmz", "web_server"),
            ("dmz", "db_server"),
            ("dmz", "internal"),
            ("internal", "workstation1"),
            ("internal", "workstation2"),
            ("internal", "workstation3"),
        ]
        
        for src_id, dst_id in connections:
            src = next(n for n in self.network_nodes if n["id"] == src_id)
            dst = next(n for n in self.network_nodes if n["id"] == dst_id)
            self.network_canvas.create_line(src["x"], src["y"], dst["x"], dst["y"], 
                                           fill="#444444", width=2)
        
        # Draw nodes
        for node in self.network_nodes:
            x, y = node["x"], node["y"]
            self.network_canvas.create_oval(x-30, y-30, x+30, y+30, 
                                           fill=node["color"], outline="white", width=2)
            self.network_canvas.create_text(x, y, text=node["label"], 
                                           fill="white", font=("Consolas", 8))

    def start_network_attack(self):
        """Simulate network attack"""
        attack_types = ["Port Scan", "SQL Injection", "DDoS", "Lateral Movement", "Data Exfiltration"]
        attack = random.choice(attack_types)
        
        # Animate attack path
        self.animate_attack_path(attack)
        
        self.log_interaction("network_attack", attack)
        self.update_score(50)

    def animate_attack_path(self, attack_type):
        """Animate attack through network"""
        path = ["internet", "firewall", "dmz", random.choice(["web_server", "db_server"])]
        
        for i in range(len(path) - 1):
            src = next(n for n in self.network_nodes if n["id"] == path[i])
            dst = next(n for n in self.network_nodes if n["id"] == path[i + 1])
            
            # Draw attack line
            line = self.network_canvas.create_line(src["x"], src["y"], dst["x"], dst["y"],
                                                  fill=self.colors["warning"], width=4)
            self.network_canvas.update()
            time.sleep(0.5)

    def deploy_defense(self):
        """Deploy defensive measures"""
        messagebox.showinfo("Defense Deployed", "Firewall rules updated. IDS/IPS activated. Endpoint protection enabled.")
        self.update_score(30)

    def monitor_traffic(self):
        """Show network traffic monitor"""
        traffic_window = tk.Toplevel(self.root)
        traffic_window.title("Network Traffic Monitor")
        traffic_window.geometry("600x400")
        traffic_window.configure(bg=self.colors["bg"])
        
        text = scrolledtext.ScrolledText(traffic_window, bg=self.colors["bg_secondary"],
                                        fg=self.colors["accent"], font=("Consolas", 10))
        text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Generate fake traffic
        for _ in range(50):
            src_ip = f"192.168.1.{random.randint(1, 255)}"
            dst_ip = f"10.0.0.{random.randint(1, 255)}"
            port = random.choice([80, 443, 22, 3389, 445, 1433])
            proto = random.choice(["TCP", "UDP", "ICMP"])
            size = random.randint(64, 1500)
            text.insert(tk.END, f"{src_ip:15} -> {dst_ip:15} | {proto:5} | Port: {port:5} | {size:4} bytes\n")

    def reset_network(self):
        """Reset network to initial state"""
        self.init_network_topology()

    def create_games_tab(self):
        """Training games tab"""
        self.games_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.games_frame, text="[G] Training")

        # Game categories
        categories_frame = tk.Frame(self.games_frame, bg=self.colors["bg"])
        categories_frame.pack(fill=tk.X, padx=20, pady=10)

        games = [
            ("Spot Phishing", self.phishing_game, "#ff4444"),
            ("Safe Websites", self.website_game, "#00aa88"),
            ("Prevent Breach", self.prevent_breach_game, "#4444ff"),
            ("Crypto Challenge", self.crypto_challenge, "#aa00ff"),
            ("Forensics Hunt", self.forensics_game, "#ff8800"),
            ("AI Quiz", self.ai_personalized_quiz, "#00ffff"),
        ]

        for text, command, color in games:
            tk.Button(categories_frame, text=text, command=command,
                     bg=color, fg="white", font=("Consolas", 12, "bold"),
                     width=15, height=3).pack(side=tk.LEFT, padx=5, pady=5)

        # Game display area
        self.game_display = tk.Label(self.games_frame, text="Select a training module",
                                     font=("Consolas", 16), bg=self.colors["bg"], fg="white")
        self.game_display.pack(expand=True)

        self.game_buttons_frame = tk.Frame(self.games_frame, bg=self.colors["bg"])
        self.game_buttons_frame.pack(fill=tk.X, padx=20, pady=10)

    def create_ctf_tab(self):
        """Capture The Flag competitions"""
        self.ctf_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.ctf_frame, text="[CTF] Competitions")

        # CTF Header
        header = tk.Frame(self.ctf_frame, bg=self.colors["bg_secondary"], height=60)
        header.pack(fill=tk.X, padx=10, pady=10)
        header.pack_propagate(False)

        tk.Label(header, text="CAPTURE THE FLAG CHALLENGES", font=("Consolas", 18, "bold"),
                fg=self.colors["gold"], bg=self.colors["bg_secondary"]).pack(side=tk.LEFT, padx=20, pady=15)

        # User stats
        self.ctf_stats_label = tk.Label(header, text="Solved: 0/5 | Points: 0 | Rank: Unranked",
                                        font=("Consolas", 12), fg=self.colors["accent"], bg=self.colors["bg_secondary"])
        self.ctf_stats_label.pack(side=tk.RIGHT, padx=20, pady=15)

        # Challenges list
        self.ctf_list = tk.Frame(self.ctf_frame, bg=self.colors["bg"])
        self.ctf_list.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.update_ctf_display()

    def update_ctf_display(self):
        """Update CTF challenges display"""
        for widget in self.ctf_list.winfo_children():
            widget.destroy()

        cursor = self.conn.execute("SELECT id, title, category, difficulty, description, hints, points FROM ctf_challenges")
        challenges = cursor.fetchall()

        for challenge in challenges:
            ch_id, title, category, difficulty, description, hints, points = challenge
            
            # Check if solved
            solved = self.conn.execute(
                "SELECT 1 FROM user_ctf_solves WHERE username = ? AND challenge_id = ?",
                (self.current_user, ch_id)
            ).fetchone()

            frame = tk.LabelFrame(self.ctf_list, text=f"{title} [{difficulty}] - {points} pts",
                                 bg=self.colors["bg_secondary"], fg=self.colors["gold" if solved else "white"],
                                 font=("Consolas", 11, "bold"))
            frame.pack(fill=tk.X, padx=5, pady=5)

            tk.Label(frame, text=f"Category: {category}", bg=self.colors["bg_secondary"], 
                    fg=self.colors["cyan"], font=("Consolas", 10)).pack(anchor="w", padx=10)
            
            tk.Label(frame, text=description, bg=self.colors["bg_secondary"],
                    fg="white", font=("Consolas", 10), wraplength=800).pack(anchor="w", padx=10, pady=5)

            if solved:
                tk.Label(frame, text="[SOLVED]", bg=self.colors["bg_secondary"],
                        fg=self.colors["accent"], font=("Consolas", 12, "bold")).pack(anchor="w", padx=10)
            else:
                btn_frame = tk.Frame(frame, bg=self.colors["bg_secondary"])
                btn_frame.pack(anchor="w", padx=10, pady=5)
                
                tk.Button(btn_frame, text="Submit Flag", 
                         command=lambda cid=ch_id, pts=points: self.submit_flag(cid, pts),
                         bg=self.colors["accent"], fg="black", font=("Consolas", 10)).pack(side=tk.LEFT, padx=5)
                
                if hints:
                    tk.Button(btn_frame, text="Hint",
                             command=lambda h=hints: messagebox.showinfo("Hint", h),
                             bg="#ffaa00", fg="black", font=("Consolas", 10)).pack(side=tk.LEFT, padx=5)

    def submit_flag(self, challenge_id, points):
        """Submit CTF flag"""
        flag = simpledialog.askstring("Submit Flag", "Enter the flag:")
        if not flag:
            return

        # Hash the submitted flag
        flag_hash = hashlib.sha256(flag.encode()).hexdigest()

        # Check against stored hash
        cursor = self.conn.execute("SELECT flag_hash FROM ctf_challenges WHERE id = ?", (challenge_id,))
        stored_hash = cursor.fetchone()[0]

        if flag_hash == stored_hash:
            # Correct!
            self.conn.execute(
                "INSERT INTO user_ctf_solves (username, challenge_id, solved_at) VALUES (?, ?, ?)",
                (self.current_user, challenge_id, datetime.now())
            )
            self.conn.commit()
            
            self.update_score(points)
            self.xp += points
            self.check_achievements()
            messagebox.showinfo("Correct!", f"Flag accepted! +{points} points")
            self.update_ctf_display()
        else:
            messagebox.showerror("Incorrect", "Invalid flag. Try again!")

    def create_certification_tab(self):
        """Certification preparation tab"""
        self.cert_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.cert_frame, text="[C] Certifications")

        tk.Label(self.cert_frame, text="PROFESSIONAL CERTIFICATION PREP",
                font=("Consolas", 18, "bold"), fg=self.colors["gold"], bg=self.colors["bg"]).pack(pady=20)

        certs = [
            ("CompTIA Security+", "Entry-level security certification", 0),
            ("CISSP", "Certified Information Systems Security Professional", 0),
            ("CEH", "Certified Ethical Hacker", 0),
            ("CySA+", "Cybersecurity Analyst", 0),
            ("GCIH", "GIAC Certified Incident Handler", 0),
        ]

        for cert_name, desc, progress in certs:
            frame = tk.LabelFrame(self.cert_frame, text=cert_name, bg=self.colors["bg_secondary"],
                                 fg="white", font=("Consolas", 12, "bold"))
            frame.pack(fill=tk.X, padx=50, pady=10)

            tk.Label(frame, text=desc, bg=self.colors["bg_secondary"], fg=self.colors["cyan"],
                    font=("Consolas", 10)).pack(anchor="w", padx=10)

            # Progress bar
            progress_var = tk.DoubleVar(value=progress)
            ttk.Progressbar(frame, variable=progress_var, maximum=100, length=400).pack(fill=tk.X, padx=10, pady=5)

            tk.Label(frame, text=f"Progress: {progress}%", bg=self.colors["bg_secondary"],
                    fg=self.colors["accent"], font=("Consolas", 10)).pack(anchor="w", padx=10)

            btn_frame = tk.Frame(frame, bg=self.colors["bg_secondary"])
            btn_frame.pack(anchor="w", padx=10, pady=5)

            tk.Button(btn_frame, text="Study Mode", command=lambda c=cert_name: self.start_cert_study(c),
                     bg=self.colors["info"], fg="white", font=("Consolas", 10)).pack(side=tk.LEFT, padx=5)
            tk.Button(btn_frame, text="Practice Exam", command=lambda c=cert_name: self.start_cert_exam(c),
                     bg=self.colors["accent"], fg="black", font=("Consolas", 10)).pack(side=tk.LEFT, padx=5)

    def start_cert_study(self, cert_name):
        """Start certification study mode"""
        study_window = tk.Toplevel(self.root)
        study_window.title(f"Study Mode - {cert_name}")
        study_window.geometry("800x600")
        study_window.configure(bg=self.colors["bg"])

        # Study content based on certification
        content = self.get_cert_content(cert_name)
        
        text = scrolledtext.ScrolledText(study_window, bg=self.colors["bg_secondary"],
                                        fg="white", font=("Consolas", 11), wrap=tk.WORD)
        text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        text.insert(tk.END, content)
        text.config(state=tk.DISABLED)

    def get_cert_content(self, cert_name):
        """Get study content for certification"""
        content = {
            "CompTIA Security+": """
DOMAIN 1: THREATS, ATTACKS, AND VULNERABILITIES

1.1 Types of Malware
- Virus: Self-replicating code that attaches to programs
- Worm: Self-replicating, network-spreading malware
- Trojan: Disguised as legitimate software
- Ransomware: Encrypts files, demands payment
- Spyware: Collects user information secretly
- Rootkit: Provides privileged access while hiding presence

1.2 Attack Types
- Phishing: Social engineering via email
- Spear Phishing: Targeted phishing
- Whaling: Phishing targeting executives
- Vishing: Voice phishing
- Smishing: SMS phishing
- Pharming: Redirecting traffic to fake sites

1.3 Threat Actors
- Script Kiddies: Unskilled attackers using tools
- Hacktivists: Politically motivated
- Organized Crime: Financially motivated
- Nation States: Government-sponsored
- Insiders: Internal threats
""",
            "CISSP": """
DOMAIN 1: SECURITY AND RISK MANAGEMENT

1.1 Security Concepts
- Confidentiality: Preventing unauthorized disclosure
- Integrity: Preventing unauthorized modification
- Availability: Ensuring timely access
- Non-repudiation: Proof of origin/execution

1.2 Risk Management
- Risk Assessment: Identify and evaluate risks
- Risk Analysis: Qualitative vs Quantitative
- Risk Treatment: Accept, Mitigate, Transfer, Avoid
- Risk Monitoring: Continuous evaluation

1.3 Compliance
- Laws: GDPR, HIPAA, SOX, PCI-DSS
- Standards: ISO 27001, NIST SP 800-53
- Frameworks: COBIT, ITIL
"""
        }
        return content.get(cert_name, "Study content coming soon...")

    def start_cert_exam(self, cert_name):
        """Start certification practice exam"""
        questions = self.get_cert_questions(cert_name)
        
        exam_window = tk.Toplevel(self.root)
        exam_window.title(f"Practice Exam - {cert_name}")
        exam_window.geometry("900x700")
        exam_window.configure(bg=self.colors["bg"])

        self.current_exam_questions = questions
        self.current_exam_idx = 0
        self.exam_score = 0

        self.show_exam_question(exam_window)

    def get_cert_questions(self, cert_name):
        """Get practice questions for certification"""
        return [
            {
                "question": "Which of the following is a characteristic of a worm?",
                "options": ["Requires user interaction to spread", "Self-replicates across networks", "Attaches to existing programs", "Only affects local files"],
                "correct": 1,
                "explanation": "Worms are self-replicating malware that spread across networks without user interaction."
            },
            {
                "question": "What is the primary purpose of a firewall?",
                "options": ["Detect malware", "Control network traffic", "Encrypt data", "Authenticate users"],
                "correct": 1,
                "explanation": "Firewalls control incoming and outgoing network traffic based on security rules."
            },
            {
                "question": "Which attack involves sending fraudulent emails that appear to be from legitimate sources?",
                "options": ["DDoS", "Phishing", "Man-in-the-Middle", "SQL Injection"],
                "correct": 1,
                "explanation": "Phishing is a social engineering attack using fraudulent emails to steal credentials."
            }
        ]

    def show_exam_question(self, window):
        """Show exam question"""
        for widget in window.winfo_children():
            widget.destroy()

        if self.current_exam_idx >= len(self.current_exam_questions):
            # Exam complete
            score_pct = (self.exam_score / len(self.current_exam_questions)) * 100
            tk.Label(window, text="Exam Complete!", font=("Consolas", 20, "bold"),
                    fg=self.colors["accent"], bg=self.colors["bg"]).pack(pady=20)
            tk.Label(window, text=f"Score: {self.exam_score}/{len(self.current_exam_questions)} ({score_pct:.1f}%)",
                    font=("Consolas", 16), fg=self.colors["gold"], bg=self.colors["bg"]).pack(pady=10)
            
            if score_pct >= 70:
                tk.Label(window, text="PASS", font=("Consolas", 24, "bold"),
                        fg=self.colors["accent"], bg=self.colors["bg"]).pack(pady=10)
                self.update_score(100)
            else:
                tk.Label(window, text="NEED MORE STUDY", font=("Consolas", 24, "bold"),
                        fg=self.colors["warning"], bg=self.colors["bg"]).pack(pady=10)
            
            tk.Button(window, text="Close", command=window.destroy,
                     bg=self.colors["accent"], fg="black", font=("Consolas", 12)).pack(pady=20)
            return

        question = self.current_exam_questions[self.current_exam_idx]

        tk.Label(window, text=f"Question {self.current_exam_idx + 1}/{len(self.current_exam_questions)}",
                font=("Consolas", 12), fg=self.colors["cyan"], bg=self.colors["bg"]).pack(anchor="w", padx=20, pady=10)

        tk.Label(window, text=question["question"], font=("Consolas", 14, "bold"),
                fg="white", bg=self.colors["bg"], wraplength=800).pack(anchor="w", padx=20, pady=10)

        for i, option in enumerate(question["options"]):
            tk.Button(window, text=option, command=lambda idx=i: self.answer_exam_question(window, idx),
                     bg=self.colors["bg_secondary"], fg="white", font=("Consolas", 11),
                     width=60, height=2).pack(pady=5)

    def answer_exam_question(self, window, choice):
        """Handle exam answer"""
        question = self.current_exam_questions[self.current_exam_idx]
        
        if choice == question["correct"]:
            self.exam_score += 1
            messagebox.showinfo("Correct", f"Right answer!\n\n{question['explanation']}")
        else:
            messagebox.showerror("Incorrect", f"Wrong answer.\n\n{question['explanation']}")
        
        self.current_exam_idx += 1
        self.show_exam_question(window)

    def create_skill_tree_tab(self):
        """Skill tree progression"""
        self.skill_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.skill_frame, text="[ST] Skill Tree")

        tk.Label(self.skill_frame, text="CYBERSECURITY SKILL TREE",
                font=("Consolas", 20, "bold"), fg=self.colors["gold"], bg=self.colors["bg"]).pack(pady=20)

        # Skill categories
        skills = {
            "Network Security": ["Firewalls", "IDS/IPS", "VPN", "Network Monitoring"],
            "Application Security": ["Secure Coding", "Web App Sec", "API Security", "Code Review"],
            "Incident Response": ["Detection", "Analysis", "Containment", "Recovery"],
            "Cryptography": ["Encryption", "Hashing", "PKI", "Steganography"],
            "Forensics": ["Evidence Collection", "Malware Analysis", "Memory Forensics", "Log Analysis"],
            "Governance": ["Risk Management", "Compliance", "Policy", "Auditing"]
        }

        for category, skill_list in skills.items():
            frame = tk.LabelFrame(self.skill_frame, text=category, bg=self.colors["bg_secondary"],
                                 fg=self.colors["accent"], font=("Consolas", 12, "bold"))
            frame.pack(fill=tk.X, padx=50, pady=10)

            for skill in skill_list:
                level = self.skill_tree.get(skill, 0)
                skill_frame = tk.Frame(frame, bg=self.colors["bg_secondary"])
                skill_frame.pack(fill=tk.X, padx=10, pady=2)

                tk.Label(skill_frame, text=skill, bg=self.colors["bg_secondary"],
                        fg="white", font=("Consolas", 10), width=20).pack(side=tk.LEFT)

                # Level indicator
                for i in range(5):
                    color = self.colors["accent"] if i < level else "#333333"
                    tk.Label(skill_frame, text="[X]" if i < level else "[ ]", bg=self.colors["bg_secondary"],
                            fg=color, font=("Consolas", 10)).pack(side=tk.LEFT, padx=2)

                tk.Button(skill_frame, text="Train", command=lambda s=skill: self.train_skill(s),
                         bg=self.colors["info"], fg="white", font=("Consolas", 8)).pack(side=tk.RIGHT, padx=5)

    def train_skill(self, skill):
        """Train a skill"""
        if self.xp >= 50:
            self.xp -= 50
            self.skill_tree[skill] = min(5, self.skill_tree.get(skill, 0) + 1)
            self.update_xp_display()
            messagebox.showinfo("Skill Improved", f"{skill} level increased!")
            self.create_skill_tree_tab()
        else:
            messagebox.showerror("Not Enough XP", "You need 50 XP to train a skill.")

    def update_xp_display(self):
        """Update XP display"""
        self.xp_label.config(text=f"XP: {self.xp}")

    def create_protection_tab(self):
        """Protection and defense strategies"""
        self.protection_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.protection_frame, text="[D] Defense")

        # Create notebook within protection tab
        protection_notebook = ttk.Notebook(self.protection_frame)
        protection_notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Defense strategies
        strategies_frame = ttk.Frame(protection_notebook)
        protection_notebook.add(strategies_frame, text="Strategies")

        tips_text = """
ENTERPRISE DEFENSE STRATEGIES

1. DEFENSE IN DEPTH
   - Multiple layers of security controls
   - Physical, technical, and administrative controls
   - Redundancy ensures no single point of failure

2. ZERO TRUST ARCHITECTURE
   - Never trust, always verify
   - Least privilege access
   - Micro-segmentation
   - Continuous monitoring

3. SECURITY FRAMEWORKS
   - NIST Cybersecurity Framework: Identify, Protect, Detect, Respond, Recover
   - ISO 27001: Information Security Management
   - CIS Controls: 20 critical security controls
   - MITRE ATT&CK: Adversary tactics and techniques

4. INCIDENT RESPONSE PLAN
   - Preparation: Tools, training, procedures
   - Detection & Analysis: Identify and assess
   - Containment: Limit damage
   - Eradication: Remove threat
   - Recovery: Restore operations
   - Lessons Learned: Improve defenses

5. SECURITY OPERATIONS CENTER (SOC)
   - 24/7 monitoring and response
   - SIEM for log aggregation and analysis
   - Threat hunting proactive defense
   - Incident triage and escalation
"""
        text = scrolledtext.ScrolledText(strategies_frame, bg=self.colors["bg_secondary"],
                                        fg=self.colors["accent"], font=("Consolas", 11), wrap=tk.WORD)
        text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        text.insert(tk.END, tips_text)
        text.config(state=tk.DISABLED)

        # Tools reference
        tools_frame = ttk.Frame(protection_notebook)
        protection_notebook.add(tools_frame, text="Tools")

        tools_text = """
SECURITY TOOLS REFERENCE

NETWORK SECURITY:
- Wireshark: Network protocol analyzer
- Nmap: Network scanner
- Snort: IDS/IPS
- pfSense: Firewall/Router

ENDPOINT SECURITY:
- OSQuery: Endpoint visibility
- Sysmon: Windows system monitoring
- Velociraptor: Endpoint monitoring
- CrowdStrike: EDR platform

THREAT INTELLIGENCE:
- MISP: Threat sharing platform
- OpenCTI: Cyber threat intel
- VirusTotal: File/URL analysis
- Abuse.ch: Threat feeds

FORENSICS:
- Autopsy: Digital forensics platform
- Volatility: Memory forensics
- Sleuth Kit: File system analysis
- Rekall: Memory analysis framework

PENETRATION TESTING:
- Metasploit: Exploitation framework
- Burp Suite: Web app testing
- Cobalt Strike: Adversary simulation
- BloodHound: Active Directory analysis
"""
        text2 = scrolledtext.ScrolledText(tools_frame, bg=self.colors["bg_secondary"],
                                         fg=self.colors["cyan"], font=("Consolas", 11), wrap=tk.WORD)
        text2.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        text2.insert(tk.END, tools_text)
        text2.config(state=tk.DISABLED)

    def create_threat_intel_tab(self):
        """Threat intelligence feed"""
        self.threat_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.threat_frame, text="[TI] Threat Intel")

        # Header with live indicator
        header = tk.Frame(self.threat_frame, bg=self.colors["bg_secondary"], height=50)
        header.pack(fill=tk.X, padx=10, pady=10)
        header.pack_propagate(False)

        tk.Label(header, text="LIVE THREAT INTELLIGENCE FEED", font=("Consolas", 16, "bold"),
                fg=self.colors["warning"], bg=self.colors["bg_secondary"]).pack(side=tk.LEFT, padx=20, pady=10)

        # Blinking live indicator
        self.live_indicator = tk.Label(header, text="[LIVE]", font=("Consolas", 12, "bold"),
                                      fg=self.colors["warning"], bg=self.colors["bg_secondary"])
        self.live_indicator.pack(side=tk.RIGHT, padx=20, pady=10)
        self.blink_live_indicator()

        # Threat display
        self.threat_text = scrolledtext.ScrolledText(self.threat_frame, bg=self.colors["bg_secondary"],
                                                     fg=self.colors["accent"], font=("Consolas", 10))
        self.threat_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.update_threat_display()

    def blink_live_indicator(self):
        """Blink the live indicator"""
        current_color = self.live_indicator.cget("fg")
        new_color = self.colors["bg_secondary"] if current_color == self.colors["warning"] else self.colors["warning"]
        self.live_indicator.config(fg=new_color)
        self.root.after(1000, self.blink_live_indicator)

    def update_threat_display(self):
        """Update threat intelligence display"""
        self.threat_text.delete(1.0, tk.END)

        cursor = self.conn.execute(
            "SELECT threat_type, severity, description, indicators, mitigation, source, discovered_at "
            "FROM threat_intel ORDER BY discovered_at DESC"
        )
        threats = cursor.fetchall()

        content = ""
        for threat in threats:
            threat_type, severity, description, indicators, mitigation, source, discovered_at = threat
            
            severity_colors = {"Low": "#00ff88", "Medium": "#ffaa00", "High": "#ff4444", "Critical": "#ff0000"}
            color = severity_colors.get(severity, "#ffffff")
            
            content += f"\n{'='*80}\n"
            content += f"[{severity}] {threat_type} | Source: {source}\n"
            content += f"Description: {description}\n"
            content += f"Indicators: {indicators}\n"
            content += f"Mitigation: {mitigation}\n"
            content += f"Discovered: {discovered_at}\n"

        self.threat_text.insert(tk.END, content)

    def create_community_tab(self):
        """Community scenarios and collaboration"""
        self.community_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.community_frame, text="[COM] Community")

        # Submit section
        submit_frame = tk.LabelFrame(self.community_frame, text="Submit Scenario", 
                                    bg=self.colors["bg_secondary"], fg="white")
        submit_frame.pack(fill=tk.X, padx=20, pady=10)

        tk.Label(submit_frame, text="Title:", bg=self.colors["bg_secondary"], fg="white").pack(anchor="w", padx=10)
        self.scenario_title = tk.Entry(submit_frame, width=50)
        self.scenario_title.pack(fill=tk.X, padx=10, pady=2)

        tk.Label(submit_frame, text="Type:", bg=self.colors["bg_secondary"], fg="white").pack(anchor="w", padx=10)
        self.scenario_type = ttk.Combobox(submit_frame, values=["Phishing", "Malware", "Social Engineering", "Web", "Network", "Other"])
        self.scenario_type.set("Phishing")
        self.scenario_type.pack(fill=tk.X, padx=10, pady=2)

        tk.Label(submit_frame, text="Difficulty:", bg=self.colors["bg_secondary"], fg="white").pack(anchor="w", padx=10)
        self.scenario_difficulty = ttk.Combobox(submit_frame, values=["Beginner", "Intermediate", "Advanced", "Expert"])
        self.scenario_difficulty.set("Intermediate")
        self.scenario_difficulty.pack(fill=tk.X, padx=10, pady=2)

        tk.Label(submit_frame, text="Description:", bg=self.colors["bg_secondary"], fg="white").pack(anchor="w", padx=10)
        self.scenario_desc = tk.Text(submit_frame, height=4, bg=self.colors["bg"], fg=self.colors["accent"])
        self.scenario_desc.pack(fill=tk.X, padx=10, pady=2)

        tk.Button(submit_frame, text="Submit", command=self.submit_scenario,
                 bg=self.colors["accent"], fg="black", font=("Consolas", 10)).pack(pady=5)

        # Community list
        list_frame = tk.LabelFrame(self.community_frame, text="Community Scenarios",
                                  bg=self.colors["bg_secondary"], fg="white")
        list_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        self.community_text = scrolledtext.ScrolledText(list_frame, bg=self.colors["bg"],
                                                       fg=self.colors["accent"], font=("Consolas", 10))
        self.community_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.update_community_display()

    def update_community_display(self):
        """Update community scenarios display"""
        if hasattr(self, 'community_text'):
            self.community_text.delete(1.0, tk.END)

            cursor = self.conn.execute(
                "SELECT username, title, type, difficulty, description, votes, created_at "
                "FROM scenarios WHERE approved = 1 ORDER BY votes DESC, created_at DESC LIMIT 50"
            )
            scenarios = cursor.fetchall()

            content = ""
            for scenario in scenarios:
                username, title, scenario_type, difficulty, description, votes, created_at = scenario
                content += f"\n{'='*60}\n"
                content += f"[{difficulty}] {title} by {username} | Votes: {votes}\n"
                content += f"Type: {scenario_type} | Submitted: {created_at}\n\n"
                content += f"{description}\n"

            if not scenarios:
                content = "No community scenarios yet. Be the first to submit!"

            self.community_text.insert(tk.END, content)

    def create_leaderboard_tab(self):
        """Global leaderboard"""
        self.leaderboard_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.leaderboard_frame, text="[L] Leaderboard")

        # User profile section
        profile_frame = tk.LabelFrame(self.leaderboard_frame, text="Your Profile",
                                     bg=self.colors["bg_secondary"], fg="white")
        profile_frame.pack(fill=tk.X, padx=20, pady=10)

        input_frame = tk.Frame(profile_frame, bg=self.colors["bg_secondary"])
        input_frame.pack(fill=tk.X, padx=10, pady=5)

        tk.Label(input_frame, text="Username:", bg=self.colors["bg_secondary"], fg="white").pack(side=tk.LEFT, padx=5)
        self.username_entry = tk.Entry(input_frame)
        self.username_entry.insert(0, self.current_user)
        self.username_entry.pack(side=tk.LEFT, padx=5)
        tk.Button(input_frame, text="Set", command=self.set_username,
                 bg=self.colors["accent"], fg="black").pack(side=tk.LEFT, padx=5)
        tk.Button(input_frame, text="Save Score", command=self.save_score,
                 bg=self.colors["info"], fg="white").pack(side=tk.LEFT, padx=5)

        # Leaderboard display
        self.leaderboard_text = scrolledtext.ScrolledText(self.leaderboard_frame,
                                                         bg=self.colors["bg_secondary"],
                                                         fg=self.colors["gold"],
                                                         font=("Consolas", 12))
        self.leaderboard_text.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        self.update_leaderboard_display()

    def update_leaderboard_display(self):
        """Update leaderboard"""
        if hasattr(self, 'leaderboard_text'):
            self.leaderboard_text.delete(1.0, tk.END)

            cursor = self.conn.execute(
                "SELECT username, score, level, xp FROM users ORDER BY score DESC LIMIT 100"
            )
            leaders = cursor.fetchall()

            content = ""
            content += "="*70 + "\n"
            content += "GLOBAL CYBERSECURITY DEFENDERS RANKINGS".center(70) + "\n"
            content += "="*70 + "\n\n"
            content += f"{'Rank':<6} {'Username':<20} {'Score':<10} {'Level':<8} {'XP':<10}\n"
            content += "-"*70 + "\n"

            for i, (username, score, level, xp) in enumerate(leaders, 1):
                marker = " <<< YOU" if username == self.current_user else ""
                content += f"{i:<6} {username:<20} {score:<10} {level:<8} {xp:<10}{marker}\n"

            content += "\n" + "="*70 + "\n"
            content += f"Your Stats: Score: {self.score} | Level: {self.level} | XP: {self.xp}\n"

            self.leaderboard_text.insert(tk.END, content)

    def create_achievements_tab(self):
        """Achievements and badges"""
        self.achievements_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.achievements_frame, text="[A] Achievements")

        tk.Label(self.achievements_frame, text="ACHIEVEMENTS & BADGES",
                font=("Consolas", 20, "bold"), fg=self.colors["gold"], bg=self.colors["bg"]).pack(pady=20)

        # Achievement categories
        achievements = {
            "Beginner Defender": {
                "icon": "[B]",
                "desc": "Complete your first simulation",
                "unlocked": "first_simulation" in self.achievements
            },
            "Phishing Hunter": {
                "icon": "[P]",
                "desc": "Score 100% on phishing game",
                "unlocked": "phishing_master" in self.achievements
            },
            "CTF Champion": {
                "icon": "[C]",
                "desc": "Solve 5 CTF challenges",
                "unlocked": "ctf_5_solved" in self.achievements
            },
            "Security Expert": {
                "icon": "[E]",
                "desc": "Reach level 10",
                "unlocked": "level_10" in self.achievements
            },
            "Knowledge Seeker": {
                "icon": "[K]",
                "desc": "Complete a certification exam",
                "unlocked": "cert_complete" in self.achievements
            },
            "Community Contributor": {
                "icon": "[CC]",
                "desc": "Submit an approved scenario",
                "unlocked": "scenario_submitted" in self.achievements
            },
            "Speed Runner": {
                "icon": "[S]",
                "desc": "Complete simulation in under 30 seconds",
                "unlocked": "speed_run" in self.achievements
            },
            "Perfect Score": {
                "icon": "[PS]",
                "desc": "Get perfect score on any game",
                "unlocked": "perfect_score" in self.achievements
            }
        }

        for name, data in achievements.items():
            frame = tk.Frame(self.achievements_frame, bg=self.colors["bg_secondary"])
            frame.pack(fill=tk.X, padx=50, pady=5)

            color = self.colors["gold"] if data["unlocked"] else "#444444"
            
            tk.Label(frame, text=data["icon"], font=("Consolas", 20),
                    fg=color, bg=self.colors["bg_secondary"], width=5).pack(side=tk.LEFT, padx=10)
            
            tk.Label(frame, text=name, font=("Consolas", 14, "bold"),
                    fg=color, bg=self.colors["bg_secondary"]).pack(side=tk.LEFT, padx=10)
            
            tk.Label(frame, text=data["desc"], font=("Consolas", 10),
                    fg="white" if data["unlocked"] else "#666666",
                    bg=self.colors["bg_secondary"]).pack(side=tk.LEFT, padx=10)
            
            status = "UNLOCKED" if data["unlocked"] else "LOCKED"
            tk.Label(frame, text=status, font=("Consolas", 10, "bold"),
                    fg=self.colors["accent"] if data["unlocked"] else self.colors["warning"],
                    bg=self.colors["bg_secondary"]).pack(side=tk.RIGHT, padx=10)

    def check_achievements(self):
        """Check and unlock achievements"""
        # Check level achievements
        if self.level >= 10:
            self.achievements.add("level_10")
        
        # Check CTF achievements
        cursor = self.conn.execute(
            "SELECT COUNT(*) FROM user_ctf_solves WHERE username = ?", (self.current_user,)
        )
        ctf_count = cursor.fetchone()[0]
        if ctf_count >= 5:
            self.achievements.add("ctf_5_solved")

    def create_control_panel(self, parent):
        """Advanced control panel"""
        control_frame = tk.Frame(parent, bg=self.colors["bg_secondary"], height=60)
        control_frame.pack(fill=tk.X, pady=(10, 0))
        control_frame.pack_propagate(False)

        # Language selector
        tk.Label(control_frame, text="Language:", bg=self.colors["bg_secondary"], fg="white").pack(side=tk.LEFT, padx=10, pady=15)
        lang_combo = ttk.Combobox(control_frame, values=list(self.languages.values()), width=15)
        lang_combo.set(self.languages.get(self.language, "English"))
        lang_combo.pack(side=tk.LEFT, pady=15)
        lang_combo.bind("<<ComboboxSelected>>", lambda e: self.change_language(lang_combo.get()))

        # Quick actions
        tk.Button(control_frame, text="[R] Reset", command=self.reset_simulation,
                 bg=self.colors["warning"], fg="white", font=("Consolas", 10)).pack(side=tk.RIGHT, padx=5, pady=15)
        
        tk.Button(control_frame, text="[H] Help", command=self.show_help,
                 bg=self.colors["info"], fg="white", font=("Consolas", 10)).pack(side=tk.RIGHT, padx=5, pady=15)

    def change_language(self, lang_name):
        """Change application language"""
        for code, name in self.languages.items():
            if name == lang_name:
                self.language = code
                break
        messagebox.showinfo("Language Changed", f"Language set to: {lang_name}")

    def show_help(self):
        """Show help documentation"""
        help_text = """
ZABISAFE PRO - HELP GUIDE

GETTING STARTED:
1. Explore Attack Simulations to understand threats
2. Complete Training Games to test your knowledge
3. Solve CTF challenges for hands-on practice
4. Study for certifications to advance your career
5. Track progress in Skill Tree and Achievements

TIPS:
- Toggle between User and Attacker views for deeper understanding
- Adjust simulation speed and complexity to match your level
- Use AI guidance for hints and explanations
- Submit your own scenarios to help the community
- Check Threat Intelligence for real-world attack patterns

KEYBOARD SHORTCUTS:
- S: Simulations tab
- G: Training Games tab
- C: CTF tab
- R: Reset current simulation
- P: Pause/Resume animation

For more help, visit: https://zabisafe.education/help
"""
        messagebox.showinfo("Help", help_text)

    # SIMULATION METHODS
    def start_phishing_sim(self):
        """Advanced phishing simulation"""
        self.current_simulation = "phishing"
        self.log_interaction("simulation_start", "phishing")
        
        complexity = self.complexity_var.get()
        
        if self.view_mode == "attacker":
            content = self.get_phishing_attacker_view(complexity)
        else:
            content = self.get_phishing_user_view(complexity)
        
        self.sim_display.delete(1.0, tk.END)
        self.sim_display.insert(tk.END, content)
        self.animate_simulation("phishing")
        
        # Award achievement
        self.achievements.add("first_simulation")
        self.check_achievements()

    def get_phishing_attacker_view(self, complexity):
        """Get attacker perspective of phishing"""
        base = """
[ATTACKER VIEW] ADVANCED PHISHING CAMPAIGN

RECONNAISSANCE PHASE:
- Target: Fortune 500 company employees
- OSINT gathered: Employee names, roles, email format
- Identified: CEO travels frequently (social media)
- Timing: Monday morning (high email volume)

INFRASTRUCTURE SETUP:
- Registered domain: secure-portal-fortune500.com
- SSL certificate: Let's Encrypt (appears legitimate)
- Hosting: Bulletproof hosting in Eastern Europe
- Email server: Configured SPF/DKIM/DMARC to pass filters

PAYLOAD CRAFTING:
- Template: Microsoft 365 login page (pixel-perfect clone)
- Pre-fill: Target's email address (increases trust)
- Urgency: "Your account will be suspended in 24 hours"
- Mobile optimized: 70% of targets use mobile email

DELIVERY MECHANISM:
- SMTP relay: Compromised legitimate business
- Rate limiting: 50 emails/hour to avoid detection
- A/B testing: Two subject lines for optimization
"""
        if complexity >= 2:
            base += """
ADVANCED TECHNIQUES:
- Spear phishing: Personalized per department
- QR code: Bypasses URL scanners
- CAPTCHA: Before credential harvest (evades bots)
- Geo-fencing: Only loads from target country
"""
        if complexity >= 3:
            base += """
APT INTEGRATION:
- Multi-stage: Credentials -> VPN access -> Lateral movement
- Persistence: Backdoor in "password reset confirmation"
- Exfiltration: DNS tunneling for data theft
- Anti-forensics: Logs deleted after 48 hours
"""
        return base

    def get_phishing_user_view(self, complexity):
        """Get user perspective of phishing"""
        return """
[USER VIEW] PHISHING EMAIL DETECTED

FROM: security@secure-portal-fortune500.com
TO: you@company.com
SUBJECT: URGENT: Account Verification Required

Dear Valued Employee,

Our security system has detected unusual activity on your 
Microsoft 365 account. Multiple failed login attempts were 
recorded from an unrecognized device in Russia.

For your protection, we have temporarily restricted access 
to your account.

[VERIFY ACCOUNT NOW] https://secure-portal-fortune500.com/login

You must verify your identity within 24 hours or your 
account will be permanently suspended.

Best regards,
IT Security Team
Microsoft 365 Support

---
RED FLAGS TO NOTICE:
1. Urgent/scary language (pressure tactic)
2. Suspicious domain (not microsoft.com)
3. Generic greeting (not your name)
4. Threat of account suspension
5. Link doesn't match legitimate Microsoft URL
"""

    def start_malware_sim(self):
        """Advanced malware simulation"""
        self.current_simulation = "malware"
        self.log_interaction("simulation_start", "malware")
        
        content = """
[RANSOMWARE SIMULATION] LOCKBIT 3.0 ANALYSIS

INFECTION CHAIN:
1. Initial Access: Phishing email with malicious attachment
2. Execution: Macro-enabled Word document
3. Persistence: Registry run key modification
4. Privilege Escalation: CVE-2021-34527 (PrintNightmare)
5. Defense Evasion: Disables Windows Defender
6. Credential Access: LSASS memory dump
7. Discovery: Network enumeration
8. Lateral Movement: SMB with stolen credentials
9. Collection: File classification by value
10. Exfiltration: Data uploaded to attacker server
11. Impact: Files encrypted with AES-256

ENCRYPTED EXTENSIONS:
.doc, .docx, .xls, .xlsx, .pdf, .jpg, .png, .sql, .db

RANSOM NOTE:
"Your data has been encrypted and stolen. 
Pay $500,000 in Bitcoin within 72 hours.
If payment is not received, data will be published."

MITIGATION:
- Isolate infected systems immediately
- Restore from offline backups
- Do NOT pay ransom (no guarantee of decryption)
- Report to law enforcement
"""
        self.sim_display.delete(1.0, tk.END)
        self.sim_display.insert(tk.END, content)
        self.animate_simulation("malware")

    def start_wifi_sim(self):
        """Wi-Fi attack simulation"""
        self.current_simulation = "wifi"
        self.log_interaction("simulation_start", "wifi")
        
        content = """
[WI-FI ATTACK SIMULATION] EVIL TWIN + MAN-IN-THE-MIDDLE

ATTACK SETUP:
1. Attacker creates fake "Starbucks_Guest" network
2. Signal strength boosted to overpower legitimate AP
3. Captive portal clones real Starbucks login page
4. DNS server redirects all traffic through attacker

ATTACK EXECUTION:
$ airmon-ng start wlan0
$ airbase-ng -e "Starbucks_Guest" -c 6 wlan0mon
$ ettercap -T -q -M arp:remote // //
$ sslstrip -a -k -f

CAPTURED CREDENTIALS:
- Facebook: user@email.com / password123
- Gmail: victim@gmail.com / Summer2024!
- Banking: username / SecurePass456
- Credit Card: 4532-****-****-8912, CVV: 123

TRAFFIC INTERCEPTED:
- 247 HTTP requests
- 89 login attempts
- 12 credit card transactions
- 3,456 personal messages

PROTECTION:
- Always use VPN on public Wi-Fi
- Verify network name with staff
- Look for HTTPS (not HTTP)
- Enable "Ask to Join Networks" off
"""
        self.sim_display.delete(1.0, tk.END)
        self.sim_display.insert(tk.END, content)
        self.animate_simulation("wifi")

    def start_login_sim(self):
        """Fake login page simulation"""
        self.current_simulation = "login"
        self.log_interaction("simulation_start", "login")
        
        login_window = tk.Toplevel(self.root)
        login_window.title("[SIMULATION] Microsoft 365 Login - FAKE PAGE")
        login_window.geometry("450x550")
        login_window.configure(bg="#f3f2f1")
        
        # Microsoft-style login
        tk.Label(login_window, text="Microsoft", font=("Segoe UI", 28, "bold"),
                bg="#f3f2f1", fg="#737373").pack(pady=20)
        
        tk.Label(login_window, text="Sign in", font=("Segoe UI", 24),
                bg="#f3f2f1", fg="#323130").pack()
        
        tk.Label(login_window, text="to continue to Outlook", font=("Segoe UI", 14),
                bg="#f3f2f1", fg="#605e5c").pack()
        
        # Warning banner
        tk.Label(login_window, text="[SIMULATION - FAKE PAGE - EDUCATIONAL ONLY]",
                font=("Segoe UI", 10, "bold"), bg=self.colors["warning"], fg="white").pack(fill=tk.X, pady=10)
        
        # Form
        form_frame = tk.Frame(login_window, bg="#f3f2f1")
        form_frame.pack(pady=20)
        
        tk.Label(form_frame, text="Email, phone, or Skype", font=("Segoe UI", 12),
                bg="#f3f2f1", fg="#323130").pack(anchor="w")
        email_entry = tk.Entry(form_frame, width=40, font=("Segoe UI", 12))
        email_entry.pack(pady=5)
        
        tk.Label(form_frame, text="Password", font=("Segoe UI", 12),
                bg="#f3f2f1", fg="#323130").pack(anchor="w")
        pass_entry = tk.Entry(form_frame, width=40, font=("Segoe UI", 12), show="*")
        pass_entry.pack(pady=5)
        
        def fake_login():
            email = email_entry.get()
            password = pass_entry.get()
            
            if email and password:
                # Simulate credential theft
                messagebox.showwarning("SIMULATION - ATTACKER VIEW",
                    f"[ATTACKER RECEIVED]\n\nEmail: {email}\nPassword: {password}\n\n"
                    f"In a real attack, these credentials would be:\n"
                    f"- Sold on dark web marketplace\n"
                    f"- Used for account takeover\n"
                    f"- Attempted on other services (credential stuffing)\n\n"
                    f"PROTECTION: Always verify URL is login.microsoft.com")
                self.update_score(25)
                login_window.destroy()
            else:
                messagebox.showerror("Error", "Please fill in both fields")
        
        tk.Button(form_frame, text="Sign in", command=fake_login,
                 bg="#0078d4", fg="white", font=("Segoe UI", 12),
                 width=20, height=1).pack(pady=20)
        
        # Educational tip
        tip_frame = tk.Frame(login_window, bg="#fff4ce", padx=10, pady=10)
        tip_frame.pack(fill=tk.X, padx=20, pady=10)
        
        tk.Label(tip_frame, text="SECURITY TIP:", font=("Segoe UI", 10, "bold"),
                bg="#fff4ce", fg="#8a6d3b").pack(anchor="w")
        tk.Label(tip_frame, text="Always check the URL before entering credentials. "
                "Legitimate Microsoft login is: login.microsoft.com",
                bg="#fff4ce", fg="#8a6d3b", wraplength=400).pack(anchor="w")

    def start_social_sim(self):
        """Social engineering simulation"""
        self.current_simulation = "social"
        self.log_interaction("simulation_start", "social")
        
        social_window = tk.Toplevel(self.root)
        social_window.title("[SIMULATION] Incoming Call - IT Support")
        social_window.geometry("400x600")
        social_window.configure(bg="#0a0a0a")
        
        # Phone UI
        tk.Label(social_window, text="Incoming Call", font=("Arial", 16),
                bg="#0a0a0a", fg="#888888").pack(pady=10)
        
        tk.Label(social_window, text="IT Help Desk", font=("Arial", 28, "bold"),
                bg="#0a0a0a", fg="#00ff88").pack(pady=10)
        
        tk.Label(social_window, text="+1 (555) 123-4567", font=("Arial", 14),
                bg="#0a0a0a", fg="#666666").pack()
        
        # Warning
        tk.Label(social_window, text="[SIMULATION]", font=("Arial", 12, "bold"),
                bg=self.colors["warning"], fg="white").pack(fill=tk.X, pady=10)
        
        # Conversation
        chat_frame = tk.Frame(social_window, bg="#1a1a1a", relief=tk.SUNKEN, bd=2)
        chat_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        chat_text = tk.Text(chat_frame, bg="#1a1a1a", fg="#00ff88",
                           wrap=tk.WORD, font=("Consolas", 11), height=15)
        chat_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        conversation = """
CALLER: "Hello, this is Mike from IT Support. I'm calling 
about a critical security alert on your account."

CALLER: "Our system shows your computer is infected with 
malware and is spreading to the network. This is very 
urgent - we need to fix this immediately."

CALLER: "I need you to download a remote access tool so I 
can clean the infection. Go to helpdesk-support.net and 
click 'Download Remote Assistant'."

CALLER: "Also, I need to verify your identity. Can you 
confirm your employee ID and the password you use to 
log into your computer?"

CALLER: "If we don't fix this in the next 5 minutes, your 
account will be locked and you'll lose all your files. 
Please hurry!"

[RED FLAGS: Urgency, asking for password, unsolicited call,
requesting remote access, threatening consequences]
"""
        chat_text.insert(tk.END, conversation)
        chat_text.config(state=tk.DISABLED)
        
        # Response buttons
        btn_frame = tk.Frame(social_window, bg="#0a0a0a")
        btn_frame.pack(pady=20)
        
        def good_response():
            messagebox.showinfo("CORRECT RESPONSE",
                "EXCELLENT! You identified this as social engineering.\n\n"
                "Key indicators:\n"
                "- Unsolicited call claiming urgency\n"
                "- Requesting password (legitimate IT never does this)\n"
                "- Asking to download unknown software\n"
                "- Pressure tactics and threats\n\n"
                "CORRECT ACTION: Hang up and call IT directly using "
                "the number from your employee directory.")
            self.update_score(30)
            self.xp += 25
            self.update_xp_display()
            social_window.destroy()
        
        def bad_response():
            messagebox.showwarning("WRONG CHOICE",
                "You fell for social engineering!\n\n"
                "In a real attack, the attacker would now:\n"
                "- Have remote access to your computer\n"
                "- Have your login credentials\n"
                "- Be able to access company systems\n"
                "- Potentially deploy ransomware\n\n"
                "Remember: Legitimate IT will NEVER ask for your password!")
            social_window.destroy()
        
        tk.Button(btn_frame, text="Hang Up", command=good_response,
                 bg="#00aa88", fg="white", width=15, height=2,
                 font=("Arial", 12, "bold")).pack(side=tk.LEFT, padx=10)
        
        tk.Button(btn_frame, text="Give Info", command=bad_response,
                 bg="#ff4444", fg="white", width=15, height=2,
                 font=("Arial", 12, "bold")).pack(side=tk.LEFT, padx=10)

    def start_apt_sim(self):
        """Advanced Persistent Threat simulation"""
        self.current_simulation = "apt"
        self.log_interaction("simulation_start", "apt")
        
        content = """
[APT SIMULATION] OCEAN BREEZE CAMPAIGN

THREAT ACTOR PROFILE:
- Origin: Nation-state sponsored
- Targets: Defense contractors, government agencies
- Active since: 2018
- Known tools: Custom backdoors, zero-days

KILL CHAIN EXECUTION:

1. RECONNAISSANCE (Months 0-3)
   - LinkedIn scraping for employee targeting
   - Infrastructure mapping via Shodan
   - Supply chain vendor identification

2. INITIAL ACCESS (Month 4)
   - Spear phishing to engineering team
   - Malicious PDF exploiting CVE-2023-XXXX
   - Compromise of junior developer workstation

3. PERSISTENCE (Month 4-5)
   - WMI event subscription backdoor
   - Legitimate tool abuse (PsExec, PowerShell)
   - Golden ticket Kerberos attack

4. PRIVILEGE ESCALATION (Month 5)
   - Exploitation of unpatched Exchange server
   - Domain Admin compromise
   - DCSync attack for credential harvesting

5. LATERAL MOVEMENT (Month 6)
   - Pass-the-hash across network
   - RDP tunneling through jump hosts
   - Compromise of 47 workstations

6. COLLECTION (Months 7-11)
   - Automated file classification
   - Database queries for project codenames
   - Email archive extraction

7. EXFILTRATION (Month 12)
   - Data staged in encrypted archives
   - DNS tunneling to C2 server
   - 2.3 TB of sensitive data stolen

DWELL TIME: 12 months (average detection: 280 days)
"""
        self.sim_display.delete(1.0, tk.END)
        self.sim_display.insert(tk.END, content)
        self.animate_simulation("apt")

    def start_supply_chain_sim(self):
        """Supply chain attack simulation"""
        self.current_simulation = "supply_chain"
        self.log_interaction("simulation_start", "supply_chain")
        
        content = """
[SUPPLY CHAIN ATTACK] SOLARWINDS-STYLE COMPROMISE

ATTACK OVERVIEW:
Target: Software vendor's build system
Impact: 18,000+ organizations compromised
Duration: 9 months undetected

ATTACK SEQUENCE:

1. INITIAL COMPROMISE
   - Target: Software vendor's development network
   - Method: Password spray attack on VPN
   - Access: Gained developer credentials

2. BUILD SYSTEM ACCESS
   - Moved laterally to build servers
   - Compromised code signing certificates
   - Modified build pipeline configuration

3. MALICIOUS CODE INJECTION
   - File: SolarWinds.Orion.Core.BusinessLayer.dll
   - Backdoor: SUNBURST (SUNSPOT dropper)
   - Trigger: 12-14 days after deployment

4. DISTRIBUTION
   - Signed by legitimate vendor certificate
   - Distributed via official update channel
   - Auto-updates pushed to all customers

5. TARGET SELECTION
   - C2 communication to attacker servers
   - Victim profiling for high-value targets
   - Secondary payloads for select organizations

6. IMPACT
   - FireEye security tools stolen
   - Microsoft source code accessed
   - US government agencies breached
   - Estimated damage: $100M+

LESSONS LEARNED:
- Verify software integrity independently
- Monitor for anomalous C2 traffic
- Implement zero-trust architecture
- Segment networks containing critical assets
"""
        self.sim_display.delete(1.0, tk.END)
        self.sim_display.insert(tk.END, content)
        self.animate_simulation("supply_chain")

    def start_zero_day_sim(self):
        """Zero-day exploit simulation"""
        self.current_simulation = "zero_day"
        self.log_interaction("simulation_start", "zero_day")
        
        content = """
[ZERO-DAY EXPLOIT] CVE-2023-XXXX - CRITICAL RCE

VULNERABILITY DETAILS:
- Type: Remote Code Execution (RCE)
- CVSS Score: 9.8 (Critical)
- Affected: Browser JavaScript engine
- Attack Vector: Network (malicious website)

EXPLOIT ANALYSIS:

VULNERABLE CODE PATTERN:
```javascript
function processData(input) {
    let buffer = new ArrayBuffer(1024);
    let view = new Uint8Array(buffer);
    // Type confusion vulnerability
    for (let i = 0; i < input.length; i++) {
        view[i] = input[i];  // No bounds checking
    }
}
```

EXPLOIT PRIMITIVE:
1. Heap spray to allocate controlled memory
2. Trigger vulnerability with oversized input
3. Overwrite vtable pointer
4. Redirect execution to shellcode
5. Bypass ASLR via info leak
6. Bypass DEP with ROP chain

SHELLCODE EXECUTION:
- Stage 1: Download second stage payload
- Stage 2: Reflective DLL injection
- Stage 3: Establish persistence
- Stage 4: Connect to C2 server

ATTACK SCENARIO:
1. Victim visits compromised news website
2. Malicious ad loads exploit code
3. Browser compromised without user interaction
4. Malware silently installed
5. Cryptocurrency miner activated

PROTECTION:
- Keep browsers updated
- Use script blockers (NoScript)
- Enable site isolation
- Run browser in sandbox
"""
        self.sim_display.delete(1.0, tk.END)
        self.sim_display.insert(tk.END, content)
        self.animate_simulation("zero_day")

    def start_dark_web_sim(self):
        """Dark web marketplace simulation"""
        self.current_simulation = "dark_web"
        self.log_interaction("simulation_start", "dark_web")
        
        dw_window = tk.Toplevel(self.root)
        dw_window.title("[SIMULATION] Dark Web Marketplace")
        dw_window.geometry("700x600")
        dw_window.configure(bg="#1a1a1a")
        
        tk.Label(dw_window, text="DARK WEB MARKETPLACE - SIMULATION",
                font=("Consolas", 16, "bold"), fg=self.colors["warning"],
                bg="#1a1a1a").pack(pady=10)
        
        # Marketplace listings
        listings_frame = tk.Frame(dw_window, bg="#0a0a0a")
        listings_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        listings = [
            ("Stolen Credentials", "10,000 corporate logins", "0.5 BTC", "Seller: DarkHunter"),
            ("Exploit Kit", "Browser RCE + C2 panel", "2.5 BTC", "Seller: 0xExploit"),
            ("Ransomware", "RAAS - 70% revenue share", "5 BTC", "Seller: LockBitDev"),
            ("DDoS Service", "100Gbps for 1 hour", "0.1 BTC", "Seller: BootStress"),
            ("Credit Cards", "US cards with PIN", "$20 each", "Seller: CardKing"),
            ("0-Day Exploit", "Windows LPE unpatched", "50 BTC", "Seller: TheEquation"),
        ]
        
        for item, desc, price, seller in listings:
            frame = tk.Frame(listings_frame, bg="#1a1a1a", relief=tk.RIDGE, bd=1)
            frame.pack(fill=tk.X, pady=5)
            
            tk.Label(frame, text=item, font=("Consolas", 12, "bold"),
                    fg=self.colors["accent"], bg="#1a1a1a").pack(anchor="w", padx=10, pady=2)
            tk.Label(frame, text=desc, font=("Consolas", 10),
                    fg="white", bg="#1a1a1a").pack(anchor="w", padx=10)
            tk.Label(frame, text=f"Price: {price} | {seller}", font=("Consolas", 9),
                    fg="#888888", bg="#1a1a1a").pack(anchor="w", padx=10, pady=2)
        
        # Educational note
        note_frame = tk.Frame(dw_window, bg="#2a1a1a", padx=10, pady=10)
        note_frame.pack(fill=tk.X, padx=20, pady=10)
        
        tk.Label(note_frame, text="EDUCATIONAL PURPOSE ONLY",
                font=("Consolas", 12, "bold"), fg=self.colors["warning"],
                bg="#2a1a1a").pack()
        
        tk.Label(note_frame, text="This simulates what cybercriminals sell on dark web markets. "
                "Understanding these markets helps defenders understand the threat landscape "
                "and the monetization of cyber attacks.",
                font=("Consolas", 10), fg="white", bg="#2a1a1a",
                wraplength=600).pack(pady=5)

    # ANIMATION METHODS
    def animate_simulation(self, sim_type, restart=False):
        """Canvas-based animation"""
        if not restart and hasattr(self, 'current_anim_window') and self.current_anim_window:
            self.current_anim_window.destroy()
        
        self.current_anim_window = tk.Toplevel(self.root)
        self.current_anim_window.title(f"{sim_type.upper()} - {'ATTACKER VIEW' if self.view_mode == 'attacker' else 'USER VIEW'}")
        self.current_anim_window.geometry("1000x500")
        self.current_anim_window.configure(bg=self.colors["bg"])
        
        self.current_canvas = tk.Canvas(self.current_anim_window, width=1000, height=400,
                                       bg=self.colors["bg"], highlightthickness=0)
        self.current_canvas.pack()
        
        # Animation controls
        ctrl_frame = tk.Frame(self.current_anim_window, bg=self.colors["bg_secondary"])
        ctrl_frame.pack(fill=tk.X, pady=5)
        
        tk.Button(ctrl_frame, text="Pause", command=self.pause_animation,
                 bg="#ffaa00", fg="black").pack(side=tk.LEFT, padx=5)
        tk.Button(ctrl_frame, text="Rewind", command=self.rewind_animation,
                 bg="#ffaa00", fg="black").pack(side=tk.LEFT, padx=5)
        tk.Button(ctrl_frame, text="Close", command=self.current_anim_window.destroy,
                 bg=self.colors["warning"], fg="white").pack(side=tk.RIGHT, padx=5)
        
        # Define stages based on simulation type
        stages = self.get_animation_stages(sim_type)
        
        self.animation_stage = 0
        self.draw_stage(stages, 0)

    def get_animation_stages(self, sim_type):
        """Get animation stages for simulation type"""
        if sim_type == "phishing":
            if self.view_mode == "attacker":
                return [("Recon", "#ff4444", 100), ("Craft", "#ff8800", 250),
                        ("Send", "#ffaa00", 400), ("Harvest", "#00ff00", 550), ("Profit", "#ffff00", 700)]
            else:
                return [("User", "#00ff88", 100), ("Email", "#ff4444", 250),
                        ("Click", "#ff8800", 400), ("Compromise", "#ff0000", 550)]
        elif sim_type == "malware":
            return [("Delivery", "#ff4444", 100), ("Execution", "#ff8800", 250),
                   ("Persistence", "#ffaa00", 400), ("Encryption", "#ff0000", 550)]
        elif sim_type == "wifi":
            return [("Rogue AP", "#ff4444", 100), ("Connect", "#ff8800", 250),
                   ("Intercept", "#ffaa00", 400), ("Steal", "#ff0000", 550)]
        elif sim_type == "apt":
            return [("Recon", "#ff4444", 80), ("Initial", "#ff6600", 200),
                   ("Persist", "#ff8800", 320), ("Escalate", "#ffaa00", 440),
                   ("Move", "#ffcc00", 560), ("Collect", "#ffff00", 680), ("Exfil", "#00ff00", 800)]
        else:
            return [("Start", "#00ff88", 100), ("Attack", "#ff4444", 300), ("Result", "#ff0000", 500)]

    def draw_stage(self, stages, stage_idx):
        """Draw animation stage"""
        if not self.current_canvas or not self.current_anim_window.winfo_exists():
            return
        
        if self.animation_paused:
            self.root.after(100, lambda: self.draw_stage(stages, stage_idx))
            return
        
        self.current_canvas.delete("all")
        
        # Draw stages
        for i, (label, color, x) in enumerate(stages):
            fill_color = color if i <= stage_idx else "#333333"
            self.current_canvas.create_oval(x-40, 150, x+40, 230, fill=fill_color, outline="white", width=2)
            self.current_canvas.create_text(x, 190, text=label, fill="white", font=("Consolas", 10, "bold"))
            
            if i < len(stages) - 1:
                next_x = stages[i+1][2]
                line_color = "#00ff88" if i < stage_idx else "#444444"
                self.current_canvas.create_line(x+40, 190, next_x-40, 190, fill=line_color, width=3, arrow=tk.LAST)
        
        # Status
        if stage_idx < len(stages):
            self.current_canvas.create_text(500, 320, text=f"Stage {stage_idx + 1}/{len(stages)}: {stages[stage_idx][0]}",
                                           fill=self.colors["accent"], font=("Consolas", 14, "bold"))
        
        # AI Guidance
        if self.ai_guidance_level.get() > 0 and stage_idx < len(stages):
            guidance = self.get_ai_guidance(stages[stage_idx][0])
            if guidance:
                self.current_canvas.create_text(500, 360, text=f"AI Tip: {guidance}",
                                               fill=self.colors["info"], font=("Consolas", 10), width=900)
        
        if stage_idx < len(stages) - 1:
            delay = int(2000 / self.simulation_speed.get())
            self.root.after(delay, lambda: self.draw_stage(stages, stage_idx + 1))

    def get_ai_guidance(self, stage_name):
        """Get AI guidance for stage"""
        level = self.ai_guidance_level.get()
        if level == 0:
            return ""
        
        tips = {
            "Recon": "Attackers research targets before attacking" if level >= 1 else "",
            "Craft": "Check for spelling errors and suspicious domains" if level >= 1 else "",
            "Send": "Verify sender identity before opening attachments" if level >= 1 else "",
            "Harvest": "Use unique passwords and enable 2FA" if level >= 1 else "",
            "User": "Stay vigilant against unsolicited communications" if level >= 1 else "",
            "Email": "Hover over links to see actual URLs" if level >= 1 else "",
            "Click": "When in doubt, don't click" if level >= 1 else "",
        }
        return tips.get(stage_name, "")

    def pause_animation(self):
        """Pause/resume animation"""
        self.animation_paused = not self.animation_paused

    def rewind_animation(self):
        """Rewind animation"""
        self.animation_stage = 0
        if self.current_simulation:
            self.animate_simulation(self.current_simulation, restart=True)

    def replay_animation(self):
        """Replay animation"""
        self.rewind_animation()

    def toggle_view_mode(self):
        """Toggle user/attacker view"""
        self.view_mode = "attacker" if self.view_mode == "user" else "user"
        self.view_button.config(
            text=self.t("attacker_view") if self.view_mode == "attacker" else self.t("user_view"),
            bg=self.colors["warning"] if self.view_mode == "attacker" else self.colors["accent"]
        )

    # GAME METHODS
    def clear_game_buttons(self):
        """Clear game buttons"""
        for widget in self.game_buttons_frame.winfo_children():
            widget.destroy()

    def phishing_game(self):
        """Phishing detection game"""
        self.clear_game_buttons()
        self.log_interaction("game_start", "phishing")
        
        clues = [
            ("From: support@paypa1.com", False, "Typosquatting - 'paypa1' not 'paypal'"),
            ("Subject: URGENT: Account suspended!", False, "Urgency is a pressure tactic"),
            ("HTTPS padlock icon visible", True, "Encryption is good"),
            ("URL: amazon-security-verify.net", False, "Suspicious domain"),
            ("Dear Valued Customer", False, "Generic greeting"),
            ("Verify within 24 hours or lose access", False, "Threatening language"),
        ]
        
        random.shuffle(clues)
        self.game_clues = clues[:self.threat_count_var.get()]
        self.current_clue_idx = 0
        self.game_score = 0
        
        self.show_phishing_clue()

    def show_phishing_clue(self):
        """Show phishing clue"""
        self.clear_game_buttons()
        
        if self.current_clue_idx >= len(self.game_clues):
            total = self.game_score * 10
            if self.game_score == len(self.game_clues):
                total += 20
                self.achievements.add("perfect_score")
            self.update_score(total)
            self.game_display.config(text=f"Complete! Score: {self.game_score}/{len(self.game_clues)} | Points: {total}",
                                   fg=self.colors["accent"])
            return
        
        clue, is_safe, explanation = self.game_clues[self.current_clue_idx]
        self.game_display.config(text=f"Clue {self.current_clue_idx + 1}/{len(self.game_clues)}:\n{clue}\n\nIs this safe?")
        
        def answer(safe):
            correct = (safe and is_safe) or (not safe and not is_safe)
            if correct:
                self.game_score += 1
            messagebox.showinfo("Result", f"{'Correct!' if correct else 'Wrong!'}\n\n{explanation}")
            self.current_clue_idx += 1
            self.show_phishing_clue()
        
        tk.Button(self.game_buttons_frame, text="Safe", command=lambda: answer(True),
                 bg="#00aa88", fg="white", width=15).pack(side=tk.LEFT, padx=10)
        tk.Button(self.game_buttons_frame, text="Not Safe", command=lambda: answer(False),
                 bg="#ff4444", fg="white", width=15).pack(side=tk.LEFT, padx=10)

    def website_game(self):
        """Website safety game"""
        self.clear_game_buttons()
        self.log_interaction("game_start", "website")
        
        sites = [
            ("https://www.chase.com", True, "Official Chase domain"),
            ("https://chase-secure-login.com", False, "Fake domain"),
            ("https://google.com", True, "Official Google"),
            ("https://g00gle-security.net", False, "Typosquatting"),
        ]
        
        random.shuffle(sites)
        self.game_sites = sites
        self.current_site_idx = 0
        self.site_score = 0
        
        self.show_website_question()

    def show_website_question(self):
        """Show website question"""
        self.clear_game_buttons()
        
        if self.current_site_idx >= len(self.game_sites):
            total = self.site_score * 10
            self.update_score(total)
            self.game_display.config(text=f"Complete! Score: {self.site_score}/{len(self.game_sites)} | Points: {total}",
                                   fg=self.colors["accent"])
            return
        
        site, is_safe, explanation = self.game_sites[self.current_site_idx]
        self.game_display.config(text=f"Site: {site}\n\nIs this website safe?")
        
        def answer(safe):
            correct = (safe and is_safe) or (not safe and not is_safe)
            if correct:
                self.site_score += 1
            messagebox.showinfo("Result", f"{'Correct!' if correct else 'Wrong!'}\n\n{explanation}")
            self.current_site_idx += 1
            self.show_website_question()
        
        tk.Button(self.game_buttons_frame, text="Safe", command=lambda: answer(True),
                 bg="#00aa88", fg="white", width=15).pack(side=tk.LEFT, padx=10)
        tk.Button(self.game_buttons_frame, text="Unsafe", command=lambda: answer(False),
                 bg="#ff4444", fg="white", width=15).pack(side=tk.LEFT, padx=10)

    def prevent_breach_game(self):
        """Breach prevention game"""
        self.clear_game_buttons()
        self.log_interaction("game_start", "prevent_breach")
        
        scenarios = [
            {
                "q": "An employee reports a suspicious email attachment. What do you do first?",
                "options": ["Open it to check", "Quarantine and analyze", "Delete immediately", "Forward to everyone"],
                "correct": 1,
                "exp": "Quarantine preserves evidence while preventing spread"
            },
            {
                "q": "Ransomware is detected on a workstation. Immediate action?",
                "options": ["Pay the ransom", "Disconnect from network", "Run antivirus", "Reboot the system"],
                "correct": 1,
                "exp": "Isolation prevents lateral movement to other systems"
            },
        ]
        
        random.shuffle(scenarios)
        self.breach_scenarios = scenarios
        self.current_breach_idx = 0
        self.breach_score = 0
        
        self.show_breach_scenario()

    def show_breach_scenario(self):
        """Show breach scenario"""
        self.clear_game_buttons()
        
        if self.current_breach_idx >= len(self.breach_scenarios):
            total = self.breach_score * 15
            self.update_score(total)
            self.game_display.config(text=f"Complete! Score: {self.breach_score}/{len(self.breach_scenarios)} | Points: {total}",
                                   fg=self.colors["accent"])
            return
        
        scenario = self.breach_scenarios[self.current_breach_idx]
        self.game_display.config(text=f"Scenario {self.current_breach_idx + 1}:\n{scenario['q']}")
        
        def answer(idx):
            correct = idx == scenario["correct"]
            if correct:
                self.breach_score += 1
            messagebox.showinfo("Result", f"{'Correct!' if correct else 'Wrong!'}\n\n{scenario['exp']}")
            self.current_breach_idx += 1
            self.show_breach_scenario()
        
        for i, opt in enumerate(scenario["options"]):
            tk.Button(self.game_buttons_frame, text=opt, command=lambda x=i: answer(x),
                     bg=self.colors["info"], fg="white", wraplength=150).pack(side=tk.LEFT, padx=5)

    def crypto_challenge(self):
        """Cryptography challenge"""
        self.clear_game_buttons()
        self.log_interaction("game_start", "crypto")
        
        challenges = [
            ("Decode Base64: SGVsbG8gV29ybGQ=", "Hello World", "Base64 is encoding, not encryption"),
            ("Caesar shift +3: KHOOR", "HELLO", "Caesar cipher shifts letters"),
            ("MD5 of 'password' (first 8 chars)", "5f4dcc3b", "MD5 is a hash function"),
        ]
        
        challenge = random.choice(challenges)
        
        self.game_display.config(text=f"Crypto Challenge:\n{challenge[0]}")
        
        answer_entry = tk.Entry(self.game_buttons_frame, width=30)
        answer_entry.pack(side=tk.LEFT, padx=10)
        
        def check():
            if answer_entry.get().lower() == challenge[1].lower():
                messagebox.showinfo("Correct!", challenge[2])
                self.update_score(50)
                self.xp += 30
                self.update_xp_display()
            else:
                messagebox.showerror("Wrong", f"Answer was: {challenge[1]}")
            self.clear_game_buttons()
        
        tk.Button(self.game_buttons_frame, text="Submit", command=check,
                 bg=self.colors["accent"], fg="black").pack(side=tk.LEFT, padx=10)

    def forensics_game(self):
        """Digital forensics game"""
        self.clear_game_buttons()
        self.log_interaction("game_start", "forensics")
        
        self.game_display.config(text="Forensics Challenge:\n\nLog entry: 192.168.1.100 - - [30/Mar/2024:14:32:15] 'GET /admin/config.php HTTP/1.1' 200 1234\n\nWhat is suspicious?")
        
        def answer(idx):
            if idx == 1:  # Accessing admin panel
                messagebox.showinfo("Correct!", "Accessing admin panel from internal IP may indicate lateral movement")
                self.update_score(40)
            else:
                messagebox.showerror("Wrong", "Look at the URL being accessed")
            self.clear_game_buttons()
        
        options = ["The timestamp", "Admin panel access", "HTTP 200 code", "Response size"]
        for i, opt in enumerate(options):
            tk.Button(self.game_buttons_frame, text=opt, command=lambda x=i: answer(x),
                     bg=self.colors["info"], fg="white").pack(side=tk.LEFT, padx=5)

    def ai_personalized_quiz(self):
        """AI personalized quiz"""
        self.clear_game_buttons()
        self.log_interaction("game_start", "ai_quiz")
        
        # Analyze weak areas
        weak = []
        for interaction in self.user_interactions:
            if "wrong" in interaction.get("detail", "").lower():
                if "phishing" in interaction.get("type", ""):
                    weak.append("phishing")
        
        if not weak:
            weak = ["phishing", "malware"]
        
        # Generate question based on weakness
        questions = {
            "phishing": {
                "q": "You get an email: 'Your Amazon order #12345 has shipped'. You didn't order anything. What do you do?",
                "options": ["Click tracking link", "Check Amazon account directly", "Reply to email", "Call number in email"],
                "correct": 1,
                "exp": "Always check accounts directly, never through email links"
            },
            "malware": {
                "q": "A pop-up says 'Your computer is infected! Call 1-800-SCAM-NOW'. What is this?",
                "options": ["Legitimate warning", "Tech support scam", "Windows update", "Antivirus alert"],
                "correct": 1,
                "exp": "Legitimate security software doesn't use pop-ups with phone numbers"
            }
        }
        
        q_data = questions.get(weak[0], questions["phishing"])
        
        self.game_display.config(text=f"[AI Personalized] Based on your learning:\n{q_data['q']}")
        
        def answer(idx):
            correct = idx == q_data["correct"]
            if correct:
                self.update_score(25)
            messagebox.showinfo("Result", f"{'Correct!' if correct else 'Wrong!'}\n\n{q_data['exp']}")
            self.clear_game_buttons()
        
        for i, opt in enumerate(q_data["options"]):
            tk.Button(self.game_buttons_frame, text=opt, command=lambda x=i: answer(x),
                     bg=self.colors["info"], fg="white", wraplength=150).pack(side=tk.LEFT, padx=5)

    # UTILITY METHODS
    def log_interaction(self, action_type, detail):
        """Log user interaction"""
        self.user_interactions.append({"type": action_type, "detail": detail, "timestamp": datetime.now()})
        self.conn.execute(
            "INSERT INTO interactions (username, action_type, action_detail, timestamp) VALUES (?, ?, ?, ?)",
            (self.current_user, action_type, detail, datetime.now())
        )
        self.conn.commit()

    def update_score(self, points):
        """Update score and level"""
        self.score += points
        self.xp += points
        new_level = max(1, self.xp // 500)
        
        if new_level > self.level:
            self.level = new_level
            messagebox.showinfo("Level Up!", f"Congratulations! You reached level {self.level}!")
        
        self.score_label.config(text=f"Score: {self.score}")
        self.level_label.config(text=f"Level: {self.level}")
        self.xp_label.config(text=f"XP: {self.xp}")
        
        self.check_achievements()

    def submit_scenario(self):
        """Submit user scenario"""
        title = self.scenario_title.get()
        scenario_type = self.scenario_type.get()
        difficulty = self.scenario_difficulty.get()
        description = self.scenario_desc.get("1.0", tk.END).strip()
        
        if not all([title, description]):
            messagebox.showerror("Error", "Please fill in all fields")
            return
        
        self.conn.execute(
            "INSERT INTO scenarios (username, title, type, difficulty, description, created_at) VALUES (?, ?, ?, ?, ?, ?)",
            (self.current_user, title, scenario_type, difficulty, description, datetime.now())
        )
        self.conn.commit()
        
        self.achievements.add("scenario_submitted")
        messagebox.showinfo("Success", "Scenario submitted!")
        self.scenario_title.delete(0, tk.END)
        self.scenario_desc.delete("1.0", tk.END)
        self.update_community_display()

    def set_username(self):
        """Set username"""
        user = self.username_entry.get().strip()
        if user:
            self.current_user = user
            messagebox.showinfo("Success", f"Username set to: {user}")

    def save_score(self):
        """Save score to database"""
        cursor = self.conn.execute("SELECT id FROM users WHERE username = ?", (self.current_user,))
        result = cursor.fetchone()
        
        if result:
            self.conn.execute(
                "UPDATE users SET score = ?, level = ?, xp = ?, last_played = ? WHERE id = ?",
                (self.score, self.level, self.xp, datetime.now(), result[0])
            )
        else:
            self.conn.execute(
                "INSERT INTO users (username, score, level, xp, last_played) VALUES (?, ?, ?, ?, ?)",
                (self.current_user, self.score, self.level, self.xp, datetime.now())
            )
        
        self.conn.commit()
        messagebox.showinfo("Saved", "Score saved to leaderboard!")
        self.update_leaderboard_display()

    def load_user_progress(self):
        """Load user progress"""
        pass  # Could load from database on startup

    def reset_simulation(self):
        """Reset simulation"""
        self.sim_display.delete(1.0, tk.END)
        self.current_simulation = None
        self.game_display.config(text="Select a training module")
        self.clear_game_buttons()

    def show_main_menu(self):
        """Show main menu"""
        welcome = """
Welcome to ZabiSafe Pro - World's Best Cybersecurity Simulator!

FEATURES:
[S] Simulations - 9 attack types with User/Attacker views
[R] Cyber Range - Virtual network with live attacks
[G] Training Games - 6 interactive training modules
[CTF] Competitions - 5+ capture the flag challenges
[C] Certifications - Security+, CISSP, CEH prep
[ST] Skill Tree - Progression system with 30+ skills
[D] Defense - Enterprise security strategies
[TI] Threat Intel - Live threat feed
[COM] Community - Share scenarios
[L] Leaderboard - Global rankings
[A] Achievements - 8 badges to unlock

Start your journey to becoming a cybersecurity expert!
"""
        messagebox.showinfo("Welcome", welcome)

    def run(self):
        """Run application"""
        self.root.mainloop()
        self.conn.close()


if __name__ == "__main__":
    app = ZabiSafe()
    app.run()
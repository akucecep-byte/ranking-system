#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Ranking System - Personal Development Tracker
Compatible with Python 3.6+
"""

import json
import os
import sys
from datetime import datetime
from flask import Flask, render_template, request, jsonify, redirect, url_for, send_from_directory

# ============================================
# KONFIGURASI AWAL & ERROR HANDLING
# ============================================

print("\n" + "="*60)
print("🚀 SISTEM RANKING PRIBADI - STARTING...")
print("="*60)

# Cek versi Python
if sys.version_info < (3, 6):
    print("❌ ERROR: Python 3.6 or higher is required!")
    print(f"   Your version: {sys.version}")
    print("   Download from: https://www.python.org/downloads/")
    sys.exit(1)

print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor} detected")
print(f"📁 Working directory: {os.getcwd()}")

# ============================================
# INISIALISASI FLASK
# ============================================

app = Flask(__name__)
app.config['SECRET_KEY'] = 'ranking-system-secret-key-2024'
app.config['TEMPLATES_AUTO_RELOAD'] = True

# ============================================
# KONFIGURASI FILE & PATH
# ============================================

# Gunakan absolute path untuk menghindari masalah
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, 'data.json')

# Pastikan folder ada
for folder in ['static', 'templates']:
    folder_path = os.path.join(BASE_DIR, folder)
    if not os.path.exists(folder_path):
        print(f"⚠️  Creating missing folder: {folder}")
        os.makedirs(folder_path)

print(f"📁 Data file: {DATA_FILE}")
print(f"📁 Templates: {os.path.join(BASE_DIR, 'templates')}")
print(f"📁 Static: {os.path.join(BASE_DIR, 'static')}")

# ============================================
# SISTEM RANKING
# ============================================

RANK_SYSTEM = [
    {"name": "Dumb", "points_needed": 1000, "color": "#8B4513", "icon": "🥉"},
    {"name": "Poor", "points_needed": 2000, "color": "#C0C0C0", "icon": "🥈"},
    {"name": "Noob", "points_needed": 3000, "color": "#808080", "icon": "🎮"},
    {"name": "Average", "points_needed": 4000, "color": "#6495ED", "icon": "📊"},
    {"name": "Student", "points_needed": 5000, "color": "#32CD32", "icon": "📚"},
    {"name": "Struggler", "points_needed": 6000, "color": "#FF8C00", "icon": "💪"},
    {"name": "Commoner", "points_needed": 7000, "color": "#9370DB", "icon": "👤"},
    {"name": "Hustler", "points_needed": 10000, "color": "#FF4500", "icon": "🔥"},
    {"name": "Aristocrat", "points_needed": 15000, "color": "#FFD700", "icon": "👑"},
    {"name": "Crazy Rich", "points_needed": 20000, "color": "#DC143C", "icon": "💰"},
    {"name": "Professor", "points_needed": 25000,
        "color": "#00CED1", "icon": "👨‍🏫"},
    {"name": "Monster", "points_needed": 30000, "color": "#8A2BE2", "icon": "👾"},
    {"name": "The 1%", "points_needed": 40000, "color": "#FF1493", "icon": "🏆"},
    {"name": "World Level", "points_needed": 50000, "color": "#00FF00", "icon": "🌍"}
]

# ============================================
# FUNGSI BANTUAN
# ============================================


def load_data():
    """Memuat data dari file JSON"""
    try:
        if os.path.exists(DATA_FILE):
            with open(DATA_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
                print(
                    f"✅ Data loaded: {len(data.get('activities', []))} activities")
                return data
    except Exception as e:
        print(f"⚠️  Error loading data: {e}")

    # Data default
    default_data = {
        "current_rank_index": 0,
        "current_points": 0,
        "total_points": 0,
        "history": [],
        "activities": []
    }
    save_data(default_data)
    return default_data


def save_data(data):
    """Menyimpan data ke file JSON"""
    try:
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
        return True
    except Exception as e:
        print(f"❌ Error saving data: {e}")
        return False


def get_current_rank_info(data):
    """Mendapatkan informasi rank saat ini"""
    rank_index = data.get("current_rank_index", 0)
    current_points = data.get("current_points", 0)

    # Validasi rank index
    if rank_index >= len(RANK_SYSTEM):
        rank_index = len(RANK_SYSTEM) - 1

    current_rank = RANK_SYSTEM[rank_index]
    points_needed = current_rank["points_needed"]

    # Hitung progress
    progress = 0
    if points_needed > 0:
        progress = min(100, (current_points / points_needed) * 100)

    # Cek apakah bisa naik rank
    can_level_up = current_points >= points_needed and rank_index < len(
        RANK_SYSTEM) - 1

    return {
        "rank_index": rank_index,
        "rank_name": current_rank["name"],
        "color": current_rank["color"],
        "icon": current_rank["icon"],
        "current_points": current_points,
        "points_needed": points_needed,
        "progress_percentage": progress,
        "can_level_up": can_level_up,
        "next_rank": RANK_SYSTEM[rank_index + 1]["name"] if rank_index < len(RANK_SYSTEM) - 1 else None,
        "next_color": RANK_SYSTEM[rank_index + 1]["color"] if rank_index < len(RANK_SYSTEM) - 1 else "#FFFFFF"
    }

# ============================================
# ROUTE UTAMA
# ============================================


@app.route('/')
def index():
    """Halaman utama"""
    try:
        print("📡 Route '/' accessed")

        data = load_data()
        rank_info = get_current_rank_info(data)

        # Ambil history terbaru
        recent_history = data.get("history", [])[-10:]
        recent_history.reverse()  # Yang terbaru di atas

        # Statistik
        activities = data.get("activities", [])
        total_positive = sum(
            1 for item in activities if item.get("point_change", 0) > 0)
        total_negative = sum(
            1 for item in activities if item.get("point_change", 0) < 0)

        print(f"✅ Rendering template with rank: {rank_info['rank_name']}")

        return render_template(
            'index.html',
            rank_info=rank_info,
            recent_history=recent_history,
            total_positive=total_positive,
            total_negative=total_negative,
            total_activities=len(activities),
            rank_system=RANK_SYSTEM
        )

    except Exception as e:
        print(f"❌ ERROR in index(): {e}")
        # Fallback ke halaman error sederhana
        return f'''
        <!DOCTYPE html>
        <html>
        <head>
            <title>Error - Ranking System</title>
            <style>
                body {{ font-family: Arial; padding: 50px; text-align: center; }}
                .error {{ color: red; font-size: 24px; margin: 20px; }}
                .info {{ color: gray; font-size: 14px; }}
            </style>
        </head>
        <body>
            <h1>⚠️ Error Loading Page</h1>
            <div class="error">{str(e)}</div>
            <div class="info">Please check the terminal for more details.</div>
            <p><a href="/debug">Debug Info</a></p>
        </body>
        </html>
        '''

# ============================================
# ROUTE API
# ============================================


@app.route('/add_activity', methods=['POST'])
def add_activity():
    """Menambah aktivitas baru"""
    try:
        data = load_data()

        description = request.form.get('description', '').strip()
        point_type = request.form.get('point_type', 'plus')

        if not description:
            return jsonify({
                "success": False,
                "message": "Deskripsi tidak boleh kosong"
            })

        # Tentukan perubahan poin
        point_change = 1 if point_type == 'plus' else -1

        # Update poin
        data["current_points"] += point_change
        data["total_points"] += point_change

        # Poin tidak boleh negatif
        if data["current_points"] < 0:
            data["current_points"] = 0

        # Buat aktivitas baru
        activity = {
            "id": len(data.get("activities", [])) + 1,
            "description": description,
            "point_change": point_change,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }

        # Tambahkan ke history
        history_entry = {
            "activity": description,
            "point_change": point_change,
            "timestamp": activity["timestamp"],
            "old_rank": RANK_SYSTEM[data.get("current_rank_index", 0)]["name"],
            "old_points": data["current_points"] - point_change,
            "new_points": data["current_points"]
        }

        # Tambahkan ke data
        if "activities" not in data:
            data["activities"] = []
        data["activities"].append(activity)

        if "history" not in data:
            data["history"] = []
        data["history"].append(history_entry)

        # Cek apakah bisa naik rank
        rank_info = get_current_rank_info(data)
        if rank_info["can_level_up"]:
            old_rank = RANK_SYSTEM[rank_info['rank_index']]['name']
            new_rank = RANK_SYSTEM[rank_info['rank_index'] + 1]['name']

            # Reset poin dan naikkan rank
            data["current_points"] = 0
            data["current_rank_index"] += 1

            # Tambahkan history level up
            level_up_entry = {
                "activity": f"⭐ LEVEL UP! Dari {old_rank} ke {new_rank}",
                "point_change": 0,
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "old_rank": old_rank,
                "new_rank": new_rank,
                "is_level_up": True
            }
            data["history"].append(level_up_entry)

        # Simpan data
        save_data(data)

        return jsonify({
            "success": True,
            "message": "Aktivitas berhasil ditambahkan!",
            "rank_info": get_current_rank_info(data)
        })

    except Exception as e:
        print(f"❌ Error in add_activity: {e}")
        return jsonify({
            "success": False,
            "message": f"Error: {str(e)}"
        })


@app.route('/level_up', methods=['POST'])
def level_up():
    """Naik level secara manual"""
    try:
        data = load_data()
        rank_info = get_current_rank_info(data)

        if not rank_info["can_level_up"]:
            return jsonify({
                "success": False,
                "message": f"Butuh {rank_info['points_needed'] - rank_info['current_points']} poin lagi!"
            })

        # Naik level
        old_rank = RANK_SYSTEM[rank_info['rank_index']]['name']
        new_rank = RANK_SYSTEM[rank_info['rank_index'] + 1]['name']

        data["current_points"] = 0
        data["current_rank_index"] += 1

        # Tambahkan history
        level_up_entry = {
            "activity": f"⭐ LEVEL UP! Dari {old_rank} ke {new_rank}",
            "point_change": 0,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "old_rank": old_rank,
            "new_rank": new_rank,
            "is_level_up": True
        }

        if "history" not in data:
            data["history"] = []
        data["history"].append(level_up_entry)

        save_data(data)

        return jsonify({
            "success": True,
            "message": f"🎉 Selamat! Sekarang rank {new_rank}!",
            "rank_info": get_current_rank_info(data)
        })

    except Exception as e:
        print(f"❌ Error in level_up: {e}")
        return jsonify({
            "success": False,
            "message": f"Error: {str(e)}"
        })

# ============================================
# ROUTE BANTUAN & DEBUG
# ============================================


@app.route('/get_history')
def get_history():
    """Mendapatkan semua history"""
    try:
        data = load_data()
        history = data.get("history", [])
        history.reverse()  # Yang terbaru di atas
        return jsonify({"success": True, "history": history})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})


@app.route('/get_stats')
def get_stats():
    """Mendapatkan statistik"""
    try:
        data = load_data()
        activities = data.get("activities", [])

        total_positive = sum(
            1 for item in activities if item.get("point_change", 0) > 0)
        total_negative = sum(
            1 for item in activities if item.get("point_change", 0) < 0)

        return jsonify({
            "success": True,
            "total_positive": total_positive,
            "total_negative": total_negative,
            "total_activities": len(activities),
            "total_points": data.get("total_points", 0)
        })
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})


@app.route('/reset', methods=['POST'])
def reset_data():
    """Reset semua data"""
    try:
        default_data = {
            "current_rank_index": 0,
            "current_points": 0,
            "total_points": 0,
            "history": [],
            "activities": []
        }
        save_data(default_data)
        return jsonify({
            "success": True,
            "message": "Data berhasil direset!"
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "message": f"Error: {str(e)}"
        })


@app.route('/debug')
def debug_info():
    """Halaman debug informasi"""
    info = {
        "python_version": sys.version,
        "working_directory": os.getcwd(),
        "flask_debug": app.debug,
        "data_file": DATA_FILE,
        "data_file_exists": os.path.exists(DATA_FILE),
        "templates_exist": os.path.exists(os.path.join(BASE_DIR, 'templates')),
        "static_exist": os.path.exists(os.path.join(BASE_DIR, 'static')),
        "files_in_templates": os.listdir(os.path.join(BASE_DIR, 'templates')) if os.path.exists(os.path.join(BASE_DIR, 'templates')) else []
    }

    return f'''
    <!DOCTYPE html>
    <html>
    <head><title>Debug Info</title></head>
    <body style="font-family: monospace; padding: 20px;">
        <h1>🔧 Debug Information</h1>
        <pre>{json.dumps(info, indent=2, ensure_ascii=False)}</pre>
        <h2>📁 File Structure:</h2>
        <pre>
{os.getcwd()}/
├── app.py
├── data.json
├── requirements.txt
├── templates/
│   └── index.html
└── static/
    ├── style.css
    └── script.js
        </pre>
        <p><a href="/">← Back to App</a></p>
    </body>
    </html>
    '''


@app.route('/health')
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "service": "ranking-system",
        "timestamp": datetime.now().isoformat()
    })

# ============================================
# STATIC FILE HANDLING
# ============================================


@app.route('/static/<path:filename>')
def serve_static(filename):
    return send_from_directory('static', filename)

# ============================================
# ERROR HANDLERS
# ============================================


@app.errorhandler(404)
def not_found(error):
    return jsonify({
        "success": False,
        "error": "Page not found"
    }), 404


@app.errorhandler(500)
def internal_error(error):
    return jsonify({
        "success": False,
        "error": "Internal server error"
    }), 500

# ============================================
# START APPLICATION
# ============================================


if __name__ == '__main__':
    print("\n" + "="*60)
    print("✅ FLASK APPLICATION READY")
    print("="*60)

    # Cek file penting
    required_files = [
        ('templates/index.html', 'HTML Template'),
        ('static/style.css', 'CSS Styles'),
        ('static/script.js', 'JavaScript')
    ]

    all_ok = True
    for file_path, desc in required_files:
        full_path = os.path.join(BASE_DIR, file_path)
        exists = os.path.exists(full_path)
        status = "✅" if exists else "❌"
        print(f"{status} {desc}: {file_path}")
        if not exists:
            all_ok = False

    if not all_ok:
        print("\n⚠️  WARNING: Some required files are missing!")
        print("   The app may not work correctly.")

    print("\n" + "="*60)
    print("🌐 Server starting on: http://localhost:5000")
    print("🌐 Alternative: http://127.0.0.1:5000")
    print("🌐 Network: http://192.168.1.11:5000")
    print("="*60)
    print("📝 Press Ctrl+C to stop the server")
    print("="*60 + "\n")

    try:
        app.run(
            debug=True,
            host='0.0.0.0',
            port=5000,
            use_reloader=True,
            threaded=True
        )
    except KeyboardInterrupt:
        print("\n👋 Server stopped by user")
    except Exception as e:
        print(f"\n❌ Server error: {e}")

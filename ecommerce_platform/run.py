#!/usr/bin/env python3
"""
Quick start script for the E-Commerce Platform
"""
import subprocess
import sys
import os


def check_python():
    if sys.version_info < (3, 8):
        print("❌ Python 3.8+ required")
        sys.exit(1)
    print(f"✅ Python {sys.version.split()[0]}")


def install_deps():
    print("\n📦 Installing dependencies...")
    result = subprocess.run(
        [sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt', '-q'],
        capture_output=True, text=True
    )
    if result.returncode != 0:
        print("❌ Failed to install dependencies:")
        print(result.stderr)
        sys.exit(1)
    print("✅ Dependencies installed")


def run_app():
    print("\n🚀 Starting application...")
    os.environ.setdefault('FLASK_ENV', 'development')
    from app import init_db
    app = init_db()
    print("\n" + "="*50)
    print("  🛍️  ShopSense E-Commerce Platform")
    print("="*50)
    print("  URL:     http://localhost:5000")
    print("  Login:   admin@shop.com / admin123")
    print("  Press Ctrl+C to stop")
    print("="*50 + "\n")
    app.run(debug=True, host='0.0.0.0', port=5000, use_reloader=False)


if __name__ == '__main__':
    check_python()
    install_deps()
    run_app()

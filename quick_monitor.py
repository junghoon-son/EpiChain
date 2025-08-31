#!/usr/bin/env python3
"""
🚀 Quick Start EpiChain Monitor
Simplified version that starts immediately without blockchain scan
"""

from monitor_app import create_app, init_socketio, socketio

def main():
    """Quick start the monitor without blockchain scanning."""
    print("🚀 Quick Start EpiChain Monitor...")
    print("=" * 50)
    
    # Temporarily disable blockchain scanning for instant startup
    import monitor_app
    original_load_history = monitor_app.TransactionMonitor._load_blockchain_history
    
    def skip_blockchain_load(self):
        print("⚡ Quick start mode - blockchain scan skipped")
        print("💡 Use 'Refresh Blockchain' button to load historical data")
    
    monitor_app.TransactionMonitor._load_blockchain_history = skip_blockchain_load
    
    try:
        app = create_app()
        init_socketio(app)
        
        # Get the monitor instance
        monitor = monitor_app.monitor
        
        if monitor:
            monitor.start_monitoring(socketio)
        
        print("✅ EpiChain Monitor Ready!")
        print(f"📊 Dashboard: http://localhost:5552/")
        print(f"🗺️ Geographic Map: http://localhost:5552/map")
        print("⚡ Quick start mode - use 'Refresh Blockchain' for historical data")
        print("\n🎯 Press Ctrl+C to stop")
        
        # Run the server
        socketio.run(app, debug=False, host='0.0.0.0', port=5552)
        
    except KeyboardInterrupt:
        print("\n👋 EpiChain Monitor stopped")
    except Exception as e:
        print(f"❌ Error: {e}")
        print("💡 Try the regular monitor: .venv/bin/python monitor_app.py")
    finally:
        # Restore original method
        monitor_app.TransactionMonitor._load_blockchain_history = original_load_history

if __name__ == "__main__":
    main()

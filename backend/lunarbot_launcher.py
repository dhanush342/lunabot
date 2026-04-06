#!/usr/bin/env python3
"""
LunarBot Simulation Launcher
Choose between different simulation modes
"""

def print_banner():
    print("=" * 70)
    print("🚀 LunarBot Navigation Simulator Launcher")
    print("=" * 70)
    print("Choose your simulation mode:\n")

def check_dependencies():
    required_packages = {'pygame': 'pygame', 'flask': 'flask', 'numpy': 'numpy'}
    missing_packages = []
    for package, pip_name in required_packages.items():
        try:
            __import__(package)
        except ImportError:
            missing_packages.append(pip_name)
    if missing_packages:
        print("⚠️  Missing required packages:")
        for package in missing_packages:
            print(f"   - {package}")
        print()
        return False
    return True

def run_pygame_simulator():
    print("🎮 Starting Pygame LunarBot Simulator...")
    print("Controls: WASD - Move, SPACE - Stop, N - Navigation mode, ESC - Exit\n")
    try:
        import lunarbot_navigation_simulator
        lunarbot_navigation_simulator.main()
    except Exception as e:
        print(f"❌ Error: {e}")

def run_web_simulator():
    print("🌐 Starting Web-based LunarBot Simulator...")
    print("Available at: http://localhost:5000\n")
    try:
        import web_navigation_simulator  # noqa: F401
    except Exception as e:
        print(f"❌ Error: {e}")

def run_console_demo():
    print("💻 Starting Console LunarBot Demo...\n")
    try:
        import navigation_demo
        navigation_demo.main()
    except Exception as e:
        print(f"❌ Error: {e}")

def main():
    print_banner()
    if not check_dependencies():
        print("Please install missing dependencies.")
        return
    
    while True:
        print("Available simulation modes:")
        print("1. 🎮 Pygame Visual Simulator")
        print("2. 🌐 Web-based Simulator")
        print("3. 💻 Console Demo")
        print("4. ❓ Help & Information")
        print("5. 🚪 Exit\n")
        
        choice = input("Enter your choice (1-5): ").strip()
        
        if choice == '1':
            run_pygame_simulator()
        elif choice == '2':
            run_web_simulator()
        elif choice == '3':
            run_console_demo()
        elif choice == '5':
            print("👋 Goodbye!")
            break
        else:
            print("❌ Invalid choice.")
        print("\n" + "="*50 + "\n")

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
Quick demonstration of the outbreak simulation.
Run this to see a sample outbreak with minimal setup.
"""

import subprocess
import sys

def main():
    """Run a quick outbreak simulation demo."""
    print("🦠🧟 EpiChain Outbreak Simulation Demo")
    print("=" * 50)
    print()
    print("This will run a 5-day simulation with:")
    print("• COVID starting in California, spreading west")
    print("• Zombies starting in NY and Boston, spreading northeast/Atlantic")
    print("• NY and SF as hotspots with increased spread rates")
    print("• 3-second intervals between days")
    print("• Real-time status updates")
    print()
    
    input("Press Enter to start the demo simulation...")
    print()
    
    # Run the outbreak simulation (standalone version for demo)
    cmd = [
        sys.executable, 
        "outbreak_simulation_standalone.py",
        "--days", "5",
        "--timer", "2", 
        "--real-time",
        "--save-results"
    ]
    
    try:
        result = subprocess.run(cmd, check=True)
        print("\n✅ Demo completed successfully!")
        print("Check the generated log files for detailed results.")
        return 0
    except subprocess.CalledProcessError as e:
        print(f"\n❌ Demo failed with exit code {e.returncode}")
        return e.returncode
    except KeyboardInterrupt:
        print("\n⚠️ Demo interrupted by user")
        return 1

if __name__ == "__main__":
    exit(main())

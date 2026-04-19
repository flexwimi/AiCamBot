import subprocess
import sys

def run_project():
    # Initialize the database
    print("Initializing database...")
    subprocess.run([sys.executable, "createDB.py"], check=True)

    # Start the recognition engine and the Telegram bot
    print("Starting Recognition and Bot processes...")
    p1 = subprocess.Popen([sys.executable, "reco.py"])
    p2 = subprocess.Popen([sys.executable, "bot.py"])

    try:
        p1.wait()
        p2.wait()
    except KeyboardInterrupt:
        print("\nShutting down processes...")
        p1.terminate()
        p2.terminate()

if __name__ == "__main__":
    run_project()

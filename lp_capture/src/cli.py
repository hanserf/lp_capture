import subprocess
import sys
import os

def main():
    """
    Entry point for the lp_capture command.
    Launches the Streamlit web interface.
    """
    # Entry point for the lp_capture command.
    # Launches the Streamlit web interface.
    #
    # ui_app.py sits alongside this script in 'src/', so we resolve it here.
    package_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Since ui_app.py is in the same directory as this script, we use that path.
    ui_app_path = os.path.join(package_dir, "ui_app.py")
    
    # We need to make sure that the 'src' directory is in the python path 
    # so that the imports inside ui_app.py (like 'from src.indexer ...') work.
    # Since ui_app.py is in src/, its parent is the project root.
    parent_dir = os.path.abspath(os.path.join(package_dir, ".."))
    
    # We'll set the PYTHONPATH to include the 'src' directory
    env = os.environ.copy()
    env["PYTHONPATH"] = parent_dir + os.pathsep + env.get("PYTHONPATH", "")

    # The command to run streamlit
    command = [sys.executable, "-m", "streamlit", "run", ui_app_path]
    
    try:
        # Run the command with the updated environment
        subprocess.run(command, check=True, env=env)
    except FileNotFoundError:
        print("Error: 'streamlit' command not found. Please ensure it is installed.")
    except Exception as e:
        print(f"An error occurred while starting the UI: {e}")

if __name__ == "__main__":
    main()

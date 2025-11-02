import sys
import subprocess
import os

def check_python():
    """Check if Python is installed and available"""
    try:
        result = subprocess.run([sys.executable, "--version"], 
                              capture_output=True, text=True, timeout=10)
        return True, result.stdout.strip()
    except Exception as e:
        return False, str(e)

def check_pip():
    """Check if pip is installed"""
    try:
        result = subprocess.run([sys.executable, "-m", "pip", "--version"], 
                              capture_output=True, text=True, timeout=10)
        return True, result.stdout.strip()
    except Exception as e:
        return False, str(e)

def check_requirements():
    """Check if required packages are installed"""
    required_packages = [
        "Flask",
        "transformers",
        "torch",
        "nltk",
        "scikit-learn",
        "numpy",
        "requests"
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing_packages.append(package)
    
    return missing_packages

def main():
    print("AI-Powered Chatbot - System Check")
    print("=" * 40)
    
    # Check Python
    python_ok, python_version = check_python()
    print(f"Python: {'✓' if python_ok else '✗'} {python_version if python_ok else 'Not found'}")
    
    # Check pip
    pip_ok, pip_version = check_pip()
    print(f"Pip: {'✓' if pip_ok else '✗'} {pip_version if pip_ok else 'Not found'}")
    
    # Check requirements
    missing_packages = check_requirements()
    if missing_packages:
        print(f"Missing packages: {', '.join(missing_packages)}")
        print("\nTo install missing packages, run:")
        print("pip install -r requirements.txt")
    else:
        print("All required packages are installed ✓")
    
    # Provide recommendations
    print("\n" + "=" * 40)
    if not python_ok:
        print("Python is not installed or not in PATH.")
        print("Please download and install Python from https://www.python.org/downloads/")
        print("Make sure to check 'Add Python to PATH' during installation.")
    elif not pip_ok:
        print("Pip is not available.")
        print("Please reinstall Python and ensure pip is included.")
    elif missing_packages:
        print("Some required packages are missing.")
        print("Run 'pip install -r requirements.txt' to install them.")
    else:
        print("Your system is ready to run the AI-Powered Chatbot!")
        print("Run 'python app.py' to start the application.")

if __name__ == "__main__":
    main()
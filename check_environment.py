import importlib
import sys

MIN_PYTHON = (3, 11)
REQUIRED_PACKAGES = ("numpy", "matplotlib")


def check_python() -> bool:
    """check if Python version >= 3.11"""
    ok = sys.version_info >= MIN_PYTHON
    found = ".".join(map(str, sys.version_info[:3]))
    needed = ".".join(map(str, MIN_PYTHON))
    print(f"[{'OK' if ok else 'FAIL'}] Python {found} (need >= {needed})")
    return ok


def check_package(name: str) -> bool:
    """check if the environment has Numpy and Matplotlib libraries."""
    try:
        module = importlib.import_module(name)
    except ImportError:
        print(f"[FAIL] {name} is not installed (pip install -r requirements.txt)")
        return False
    print(f"[OK]   {name} {getattr(module, '__version__', 'unknown version')}")
    return True


def main():
    results = [check_python()] + [check_package(p) for p in REQUIRED_PACKAGES]
    if all(results):
        print("\nEnvironment is ready.")
        return 
    print("\nEnvironment is NOT ready. Fix the items marked FAIL.")
    return 


if __name__ == "__main__":
    main()

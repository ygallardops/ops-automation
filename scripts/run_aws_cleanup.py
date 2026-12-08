import sys
import os

# Agregamos 'src' al path para poder importar nuestros modulos
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.path.join(PROJECT_ROOT, "src"))

from ops_core.common.config import load_config  # noqa: E402
from ops_core.aws.snapshots import cleanup_snapshots  # noqa: E402


def main():
    try:
        # 1. Cargar configuracion
        config = load_config(os.path.join(PROJECT_ROOT, "config", "rules.yaml"))

        # 2. Ejecutar logica
        if not cleanup_snapshots(config):
            sys.exit(1)

    except Exception as e:
        print(f"Critical Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()

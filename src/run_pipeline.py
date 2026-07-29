import subprocess
import sys


SCRIPTS = [
    "src/generate_data.py",
    "src/prepare_data.py",
    "src/train_model.py",   
    "src/create_inventory_risk.py",
    "src/build_dashboard_data.py",
]


def run_script(script_path: str) -> None:
    print("\n" + "=" * 70)
    print(f"Ejecutando: {script_path}")
    print("=" * 70)

    result = subprocess.run(
        [sys.executable, script_path],
        check=False,
    )

    if result.returncode != 0:
        raise RuntimeError(
            f"Error al ejecutar {script_path}"
        )


def main() -> None:
    for script in SCRIPTS:
        run_script(script)

    print("\nPipeline completado correctamente.")


if __name__ == "__main__":
    main()

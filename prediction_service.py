"""Integration with the serialized Weka J48 model through a Java worker."""

from __future__ import annotations

import os
import subprocess
import threading
from pathlib import Path


class WekaSetupError(RuntimeError):
    """Raised when Java or Weka assets are unavailable."""


class WekaPredictionError(RuntimeError):
    """Raised when the running Weka worker cannot classify an instance."""


class WekaModelClient:
    """Keeps a Java process alive so the serialized Weka model loads once."""

    def __init__(
        self,
        base_dir: Path,
        java_executable: str | None = None,
    ) -> None:
        self.base_dir = base_dir
        local_java = next(
            iter(sorted((base_dir / "tools" / "runtime").glob("jdk-*/bin/java.exe"))),
            None,
        )
        self.java_executable = (
            java_executable
            or os.environ.get("JAVA_EXE")
            or (str(local_java) if local_java else "java")
        )
        self.model_path = base_dir / "models" / "clima_cartagena_j48.model"
        self.arff_path = base_dir / "models" / "clima_cartagena_v2.arff"
        self.weka_jar = Path(
            os.environ.get("WEKA_JAR", str(base_dir / "tools" / "weka" / "weka.jar"))
        )
        self.bridge_bin = base_dir / "java_bridge" / "bin"
        self._process: subprocess.Popen[str] | None = None
        self._lock = threading.Lock()

    def start(self) -> None:
        missing = [
            path
            for path in (self.model_path, self.arff_path, self.weka_jar)
            if not path.exists()
        ]
        if missing:
            files = ", ".join(str(path) for path in missing)
            raise WekaSetupError(f"Faltan archivos para ejecutar el modelo: {files}")

        class_file = self.bridge_bin / "WekaPredictionService.class"
        if not class_file.exists():
            raise WekaSetupError(
                "El puente Java no esta compilado. Ejecuta scripts/setup_weka.ps1."
            )

        classpath = os.pathsep.join((str(self.bridge_bin), str(self.weka_jar)))
        command = [
            self.java_executable,
            "-Dfile.encoding=UTF-8",
            "-cp",
            classpath,
            "WekaPredictionService",
            str(self.model_path),
            str(self.arff_path),
        ]
        try:
            self._process = subprocess.Popen(
                command,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                encoding="utf-8",
                bufsize=1,
            )
        except FileNotFoundError as exc:
            raise WekaSetupError(
                "Java no esta instalado o no esta en PATH. Instala Java 17 o "
                "define JAVA_EXE con la ruta de java.exe."
            ) from exc

        if self._process.stdout is None:
            raise WekaSetupError("No se pudo abrir la salida del proceso Weka.")

        # The model is read before READY is printed by the Java service.
        ready = self._process.stdout.readline().strip()
        if ready != "READY":
            error = ""
            if self._process.stderr is not None:
                error = self._process.stderr.read().strip()
            self.close()
            raise WekaSetupError(
                "Weka no pudo cargar el modelo entrenado. "
                + (error or f"Respuesta inesperada: {ready}")
            )

    @property
    def is_ready(self) -> bool:
        return self._process is not None and self._process.poll() is None

    def predict(self, features: dict[str, float | int | str]) -> dict[str, object]:
        if not self.is_ready or self._process is None:
            raise WekaPredictionError("El modelo no se encuentra disponible.")
        if self._process.stdin is None or self._process.stdout is None:
            raise WekaPredictionError("No hay comunicacion con el proceso Weka.")

        request_line = "|".join(
            str(features[key])
            for key in ("tavg", "tmin", "tmax", "wspd", "pres", "mes", "epoca")
        )
        with self._lock:
            self._process.stdin.write(request_line + "\n")
            self._process.stdin.flush()
            response = self._process.stdout.readline().strip()

        if not response:
            raise WekaPredictionError("Weka termino sin devolver una prediccion.")
        if response.startswith("ERROR\t"):
            raise WekaPredictionError(response.split("\t", 1)[1])

        pieces = response.split("\t")
        if len(pieces) != 4:
            raise WekaPredictionError(f"Respuesta invalida del modelo: {response}")
        return {
            "raw_class": pieces[0],
            "probabilities": {
                "soleado": float(pieces[1]),
                "parcialmente_nublado": float(pieces[2]),
                "lluvioso": float(pieces[3]),
            },
        }

    def close(self) -> None:
        if self._process is None:
            return
        if self._process.poll() is None:
            self._process.terminate()
            try:
                self._process.wait(timeout=3)
            except subprocess.TimeoutExpired:
                self._process.kill()
        self._process = None

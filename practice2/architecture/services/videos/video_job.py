"""Shared state for a running, user-cancellable FFmpeg job."""
import subprocess
from tempfile import TemporaryFile
from threading import Event
from time import monotonic


class ConversionCancelled(Exception):
    pass


class VideoJob:
    def __init__(self, path, duration):
        self.path = path
        self.duration = duration
        self.cancel = Event()
        self.stage = "encode"
        self.metrics = {}
        self.frames = 0
        self.analysis_fps = None

    def __str__(self):
        return str(self.path)

    def write_text(self, *args, **kwargs):
        return self.path.write_text(*args, **kwargs)

    def check(self):
        if self.cancel.is_set():
            raise ConversionCancelled

    def snapshot(self):
        try:
            lines = self.path.read_text(encoding="ascii").splitlines()
        except FileNotFoundError:
            lines = []
        values = dict(line.split("=", 1) for line in lines if "=" in line)
        result = {"percent": None, "finalizing": values.get("progress") == "end"}
        try:
            seconds = int(values.get("out_time_us", "")) / 1_000_000
            if self.duration and self.duration > 0:
                result["percent"] = min(100, max(0, round(seconds / self.duration * 100)))
            if "frame" in values:
                result["frame"] = int(values["frame"])
                speed = float(values.get("speed", "").rstrip("x"))
                if speed > 0 and self.duration:
                    result.update(speed=speed, eta=max(0, round((self.duration - seconds) / speed)))
        except ValueError:
            pass  # The progress file can end in a partial line during a write.
        if self.analysis_fps and self.duration:
            if self.stage == "motion":
                result["frame"] = self.frames
                result["percent"] = min(50, round(50 * self.frames / self.analysis_fps / self.duration))
            else:
                result["percent"] = 50 + (result["percent"] or 0) // 2
        if self.stage != "encode":
            result["stage"] = self.stage
        return result


def run_media(command, *, progress=None, timeout, cwd=None):
    if not isinstance(progress, VideoJob):
        return subprocess.run(command, cwd=cwd, check=True, capture_output=True, timeout=timeout)
    progress.check()
    if progress.stage == "encode" and "-progress" not in command:
        command = [command[0], "-progress", str(progress.path), *command[1:]]
    deadline = monotonic() + timeout
    with TemporaryFile() as errors, subprocess.Popen(
        command, cwd=cwd, stdout=subprocess.DEVNULL, stderr=errors,
    ) as process:
        try:
            while process.poll() is None:
                progress.check()
                if monotonic() >= deadline:
                    raise subprocess.TimeoutExpired(command, timeout)
                try:
                    process.wait(timeout=0.15)
                except subprocess.TimeoutExpired:
                    continue
            if process.returncode:
                errors.seek(0)
                raise subprocess.CalledProcessError(process.returncode, command, stderr=errors.read())
        finally:
            if process.poll() is None:
                process.kill()
                process.wait()

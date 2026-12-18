"""Run one prepared Show 24 probe offline under the caller's game lease.

Windows only. Supply a new scratch folder. Write button names to pad.txt in
that folder and clear it to release them. Create a file named stop to exit.
Omit --manifest for stock. For a valid generic-head check, verify the log
reports GPU-written 256x512 ... is read back to guest memory.
"""
import argparse
import ctypes
import os
from pathlib import Path
import subprocess
import time


def environment(scratch, manifest):
    # Match the offline show24.cpp launch plan. In particular the GPU writes
    # the generic-head palette and the game samples the result on the CPU.
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("BB_")}
    env.update(BB_CONFIG=str(scratch / "bbport.ini"),
               BB_INPUT_CONFIG=str(scratch / "input.ini"),
               BB_GPU_USER_DIR=str(scratch / "user"),
               BB_VBLANK_HZ="60", BB_READBACK_SMALL_BUFFERS="1",
               BB_READBACK_SMALL_GATE="1", BB_READBACK_SMALL_MAX="4096",
               BB_READBACK_TARGETS="256x512", BB_EXE="eboot.bin",
               BB_LOADEXEC_FILE=str(scratch / "loadexec.txt"), BB_LOG_BUFFER="1",
               BB_WINDOW_SIZE="1280x720", BB_FULLSCREEN="0", BB_USER_NAME="Player",
               TEMP=str(scratch), TMP=str(scratch))
    if manifest:
        env.update(BB_EDITION="intl-classic", BB_MODS_MANIFEST=str(manifest.resolve(strict=True)))
    # Suppress host input, activation and audio for shared-machine tests.
    env.update(BB_PAD_FILE=str(scratch / "pad.txt"), BB_AUDIO="none", BB_MOD_TRACE="1",
               SDL_WINDOW_ACTIVATE_WHEN_SHOWN="0", SDL_WINDOW_ACTIVATE_WHEN_RAISED="0")
    dlls = Path(env.get("MSYS2_ROOT", "C:/msys64")) / "clang64/bin"
    env["PATH"] = str(dlls) + os.pathsep + env["PATH"]
    return env


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("probe", "prepared", "game", "scratch"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--manifest", type=Path)
    parser.add_argument("--seconds", type=int, default=600)
    args = parser.parse_args()
    scratch = args.scratch.resolve()
    env = environment(scratch, args.manifest)
    command = [args.probe.resolve(strict=True), (args.prepared / "boot-linked.bin").resolve(strict=True),
               "--content-profile", (args.prepared / "content.bin").resolve(strict=True),
               "--app0", args.game.resolve(strict=True), "--user", scratch / "user", "--timeout", "0"]
    scratch.mkdir()
    (scratch / "user").mkdir()
    (scratch / "pad.txt").touch()
    startup = subprocess.STARTUPINFO()
    startup.dwFlags |= subprocess.STARTF_USESHOWWINDOW
    startup.wShowWindow = 4  # SW_SHOWNOACTIVATE
    windows = ctypes.windll.user32
    windows.GetForegroundWindow.restype = ctypes.c_void_p
    foreground = ctypes.c_ulong()
    polls = 0
    with (scratch / "out.log").open("wb") as out, (scratch / "err.log").open("wb") as err:
        game = subprocess.Popen(command, cwd=scratch, env=env, stdin=subprocess.DEVNULL,
                                stdout=out, stderr=err, startupinfo=startup,
                                creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            (scratch / "pid").write_text(str(game.pid))
            print(f"Started PID {game.pid}", flush=True)
            deadline = time.monotonic() + args.seconds
            while game.poll() is None:
                if (scratch / "stop").exists():
                    return 0
                if time.monotonic() >= deadline:
                    raise TimeoutError("probe time limit reached")
                windows.GetWindowThreadProcessId(ctypes.c_void_p(windows.GetForegroundWindow()),
                                                 ctypes.byref(foreground))
                polls += 1
                if foreground.value == game.pid:
                    raise RuntimeError("probe took foreground")
                time.sleep(.01)
            return game.returncode
        finally:
            if game.poll() is None:
                game.terminate()
            game.wait()
            print(f"Stopped PID {game.pid} after {polls} foreground checks")


if __name__ == "__main__":
    raise SystemExit(main())

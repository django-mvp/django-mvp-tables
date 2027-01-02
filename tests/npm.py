"""Install Node packages for the tests that build a stylesheet with Tailwind.

Every xdist worker may install at once, and several installs writing npm's shared cache
at the same time, or a slow registry on a busy machine, make one fail now and then.
So every install takes one lock, and a failed one is tried again.
"""

import fcntl
import subprocess
import time
from pathlib import Path

#: How many times an install is tried before the test fails.
ATTEMPTS = 3

#: The lock every install and build in the repository takes in turn.
BUILD_LOCK = Path(__file__).resolve().parent.parent / ".tailwind-build.lock"


def install_packages(command: list[str], cwd: Path, lock: Path = BUILD_LOCK) -> None:
    """Run an npm install, holding the lock and trying again when it fails.

    Args:
        command: The install command, starting with the npm executable.
        cwd: The directory to install in.
        lock: The file whose lock the install holds.

    Raises:
        AssertionError: When every attempt failed, with what npm wrote on the last.
    """
    with lock.open("w") as held:
        fcntl.flock(held, fcntl.LOCK_EX)
        for attempt in range(1, ATTEMPTS + 1):
            done = subprocess.run(  # noqa: S603
                command, cwd=cwd, capture_output=True, text=True, check=False
            )
            if done.returncode == 0:
                return
            if attempt < ATTEMPTS:
                time.sleep(2 * attempt)
    message = f"npm install failed {ATTEMPTS} times; last said:\n{done.stderr[-2000:]}"
    raise AssertionError(message)

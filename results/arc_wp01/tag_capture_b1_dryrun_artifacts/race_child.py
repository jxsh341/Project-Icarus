
import sys, json, os, time
sys.path.insert(0, r"C:\Users\user\arc-wp01-worktree")
sys.path.insert(0, r"C:\Users\user\arc-wp01-worktree\scripts")
from arc_wp01_b1_exec import ExecutionLock, Suspend
lock_path, result_path, hold_s = sys.argv[1], sys.argv[2], float(sys.argv[3])
lock = ExecutionLock(lock_path)
try:
    lock.acquire()
    # observe the survivor lock state WHILE still holding it
    final = json.loads(open(lock_path).read())
    json.dump({"outcome": "acquired", "token": lock._token, "pid": os.getpid(),
               "final_lock": final},
              open(result_path, "w"))
    time.sleep(hold_s)  # hold the lock to widen any residual race window
    lock.release()
except Suspend as s:
    json.dump({"outcome": "refused", "reason": str(s), "pid": os.getpid()},
              open(result_path, "w"))

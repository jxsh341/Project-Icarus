
import sys, json, os
sys.path.insert(0, r"C:\Users\user\arc-wp01-worktree")
sys.path.insert(0, r"C:\Users\user\arc-wp01-worktree\scripts")
from arc_wp01_b1_exec import ExecutionLock, Suspend
lock_path, result_path = sys.argv[1], sys.argv[2]
lock = ExecutionLock(lock_path)
lock.guard_timeout_s = 0.5
out = {"pid": os.getpid()}
try:
    lock.acquire()
    out["outcome"] = "UNEXPECTEDLY_ACQUIRED"
except Suspend as s:
    out["outcome"] = "refused_busy"
    out["reason"] = str(s)
except OSError as e:
    out["outcome"] = "MASKED_BY_OSERROR"  # the defect the correction removes
    out["reason"] = repr(e)
except Exception as e:
    out["outcome"] = "UNEXPECTED_EXCEPTION"
    out["reason"] = repr(e)
json.dump(out, open(result_path, "w"))

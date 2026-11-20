#!/usr/bin/env bash
# 等 80 格全部用当前判定版本复判完（watcher 跑 sweep --from-rows --force 之后才会盖上 impl 戳），
# 然后跑一次 audit --full，把结果落盘。不联网检索，不跟在飞的 sweep 抢状态。
cd /e/Qoder/黑客松作品 || exit 1
for i in $(seq 1 100); do
  read -r stamped total <<<"$(PYTHONIOENCODING=utf-8 python -c "
import json
from litreview import fetch, sweep
st = sweep.load_state()
print(sum(1 for r in st.values() if r.get('impl') == fetch.IMPL), len(st))" 2>/dev/null)"
  echo "$(date +%H:%M:%S) stamped=${stamped:-?}/${total:-?} round=$i"
  if [ "${total:-0}" -ge 80 ] && [ "${stamped:-0}" -ge 80 ]; then
    echo "全部 80 格已统一复判"
    break
  fi
  if [ "$i" -gt 6 ]; then
    now=$(date +%s)
    mtime=$(stat -c %Y litreview_out/sweep_log.txt)
    idle=$(( now - mtime ))
    if [ "$idle" -gt 480 ] && [ "${stamped:-0}" -ge 70 ]; then
      echo "日志静默 ${idle}s，已复判 ${stamped} 格，停止等待"
      break
    fi
  fi
  sleep 60
done
PYTHONIOENCODING=utf-8 python -m litreview audit --full > litreview_out/audit_full.txt 2>&1
echo "audit --full rc=$?  写入 litreview_out/audit_full.txt"

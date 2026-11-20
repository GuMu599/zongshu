#!/usr/bin/env bash
# 终局编排：不看"日志静默"这种间接信号，而是等在线扫描进程真的退出，
# 再由这一个写入者统一复判（盖 impl 戳），最后跑 audit --full 落盘。
cd /e/Qoder/黑客松作品 || exit 1
SWEEP_PID=${1:-246560}
OUT=litreview_out/finish.log
exec >>"$OUT" 2>&1

stamped() {
  PYTHONIOENCODING=utf-8 python -c "
from litreview import fetch, sweep
st = sweep.load_state()
print(sum(1 for r in st.values() if r.get('impl') == fetch.IMPL), len(st))" 2>/dev/null || echo "0 0"
}

echo "[$(date +%H:%M:%S)] 等在线扫描 pid=$SWEEP_PID 退出"
for i in $(seq 1 200); do                     # 最多陪跑 100 分钟
  if ! ps -W | grep -qw "$SWEEP_PID"; then break; fi
  sleep 30
done
if ps -W | grep -qw "$SWEEP_PID"; then
  echo "[$(date +%H:%M:%S)] 超过等待上限，扫描进程仍在 —— 不并发写状态，终止编排"
  exit 1
fi
read -r s t <<<"$(stamped)"
echo "[$(date +%H:%M:%S)] 扫描已退出：$t 格，其中当前判定版本 $s 格 -> 开始统一复判"
PYTHONIOENCODING=utf-8 python -m litreview sweep --from-rows --force --quiet
read -r s t <<<"$(stamped)"
echo "[$(date +%H:%M:%S)] 复判结束：$t 格，当前判定版本 $s 格"
PYTHONIOENCODING=utf-8 python -m litreview audit --full > litreview_out/audit_full.txt 2>&1
echo "[$(date +%H:%M:%S)] audit --full rc=$? -> litreview_out/audit_full.txt"

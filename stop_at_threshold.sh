#!/usr/bin/env bash
# 让在线扫描在"中英双列齐全 >= 32 个学科"处收笔：先满足任务书 30+ 学科的硬门槛并把矩阵交给
# 统一复判与验收（finish_matrix.sh 等的就是这个进程退出），剩下的学科之后用
# `python -m litreview sweep`（不带 --force）续跑补齐——同口径格子会被直接跳过。
cd /e/Qoder/黑客松作品 || exit 1
exec >>litreview_out/stopwatch.log 2>&1
TARGET=${1:-32}
SWEEP_PID=${2:-246560}
both() {
  PYTHONIOENCODING=utf-8 python -c "
import json
st = json.load(open('litreview_out/sweep_state.json', encoding='utf-8'))
print(len({d for d in {k.split('|')[0] for k in st}
           if st.get(d + '|en') and st.get(d + '|zh')}), len(st))" 2>/dev/null || echo "0 0"
}
echo "[$(date +%H:%M:%S)] 起跑线：$(both)，目标双列 >= $TARGET"
for i in $(seq 1 240); do
  if ! ps -W | grep -qw "$SWEEP_PID"; then
    echo "[$(date +%H:%M:%S)] 扫描进程已自然退出（$(both)）"
    exit 0
  fi
  read -r b c <<<"$(both)"
  if [ "${b:-0}" -ge "$TARGET" ]; then
    echo "[$(date +%H:%M:%S)] 双列齐全 $b 科 / $c 格，收笔：结束在线扫描以便唯一写入者统一复判"
    taskkill //PID "$SWEEP_PID" //F
    break
  fi
  sleep 20
done
echo "[$(date +%H:%M:%S)] 退出，当前 $(both)"

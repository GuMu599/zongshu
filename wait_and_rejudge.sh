#!/usr/bin/env bash
# 等在线扫描结束后，用「复用首次落盘切片」的方式在统一判定实现（fetch.IMPL）上复判全部格子。
# 完成判据用"日志静默"而不是格子数：在线进程每条格子上线一次日志（约 1-2 分钟一条），
# 只有确认它不再推进才动手，避免两个进程同时写 sweep_state.json 把矩阵改回旧判定版本。
cd "$(dirname "$0")" || exit 1
LOG=litreview_out/sweep_log.txt
count() {
  python -c "import json;print(len(json.load(open('litreview_out/sweep_state.json',encoding='utf-8'))))" 2>/dev/null || echo 0
}
idle_sec() {
  [ -f "$LOG" ] || { echo 0; return; }
  echo $(( $(date +%s) - $(stat -c %Y "$LOG") ))
}
done_waiting=0
for _ in $(seq 1 360); do          # 最多陪跑 3 小时
  if [ "$(idle_sec)" -ge 420 ]; then done_waiting=1; break; fi
  sleep 30
done
if [ "$done_waiting" -ne 1 ]; then
  echo "等到上限仍未见扫描停笔（当前 $(count) 格，静默 $(idle_sec)s）——不并发写状态，请手动复判：python -m litreview sweep --from-rows --force"
  exit 1
fi
echo "在线扫描停止推进（日志静默 $(idle_sec)s），已落盘 $(count) 格；开始离线复判"
PYTHONIOENCODING=utf-8 python -m litreview sweep --from-rows --force --quiet
echo "复判完成：$(count) 格，判定版本分布见 coverage_matrix.txt 表头"

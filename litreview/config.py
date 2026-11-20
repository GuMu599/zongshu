"""运行时配置：凭证、路径、预算。凭证一律来自环境变量或 .env，不写进源码。"""

import os
import time
from dataclasses import dataclass, field

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def load_env(*paths):
    """把 .env 读进环境变量；已存在的环境变量优先（不被 .env 覆盖）。"""
    for p in paths:
        if not p or not os.path.exists(p):
            continue
        for line in open(p, encoding="utf-8"):
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())


load_env(os.path.join(ROOT, "litreview", ".env"),
         os.path.join(ROOT, "probe", ".env"),
         os.path.join(ROOT, ".env"))

CACHE = os.path.join(ROOT, "litreview_cache")
OUT = os.path.join(ROOT, "litreview_out")
os.makedirs(CACHE, exist_ok=True)
os.makedirs(OUT, exist_ok=True)

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) litreview/0.1"}
API_KEY = os.environ.get("OPENALEX_API_KEY", "")
MAILTO = os.environ.get("OPENALEX_MAILTO", "")

# OpenAlex 成本随查询类型差 10 倍：纯 filter $0.0001，带 search= $0.001。
BUDGET_FLOOR_USD = 0.02
LAST = {"usd": None, "requests": 0, "spend_usd": 0.0}


@dataclass
class FetchPolicy:
    """单条下载的预算与重试。

    实测教训：`timeout=(10,30)` 会让中文慢站整批假阴性（sci-open.net 第一轮 8/16、
    放宽读超时后 14/16）；而 11.7MB 的 MDPI/中国激光综述被 max_bytes 截断成 partial。
    所以读超时必须可配且递增，字节上限必须高于大综述体积。
    """
    connect_to: float = 15.0
    read_to: float = 60.0
    read_to_retry: float = 120.0
    deadline: float = 300.0
    max_bytes: int = 32_000_000
    min_valid_bytes: int = 2000
    retries: int = 2
    workers: int = 8


@dataclass
class Budget:
    """检索层的钱与时间闸门：无 key 时共享额度会瞬间见底，必须先熔断再退避。"""
    floor_usd: float = BUDGET_FLOOR_USD
    max_retries: int = 8
    backoff_cap: float = 90.0
    pacing: float = 0.6
    _last_call: float = field(default=0.0, repr=False)

    def wait_pacing(self):
        gap = time.time() - self._last_call
        if gap < self.pacing:
            time.sleep(self.pacing - gap)
        self._last_call = time.time()


def now_iso():
    return time.strftime("%Y-%m-%dT%H:%M:%S")


# 全进程共享： pacing 与额度轨迹只有跨查询累积才有意义
BUDGET = Budget()

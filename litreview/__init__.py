"""跨学科文献综述管线（检索 → 闸门 → 全文 → 证据校验）。

设计约束全部来自 2026-11-18/19 的实测，不是猜测：
  * OpenAlex 无 key 会被按 IP 限流，批量必须用已激活 key，且每个请求带 mailto；
  * `language:zh` 不等于中文文献，判中文要用标题 CJK；
  * `best_oa_location.pdf_url` 有噪声（指向落地页、指向 doi.org），必须嗅探内容再判成功；
  * 下载失败分 blocked / not_pdf / partial / scanned / error 五类，partial 不能当不可得。
"""

__all__ = ["config", "disciplines", "search", "gate", "fetch", "fetchtest",
           "evidence", "verify", "sweep", "audit"]

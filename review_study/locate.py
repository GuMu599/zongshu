"""候选引文定位器：给 (篇序, 引文) 打印全部命中页，供写稿时标页码。

为什么单独一步：报告里的页码必须是「全文命中页」而不是记忆里的估计。
evidence.Doc.locs() 返回全部命中页（页眉/重复摘要会让同句出现在多页），
写成集合比对，避免把重复出现的句子标成错页。
"""

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from litreview import evidence  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))

CAND = [
    (0, "r 值从0 到0.75 均有报告"),
    (0, "成为了亟待解决的问题"),
    (0, "二者的相关强度受社交媒体使用测量指标和社交媒体类型的调节"),
    (0, "对检索后获得的65 项研究(70 个独立样本)使用随机效应模型进行了元分析"),
    (1, "本文从数据、模型、系统与评测4个维度全面梳理了具身智能的前沿技术演进"),
    (1, "提出了“数据金字塔”结构"),
    (2, "然而，现有综述主要集中在遥感基础大模型上，对遥感预训练模型的参数高效微调关注有限"),
    (2, "本文收集归纳并总结了多个代表性数据集上30余种用于遥感图像解译任务的参数高效微调方法的性能"),
    (2, "从模型精度、训练参数量和推理耗时角度综合评估了方法性能"),
    (3, "报道了第一个可用于特异性检测MAO-B 的双光子荧光探针55"),
    (4, "长余辉"),
    (5, "We extend this review literature by conducting a systematic review of the features"),
    (5, "The speciﬁc objectives of this review are to"),
    (5, "using the ISI Web of Science and Google Scholar databases"),
    (5, "Criteria Used to Select Literature"),
    (6, "Eligibility criteria were"),
    (6, "Six studies met the search criteria"),
    (7, "Conclusion"),
    (8, "This survey systematically deconstructs LLM agent systems through a methodology-centered taxonomy"),
    (8, "Methodology-centered taxonomy"),
    (8, "Awesome-Agent-Papers"),
    (9, "Search strategy in PubMed"),
    (9, "PRISMA flow chart"),
]


def main():
    c = json.load(open(os.path.join(HERE, "corpus.json"), encoding="utf-8"))
    docs = {i: evidence.load_pdf(r["path"]) for i, r in enumerate(c)}
    for i, q in CAND:
        d = docs[i]
        locs, how = d.locs(q)
        print("%-38s p.%-16s %-6s | %s" % (
            c[i]["title"][:26], (str(locs[:6]) if locs else "-"), how or "-", q[:60]))
    print("\n索引对照：")
    for i, r in enumerate(c):
        print("  %d %s %s %s" % (i, r["side"], r["journal"][:28], r["title"][:44]))


if __name__ == "__main__":
    main()

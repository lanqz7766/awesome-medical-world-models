#!/usr/bin/env python3
"""Regenerate README.md (and README_zh.md) from data/medical_world_models.csv.

Usage:  python generate_readme.py
Edit the CSV to add/update entries, then re-run. Do not hand-edit the READMEs.
"""
import csv, os, re, collections

HERE = os.path.dirname(os.path.abspath(__file__))
CSV = os.path.join(HERE, "data", "medical_world_models.csv")
# This is the latest completed evidence-audit snapshot, not the date on which a
# README happens to be regenerated. Counts below are recomputed from CSV fields.
AUDIT_SNAPSHOT = "2026-07-21"

TRACK_ORDER = [
    "T1_definition_review_digital_twin",
    "T2_imaging_representation_world_model",
    "T3_longitudinal_disease_progression",
    "T4_ehr_patient_trajectory",
    "T5_counterfactual_treatment_planning",
    "T6_surgical_robotic_physiology_world_model",
    "T7_background_methods",
]
TRACK = {
    "T1_definition_review_digital_twin":        ("Definitions, Reviews & Digital Twins", "定义、综述与数字孪生", "t1"),
    "T2_imaging_representation_world_model":     ("Medical Imaging World Models",          "医学影像世界模型",     "t2"),
    "T3_longitudinal_disease_progression":       ("Longitudinal Disease Progression",      "纵向疾病进展",         "t3"),
    "T4_ehr_patient_trajectory":                 ("EHR & Patient-Trajectory Models",       "EHR 与患者轨迹模型",   "t4"),
    "T5_counterfactual_treatment_planning":      ("Counterfactuals & Treatment Planning",  "反事实与治疗规划",     "t5"),
    "T6_surgical_robotic_physiology_world_model":("Surgical, Robotic & Physiology Models",  "手术、机器人与生理模型","t6"),
    "T7_background_methods":                      ("Foundational & Background Methods",      "基础与背景方法",       "t7"),
}
LEVELS = ["L0", "L1", "L2", "L3", "L4"]
LEVEL_COLOR = {"L0": "7A7A7A", "L1": "3B6CA8",
               "L2": "4E9A51", "L3": "D98A3D", "L4": "C0504D"}
LEVEL_DESC = {
    "L0": ("current-state representation or static prediction", "当前状态表征或静态预测"),
    "L1": ("future-state or event prediction", "未来状态或事件预测"),
    "L2": ("action-conditioned rollout", "动作条件下的前向推演"),
    "L3": ("counterfactual reasoning", "反事实推理"),
    "L4": ("model-based action selection, optimization, or control", "基于模型的动作选择、优化或控制"),
}

T = {  # UI strings: (en, zh)
    "title": ("🏥 Awesome Medical World Models", "🏥 Awesome Medical World Models"),
    "tagline": ("**From static prediction to clinically valid, action-aware simulation.**",
                "**从静态预测，迈向临床有效、可感知动作的仿真。**"),
    "intro": (
        "A curated, **capability-coded** map of medical world models. Every paper is placed on a "
        "**capability ladder** (how far it reaches) and audited with a **SATO-V** rubric (which evidence it actually has), "
        "so that *\"looks like a world model\"* and *\"supports a clinical decision\"* can finally be told apart.",
        "一份**按能力编码**的医学世界模型地图。每篇论文都被放在一条**能力阶梯**上（走到了哪一层），"
        "并用 **SATO-V** 准则审计（到底有哪块证据），从而把*“看起来像 world model”*和*“真的能支持临床决策”*区分开。"),
    "records": ("evidence records", "证据记录"),
    "works": ("canonical works", "去重 work"),
    "adjudicated": ("adjudicated works", "已裁决 work"),
    "verified": ("audit snapshot", "审计快照"),
    "stat_records": ("📚 Evidence records", "📚 证据记录"),
    "stat_works": ("🧾 Canonical works", "🧾 去重 work"),
    "stat_adjudicated": ("🔎 Independently adjudicated canonical works", "🔎 已独立复核并裁决的 canonical work"),
    "stat_eligible": ("🪜 Eligible implemented works for the capability distribution", "🪜 可进入能力分布的已实现 work"),
    "stat_levels": ("🪜 Capability levels", "🪜 能力层级"),
    "stat_tracks": ("🗂️ Catalog groups", "🗂️ 目录分组"),
    "stat_verified": ("✅ Audit snapshot", "✅ 审计快照"),
    "lang": ("🌐 Language: **English** | [中文](./README_zh.md)",
             "🌐 语言: [English](./README.md) | **中文**"),
    "legend_h": ("## 🪜 The Capability Ladder", "## 🪜 能力阶梯"),
    "legend_lvl": ("Level", "层级"),
    "legend_mean": ("Meaning", "含义"),
    "satov": ("**SATO-V** = **S**tate · **A**ction · **T**ransition · **O**utcome · **V**alidation — the five components a medical world-model claim should evidence.",
              "**SATO-V** = **S**tate（状态）· **A**ction（动作）· **T**ransition（转移）· **O**utcome（结局）· **V**alidation（验证）—— 一个医学 world model 论断应当具备的五个证据要素。"),
    "markers": ("**Markers:** ![code](https://img.shields.io/badge/code-181717?logo=github&style=flat-square) linked public code resource · † duplicate version retained for provenance. Catalog labels indicate the reported implementation capability where available; records awaiting independent adjudication or with blocked full text remain visible but are excluded from the primary distribution.",
                "**标记:** ![code](https://img.shields.io/badge/code-181717?logo=github&style=flat-square) 已链接的公开代码资源 · † 为保留来源链的重复版本。目录中的层级仅表示可得时的已实现能力；待独立复核或全文受阻的记录仍保留在目录中，但不进入主分布。"),
    "contents": ("## 📑 Contents", "## 📑 目录"),
    "toc_overview": ("Category Overview", "分类总览"),
    "toc_featured": ("Featured: Records with Linked Public Code", "精选：带公开代码链接的工作"),
    "toc_contrib": ("Contributing", "参与贡献"),
    "toc_cite": ("Citation", "引用"),
    "overview_h": ("## 🗂️ Category Overview", "## 🗂️ 分类总览"),
    "ov_track": ("Track", "轨道"),
    "ov_papers": ("Evidence records", "证据记录"),
    "ov_open": ("Linked code", "代码链接"),
    "ov_total": ("Total", "总计"),
    "ov_note": (
        "> The level counts below use only **independently adjudicated, implemented canonical works**. They are descriptive task-form labels, not a maturity ranking: `L4` requires model-based action selection/optimization/control, but does not establish counterfactual identification (`L3`) or clinical readiness.",
        "> 下方层级计数仅使用**已独立复核并裁决、且实现了系统的 canonical work**。它们是描述性的任务形式标签，而非成熟度排名：`L4` 要求基于模型进行动作选择、优化或控制，但不自动意味着反事实可识别性（`L3`）或临床可部署性。"),
    "featured_h": ("## 🚀 Featured: Records with Linked Public Code", "## 🚀 精选：带公开代码链接的工作"),
    "featured_sub": ("A compact, independently adjudicated selection with a linked public code resource. The catalog remains the complete provenance map.",
                     "一个已独立复核、且含公开代码链接的精选子集；完整来源记录请见下方目录。"),
    "col_paper": ("Paper", "论文"),
    "col_level": ("Level", "层级"),
    "col_links": ("Links", "链接"),
    "col_code": ("Code", "代码"),
    "col_summary": ("Summary", "简介"),
    "catalog_h": ("## 📚 Catalog", "## 📚 全部条目"),
    "catalog_note": ("Entries are grouped by primary clinical setting and sorted by year (newest first). Two linked duplicate versions are retained for provenance; unadjudicated and blocked records are listed but excluded from the primary capability summary.",
                     "条目按主要临床场景分组，并按年份（由新到旧）排序。两个关联的重复版本为保留来源链而列出；未裁决和受阻记录也保留，但不进入主能力分布。"),
    "contrib_h": ("## 🤝 Contributing", "## 🤝 参与贡献"),
    "contrib_body": (
        "Contributions are very welcome! To add or fix an entry, edit [`data/medical_world_models.csv`](data/medical_world_models.csv) and run `python generate_readme.py` to regenerate both READMEs. Please keep the **conservative public-evidence rule**: mark code/data/validation as *unknown* unless you can link public evidence. See [CONTRIBUTING.md](CONTRIBUTING.md).",
        "非常欢迎贡献！新增或修正条目：编辑 [`data/medical_world_models.csv`](data/medical_world_models.csv)，再运行 `python generate_readme.py` 重新生成两个 README。请遵守**保守的公开证据规则**：除非能给出公开证据链接，否则代码/数据/验证一律标为 *unknown*。详见 [CONTRIBUTING.md](CONTRIBUTING.md)。"),
    "cite_h": ("## 📌 Citation", "## 📌 引用"),
    "cite_body": ("If this resource helps your work, please cite it:", "如果本资源对你有帮助，请引用："),
    "license_h": ("## 📄 License", "## 📄 许可"),
    "license_body": (
        "[![CC0](https://licensebuttons.net/p/zero/1.0/80x15.png)](LICENSE) The curated metadata is released under **CC0 1.0** (public domain). Linked papers and code remain under their own licenses.",
        "[![CC0](https://licensebuttons.net/p/zero/1.0/80x15.png)](LICENSE) 本整理的元数据以 **CC0 1.0**（公有领域）发布。所链接的论文与代码各自遵循其原始许可。"),
}

def g(key, lang): return T[key][0 if lang == "en" else 1]

def lvl(r):
    """Return the implemented label when it is known, otherwise a display state."""
    if (r.get("adjudication_status", "") or "").strip() in {
        "blocked_missing_pdf", "blocked_encrypted_pdf"
    }:
        return "Pending"
    source = r.get("implemented_level", "") or r.get("capability_level", "") or ""
    m = re.match(r"(L\d)", source)
    if m:
        return m.group(1)
    if (r.get("adjudication_status", "") or "").strip() in {
        "codex_complete", "blocked_missing_pdf", "blocked_encrypted_pdf"
    }:
        return "Pending"
    return "NA"


def track_for(r):
    return (r.get("catalog_track", "") or r.get("topic_track", "") or "").strip()


def is_canonical(r):
    # Blank is retained as canonical in the source ledger; only known linked
    # versions are excluded from work-level denominators.
    return (r.get("record_status", "") or "").strip() != "duplicate_version"


def is_dual_reviewed(r):
    return (r.get("adjudication_status", "") or "").strip() == "dual_review_complete"


def capability_sample(rows):
    return [r for r in rows if is_canonical(r) and is_dual_reviewed(r)
            and lvl(r) in LEVELS]

def has_code(r):
    c = (r.get("code_available", "") or "").strip().lower()
    u = (r.get("code_url_verified", "") or r.get("code_url", "") or "").strip()
    return c == "yes" or (u and u.lower() not in ("", "unknown", "n/a", "na", "not_extracted"))

def cell(s, limit=None):
    s = re.sub(r"\s+", " ", (s or "").replace("|", "\\|").replace("\n", " ")).strip()
    if limit and len(s) > limit:
        s = s[:limit].rsplit(" ", 1)[0] + "…"
    return s

def safe_title(s):
    return cell((s or "").rstrip(".").replace("[", "(").replace("]", ")"))

def authors_short(a):
    a = (a or "").strip()
    if not a or a.lower() in ("unknown", "n/a", "na"):
        return ""
    parts = [p.strip() for p in a.split(";") if p.strip()]
    return (parts[0] + (" et al." if len(parts) > 1 else "")) if parts else ""

def venue_clean(v):
    v = (v or "").strip()
    if v.lower() in ("unknown", "n/a", "na", "not_reported", ""):
        return ""
    return {"ArXiv.org": "arXiv", "Arxiv.org": "arXiv",
            "arXiv (Cornell University)": "arXiv", "ArXiv (Cornell University)": "arXiv"}.get(v, v)

def level_badge(L):
    if L == "NA":
        return "![NA](https://img.shields.io/badge/NA-7A7A7A?style=flat-square)"
    if L == "Pending":
        return "![pending](https://img.shields.io/badge/pending-B08A3E?style=flat-square)"
    return f"![{L}](https://img.shields.io/badge/{L}-{LEVEL_COLOR.get(L,'999')}?style=flat-square)"

def code_badge(r):
    u = (r.get("code_url_verified", "") or r.get("code_url", "") or "").strip().rstrip(".")
    if u and u.lower() not in ("unknown", "n/a", "na", "not_extracted"):
        return f"[![code](https://img.shields.io/badge/code-181717?logo=github&style=flat-square)]({u})"
    if (r.get("code_available", "") or "").strip().lower() == "yes":
        return "![available](https://img.shields.io/badge/code-available-4E9A51?style=flat-square)"
    return "—"

def links_cell(r):
    out = []
    url = (r.get("url", "") or "").strip()
    arx = (r.get("arxiv_id", "") or "").strip()
    pdf = (r.get("pdf_url", "") or "").strip()
    if url:
        out.append(f"[Paper]({url})")
    if arx and "arxiv" not in url.lower():
        out.append(f"[arXiv](https://arxiv.org/abs/{arx})")
    if pdf and pdf != url and "arxiv" not in pdf.lower():
        out.append(f"[PDF]({pdf})")
    return " · ".join(out) if out else "—"

def row(r):
    duplicate = "† " if not is_canonical(r) else ""
    title = safe_title(r.get("title", ""))
    sub_bits = [x for x in [authors_short(r.get("authors", "")), venue_clean(r.get("venue", "")),
                            (r.get("year", "") or "").strip()] if x]
    sub = " · ".join(sub_bits)
    paper = f"{duplicate}**{title}**" + (f" <br><sub>{cell(sub)}</sub>" if sub else "")
    summary = cell(r.get("description", ""), 150) or "—"
    return f"| {paper} | {level_badge(lvl(r))} | {links_cell(r)} | {code_badge(r)} | {summary} |"

def table_header(lang):
    return (f"| {g('col_paper',lang)} | {g('col_level',lang)} | {g('col_links',lang)} | "
            f"{g('col_code',lang)} | {g('col_summary',lang)} |\n| --- | :---: | --- | :---: | --- |")

def build(rows, lang):
    n = len(rows)
    nworks = sum(1 for r in rows if is_canonical(r))
    dual = [r for r in rows if is_dual_reviewed(r)]
    ndualworks = sum(1 for r in dual if is_canonical(r))
    coded = [r for r in rows if (r.get("adjudication_status", "") or "").strip()
             in {"dual_review_complete", "codex_complete"}]
    ncodedworks = sum(1 for r in coded if is_canonical(r))
    pending = sum(1 for r in rows if (r.get("adjudication_status", "") or "").strip() == "codex_complete")
    blocked = sum(1 for r in rows if (r.get("adjudication_status", "") or "").strip()
                  in {"blocked_missing_pdf", "blocked_encrypted_pdf"})
    eligible = capability_sample(rows)
    levels = collections.Counter(lvl(r) for r in eligible)
    tracks = collections.Counter(track_for(r) for r in rows)
    nopen = sum(1 for r in rows if has_code(r))
    B = []
    A = B.append
    track_name = lambda t: TRACK[t][0 if lang == "en" else 1]

    def sh(s):  # escape text for shields.io badge segments
        return str(s).replace("-", "--").replace("_", "__").replace(" ", "%20")
    A('<a id="top"></a>')
    A('<p align="center"><img src="assets/hero.png" alt="Medical World Models" width="760"></p>')
    A("")
    A(f"<h1 align=\"center\">{g('title',lang)}</h1>")
    A(f"<p align=\"center\"><b>{g('tagline',lang).replace('**','')}</b></p>")
    A('<p align="center">')
    A(f'  <a href="https://awesome.re"><img src="https://awesome.re/badge-flat2.svg" alt="Awesome"></a>')
    A(f'  <img src="https://img.shields.io/badge/{sh(g("records",lang))}-{n}-3B6CA8?style=flat-square" alt="evidence records">')
    A(f'  <img src="https://img.shields.io/badge/{sh(g("works",lang))}-{nworks}-4E9A51?style=flat-square" alt="canonical works">')
    A(f'  <img src="https://img.shields.io/badge/{sh(g("adjudicated",lang))}-{ndualworks}-D98A3D?style=flat-square" alt="adjudicated works">')
    A(f'  <img src="https://img.shields.io/badge/license-CC0--1.0-lightgrey?style=flat-square" alt="license">')
    A(f'  <a href="CONTRIBUTING.md"><img src="https://img.shields.io/badge/PRs-welcome-brightgreen?style=flat-square" alt="PRs welcome"></a>')
    A(f'  <img src="https://img.shields.io/badge/{sh(g("verified",lang))}-{sh(AUDIT_SNAPSHOT)}-2E8B86?style=flat-square" alt="audit snapshot">')
    A('</p>')
    A("")
    A(f"> {g('tagline',lang)}  ")
    A(f"> {g('intro',lang)}")
    A("")
    if lang == "en":
        A(f"> **Audit status ({AUDIT_SNAPSHOT}).** The catalog contains **{n} evidence records** representing **{nworks} canonical works**; two linked duplicate versions remain for provenance. **{len(coded)} records / {ncodedworks} works** have complete-text coding, and **{len(dual)} records / {ndualworks} works** have completed independent review and adjudication. **{pending}** complete-text records awaiting independent adjudication and **{blocked}** records with blocked or encrypted full text remain visible but are excluded from the primary capability summaries.")
    else:
        A(f"> **审计状态（{AUDIT_SNAPSHOT}）。** 目录含 **{n} 条证据记录**，对应 **{nworks} 个 canonical work**；两个关联的重复版本为保留来源链而列出。**{len(coded)} 条记录 / {ncodedworks} 个 work** 已完成全文编码，**{len(dual)} 条记录 / {ndualworks} 个 work** 已完成独立复核与裁决。另有 **{pending}** 条已有全文但待独立裁决的记录，以及 **{blocked}** 条全文受阻或加密的记录；它们仍可见，但不进入主能力汇总。")
    A("")
    A(f"- {g('stat_records',lang)}: **{n}**")
    A(f"- {g('stat_works',lang)}: **{nworks}**")
    if lang == "en":
        A(f"- {g('stat_adjudicated',lang)}: **{ndualworks}** ({len(dual)} evidence records)")
    else:
        A(f"- {g('stat_adjudicated',lang)}: **{ndualworks}**（{len(dual)} 条证据记录）")
    A(f"- {g('stat_eligible',lang)}: **{len(eligible)}**")
    A(f"- {g('stat_levels',lang)}: **5** (L0 · L1 · L2 · L3 · L4)")
    A(f"- {g('stat_tracks',lang)}: **7**")
    A(f"- {g('stat_verified',lang)}: **{AUDIT_SNAPSHOT}**")
    A(f"- {g('lang',lang)}")
    A("")

    # Contents
    A(g("contents", lang))
    A("")
    A(f"- [{g('toc_overview',lang)}](#overview)")
    A(f"- [{g('toc_featured',lang)}](#featured)")
    A(f"- [{g('catalog_h',lang).lstrip('# ')}](#catalog)")
    for t in TRACK_ORDER:
        if tracks.get(t):
            A(f"  - [{track_name(t)}](#{TRACK[t][2]})")
    A(f"- [{g('toc_contrib',lang)}](#contributing)")
    A(f"- [{g('toc_cite',lang)}](#citation)")
    A("")

    # Capability ladder legend
    A(g("legend_h", lang))
    A("")
    A(f"| {g('legend_lvl',lang)} | {g('legend_mean',lang)} |")
    A("| :---: | --- |")
    for L in LEVELS:
        A(f"| {level_badge(L)} | {LEVEL_DESC[L][0 if lang=='en' else 1]} |")
    A("")
    A(g("satov", lang))
    A("")
    A(g("markers", lang))
    A("")

    # Category overview
    A('<a id="overview"></a>')
    A(g("overview_h", lang))
    A("")
    A(f"| {g('ov_track',lang)} | {g('ov_papers',lang)} | {g('ov_open',lang)} |")
    A("| --- | ---: | ---: |")
    for t in TRACK_ORDER:
        if tracks.get(t):
            o = sum(1 for r in rows if track_for(r) == t and has_code(r))
            A(f"| [{track_name(t)}](#{TRACK[t][2]}) | {tracks[t]} | {o} |")
    A(f"| **{g('ov_total',lang)}** | **{n}** | **{nopen}** |")
    A("")
    # capability level mini-table
    A("| " + " | ".join(level_badge(L) for L in LEVELS) + " |")
    A("| " + " | ".join(":---:" for _ in LEVELS) + " |")
    A("| " + " | ".join(str(levels.get(L, 0)) for L in LEVELS) + " |")
    A("")
    A(g("ov_note", lang))
    A("")

    # Featured code-linked records
    A('<a id="featured"></a>')
    A(g("featured_h", lang))
    A("")
    A(g("featured_sub", lang))
    A("")
    A(table_header(lang))
    osrc = [r for r in rows if has_code(r) and is_canonical(r) and is_dual_reviewed(r)
            and lvl(r) in LEVELS and (r.get("inclusion_tier", "") or "").strip() == "core"]
    osrc.sort(key=lambda r: (TRACK_ORDER.index(track_for(r)) if track_for(r) in TRACK_ORDER else 9,
                             LEVELS.index(lvl(r)) if lvl(r) in LEVELS else 9))
    for r in osrc[:24]:
        A(row(r))
    A("")

    # Catalog per track
    A('<a id="catalog"></a>')
    A(g("catalog_h", lang))
    A("")
    A(f"_{g('catalog_note',lang)}_")
    A("")
    for t in TRACK_ORDER:
        sub = [r for r in rows if track_for(r) == t]
        if not sub:
            continue
        o = sum(1 for r in sub if has_code(r))
        A(f'<a id="{TRACK[t][2]}"></a>')
        A(f"### {track_name(t)}  ·  {len(sub)} {g('ov_papers',lang).lower()}  ·  {o} {g('ov_open',lang).lower()}")
        A("")
        sub.sort(key=lambda r: (-(int(r["year"]) if (r.get("year", "") or "").isdigit() else 0),
                                r.get("title", "")))
        A(table_header(lang))
        for r in sub:
            A(row(r))
        A("")
        A(f'<p align="right"><a href="#top">↑ back to top</a></p>')
        A("")

    # Contributing
    A('<a id="contributing"></a>')
    A(g("contrib_h", lang))
    A("")
    A(g("contrib_body", lang))
    A("")

    # Citation
    A('<a id="citation"></a>')
    A(g("cite_h", lang))
    A("")
    A(g("cite_body", lang))
    A("")
    A("```bibtex")
    A("@misc{awesome_medical_world_models,")
    A("  title        = {Awesome Medical World Models},")
    A("  author       = {lanqz7766},")
    A("  year         = {2026},")
    A("  howpublished = {\\url{https://github.com/lanqz7766/awesome-medical-world-models}},")
    A("  note         = {A capability-coded map of medical world models (L0--L4 + SATO-V)}")
    A("}")
    A("```")
    A("")

    # License
    A(g("license_h", lang))
    A("")
    A(g("license_body", lang))
    A("")
    return "\n".join(B) + "\n"

def main():
    rows = list(csv.DictReader(open(CSV, newline="", encoding="utf-8")))
    open(os.path.join(HERE, "README.md"), "w", encoding="utf-8").write(build(rows, "en"))
    open(os.path.join(HERE, "README_zh.md"), "w", encoding="utf-8").write(build(rows, "zh"))
    print(f"wrote README.md and README_zh.md ({len(rows)} evidence records)")

if __name__ == "__main__":
    main()

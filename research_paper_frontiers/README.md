# Frontiers in Artificial Intelligence submission (Original Research)

Port of the IEEE Access version in `../research_paper_v2/` to the official Frontiers LaTeX template
(v3.4, `FrontiersinHarvard.cls` + `Frontiers-Harvard.bst`; Frontiers in Artificial Intelligence uses
the Harvard author-date style). The numbers are the same as in the IEEE version; their sources are in
`../research_paper_v2/evidence/`.

## Build

- Local preview: `./build.sh` (tectonic). Tectonic cannot read EPS, so the script compiles a copy
  whose class loads `logo1.pdf`; `FrontiersinHarvard.cls` in this folder is the unmodified official
  file.
- Overleaf / pdfLaTeX: upload this folder, set the compiler to pdfLaTeX, main file `main.tex`.
- `wordcount.tex` holds the main-text word count printed on page 1 (Frontiers asks for it there).
- Figures: `../.venv/bin/python research_paper_frontiers/scripts/make_figures.py` from the repository
  root regenerates `figures/{overforgetting,repair_cost}.{pdf,eps,tif}` from `results/*/analysis/*.csv`.
  `figures/pipeline.pdf` comes from `figures/pipeline.tex` (standalone TikZ).

## Files to upload at submission

1. `main.tex`, `sections/*.tex`, `references.bib` (or a single flattened .tex), and the compiled
   `main.pdf`.
2. Figures, individually and in order: Figure 1 `figures/pipeline.pdf`, Figure 2
   `figures/overforgetting.*`, Figure 3 `figures/repair_cost.*` (EPS and 600-dpi TIFF are provided for
   production).

## Journal requirements and how the manuscript meets them

| Requirement (Frontiers author guidelines / article types) | Status |
|---|---|
| Original Research: at most 12,000 words (main text, footnotes, in-text citations) | about 11,700 (see page 1) |
| At most 15 figures + tables combined | 3 figures + 10 tables |
| Abstract structured with section labels (IMRaD), no citations | Introduction / Methods / Results / Discussion |
| 5 to 8 keywords | 8 |
| Word, figure and table counts on the first page | below the keywords |
| Introduction without subheadings | yes |
| Single spacing, page and line numbers | yes |
| Harvard references, DOIs where available, preprints marked as such | Frontiers-Harvard.bst |
| Tables in LaTeX, caption above, at the end of the manuscript | endfloat, tables first |
| Figure captions at the end, panels (A), (B) not drawn in the image | yes |
| Figure text at least 8 pt, RGB, 300 dpi or vector | vector PDF; EPS and 600-dpi TIFF |
| Affiliations without street address or zip; full address for the corresponding author | yes |
| Equal contribution marked with a dagger | yes |
| Statements: data availability, ethics, author contributions (CRediT), funding, acknowledgments, conflict of interest, generative AI | yes; see below |
| Generative AI use acknowledged in Acknowledgments with name, version, model and source | yes |

## The authors must confirm before submitting

- **Names and order.** Ayush Amit Govindwar, Vipin Chandran, Mohit Talgotra (equal first authors),
  Bala Krishnan Raghupathy, Sivaranjani A (corresponding). Check the exact spelling each author uses.
- **Author contributions** (CRediT) are a draft.
- **Funding**: the draft says no funding. If anyone paid for the GPU time or the APC from a grant or
  institution, say so.
- **Generative AI statement and Acknowledgments**: these describe the use of Claude Opus 5.5 for drafting,
  editing, scripts and checking. They must match what was actually done.
- **Data availability (blocking)**: the paper points to `github.com/Mohit-Talgotra/RAGLeakage`, which
  was last pushed on 26 Oct 2026. It does not yet hold the re-derivation code, the `p4_*`, `p5_*`,
  `p9_*` configurations and analysis output, `guard/`, or the paper sources; the local clone's `origin`
  is the fork `ayush-govindwar/RAGLeakage`. Commit and push everything to the Mohit-Talgotra repository
  before submitting. The statement says raw per-query logs (3.7 GB, gitignored) are available on
  request; depositing them on Zenodo and citing the DOI instead would be stronger.
- **Submission form**: e-mails of all authors (Bala Krishnan Raghupathy: r.balakrishnan@vit.ac.in),
  journal section, and the 200-word scope statement below.

## Journal section

Frontiers in Artificial Intelligence has no security or privacy section. Closest fits:
"Computational Linguistics and Natural Language Processing" (LLM and RAG systems) or "Machine
Learning".

## Scope statement (draft, for the submission form)

Applications built on retrieval-augmented generation serve several users and roles from one document
collection, and they copy that collection's permissions and content into derived state: an index with
access-control lists, a semantic cache, and chat memory with model-written summaries. This manuscript
shows that revoking a user's access in the identity system revokes none of these copies, and measures
what they disclose afterwards on real e-mail with three open-weight language models and on unmodified
LangChain, Chroma and RedisVL components. It introduces exact revocation, a reference that compares a
defense with a world in which the revoked grant never existed, and shows that existing defenses stop
the leak but cost up to 35 points of the user's recall on documents the user may still read, because provenance taint spreads to
nearly every later answer. It then proposes read-time re-derivation, which rebuilds a session under
current permissions and matches the never-granted world without loss of recall. The work fits the
journal's scope in trustworthy and secure deployment of large language model systems, and it releases
the testbed, configurations, analysis output and scripts.

## Pre-submission check (17 Dec 2026)

Four independent checks were run on the final text; every finding below was verified against the
source and fixed in this version (the IEEE version in `../research_paper_v2/` still has the old text).

**References (103 checked, plus 2 added).** All exist. Fixes:
- Misdescribed works: Jeong & Lee check the live IAM (they do not copy ACLs into the index); Chen et al.
  check a separate permissions database after retrieval; Tavakoli & Sanderson do audit revocation
  (globally), so the table now says "partly (global)"; Wang et al. use a RAG knowledge base to
  *simulate* unlearning; GateMem's access boundaries are contextual, not static; Yao et al.'s bound is
  a worst-case bound without token-level attribution; Myers-Liskov and Sabelfeld-Myers are (mostly
  static) information-flow control; IsolateGPT is isolation, not IFC; Koga et al. make generation
  (not retrieval) private; MeanCache has no TTL; Buneman et al. is data provenance; DELF's 20% is
  for Instagram edge types; Obuchowski is the clustered-ROC setting (intervals are cluster bootstrap).
- Concurrent work added and novelty claims scoped: Shen et al. (NeurIPS 2026 PALM workshop) and
  Xu et al. (IEEE BigData 2026 TrustAI-BD workshop).
- Siddiqui et al. now cited as TMLR 2025; missing pages/volumes/DOIs added (13 entries); two
  documentation titles updated; arXiv-only works marked "[Preprint]" with DataCite DOIs.
- Not fully confirmed: the LNCS volume of Zheng et al. (APPT 2026) is omitted; pages and DOI are
  confirmed.

**Numbers (about 600 checked against results/).** No table cell was wrong. Text fixes:
35 (not 36) points maximum recall loss; taint's maximum is 14 (not 16) points on the user's own
documents; Enron role agreement 0.6% (not 8.6%); refusals "no significant change (at most 0.3
points)" (Qwen +0.3); only the live ACL check and transitivity are individually load-bearing in the
ablation; 44% (not 43%) of Enron fact values are shared; 23.0 (not 23.1) authorization decisions;
0.331 (not 0.329) baseline; memory "part" outlasts a day; flush/full_fine/79.1% wording made exact;
the 8192-token cap applied only to the five rerun long-session jobs; v2 (not v1) corpus; which runs
have never-granted cells, paraphrased probes, 48 h probes; Clopper-Pearson wording; "offboard"
defined; three causal explanations hedged where no run isolates the cause.

**Still unverifiable from files** (stated as in the repository docs): the laptop and 4-bit builds of
the older Ollama runs; that Llama-3.1-8B wrote the probe rewordings (script docstring only).

"""One-off: a SHORT episode on the singularity, prompted by Boris Cherny's
December 2026 claim that the "software singularity" has arrived.

Built 2026-12-23. This file is only the episode's data; the machinery lives in
`rabbit_hole.oneoff`.

  python scripts/make_singularity_episode.py --fetch --check
  .\\scripts\\run_oneoff_detached.ps1 singularity
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from rabbit_hole.oneoff import EpisodeSpec, run  # noqa: E402

PDF_SOURCES = [
    # Vinge 1993, the essay that popularised "the singularity"
    ("01-vinge-coming-technological-singularity.pdf",
     "https://ntrs.nasa.gov/api/citations/19940022856/downloads/19940022856.pdf"),
    # Chalmers, the philosophical analysis of the intelligence-explosion argument
    ("02-chalmers-singularity-philosophical-analysis.pdf",
     "https://consc.net/papers/singularity.pdf"),
    # METR: length of tasks AI can complete
    ("03-metr-long-tasks.pdf", "https://arxiv.org/pdf/2503.14499"),
    # METR: the trial where experienced developers were slower with AI (early 2025)
    ("04-metr-developer-productivity-rct.pdf", "https://arxiv.org/pdf/2507.09089"),
]

URL_SOURCES = [
    "https://borischerny.com/ai/2026/12/21/software-singularity.html",
    "https://the-decoder.com/claude-code-creator-boris-cherny-says-the-software-singularity-has-arrived/",
    "https://braddelong.substack.com/p/crosspost-boris-cherny-we-are-entering",
    "https://www.bruegel.org/analysis/singularity-has-started-evidence-major-ai-shift-2026",
]

FOCUS = (
    "A short, tight episode for a curious listener who keeps hearing the word "
    "'singularity'. Answer three questions in order. (1) What did the term "
    "originally mean: Good's intelligence explosion, Vinge, and Chalmers's "
    "version of the argument. (2) What exactly is Boris Cherny claiming with "
    "'software singularity' (software faster to build than to plan), and how is "
    "that narrower than the original idea? (3) Has it happened? Weigh the "
    "evidence against the objections: bottlenecks, economy-wide productivity, "
    "self-reported company figures, and that Cherny works for the company that "
    "sells the tool. Note that the trial finding developers slower used early-2025 "
    "tools and is dated. It is December 2026. Give a plain verdict at the end."
)

SPEC = EpisodeSpec(
    slug="singularity",
    label="singularity",
    title="Has the singularity arrived?",
    topic_bucket="Technology and society",
    pdf_dir=ROOT / "data" / "pdfs" / "singularity-episode",
    pdf_sources=PDF_SOURCES,
    url_sources=URL_SOURCES,
    focus=FOCUS,
    audio_length="short",
)


if __name__ == "__main__":
    sys.exit(run(SPEC, sys.argv[1:]))

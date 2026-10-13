README: data/corpus_extracted

This directory contains JSON extractions of primary-source PDFs from data/corpus.

Format:
{
  "source_pdf": "data/corpus/...pdf",
  "source_url": "https://...",
  "pages_total": int,
  "pages_with_text": int,
  "extraction": "pdfplumber-text-layer" | "pending_source_fetch",
  "paragraphs": [
    {"page": 1, "chars": 1234, "text": "..."}
  ]
}

Current inventory:
- 10 text-layer PDFs extracted via pdfplumber
- 29 scanned PDFs with placeholder source_ref.json referencing canonical URLs

Scanned PDFs still in data/corpus/ need replacement with UTF-8 sources. See data/MANIFEST.md and /tmp/corpus_source_map.json for canonical URLs.

For LFS migration: data/corpus/**/*.pdf are primary artifacts; these JSON files are derived and can be regenerated.


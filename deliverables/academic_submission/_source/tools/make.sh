#!/bin/sh
# Build the named documents (source stems), refresh fields and export PDFs in Word, then run the PDF checks.
# Usage: sh make.sh <stem> [...]
cd "$(dirname "$0")" || exit 1
for n in "$@"; do
  out=$(python build_docs.py "$n") || exit 1
  echo "$out"
  docx=$(echo "$out" | sed -n 's/^built \([^ ]*\.docx\).*/\1/p')
  f=$(find ../.. -name "$docx" -not -path "*/_source/*" | head -1)
  powershell -ExecutionPolicy Bypass -File update_and_export.ps1 "$f"
  python qc_pdf.py ${QC_SHEETS:+--sheets "$QC_SHEETS"} "${f%.docx}.pdf" 2>/dev/null
done

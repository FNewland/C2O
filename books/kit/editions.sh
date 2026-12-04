#!/bin/sh
# All editions of one draft volume: e-book cover panels, e-book with covers, hardback interior,
# hardback case wrap (Mixam, spine estimated from D1's 732 pp : 1.67 in) and the wrap check.
#   sh editions.sh S3
set -e
V=$1
cd "$(dirname "$0")"
DIR=$(python3 -c "import sys;sys.path.insert(0,'.');import series as S;print(S.volume('$V')['folder'])")
python3 cover/make_series_cover.py $V en --panels --outdir "$PWD/../$DIR/cover"
python3 build_draft.py $V
python3 build_draft.py $V --print
INT=$(ls ../$DIR/pdf/*_DRAFT_print.pdf)
python3 cover/make_series_cover.py $V en --pdf "$INT" --printer mixam --format hardcover --spine-ref 732:1.67 --outdir "$PWD/../$DIR/pdf"

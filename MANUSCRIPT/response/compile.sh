#!/bin/sh
# Builds response_to_reviewers.pdf. No local TeX installation is needed:
# the document is compiled inside the official TeX Live container.
#
#   sh compile.sh
#
# MSYS_NO_PATHCONV=1 stops Git Bash from rewriting the container paths.
set -e
cd "$(dirname "$0")"
DIR=$(pwd -W 2>/dev/null | tr '\\' '/' || pwd)
MSYS_NO_PATHCONV=1 docker run --rm -v "$DIR:/w" -w /w texlive/texlive:latest-small \
    pdflatex -interaction=nonstopmode -halt-on-error response_to_reviewers.tex
rm -f response_to_reviewers.aux response_to_reviewers.out response_to_reviewers.log
echo "response_to_reviewers.pdf written"

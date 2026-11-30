all:
	latexmk -xelatex -interaction=nonstopmode -halt-on-error main.tex
print:
	latexmk -xelatex -interaction=nonstopmode -halt-on-error -jobname=main-print main.tex
figures:
	for f in figures/scripts/*.py; do python $$f; done
clean:
	latexmk -C

---
title: 'ThermotopesC_DEW: A Python GUI application to automate EQ3/6 thermodynamic computations'
tags:
  - Python
  - Thermodynamic modeling
  - Fluid-rock interactions
  - EQ3/6
  - Graphical User Interface
authors:
  - name: Guillaume Siron
    orcid: 0000-0001-6646-7648
    corresponding: true
    affiliation: "1, 2"
  - name: Alberto Vitale Brovarone
    affiliation: "1, 3, 4"
  - name: Simon W. Matthews
    affiliation: 5
affiliations:
 - name: Dipartimento di Scienze Biologiche, Geologiche e Ambientali (BiGeA), Alma Mater Studiorum Università di Bologna, Bologna, Italy
   index: 1
   ror: 00hx57361
 - name: Université Marie et Louis Pasteur, CNRS, Chrono-environnement (UMR 6249), F-25000 Besançon, France
   index: 2
 - name: Institut de Minéralogie, de Physique des Matériaux et de Cosmochimie (IMPMC), Sorbonne Université, CNRS, MNHN, IRD, 75005 Paris, France
   index: 3
 - name: Institute of Geosciences and Earth Resources, National Research Council of Italy, Pisa, Italy 
   index: 3
date: 13 August 2017
bibliography: paper.bib

# Optional fields if submitting to a AAS journal too, see this blog post:
# https://blog.joss.theoj.org/2018/12/a-new-collaboration-with-aas-publishing
aas-doi: 10.3847/xxxxx <- update this with the DOI from AAS once you know it.
aas-journal: Astrophysical Journal <- The name of the AAS journal.
---

# Summary

The forces on stars, galaxies, and dark matter under external gravitational
fields lead to the dynamical evolution of structures in the universe. The orbits
of these bodies are therefore key to understanding the formation, history, and
future state of galaxies. The field of "galactic dynamics," which aims to model
the gravitating components of galaxies to study their structure and evolution,
is now well-established, commonly taught, and frequently used in astronomy.
Aside from toy problems and demonstrations, the majority of problems require
efficient numerical tools, many of which require the same base code (e.g., for
performing numerical orbit integration).

# Statement of need

`ThermotopesC_DEW` is a graphical user interface application that allow users to 
easily automate thermodynamic modeling computation using EQ3/6 and the DEW model.
The software is written in Python 3 and was designed to be user-friendly.
`ThermotopesC_DEW` allow users to easily compute large amount of thermodynamic 
computations with different fluid-rock ratios or different protolith compositions
within a ternary. It also provide the user with useful ways of displaying the results 
of these computations (fluid composition, mineral and solid solution proportions),
whether it is for single computation, with fluid-rock ratio as x axis or within a
ternary as colormap. `ThermotopesC_DEW` significantly 

`Gala` was designed to be used by both astronomical researchers and by
students in courses on gravitational dynamics or astronomy. It has already been
used in a number of scientific publications [@Pearson:2017] and has also been
used in graduate courses on Galactic dynamics to, e.g., provide interactive
visualizations of textbook material [@Binney:2008]. The combination of speed,
design, and support for Astropy functionality in `Gala` will enable exciting
scientific explorations of forthcoming data releases from the *Gaia* mission
[@gaia] by students and experts alike.

# Mathematics

Single dollars ($) are required for inline mathematics e.g. $f(x) = e^{\pi/x}$

Double dollars make self-standing equations:

$$\Theta(x) = \left\{\begin{array}{l}
0\textrm{ if } x < 0\cr
1\textrm{ else}
\end{array}\right.$$

You can also use plain \LaTeX for equations
\begin{equation}\label{eq:fourier}
\hat f(\omega) = \int_{-\infty}^{\infty} f(x) e^{i\omega x} dx
\end{equation}
and refer to \autoref{eq:fourier} from text.

# Citations

Citations to entries in paper.bib should be in
[rMarkdown](http://rmarkdown.rstudio.com/authoring_bibliographies_and_citations.html)
format.

If you want to cite a software repository URL (e.g. something on GitHub without a preferred
citation) then you can do it with the example BibTeX entry below for @fidgit.

For a quick reference, the following citation commands can be used:
- `@author:2001`  ->  "Author et al. (2001)"
- `[@author:2001]` -> "(Author et al., 2001)"
- `[@author1:2001; @author2:2001]` -> "(Author1 et al., 2001; Author2 et al., 2002)"

# Figures

Figures can be included like this:
![Caption for example figure.\label{fig:example}](figure.png)
and referenced from text using \autoref{fig:example}.

Figure sizes can be customized by adding an optional second parameter:
![Caption for example figure.](figure.png){ width=20% }

# Acknowledgements

We acknowledge contributions from Brigitta Sipocz, Syrtis Major, and Semyeong
Oh, and support from Kathryn Johnston during the genesis of this project.

# References
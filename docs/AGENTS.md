# Working on the docs, the README and the blog post

The rules in ../AGENTS.md hold here too, above all those under "Writing".

## Docs

- src/guide.html is for people who use bonsai, the other pages for people who want to
  understand it. Those keep the reasons, and leave to the API reference what it says already.
- The docs and the figures share one look, dark Catppuccin Mocha with Inter: the CSS in
  tools/gendocs.py and the colours at the top of tools/figures/draw.py.
- Explain something complicated step by step with an example, even if that makes it longer.

## README.md

It keeps its images.

## Blog post

- First person and casual. It doesn't mention where it is posted.
- It grows by replacing sentences, not by adding paragraphs.
- bonsai is the tool and Bonsai the model.
- Before it goes out, recompute its numbers from `run.json`. tools/figures/README.md lists them.

## Figures

- Interactive HTML and SVG, with short texts: a blog, not a paper.
- Colours must stay apart for red-green colour weakness, so they differ in brightness, not only in
  hue. tools/figures/README.md has the other rules.

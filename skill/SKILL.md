---
name: llvg
description: Build publication-grade scientific figures as layered SVG via the LLVG MCP server. Use when the user wants to compose, assemble, lay out, draw, label, annotate, render, check, correct or export a vector figure (molecular-biology schematics, multi-panel mechanism figures, cycle diagrams, micrograph overlays), or to design tailor-made illustrated shapes (a ribosome, a factor, a tRNA, any organelle or protein silhouette), or to bring in open-licence icons and silhouettes, or to draw strands (mRNA with nucleotide ticks, stem-loops, codons, DNA helices, peptide ribbons, membranes, flow arrows). Start with a FIGURE DOCUMENT: the whole figure written as structure and relations (panels, columns, lanes, flows, clusters, rings, sectors; right-of / above / on a strand / docked; arrows (forks, merges, inhibitions), strands, callouts, zones) with no coordinates, built, rendered and linted in one call and corrected by patching lines; data panels too (bar, line, point, histogram, density and trace charts from inline values or CSV, with legends, lined up across a figure) and pictures (micrographs, gels, matplotlib SVG) and open-licence icons placed as leaves, with scale bars and insets on the pictures; a page frame at a journal's column width that letters the panels, checks the journal's limits (type, line width, resolution, height) and exports at the printed size (PNG, TIFF, PDF, and PowerPoint: one slide of native shapes and live text, a group per element and per panel, checked by opening it in LibreOffice); a composition pass decides what the document leaves open (sectors fitted to their wedges with their titles placed, all callouts placed together, labels settled off overlaps, type held at a minimum size) and one light shades the whole figure. Underneath: a visual grammar (shapes written as a few lines of filleted field algebra, strands drawn with brushes and threaded through bodies, one style sheet that inks every class consistently, ports that are frames), generators (stem-loops from dot-bracket, shapes sized to their labels, lettered marks), a molecular-biology recipe vocabulary, an 11,658-asset index, callouts placed collision-free, themes, and a real see→correct loop (lint that knows your declared contacts, a debug overlay, in-place correction), text kept as text, PDF/PNG/TIFF/PowerPoint export; and the figure in words, from its document: an alt text, a long description and a draft legend that states the conventions as drawn, with the SVG carrying its title, its alt text and its provenance (the document and the checksums of the files it read); and starting from a sketch or a published image: the picture read (its labels, colours, panel letters, type size, a seed document), then compared with the figure after every build (the ink each covers of the other, what is missing and extra and where, the labels found, the type scale), side by side or ghosted under it.
---

# LLVG: LLM-assisted Layered Vector Graphics for scientific figures

LLVG is a D-native toolkit + MCP server for building figures as **strict SVG 1.1**
(shapes, paths, text kept as `<text>`, never outlined) with a real
**see → correct** loop: you author the figure by *intent*, the engine computes
the geometry, you **measure** the result (lint + a debug overlay), and you
**correct in place** until it is right.

The MCP server is registered as **`llvg`** (64 tools). If the tools below are
not visible, see "Activation" at the bottom.

## Mental model: what, how it looks, where

0. **The figure document (start here)**: a whole figure is one short text of
   *structure and relations*: frames (page, panel, column, row, lane, flow, cluster,
   ring, sectors) decide where things go from what they contain, relations
   (right-of, above, on a strand at t, docked on a port) place things against
   their siblings, and arrows, strands, callouts and zones are drawn after
   layout. `figure_build` measures every object, lays the tree out, renders
   and lints in **one call**; `figure_patch` corrects by editing lines and
   everything reflows; `figure_dump` returns the document (the source of
   truth). No coordinates: the model writes what things are and how they
   relate, the engine does where. Then a **composition pass** decides what
   the document leaves open (how large a sector's content is and where its
   title goes, where every callout sits, which label must step off what it
   overlaps, how small type may get) and says what it did (`compose` in the
   reply). Everything below is what a document is made of, and remains
   available as tools for what a document cannot say.
1. **Forms (what things are)**: tailor-made objects are *written*, not
   searched for: a **form document** of a few lines names parts, merges them
   with a fillet (`blend`), carves notches and pockets (`carve`), clips detail
   inside a body (`clip`), and says where the ports and labels go
   (`form_build` to try, `component_add_form` or `recipe_define grammar:` to
   keep). **Strands** (mRNA, DNA, peptides, membranes, arrows) are the
   other half: a spine drawn with a *brush* (comb, beads, ribbon, bilayer,
   helix, arrow), in a document (`draw wave(…) as mrna`) or through the scene
   (`scene_strand`). The vocabulary recipes `ribosome`, `lsu`, `ssu`, `eif4e`,
   `helicase`, `gtpase`, `trna_glyph`, `protein`, `mark`, `mrna`, `dna`,
   `membrane`, `peptide` are such documents: `recipe_list recipe:<name>
   source:true` prints one to copy and adapt.
2. **Style sheet (how things look)**: every drawn part names a semantic
   **class** (`ribosome`, `factor.gtpase`, `mod.m6A`, `label.part` …); one
   sheet decides fill, outline, *treatment* (flat / outline / soft / line /
   hatch / ghost) and text style per class, figure-wide. Proteins stay
   muted and outlined in their own hue; saturated colour is reserved for
   modifications. `style_set` changes a class and restyles every form in
   place; `set_theme` feeds the sheet's defaults.
3. **Scene (where)**: placement by intent above the canvas: ports are
   **frames** (a point *and* a facing), so `scene_attach` docks one part onto
   another (a tRNA's anticodon into an A site, a factor's pocket onto a
   surface, a label above a complex); `scene_arrange` (row / column / ring),
   `scene_layout` (constraints), `scene_node` (pin a port onto a point),
   `scene_strand` (strands through ports and points, threaded under bodies,
   routed round what is in the way, re-tracking when things move),
   `scene_connect` (simple arrows between ports), `scene_zone`
   (a background fitted around members), `scene_annotate` (callouts placed
   collision-free).
4. **Canvas**: the master figure. Placements (transform + z-order), render,
   lint, save, export.

Do not hand-compute canvas coordinates when a layout tool or a frame can
derive them, and do not hand-type path curves: write a form instead. Those are
the failure modes the grammar and scene exist to remove.

## The loop

1. **Write a figure document** and `figure_build` it (next section). Give every
   object a name, put related things in the same `lane`, sequences in a `flow`,
   complexes in a `cluster`, the page in `panel`s, a cycle in `sectors`. Style
   classes go at the top (`style CLASS key=value`); new vocabulary goes in
   `define` blocks or inline `form:` leaves.
2. **Read the result**: the render comes back inline (a default preview file
   belongs to the server process and goes when it stops; give `out=` to keep
   a render); the JSON carries
   `compose` (what the composition pass decided: each fitted sector's scale
   and title side, the labels it settled, the type floor; absent when it
   decided nothing), `attempts` (a fitted document is evaluated up to four
   times; absent when once was enough), `warnings` (with line
   numbers: an arrow with no room, an arrow end left at a port off the ink,
   content wider than the figure, a callout with no clean spot, a sector whose
   content does not fit) and `lint` (errors, warnings, info
   counts). Contacts the document declares show up as `expected-contact` info,
   so a warning is a real problem.
3. **Correct with `figure_patch`**: `edits: [{old, new}]` on the document's
   exact text (a gap, a position, a label, a new line). It rebuilds and says what
   moved, was redrawn, added or removed (`changed`); an element is followed by
   its statement, so when an inserted unnamed frame shifts the ids of
   same-named elements after it, `renumbered` lists old → new. `figure_dump`
   shows the current text.
4. **Only what a document cannot say** goes through the imperative tools
   below: every figure element is a scene node whose id the build reports in
   `nodes` (document path → id, e.g. `b.r1.eif3` → `b-r1-eif3`), so
   `instance_update`, `port_query`, `scene_annotate`, `style_set` … all work on
   it, and `canvas_lint` keeps the document's declared contacts. `figure_dump`
   lists such changes (moves, turns, z, redraws, style/theme/font) and
   `figure_patch` says which it discarded: put lasting changes in the document.
   Font sizes above all: nodes and marks are measured for their labels when the
   document is built, so `style label.node fontSize=…` belongs in the document;
   a `style_set` font change keeps their shapes (its reply says so). Tools
   that create something under an id (`scene_node`, `scene_connect`,
   `scene_zone`, `scene_annotate`, `component_create`, `recipe_build` …)
   refuse the id of a figure element and an id that names another kind of
   thing; rebuilding your own connector, zone or component under its id is
   allowed, what is attached to it is re-tracked, and the reply says what it
   replaced and re-tracked.
5. **Export**: `canvas_save_svg`; `canvas_export` prints the figure at its page's
   size (a PDF through Inkscape with the fonts embedded as subsets and the text
   kept as text; a PNG or TIFF at an exact dpi, the resolution recorded) and
   states the size, the resolution and the fonts (*Pages* below); `format:"pptx"`
   gives the same figure as a PowerPoint slide someone can edit (*PowerPoint*
   below); `canvas_credits` when assets were used; `figure_describe` for the alt text, a
   draft legend and the provenance (*Words* below).

To redraw a sketch or a published figure, start from the picture: *Starting from a sketch or
a published image* below.

Without a document (small edits, experiments), the imperative loop still works:
style (`set_theme`, `style_set`) → canvas (`canvas_create`, ~6 px per mm of
print width) → vocabulary (grammar recipes, `form_build` / `component_add_form`,
assets) → place by intent (`scene_attach`, `scene_arrange`, `scene_layout`,
`scene_node`) → connect (`scene_strand`, `scene_connect`, `scene_zone`) →
annotate (`scene_annotate`) → check (`canvas_lint`, `canvas_render_debug`) →
correct in place (`instance_update`, `component_add_form replace:true`,
`scene_retrack`). To **thread** an mRNA through a ribosome, build the `ribosome`
recipe twice (`layer:"back"` and `layer:"front"`), pin both by `channel` to the
same point and run a strand of class `mrna` through `RS.mrna5` and `RS.mrna3`
with a z between them.

## Figure documents

One statement per line; `//` comments; a line ending in `:` opens an indented
block. Numbers are sizes, gaps and fractions, never positions.

```
figure 560 auto minpt=6 print=85       // W H: numbers or auto; theme=aqua|slate|mono font="Liberation Sans" margin=8 background=white|none|#hex
style default light=-135                             // one light for the figure: every soft class is drawn lit
style factor.eif3 fill=#a8d8a0 treatment=outline     // any style_set key
style label.node  fontSize=12 fontWeight=normal textColor=#1f2328
style input fill=#ffffff treatment=outline           // a new class for the Stress box

panel b "**(b)** 5′ UTR m^{6}A → cap-independent initiation":
  column gap=18:
    lane r1:
      m = rna len=350 cds=0.66..1 hairpin 0.09 "((((((..((((.....))))..))))))" hairpin 0.18 "((((.......))))"
      k = mark "m^{6}A" stalk=20 on m at 0.40
      f = node "eIF3" pill factor.eif3 right-of k.head gap=-3
      s = node "Stress" box input above f gap=24
      arrow s -> f
      flow from f gap=18 track=stages:
        pic = cluster:
          core = ssu names=false scale=0.36
          e2 = node "eIF2" oval factor.small at-left overlap=0.22
          e1 = node "eIF1A" oval factor.eif1a at-bottom-right overlap=0.22
        o1 = text "Cap-independent" size=11
    lane r2:
      …                                  // flows with the same track share columns across lanes
```

**Top**: `figure W H` first; it also sets the theme (default aqua), the
font (default Liberation Sans) and the page (`background=`: white by default,
so renders and exports are opaque; `none` = transparent), so a document is
complete on its own;
`minpt=6 print=170` hold every text at 6 pt or more at a 170 mm print width
(small classes and sizes are raised; lint then measures at that width and
that minimum, and `minpt=0` turns its size check off; `print` is 10…2000 mm
and `minpt` 0…72, as for the tools). The floor needs a fixed width: an
auto-width figure grows with its type, so there it is refused with a warning;
`callouts=greedy` places callouts one by one in document order instead of
together (the default, `joint`); with a `page` frame (*Pages* below) the figure is `figure auto
auto`: the page decides the width and the print size, and `print=` is refused. `title="…"`
and `alt="…"` name and describe the figure in your own words (the SVG's `<title>` and `<desc>`;
*Words* below), and `provenance=full|hash|none` says how much of its source the SVG records.
`reference "picture.png" [region=x,y,w,h show=side|under|none opacity=0.35 ocr=on|off]` names the
sketch or published figure this one is drawn from: never drawn into it, compared with it after
every build (*Starting from a sketch or a published image* below). `style
CLASS key=value …` (the document's style sheet replaces any earlier
`style_set`); `define NAME "summary":` + indented form-grammar lines (a new
recipe, usable as `x = NAME …`; a document may not redefine a built-in recipe,
and a define belongs to its document: the next build starts without it).

**Frames** (end with `:`; a name may follow the kind: `lane r1:`):
- `page [journal=KEY] [width=single|1.5|double|MM] [height=MM|full] [letters=upper|lower|paren|none] [dpi=300] [minline= mindpi= maxheight=] [pad=0 gap=14]:`
  The top frame of a figure for a journal: the figure takes the journal's printed width and
  letters its panels (*Pages* below).
- `panel NAME "title" [fill= stroke= strokewidth= pad= radius= titlesize= titlegap= titlealign=left|center|right titleclass= indent= width= height= letter= alt=]`:
  background + rich-text title; at the top of a fixed-width figure it fills the width. The title
  is a text of class `label.title` when the document styles that class (`style label.title
  fontWeight=bold`), or of the class `titleclass=` names; otherwise the plain 15 u title. A
  class sets the size unless `titlesize=` does. Nested
  panels draw above the panel round them (`fill=none` for a frame without a background). In a
  page a panel is a paper panel: no box unless `fill=` or `stroke=` asks for one, `pad=6`, and
  its letter at the top left corner (`letter=B` names it).
- `column [gap= align=left|center|right stretch]`, `row [gap= align=top|middle|bottom stretch]`
  Stacks (`stretch` evens panel sizes); positions inside are theirs.
- `lane`: children placed against EARLIER siblings (below); an unplaced child
  goes right of the previous one, and its `gap=`, `align=` and `dx=`/`dy=`
  apply there as they would to `right-of` it.
- `flow [from SIBLING] [gap= step= dir=right|down arrow=CLASS|none track=NAME]`
  Items in sequence joined by arrows; `gap` = distance from what it follows,
  `step` = item spacing; flows in sibling lanes with the same `track` align their columns.
- `cluster`: the first child is the core; members `at-left|at-right|at-top|at-bottom|at-top-left|…`
  with `overlap=F` (0 touching, 0.5 centred on the edge) or `angle=DEG`.
- `ring radius= [start=-90 sweep=360 clockwise]`: children on a circle.
- `sectors radius= [start=-135 gap= at=0.56 title=0.8 arrows arrowat= arrowspan= fit]`
  with `sector "TITLE" [fill= title= titledx= titledy= at=]:` blocks: a disc of
  titled sectors, each content centred in its sector; `arrows` draws the cycle's
  arcs across each boundary. **`fit`** (recommended): each sector's content is
  scaled (geometry, not type) and slid along its bisector to fill its wedge,
  and a title you do not place (no `title=`/`titledx=`/`titledy=`) goes beside
  the content: above, below, left or right, on one or two lines, whichever
  lets the content be largest (the side facing the centre wins a tie, leaving
  the rim to callouts). `fitmargin=8 fitrim=0.9 fitmax=2.5 fitmin=0.3` tune it;
  a sector's own `at=` pins its place. A recipe or form whose own label would
  no longer fit its body stays at the size the label needs (`compose` counts
  them). Content that is wide and flat (a long straight mRNA) fits a wedge
  badly: keep it compact, or accept a smaller scale.
  A title breaks into lines at `\n`.
- A frame may take a position inside a lane (`c = column right-of hub:`), and
  frame names are valid relation ends (`arrow elong -> mito`).
- **`level=NAME`** on anything inside a `column` lines it up with its namesakes in the
  other columns of the same `row`: the higher one moves down (with what follows it in its
  column), for two columns of steps whose gradient tubes or last arrows must sit level. Give
  levels the same order in every column (levels that cross cannot all line up: a warning
  says which did not); outside the columns of a row `level=` has no effect, and says so.

**Leaves** (`NAME = …`):
- `node "label" pill|hexagon|oval|box|round CLASS [text=TEXTCLASS size= pad= padx= pady= w= h=]`:
  a shape sized to its label (ports left right top bottom); `w=`/`h=` ask for at least that
  size (the label stays centred), for a column of boxes of one width. The label's padding is
  `padx` = the larger of 6 and 0.75 × the type size, `pady` = the larger of 3 and 0.38 × it
  (`pad=` sets both); a label that needs more than `w=` or `h=` makes the node larger, and the
  build says so (a row of boxes goes ragged otherwise): a smaller `padx=`/`pady=`, a larger
  size or a shorter label.
- `mark "m^{6}A" [class=mod.m6A shape=disc|diamond|square stalk= r= inside=true]`:
  lettered head on a stalk (ports base head left right); a label broken with
  `\n` gets a head that holds every line.
- `rna len=N [cds=0.6..1] [hairpin T "dot-bracket"] … [ends=true lw= colour=]`: a
  straight RNA 5′→3′ with stem-loops (one unbranched stem-loop per hairpin:
  stems, internal loops, a hairpin loop); ports `end5 end3 loopK stemK stemKr`, `m@t`.
- `text "rich **markup**" [class= size= width= anchor=start|middle|end colour= bold italic]`: a
  line of text holds at most 1000 characters and a word 200 (the renderer
  slows sharply beyond); give a long text a `width=` to wrap it. **`\n`** in
  any string of a document breaks the line (texts, nodes, marks, callouts,
  sector titles).
- any recipe by name with its parameters, plus `width=W` / `height=H` (a target
  size: strokes keep their width) or `scale=S`; `recipe NAME …` reaches a recipe
  whose name a generator shadows (`mark`). `z=` sets the draw order.
- `NAME = form:` + indented grammar lines: a bespoke object inline.
- `space w= h=`: an invisible spacer (a waypoint for strands, a hub for a fork, a
  member of a zone).
- **`image "file.png|.jpg|.gif|.svg" [width= height= opacity=]`**: a picture as a leaf, a
  micrograph, a gel, a screenshot (embedded), or an SVG (a matplotlib plot, an Illustrator or
  Inkscape drawing) imported as vectors, fitted to its ink. One size keeps the aspect; both fit
  it in that box. Relative names start at the document's directory (`--build`), `figure_build`'s
  `base`, or else the working directory. An imported SVG is made inert and self-contained:
  scripts, event handlers, animation, `<foreignObject>` and every reference out of the file
  (`http:`, `file:`, `javascript:`) are removed (each warned); its style sheet's class, type,
  id and `*` rules are inlined; a DOCTYPE's entities (Illustrator's `&ns_ai;`) are expanded,
  external entities never read. **`pixelsize=0.15 [unit=um|nm|mm]`** states the size of one
  pixel (a micrograph's calibration, micrometres unless `unit=` says): the picture then takes a
  `scalebar` and an `inset`.
- **`inset from=IMAGE region=x,y,w,h [zoom=2] [width= height=] [colour=white|ink|#hex] [strokewidth=1]`**
  A region of a picture, in the picture's own pixels, cut out 1:1 (no resampling) and shown
  `zoom` times larger (or at `width=`/`height=`), the region boxed on the picture in the same
  colour (a node of its own, `NAME--region`); placed like any leaf (`right-of m gap=8`). A region
  outside the picture, or a `from=` that is not a picture, is an error.
- **`asset ID|"words" [width= height= recolour=none|ink|mono|#hex licence=safe|attribution|any]`**
  An open-licence icon from the 11,658-asset index (`asset_search` lists them; words pick
  the best match under the licence, `safe` by default); its credit goes to `canvas_credits`.
- **`chart … :`** and **`legend CHART`**: data panels; see *Charts* below.
- **`rot=DEG`** on any leaf turns it about its box centre (its ports turn with
  it, and its layout box is its ink as drawn turned): a transcript rising out
  of a polymerase is `tx = mrna … rot=-25 at pol.right pin=end5`, and marks
  placed `on tx at 0.4` follow the turned strand (they stay upright). A
  turned leaf keeps the figure's one light (it is built lit from where the
  light is; an instance turned afterwards with `instance_update rot=` turns
  its shading with it).
- **Threading through your own shape**: in a `define`, give the parts that
  lie in front `layer front` and declare `param layer = "all"`; place it twice
  (`pb = mypol layer=back` and `pf = mypol layer=front at pb.c pin=c`) and run
  a strand between them (`strand dna from=… to=… via=pb.channel z=20`), exactly
  as the vocabulary `ribosome` does.

**Positions**: against an earlier sibling in the same frame: `right-of|left-of
NAME[.port]` (vertical centre on the box, or on the port) `[gap= align=top|middle|bottom]`;
`above|below NAME[.port] [gap= align=left|center|right]`; `at NAME.port [pin=PORT]`
(pin one of your ports onto theirs); `on STRAND at T [pin=]` (a point along an
`rna`/`mrna`, pinned by `base` if you have one); `dock NAME.port [pin= gap=]`
(along that port's facing); `dx= dy=` nudge. A position key with nothing to
act on (a `gap=` or `dx=` on a lane's first element, `gap=` with `at`, `pin=`
with `right-of`, `dx=` on a child of a column) is an error, not a silent
no-op. A frame placed against a sibling cannot also set its own `gap=` and `align=` (in
`column gap=16 below h gap=14` the keys are the placement's, and twice is refused): place the
frame first and put its heading `above` it. `align=` lines up ink boxes, so a text and a box
aligned left share their inked left edge; compare renders, not instance translations (a text's
origin carries its side bearing).

**Relations** (after layout; name one to refer to it: `bridge = arrow a -> b`).
Names resolve by name, never by id: the first name from the statement's frame
outward, each following name as a descendant (`init.k1`, `r1.pic.core`), and
what is left is a port (`r1.eif3.right`). A bare name reaches into unnamed
frames but not through named ones: `L` beside `M.L` is the `L`, while a `k`
in both `r1` and `r2.c` is an error that lists them; write `r1.k`.
Automatic names (`lane-2`, `text-3`) are not references (they shift when
something is inserted); name a frame to refer into it:
- `arrow A -> B [class=flow dash[=4,3] route=straight|smooth|curved|elbow|auto bow= avoid across ext= gap= width= head= lead= trunk= end= start=]`
  Trimmed at the ends' ink (`gap` = the clearance left there); a port the
  document names (`-> c.wt2`, a datum inside a plot; `-> h.h2_1`, a heat map's
  cell) is where the arrow ends, whatever ink lies on the way, and a port on
  an element's edge is trimmed like a bare end; a short
  arrow keeps a proportionate head; `width` = shaft, `head` = arrowhead
  length, `bow` = how far a curved arrow bends (+ right of travel), `lead` =
  how far a smooth route leaves along a port's facing; `across` draws it
  untrimmed across an element, extended by `ext` (a scanning arrow).
  **Ends**: `end=head|tee|dot|none` (default head), `start=none|head|tee|dot`; **`A -| B`** is an
  inhibition (a tee: a bar across the tip, 2 u off the target). `class=` must be a brush class
  (`flow`, `flow.proposed`, `link`, `strand` or one of yours with `treatment=arrow|line`).
  A bare end (no port named) stops at the first of the element's ink it meets, even when the
  element's middle is empty (rows of bars, a legend). A dash whose gaps are no wider than the
  line is warned (round caps close them: it would draw solid).
  **`arrow A, B -> C`** merges: a branch out of each start, one bar, one head into C (an elbow
  by default; with another `route=` an arrow from each start).
  **`arrow A -> B, C, D`** forks: one trunk out of A, a branch into each
  target, drawn as an **elbow** (square corners, the turn `trunk=0.5` of the
  way to the nearest target) unless another route is asked; with no room for
  a trunk and a head between the start and its targets, it is drawn as
  separate arrows (said when you asked for `route=elbow`). A fork's target is
  never its own start, nor one element twice (through a port either). An
  elbow (`route=elbow` works for one target too) leaves and enters along
  the facings of named ports: an L or a Z when that is clear, else a U round
  or an S behind the two boxes; `bow=` and `lead=` do not apply to it (an
  error). An arrow's ends are declared contacts. Rules the 2.0 review
  settled: `bow=` needs `route=curved` and `lead=` needs `route=smooth`, for
  every arrow (else an error); an elbow on one port is an error (name two
  different ports); elbows keep clear of every other drawn element (the router is an
  A* search over the free space round every element: no route through a node,
  its own start included, no knots or hooks; only when nothing is clear does it
  cross, and the warning names what it crosses) and shorten a leg at the
  figure's margin rather than leave it (the warning suggests `margin=`); a head
  that has too little room in front of its port is drawn smaller and warned; a fork branch that cannot come round to its port's
  facing arrives from the fork's side, with a warning; a jog under 0.75 u is
  drawn straight; an empty line (`\n\n`) in a text is drawn as a blank line;
  a size the fit keeps for its label is warned about when it then collides;
  a callout's `tipDx` lies within ±2000.
- `strand CLASS from=A to=B [via=X,Y under=R,S route= z=]:` + `range t0= t1= class= [replace]` /
  `range at=A.port len= class=`: threading, codons, poly(A) tails.
- `callout "title" "body" on NAME [class=m6A|psi|rRNA|tRNA|reader|mito prefer=n,ne w=]`
  All the callouts of a document are placed **together** after everything
  else: many spots around each target scored on the scene's ink (text and
  lines count most), leaders short and crossing nothing, no two bubbles
  touching, never over another panel (a bubble may reach past its own panel
  into free canvas, and an auto-height figure grows to hold one). A tail
  reaches the target's ink itself (slanted when it must; a leader when no
  short tail gets there; the box of a turned target is mostly empty).
  Whatever clash is left (a bubble over another callout, a word or ink; a
  tail or leader under another callout; a leader across other ink) is
  named in `warnings`, with the other callout's line. `prefer` is a mild
  preference, not an order; `w` is the text width (the pass also tries a
  wider bubble).
- `zone ["title"] around A B [fill=|none opacity= stroke= width= dash[=4,3] class= pad= z=]` (dash lengths
  are 0 or more, not all 0; behind the content by
  default: a zone drawn over it is not a background; `style zone stroke=… dash=…` styles every
  zone, and `class=` gives one zone a class of yours, so a house style carries frame weights and
  dashes; a dash with zero-length dashes, `dash=0,3`, draws dots; a zone follows its members'
  outline, so for a true rectangle fit it round two full-width spacers; a `space` may be a
  member, so a zone can take a shape you give it); `expect A B ["why"]` (two
  separate elements, no ports; a frame counts its leaves, up to 64 pairs).
- `scalebar LENGTH on IMAGE [unit=nm|um|mm] [at=bottom-right|bottom-left|top-right|top-left] [colour=white|ink|#hex] [label="10 µm"|none] [thickness=2.5] [z=]`
  A bar of a known length on a picture that gave its `pixelsize=`: the pixels it spans come
  from the calibration, the bar is drawn at the picture's own scale in the corner asked (a margin
  in from the edge), white by default (`ink` on a bright picture), labelled `20 µm` unless
  `label=` says otherwise; a port `bar` at its middle; the `compose` note shows the arithmetic. A
  bar wider than nine tenths of the picture, or under 2 u, is refused.

**Declared intent**: cluster members (with the core and each other), pins
(`at`), `on`, `dock`, touching or slightly overlapping neighbours (gap ≤ 1, an
overlap up to about a third of the smaller box), `arrow … across`, strands
through/under/at their elements (and what is pinned onto those) and callouts on
their targets lint as `expected-contact` info (with the declaring line);
panels, sector discs and zones behind the content are backgrounds. A pin
declares the contact **where the pinned port lands** (2.8.2): a text of the
pinned element (a label pinned in a cell, a mark's letters) that meets the other
element's ink elsewhere is a `text-collision`. The lint reads that ink as drawn:
a drawn line, a small or thin shape (a bead, a pore, an envelope's band) and the
edge of a dark region count; the edge of a large pale region (a change of tint)
does not, nor what lies hidden under the text's own opaque body, nor ink within
1 u of the text's box. An undeclared overlap is a warning: fix it with a gap or
declare it with `expect`; an element lying entirely under another drawn above it
is `hidden`.

**The composition pass** (what the document leaves open is decided, what it
writes is kept):
- *fit* (`sectors … fit`): content scale and place per wedge, titles beside
  their content (above);
- *callouts*: placed jointly (above);
- *settle*: a free `text` (placed next to something, not pinned, docked or on
  a strand) that overlaps another element moves the shortest way out, taking
  what was placed against it along (at most three moves, reported);
- *type floor*: `figure … minpt=6 print=170`.
Numbers that remain yours are sizes and gaps that say something (a recipe's
`scale`, a flow's `step`); the pass does not second-guess them.

**Errors** carry line and column; unknown keys list the keys that statement
takes; a class the style sheet does not know, a non-positive size, a stray
word, a block under a leaf or `on` something that is not a strand are errors.
Nothing changes (canvas, style sheet, theme, font, recipes) until a document
builds. Frames nest at most 64 deep; a figure is at most 20000 units a side,
and an auto-sized one grows to hold its callouts, zones and arrows. **Typography**:
lint measures type at `printWidthMm` (the document's `print=`, else 170;
pass 85 for a half-width panel); a warning `text-too-small` is about the
print, not the layout.

## Pages: a figure for a journal

`page journal=nature width=double:` at the top of a `figure auto auto` document (only `style`,
`define` and relations stand beside it) makes the figure a journal page. **Its width is the
journal's printed width, and its units print as CSS pixels (96 to the inch)**, so what the
document sizes in units prints at that size: a 150 u plot area is 39.7 mm. A fixed figure
width and `print=` are refused (the page is both); `margin=` is 0 unless the document gives
one. The `compose` notes say what the page is, what the journal asks, and where that was read.

- **Width and height**: `width=single|1.5|double` reads the journal's table below; `width=178`
  is millimetres, with or without a journal; `height=MM` or `height=full` (the journal's page
  depth) fixes the height too. A width the journal does not state is refused, with the fix.
- **Letters**: the page's top panels are lettered in document order, in the journal's style
  (`letters=upper|lower|paren|none` overrides: `A`, `a`, `(A)`); `panel … letter=B` names one,
  and the count goes on from it (a letter an earlier panel has, or one the count would reach
  again, is refused: give the later panels `letter=` too); a nested panel takes none. The letter is `label.letter` (11 u
  bold, 8 pt on the page), the title beside it.
- **The journal's limits**: the type floor (its minimum type size, unless the document gives
  `minpt=`), the thinnest line (`line-too-thin`, per element, the thinnest named), photographs'
  resolution (`image-resolution`: pixels over printed millimetres, against the dpi it asks)
  and the page depth (`page-too-tall`). Without a journal, `minline=0.5 mindpi=300
  maxheight=240` set your own; with none, these checks stay silent.
- **Exports at the printed size**: `canvas_export format=pdf|png|tif [dpi=] [out=]` (the format
  may be read from `out`'s extension; a name that disagrees with the format is refused): a PDF whose
  page is the printed size (Inkscape; fonts embedded as subsets, text kept as text; checked
  with `pdffonts` and `pdfinfo` when they are installed), a PNG of exactly the pixels the width
  and the dpi give (the page's `dpi=`, else 300; the resolution recorded in the file), or a
  TIFF from it (ImageMagick, LZW). The reply states the size, the resolution and the fonts;
  `figure_build`'s reply carries `page {widthMm, heightMm, dpi, journal}`. Without a page a
  figure's units are CSS pixels (a 200 u figure prints 52.9 mm wide). From the shell,
  `llvg --build FILE.fig --out DIR --export png,tif,pdf` writes `FILE.print.png`, `FILE.tif`
  and `FILE.pdf` beside the preview.
- **Micrographs**: `m = image "cells.png" width=170 pixelsize=0.15` (micrometres per pixel;
  `unit=nm|mm` for another unit), then `scalebar 20 on m` and `i = inset from=m
  region=620,400,240,180 zoom=1.5 right-of m gap=8`. A zoomed inset has fewer pixels per
  millimetre than its picture: the resolution check says when the source pixels are too few.
- **Depth with solid fills**: for a journal that asks for objects filled with solid colour,
  keep to `soft` (its depth is solid shapes: a rim shade and a highlight cut from the
  silhouette); `lit`, and `light=` on `default` (which draws every `soft` class `lit`), are
  gradients. Check the SVG for `gradient`.

The journals the table knows, each value read from the journal's own page (the `compose` note
names the page and the date; a blank is a value the page does not state, and `width=` in mm is
then asked for). Widths in mm; type and lines in pt at the printed size.

| `journal=` | single | 1.5 | double | depth | type | lines | line art | photographs | letters | read |
|---|---|---|---|---|---|---|---|---|---|---|
| `bioinformatics-advances` | 86 | | 178 | | | | 600 dpi | 350 dpi | A | 2026-09-29; the widths from the OUP LaTeX template (the page states none) |
| `bioinformatics` | 86 | | 178 | | | | 1200 dpi | 350 dpi | | 2026-09-28 |
| `nature` | 89 | 120 | 183 | 247 | 5 | 0.25 | | 300 dpi | a | 2026-09-29 (120 to 136 mm for a column and a half) |
| `nature-communications` | 88 | | 180 | | | 1 | 1200 dpi | 300 dpi | a | 2026-09-29 |
| `cell` | 85 | 114 | 174 | 200 | 6 | 0.5 | 1000 dpi | 300 dpi | A | 2026-09-29 |
| `plos` | 132 | | 190.5 | 222.3 | 8 | | 300 dpi | 300 dpi | (A) | 2026-09-29 (PLOS Computational Biology) |
| `elife` | | | | | | | 300 dpi | 300 dpi | | 2026-09-29 (10 cm at least, 20 cm for a full page) |
| `science` | 57 | 121 | 184 | | 5 | 0.5 | 300 dpi | 300 dpi | A | 2026-09-29 (1.5 = its two column width; 300 dpi at submission) |
| `pnas` | 90 | 110 | 180 | 220 | 6 | | 1000 dpi | 300 dpi | | 2026-09-29 (its small, medium and large figures) |

The `compose` note names the page each row was read from. For any other journal, `page
width=MM [height=MM] [minline= mindpi= maxheight=]` says the same things directly.

## PowerPoint: the figure as a slide to edit

`canvas_export format:"pptx" out:"fig.pptx"` writes the figure as one PowerPoint slide of its
printed size (a page's width in mm, else 96 units to the inch). Nothing in it is a picture of
the figure: a collaborator can move, recolour and retype everything.

- **Groups**: the whole figure is one group named by its title, carrying its alt text
  (PowerPoint's Alt Text; *Words* below); inside it every element (a leaf, an arrow, a callout,
  a strand) is a group named by its document path (`a.cycle.init.m`), a one-shape element is
  that shape; the elements inside a panel are grouped as the panel (`right.b`; `panel A` for an
  unnamed panel on a page), with the panel's own sentence as its alt text, unless that would
  change what is drawn over what (the reply says so). The file's description is the alt text too.
- **Shapes**: rectangles (rounded too), circles and ellipses are PowerPoint's own shapes; a
  straight line is a connector (drag its ends); every other outline is a custom shape with its
  Bézier curves (Edit Points works); an arrow is its shaft and its head, grouped (the head
  keeps LLVG's size). Fills, transparency, line widths, caps, joins, dashes,
  linear gradients and the drop shadow are PowerPoint's own; a radial gradient (the `lit`
  treatment) is a path gradient from its focal point, close to the SVG's.
- **Text** is live text: one text box per label, its runs (bold, italic, colour, a super or
  subscript as PowerPoint's own, which the application draws smaller), its lines as LLVG broke
  them, its alignment from the anchor, turned text turned. Each baseline lands where LLVG draws
  it (measured, not guessed). Liberation Sans is written as Arial, Liberation Serif as Times
  New Roman and Liberation Mono as Courier New (the same metrics, on every Office machine;
  Courier New looks lighter than Liberation Mono); `--keep-fonts` on the command line keeps the
  names.
- **Pictures** carry their own pixels (a sliced or letterboxed picture cropped as shown). What
  has no PowerPoint form (a mask, a clip that cuts its content, a pattern fill, a filter other
  than the drop shadow) becomes a picture of itself at 384 dpi, and the reply names each one.
- **Check it**: `check:true` opens the file with LibreOffice (headless, a private profile),
  draws its page and compares it with LLVG's drawing: the page size; how far each drawing's ink
  lies from the other's (the pass: 95 % within a point); the colours inside fills, away from
  edges and text (the pass: at most 5 % of those pixels over 40 of 255 apart); and every word
  read back. LibreOffice's page is kept beside the file as `.office.png`. The seven example
  figures agree within 0.5 pt (one pixel at 150 dpi) for 95 % of their ink, with 0.2 to 2.2 % of
  fill pixels off (the lit gradients' approximation); the same slide with its gradients drawn
  inside out fails at 7.7 %.
- **From the shell**: `llvg --build FILE.fig --out DIR --export pptx --check`, or any SVG with
  `llvg --pptx FILE.svg [--out F.pptx] [--width MM] [--check]`; `llvg --check-pptx F.pptx --svg
  FILE.svg [--width MM]` checks a file edited since, or made elsewhere, against its figure.

PowerPoint itself was not available to test: the file is checked against the ISO/IEC 29500
schemas and by LibreOffice. If PowerPoint shows a difference, report it with the file.
LibreOffice (26.2) reads the alt text of a shape but not of a group: it shows the file's
description, not the figure group's.

## Words: alt text, a legend, provenance

A figure document knows what it draws, so LLVG says it in words. `figure_describe` (from the
shell, `llvg --describe FILE.fig [--json] [--out F.md]`) returns:

- **`alt`**: the alt text the figure carries (the SVG's `<desc>`, the slide's figure group): the
  document's own `figure … alt="…"` when it gives one, else the draft below without its brackets.
- **`altDraft`**, panel by panel, for the journal's "Alt text:" line and for screen readers:
  "Five panels. Panel A, Expression: a bar chart of reads per gene by genotype (WT, KO and DKO)
  for Control and Drug; Control rises from 3.2 (WT) to 8.4 (DKO); Drug rises from 2.9 (WT) to 9.1
  (DKO); a bracket marks WT against DKO (***, p = 0.0002). Panel B, Micrograph: a picture [what
  the picture shows] with a 20 µm scale bar and an inset of the boxed region magnified 1.5 times.
  Panel C, Model: a diagram of Stress, eIF2α-P, ATF4 and Global translation; arrows from Stress
  to eIF2α-P and from eIF2α-P to ATF4; eIF2α-P inhibits Global translation. …" Charts are read
  from their values (how each series runs, the medians of boxes and violins, a heat map's
  extremes, brackets with their stars); cycles, sequences, callouts and arrows (forks, merges,
  `-|` as inhibits) by what they join. What only you can say is asked for in brackets.
- **`description`**: everything, element by element, every value, every relation (a long
  description for the supplement or a screen reader).
- **`legend`**: a draft in a journal's form, `**Figure [N].** Title.` and a sentence or two per
  panel, stating the conventions as drawn: bars and ± error bars ([SD or SEM], n = [n]); the
  quartiles (R's type 7), whiskers (Tukey, 1.5 IQR), points and means of box plots; a violin's
  kernel and bandwidth; histogram bins; log axes; heat map scales; a generated trace flagged as
  schematic, not data; scale bars and insets; the significance levels actually used ([test]);
  arrows ending in a bar as inhibition, other arrow styles as [meaning]. `placeholders` lists
  every bracket to fill.
- **`provenance`**: the generator, the document's SHA-256, and each file the build read (data,
  pictures) with its size and SHA-256.

`format:"markdown"` returns it all as one text and `out:` writes it. Put your own words in the
document (`figure … title="…" alt="…"`, `panel … alt="…"` for a panel's sentence); the draft
stays available beside them. The description follows the document: after imperative edits the
reply says so.

**The SVG says what it is.** A figure document's SVG opens with `<title>` (the title, else the
panels' titles) and `<desc>` (the alt text), the accessible name and description SVG 1.1 gives
an image, then `<metadata>`: Dublin Core, and the document itself with its SHA-256 and every
file it read, by the name the document gave (never a path of your machine), with its size and
SHA-256. There is no date: the same document gives the same bytes. `figure … provenance=hash`
keeps the checksums without the document's text (a document with private comments);
`provenance=none` writes no metadata (the title and the alt text stay). Renderers ignore all of
it: the pixels are the same. `llvg --source FIG.svg [--out F.fig]` prints the document back,
checked against its SHA-256; `--check` compares each file with the one of that name beside the
SVG (the same, DIFFERS, or missing). A saved SVG whose canvas other tools changed after the
build says so in its provenance (`llvg:edited`).

## Starting from a sketch or a published image

The picture the figure is drawn from (a hand sketch, photographed or scanned; a published figure)
is the document's **reference**. It is a camera lucida, not a layer: it never enters the figure,
its SVG or its exports.

1. **Read the picture first**: `reference_read file:"target.png"` (from the shell, `llvg
   --reference target.png --out seed.fig`). It returns the picture's size and resolution, its
   background and main colours with their shares, the words tesseract reads in it in lines top to
   bottom with their places, panel letters (A, B, … in sequence), the size of its labels as a font
   size in figure units, and a **seed document**: `figure W auto`, `reference "target.png"`, the
   type size as `style` lines, and the colours and labels as comments. To draw one panel of a
   figure, or to leave out the legend printed under it, give `region: [x, y, w, h]` (the
   picture's pixels; `region=x,y,w,h` in the document).
2. **Write the structure** from the seed: frames, leaves and relations by what the picture shows.
   Never measure positions off the picture or lay a grid over it: the document says what things
   are and how they relate, and the engine places them. The labels list is OCR: check each word
   against the picture (l for I, merged or split words; turned text is not read).
3. **Build**: with a reference, `figure_build` and `figure_patch` reply with a `reference` block
   and the image becomes the picture beside the figure (`show=side`, the default) or the picture
   ghosted under it with the regions boxed (`show=under`; `canvas_render_debug` ghosts it too):
   - `coverage`: the share of the picture's ink that has the figure's ink near it, and the other
     way, within 1 % of the picture's diagonal, after fitting the figure onto the picture (one
     scale and a shift, matched on the two drawings' edges);
   - `missing`: regions of the picture the figure lacks (where, and the picture's words there);
     `extra`: the figure's ink the picture lacks (where, and your elements there, by path);
   - `labels`: the picture's words (three letters or more) found in the figure's text, and those
     missing. A word is found when the figure has it; when it is the head or the tail of a figure
     word (OCR split one); when it is figure words run together, the last cut short (OCR merged
     them, or a sequence the figure writes in pieces round a marked base); or within one slip
     from four letters and two from eight, letters only: a label with a digit (ATF4, eIF4E)
     must match exactly, and "Phospho" is not "Phosphorylation";
   - `type`: the picture's labels over the figure's, measured on the words both show, with the
     change to make ("raise the text classes by about 16 %").
4. **Correct** with `figure_patch`: first what is missing (a label not found; a missing region
   whose words you have not drawn), then what is extra, then the proportions (the type advice,
   gaps). A missing region whose words the figure does have is a placement difference: move it
   when the placement carries meaning. `figure_compare` compares again on demand (another
   `file`, `show`, `out`).
5. **Stop** when the labels are all found and what remains missing is style, not content. A
   redraw in LLVG's shapes and spacing does not cover 100 %: a cold redraw of a published pathway
   figure (WIREs RNA 2018, Fig. 2) covered 94.5 % of its ink with all 54 of its labels found.

The picture's name and SHA-256 go to the provenance (role `reference`), and the draft legend adds
"Redrawn from [source], [licence]." A published figure keeps its rights: cite it, and check its
licence before publishing a redraw. OCR needs tesseract (`llvg --doctor`); a picture is read once
(its words are kept by checksum), a comparison then adds about a second to a full figure's
build (half of it with `ocr=off`, which skips the labels and the type).

## Charts (data panels)

A chart is a leaf like any other: it sits in a lane, column or row, sizes
itself round a **plot area of `w` × `h`** (default 150 × 110), draws exact
geometry (rectangles, polylines, circles; no traced contours), keeps every
label as text, takes its colours from the style sheet and gives every datum a
port. Its series are the indented lines under it:

```
style series.cnn    fill=#3fd0d4          // a series' class is series.<name>; unstyled series
style series.resnet fill=#1f78d1          // take a colour-blind-safe palette (Okabe and Ito)
row gap=24 align=top:
  c = chart track=left w=160 h=110 x=1,2,3,4 xtitle="Signal length (s)" ytitle="Accuracy (%)" ymax=100 ystep=20:
    bars cnn y=77,77,84,88 label="CNN"            // several bars series: grouped side by side
    bars resnet y=80,85,87,89 err=2,1,1,1 label="ResNet"
    sig 1 4 p=0.0003                              // a significance bracket: *** from the p value
  m = chart track=right w=180 h=100 data="meta.csv" xtitle="Position (nt)" ytitle="Reads" grid:
    line wt x=pos y=wt markers                    // with data=, x= y= values= err= by= name columns
    line ko x=pos y=ko
  b = chart w=150 h=100 x=WT,KO ylog ytitle="Reads per gene":
    box n values=120,340,560,1500,2400,3100 by=WT,WT,WT,KO,KO,KO points   // a box per category
    sig WT KO p=0.01
  h = chart w=160 h=100 x="0 h","2 h","6 h" ztitle="log2 FC":
    heat fc values=0.1,0.8,2.5,-0.2,-1.4,-2.8 rows=ATF4,DDIT3 scale=diverging labels
lg = legend c title="Model" dir=row               // swatches in the series' colours; before or
                                                  // after its chart; only=cnn keeps cnn's colour
callout "Peak" "the initiation peak" on m.wt8     // a datum's port: series name + index (1-based);
                                                  // the bubble sits at that datum (a port that does
                                                  // not exist is an error)
```

- **Chart keys**: `w= h=` (the plot area), `x=a,b,c` (categories along x: bars, boxes and
  violins need them; quote a label that starts with a digit: `"0 h"`), `xtitle= ytitle=` (`\n`
  breaks a title), `ymin= ymax= ystep= yticks=1,2,5` and the same for x (a numeric x),
  **`xlog` `ylog`** (a log axis: its ticks are the decades, with 2 and 5 within them when the span
  is short and minor ticks otherwise, written as numbers up to 10^±4 and as powers beyond; values
  are above 0; bars rise from the axis's floor; `ystep=` has no meaning there), `xrot=45`
  (category labels turned, 0…90; the chart grows to hold them), `stack` (bars stacked), `grid` (y
  grid lines), `frame=axes|box|none`, `noxaxis noyaxis`, `groupwidth=0.8`, `data="file.csv|tsv"`
  (a header row; the series name its columns), `ztitle=` and `nozaxis` (a heat map's colour bar),
  **`track=NAME`** (charts on a track share their left and bottom margins, so their plot areas
  line up in a column or a row; use it for every panel grid of charts).
- **Series** (`KIND NAME [label= class=] …`): `bars NAME y=…` (in category order; `err=`),
  `line NAME [x=…] y=… [markers err=]`, `points NAME x= y= [r= err=]`, `area NAME x= y=`,
  `hist NAME values=… [bins= density]`, `density NAME values=… [bw=]` (a Gaussian kernel
  estimate, filled), `trace NAME y=…` or `trace NAME walk=240 seed=7 amp=0.8` (a seeded random
  walk: the squiggle of a method figure). Everything is clipped to the plot area; a range the
  document gives wins over the data's, and what it cuts (values, error bars) is warned.
- **Distributions**: `box NAME values=… [by=…] [whiskers=tukey|minmax] [points] [mean] [width=]`
  draws the quartiles (R's type 7), the median, whiskers to the last value within 1.5 IQR
  (`tukey`, the rest as open circles) or to the extremes (`minmax`); `points` scatters every
  value over it (a fixed jitter), `mean` marks the mean with a diamond. `violin NAME values=…
  [by=…] [bw=] [inner=box|none] [points]` mirrors a kernel density trimmed to the data's range,
  with a thin box and the median dot inside. On a chart with categories, `by=` names each
  value's category (`by=WT,WT,KO,KO`, or a column of `data=`), and several such series stand
  side by side in each category like grouped bars; with no `x=`, each box or violin is a
  category of its own, labelled by its `label=`. A group needs at least two values. On a log
  axis the density is estimated in log space.
- **Significance brackets**: `sig A B p=0.003` in the chart's block draws a bracket between two
  categories (`WT KO`) or two data (`ctrl2 drug2`: two bars of one category) with stars from the
  p value (`*` below 0.05, `**` 0.01, `***` 0.001, `****` 0.0001, else `ns`); `show=p` writes the
  value (`p = 0.003`, `p < 0.0001`); `text="n = 6"` a label of your own. Brackets stand above
  everything under their span and stack (the narrow first, a wide one over them). The y axis
  grows to make room, unless `ymax=` or `yticks=` fixes it (then they stand above the plot,
  warned) or the stack would take over three fifths of the plot (then they stand above it and
  the warning asks for more `h=`). Each is a port: `sig1`, `sig2` … in document order.
- **Heat maps**: `heat NAME values=… rows=a,b,c [scale=viridis|greys|blues|diverging] [zmin=
  zmax=] [centre=0] [labels] [reverse]` is a chart of its own: the chart's `x=` are the columns,
  `rows=` the rows, `values=` runs row by row. From a wide table, `heat NAME data="m.csv"
  rows=gene` takes the label column and every other column (or the chart's `x=`, in that order).
  A colour bar with its ticks stands to the right (`ztitle=` names it, `nozaxis` drops it);
  `diverging` (blue, white, red) is centred at `centre=` (0), the white kept at the centre when
  `zmin=` and `zmax=` are not symmetric about it (the two halves map to the two halves of the
  scale, the colour bar alike); `labels` writes each value in its cell, white on dark cells
  (cells too small for their label are warned, and the draft legend says so); values past
  `zmin= zmax=` take the end colour and are warned.
  Ports: `NAME1_2` (row 1, column 2) and `scale`. A heat map takes no legend and no other series.
- **A chart with categories** (`x=a,b,c`) takes `bars`, `box`, `violin`, and `line`, `points`,
  `area` with one `y` per category (no `x=`), drawn at the categories' centres; `hist`, `density`
  and `trace` run along a numeric x axis: give them a chart of their own. Values are finite,
  within ±1e15 (a CSV cell that is not says which row; inline numbers are read to ±1e7), and a
  `line`, `points` or `area` series draws at most 200 000 points (downsample, or draw a `hist` or
  `density`). CSV files may open with a byte-order mark and may separate by `;` (a European
  spreadsheet's export); a header that names a column twice is refused. Category labels that
  run into each other are warned (turn them with `xrot=`, or widen the chart); `bw=` is positive.
- **Legends**: `lg = legend CHART [title= dir=row|column only=a,b]`: a swatch and label per
  series in the colour it has in its chart. `CHART` is found as any name is: from the legend's
  frame outward, so a legend in a panel reads that panel's chart; two charts it could mean are
  an error: name one by its path (`legend p1.c`).
- **Ports**: `plot` (centre), `plottop`, `xaxis`, `yaxis`, `origin`; per datum `NAME1…` (bars at
  the top of the bar, points and lines at the point, a box or violin at the top of its group's
  values); a line, trace, density or hist also answers its bare series name. Callouts and arrows
  reach data through them.
- **Style**: `series.NAME` (fill, `strokeWidth` for lines, `opacity`, `treatment=outline` for
  outlined bars), `chart.axis`, `chart.grid`, `chart.sig` (the brackets' lines), `label.tick`,
  `label.axis`, `label.legend`, `label.sig` (the stars), `label.cell` (a heat map's cell values).
- A plot LLVG does not draw: make it with matplotlib as SVG and place it with
  `image "plot.svg" width=…`; its text stays text.

## Text: markup, fonts, anchors

- **Markup** in every string of a document and a form: `**bold**`, `*italic*`, `^{sup}`,
  `_{sub}`, `{#e6007e:coloured}` (markup allowed inside: `{#e6007e:**A**}`), `\n` a line break,
  `\*` a literal star; an unmatched `*` stays a star. A class's own weight and slant hold:
  `**x**` inside a bold class stays bold. Spaces round a styled run are kept.
- **Fonts**: the figure's font is `figure … font="Liberation Sans"`; a text class can take its
  own: `style label.seq fontFamily="Liberation Mono"` (sequences in columns), `"Liberation
  Serif"` (site letters). `fc-list : family` shows what is installed; a missing family falls
  back to the default.
- **Anchors**: text is placed by its **vertical middle** (the house rule `dominant-baseline:
  middle`): form `text "…" at (x, y)` puts the middle of the line at y, not its baseline; a
  block of several lines is centred on y. `anchor start|middle|end` sets the horizontal side.
- A `text` leaf has only the nine box anchors as ports (`n s e w c ne nw se sw`); a `node` has
  `left right top bottom`. Do not name a form's own port like an anchor (`c`, `n`, `ne` …).

## Writing forms (the visual grammar)

A form document is one statement per line (`//` comments; `;` also
separates). Coordinates are the document's own (centre your object on
(0, 0)); the component is sized to fit automatically.

```
// an illustrated cap-binding factor
param label = "eIF4E" "label text"
cup  = carve(6, ellipse(0,0,44,34), circle(16,-18,19))   // a body with a pocket bitten out
draw cup as factor                                      // inked by the style sheet
draw circle(16,-18,11) as cap                           // the cap sits in the pocket
text "${label}" at (-8,10) as label.part
port cap at (16,-18) facing up
port body at centroid(cup)
```

Statements:
- `param NAME = DEFAULT "doc"`: number, `"text"`, `true/false` or `#colour`;
  refer to it as `$NAME` (and `${NAME}` inside strings and `with` values).
  **Reserved names**: a param `scale` scales the geometry (strokes and text
  keep their size); a param `layer` selects the statements marked `layer NAME`
  (a form that marks none reads it as an ordinary parameter, and the build says
  so: better to call it something else); a port `tip` is a callout's tail (the
  lint takes a form with it for a callout; the build warns); the box anchors
  (n s e w c ne nw se sw) are refused as port names.
- `NAME = FIELD`: a named **part** (no dots in names).
- `draw FIELD [as CLASS] [with key=value …] [layer L] [when COND]`: `with`
  overrides the class for this draw (`fill=lighten(@ribosome,0.3)`,
  `treatment=ghost`, `dash="4,3"` or `dash=4 3`; an unquoted comma separates
  pairs): any style key, the treatment included, and the draw keeps its class
  name (`draw wave(…) as chromatin with treatment=line width=2.8` draws one
  stretch of a helix class as a plain linker). Draws stack in order (later on top).
- `text "…" at POINT [as CLASS] [anchor start|middle|end] [size N] [when COND]`
  Rich markup: `**bold**`, `*italic*`, `^{sup}`, `_{sub}`.
- `port NAME at POINT [facing up|down|left|right|out|in|DEG]`: `surface()` /
  `hit()` ports face outward by default. Do not use box-anchor names
  (n s e w c ne nw se sw).

Fields: `circle(cx,cy,r)`, `ellipse(cx,cy,rx,ry)`, `box(cx,cy,w,h,r)`,
`rect(x,y,w,h,r)`, `capsule(x1,y1,x2,y2,r)` (a rounded segment: arms,
stalks), `polygon(x1,y1,x2,y2,…)` (where a shape takes coordinates, a point
does too: `capsule(along(o, 0.3), along(o, 0.35), 2)`, `box(centre(p), 20, 10)`,
`polygon(p1, p2, p3)`), `halfplane(x,y,nx,ny)` (only inside
`clip`/`inter`/`sub`), `path("d")` (any closed SVG path), `shape("blob",
rx=40, ry=30, …)` (any `shape_list` generator).
Operators: `blend(k, a, b, …)` = union with fillet radius k (the soft joins
of illustration; k ≈ 10 to 20 % of the parts' size), `carve(k, a, b, …)` = a
minus the rest with fillet k (notches, pockets, clefts), `clip(k, a, b)` =
intersection (sites and windows *inside* a body; no clipPath needed);
`union`/`sub`/`inter` are the hard versions. `offset(a, d)` grows (+) or
shrinks (−); `shell(a, w)` = an outline band (rings, loops);
`move(a, dx, dy)`, `rotate(a, deg)`, `scale(a, s)` (about the part's centre
unless cx, cy given); `mirror(a, x=0)` adds the reflection (symmetric
shapes: write one half); `array(a, n, dx, dy)`, `radial(a, n, cx, cy)`
(repeats, e.g. a hexameric ring); `wobble(a, amp)` (organic outline).
Points: `(x, y)`, `centre(p)`, `centroid(p)`, `top/bottom/left/right(p)`,
`surface(p, deg)` (the outermost boundary point in that direction from the
part's centre), `hit(p, x, y, deg)` (first boundary crossing along a ray),
and `POINT + (dx, dy)`. Numbers: `+ − * /`, `sin cos tan` (degrees), `sqrt
abs min max clamp floor round`, `pi`; conditions `== != < <= > >= and or not`
(strings compare with `==`; `not $a == "x"` negates the comparison, `!` binds
tighter). **Angles: 0 = right, 90 = down, −90 = up.** Outside strings the
grammar is ASCII (a typographic minus and curly quotes are accepted); strings
may hold any text. Limits: a form up to 8000 units across (draw at figure
scale; scale the placement), numbers within ±1e7, and a cost budget that
stops runaway repetition with a message.

Layers: statements without `layer` belong to `back`; building with
`layer:"front"` keeps only `front` items (threading, see step 4).

Every new form component also answers **surface ports** on demand:
`part@deg` (a named part) or `@deg` (the whole drawn form) → the outer
boundary point in that direction with the outward normal as its facing. Use
them anywhere a port goes: `scene_attach … toPort:"lsu@-60" gap:40`.

How to work: `form_build` (inline PNG + a JSON report of parts, draws, ports,
segments) until it looks right (errors come with line and column); then
`component_add_form` (a new id is sized and remembered for restyle) or
`recipe_define {name, summary, grammar}` to reuse it with parameters. Start
from a vocabulary document (`recipe_list recipe:ribosome source:true`) rather
than a blank page.

## Strands

A strand is a **spine** drawn with its class's **brush**:

| class | brush | for |
|---|---|---|
| `mrna` | comb (backbone + nucleotide ticks) | messenger RNA |
| `codon.1…4` | comb ticks only, coloured | codons / bases over an mRNA (same tick positions) |
| `polya` | beads | poly(A) tails, bead chains |
| `dna` | helix (two strands, rungs, alternating over/under; `accent` = the second strand's colour) | DNA |
| `peptide`, `peptide.1…5` | ribbon (round ends) | polypeptides, coloured segments |
| `membrane` | bilayer (heads + inward tails) | membranes, organelle outlines |
| `flow`, `flow.proposed` | arrow (head at `ends` end/start/both) | flow and cycle arrows (dashed: proposed) |
| `link`, `strand` | dashed / plain line | bridges, generic lines |

Brush keys for `style_set` / `with` / `style:{}`: `width`, `tick`, `spacing`,
`tickWidth`, `bead`, `gap`, `period`, `head`, `ends`, `side`
(left | right | both), `accent` (second colour), `dash`, `fill`.
**The bilayer** (`membrane`, or any class with `treatment=bilayer`): `gap` is how far
each row of heads lies from the line (half the thickness), `bead` the head radius,
`tick` the tail length, `spacing` the step between pairs of heads (a wider step
opens gaps between heads, which keeps a membrane round a whole figure light),
`strokeWidth` the heads' outline, `tickWidth` the tails' width, `accent` their
colour. `width` does not size it (the build says so).

**In a form document** a strand is a value: `spline(p1, p2, …)`,
`polyline(…)`, `arc(cx, cy, r, a0, a1)`, `wave(p1, p2, amp[, wavelength])`,
`curve("d")`, `outline(part)` (a shape's edge, closed), `span(s, t0, t1)`,
`offset(s, d)` (parallel, + = left of travel), `reverse(s)`, `move/rotate/
scale(s, …)`, `length(s)`; points `along(s, t)`; `tube(s, r)` makes a body.
`outline(part)` starts at the shape's topmost point (the left end of a flat or
sampled top) and runs anticlockwise on screen, leftwards first; its t is the
fraction of the edge's length, not of an angle (on an ellipse equal steps of t
are not equal angles: place gaps by computing t). `span(s, t0, t1)` on a closed
strand runs through the seam when t0 > t1, or with t1 up to t0 + 1 (`span(o,
0.9, 0.1)` is the stretch across the top); on an open strand t0 < t1.
`draw s as mrna`; `draw span(m, 0.45, 0.5) as codon.1` recolours those ticks;
`draw shape as membrane` brushes a shape's outline; `text "…" along s rise N`;
`port p at along(m, 0.3)` faces the strand's left (up for a strand running
right); a named strand `m` also answers `m@t` ports. The **left** of a strand
is "up" when it runs left → right.

**In the scene**, `scene_strand` routes a strand through waypoints
(`from`, `via` […], `to`: "node.port" | "node" | [x, y] | a port plus an offset
`{"at": "node.port", "dx": 40, "dy": 0}` to extend a strand past a port without
copying numbers):
- `route`: `smooth` (default; leaves and arrives along directed ports),
  `straight`, `curved` (`bow` > 0 bends right of travel, < 0 left; for a
  clockwise cycle negative bows sweep outside), `free` (A* through free
  space), `auto` (best of straight, both bows and free).
- `avoid:true` nudges the route out of other elements' ink (`clear` units);
  obstacles are elements at or above the ends' z (not backgrounds, connectors,
  or the ends).
- `trimToInk` (default true) stops at the end elements' ink.
- **Depth**: `under:[ids]` hides the stretches under those elements (a strand
  passing behind a body); a strand at higher z crossing another opens a
  knockout gap in the lower one; with the layered ribosome, z-order does the
  threading and the window shows the strand.
- `ranges`: `[{at: "RS.psite", length: 13, class: "codon.3"},
  {t0: 0.87, t1: 1, class: "polya", replace: true}]`: codons under the sites
  and a poly(A) tail on one strand.
- Ports: `start`, `end`, and `@t` (0…1 along, facing its left); stand a
  `mark` on an mRNA with `scene_attach … toPort:"@0.66" rotate:true`.
- It re-tracks when its ends, vias or under elements move, and restyles with
  `style_set` / `set_theme`.

## The style sheet

Classes are dot paths; each inherits from its prefixes and from `default`, so
`ribosome.site.active` → `ribosome.site` → `ribosome` → `default`. House
classes include: `protein`, `ribosome` (+ `.site`, `.site.active`, `.cavity`,
`.mito`), `factor` (+ `.gtpase`, `.reader`, `.release`), `gtp`, `cap`, `rna`,
`trna`, `aa`, `stalk`, `mod` (+ `.m6A`, `.psi`, `.rRNA`, `.tRNA`, `.reader`,
`.mito`), `nt.1…4` (base ticks), `proposed`, `zone`, and text classes
`label`, `label.title`, `label.part`, `label.site`, `label.small`,
`label.tiny`, `label.badge`, `label.onfill`. `style_get` lists them;
`style_get class:<name>` shows one resolved, with its chain.

Treatments: `flat` (fill), `outline` (fill + outline in the fill's own hue),
`soft` (outline + a rim shade and a highlight carved from the silhouette:
the illustrated look), `lit` (one radial gradient derived from the fill,
lighter where the light falls, darker at the far edge, plus the outline:
the shaded, three-dimensional look), `line`, `hatch` (for greyscale print),
`ghost` (translucent + dashed: proposed / emerging), `none`.
**Light**: `style default light=-135` (degrees the light comes from; −135 =
upper left) draws every `soft` class `lit`, one light for the whole figure;
`light=off` on a class keeps it soft; `shine` and `shade` (0…1) set how much
lighter and darker it gets. Gradients are SVG 1.1 paint servers; all three
renderers draw them the same.
Colours: `#rrggbb`, basic names (`red`, `teal`, `grey`…), `none`,
`token:<palette>` (`token:machinery`, `token:clsM6A` …),
`class:<m6A|psi|rRNA|tRNA|reader|mito>`, `@<class>` (that class's fill; a
misspelt class is an error; in a document's style line it may be bare,
`fill=@ink`, or quoted), `lighten(c,t)`, `darken(c,t)`, `mix(a,b,t)`,
`alpha(c,a)` with t within 0…1.

`style_set {rules: {ribosome: {fill: "#7d93ad"}, "factor.gtpase":
{treatment: "hatch"}}}` recolours the ribosome (its sites follow, because
they are defined relative to it) and rebuilds every form and grammar-recipe
component in place (same frame, placements and connectors untouched; a form
you have since drawn into is left as it is and reported). Rules in one call
may refer to each other; a rule that does not resolve is rejected with the
reason, and a call where nothing applies changes nothing. Everything the
sheet emits is plain paths (no filters, clipPaths or gradients), so all three
renderers agree.

## Style keys (all of them)

| key | what | for |
|---|---|---|
| `treatment` | flat · outline · soft · lit · line · hatch · ghost · none (shapes); comb · beads · ribbon · bilayer · helix · arrow · line (strands) | every class |
| `fill` · `stroke` | colour expressions (`#hex`, `token:…`, `@class`, `lighten(c,t)` …); `stroke` "" = the fill darkened by `ink` | shapes, strands |
| `strokeWidth` · `dash` · `opacity` | outline width; dash array (`4,3`, `none`); fill opacity 0…1 | shapes, zones, series |
| `ink` · `rim` · `highlight` · `highlightOpacity` | outline darkening; soft rim; soft highlight | soft / outline |
| `light` · `shine` · `shade` | a figure-wide light (`style default light=-135`), how much lighter / darker | lit |
| `hatchAngle` · `hatchGap` | hatch lines | hatch |
| `fontSize` · `fontWeight` · `fontStyle` · `fontFamily` · `textColor` | type | text classes (`label.*`) |
| `width` · `head` · `ends` · `endCap` · `startCap` | a strand's width; an arrowhead's length; which ends have heads; what each end is (head · tee · dot · none) | strands, arrows |
| `tick` · `spacing` · `tickWidth` · `side` · `accent` | comb ticks (mRNA), their spacing, width, side; a second colour | comb, helix, bilayer |
| `bead` · `gap` · `period` | a bead's or a bilayer head's radius; the bilayer's half thickness (to its heads), the helix's gap; the helix period | beads, bilayer, helix |

`style_get class:NAME` shows a class resolved with its chain; an unknown key is refused with
the list above.

## The grammar vocabulary

| recipe | what | ports |
|---|---|---|
| `ribosome` | RS: LSU top, SSU below, E-P-A sites left→right, decoding window; `layer` back/front, `active` site, `names`, `cls` (e.g. `ribosome.mito`) | esite psite asite (up), channel, mrna5/mrna3, exit (up), lsu, ssu, top, bottom |
| `lsu` / `ssu` | free subunits (recycling) | exit/top/face/body; ssu: top/face/mrna5/mrna3/body |
| `eif4e` | cup holding the m⁷G cap | cap (up), body |
| `helicase` | eIF4A-style open jaw; `facing`, `open` | mouth, body |
| `gtpase` | kidney with a pocket + bound nucleotide (eEF1A, eEF2, eRF3, IF2mt…) | dock (pocket, left), gtp, body |
| `trna_glyph` | cloverleaf line glyph, coloured anticodon, amino-acid bead | anticodon (down), aa (up), body |
| `protein` | oval + lobe, optional `wobble` outline | body, top/bottom/left/right |
| `mark` | modification head on a stalk; `shape` disc/diamond/square/triangle (reads in greyscale) | base (down), head (up) |
| `mrna` | mRNA 5′ → 3′ left to right (Rule B): comb strand, cap, start/stop codons, poly(A); `length`, `amp`, `start`, `stop` | end5, cap, utr5, start, cds, stop, utr3, tail, end3 (facing up); m@t |
| `dna` | double helix along a gentle curve | end5, mid, end3; d@t |
| `membrane` | lipid bilayer along a gentle curve | left, mid, right; m@t |
| `peptide` | coloured ribbon rising from its start (dock `start` on a ribosome's `exit`) | start (down), end (up); p@t |

## Reading `canvas_lint`

Findings carry `severity`, `kind`, `subject`, `detail` and, where useful, a
canvas-space `bbox` (also drawn in red by `canvas_render_debug`).

- **error** (always fix): `off-canvas`, `dangling-connector`, `dangling-strand`,
  `dangling-port` (a port the connector or strand runs to no longer exists:
  a `replace` dropped it), `dangling-callout` (its target was removed).
- **warn** (judge): `overlap` (ink actually meets; in a figure document the
  contacts it declares are reported as `expected-contact` info instead; in an
  imperative scene docking, threading and a mark on its strand show up here),
  `cvd-ambiguous` (two large fills, rectangles and paths alike (an area, a
  violin, a density), that differ to normal vision but read alike to a
  protanope, deuteranope or tritanope, simulated with the Machado 2009 model:
  take colours from the Okabe and Ito palette, which series use unless styled,
  or separate the two by lightness, hatch or outline),
  `line-too-thin`, `image-resolution` and `page-too-tall` (with a page frame only: lines thinner,
  photographs coarser and a figure taller than the journal, or the page's own `minline= mindpi=
  maxheight=`, allow at the printed size),
  `hidden` (an element lies entirely under another drawn above it),
  `text-collision` (a text pinned in a form, met by that form's ink away from the pin; a text
  lying on a form drawn below it, met by the form's drawn lines, small or thin shapes or dark
  edges, never its tints), `text-too-small` (points at `printWidthMm` below `minPt`:
  the document's `print=` and `minpt=`, else 170 and 6), `connector-crosses` (the route meets
  an element's ink, not only its box: an outline frame's inside is empty, a region holding both
  ends is a backdrop, a word is crossed at its box), `empty-component`, and the three stale
  kinds: `stale-connector` (drawn to where an element's port used to be),
  `stale-zone` (no longer fitted round a member that moved, resized or went)
  and `stale-callout` (pointing at where its target was). Moves, replacements
  and restyles re-track all three themselves; these appear after
  `instance_update … retrack:false` or other hand edits, and `scene_retrack`
  fixes them. Nothing may follow itself: a zone cannot hold a callout that
  points at the zone, a strand that ends on it, or a zone that holds it (the
  tool refuses and names the chain).
- **info** (hints): `expected-contact` (a contact the document declared, with
  its line), `text-overflow`, `unconnected-callout`, `greyscale-ambiguous` (use
  `hatch` or a mark `shape` to separate classes).

`maxPerKind` caps each kind (default 25); toggle groups with
`text` / `overlaps` / `connectors` / `colours`.

## The 64 tools

Figure documents: `figure_build`, `figure_patch`, `figure_dump`, `figure_describe`; from a picture:
`reference_read`, `figure_compare`.

Fonts, theme & style: `set_font`, `get_font`, `set_theme`, `get_theme`,
`style_set`, `style_get`.

Forms & recipes: `form_build`, `component_add_form`, `recipe_list`
(`source:true`), `recipe_build`, `recipe_define` (`grammar` or a JSON `spec`),
`shape_list`, `shape_build`, `path_boolean`, `asset_search`, `asset_place`,
`label_measure`.

Canvas: `canvas_create`, `canvas_place`, `canvas_render`,
`canvas_render_selection`, `canvas_render_debug`, `canvas_lint`,
`canvas_save_svg`, `canvas_export`, `canvas_credits`.

Components: `component_create`, `component_add_text`, `component_add_label`,
`component_add_text_on_path`, `component_add_rect`, `component_add_circle`,
`component_add_ellipse`, `component_add_line`, `component_add_path`,
`component_add_image`, `component_add_shape`, `component_render`,
`component_bbox`, `component_shadow`, `component_port` (`facing`),
`component_remove`.

Scene: `scene_attach`, `scene_strand`, `field_query`, `scene_node`, `scene_arrange`, `scene_layout`,
`scene_connect`, `scene_zone`, `scene_annotate`, `scene_annotate_all`,
`scene_group` (members keep facings and surface ports as
`<member>.<port>`), `scene_describe`, `scene_retrack`, `port_query` (reports
facings), `instance_update`, `instance_remove`.

## Conventions that matter

- **Document first.** Write the figure as a document and patch it; reach for the
  imperative tools only for what a document cannot say (and fold lasting changes
  back into the document; a rebuild discards the rest).
- **Coordinates are SVG user units** (≈ px at scale 1). Y grows downward.
  Angles everywhere: degrees, 0 = right, 90 = down, −90 = up (12 o'clock),
  clockwise positive. Placement rotation is about the component's (unscaled)
  box centre.
- **Ports over coordinates; frames over ports.** Dock with `scene_attach`,
  pin with `scene_node`, query with `port_query`. `rotate:true` turns the
  docked part to face its target; leave it off for parts that carry text.
- **Forms over curves.** Write a form (fields + fillets) instead of typing a
  `d`; `shape_build` + `path_boolean` remain for simple geometric outlines.
- **One style sheet.** Choose the look per class, not per object; use
  `with` only for the exception.
- **Text stays editable**: never request outlining; rich runs are supported;
  do not use SVG `textPath` (librsvg does not draw it;
  `component_add_text_on_path` is the portable form).
- **Callouts by class**: border, title and leader take the class accent.
- **Licences.** Prefer `safe` assets; `attribution` needs the credit line in
  the legend (`canvas_credits`).
- **Measure, then look.** `canvas_lint` and `canvas_render_debug` after any
  non-trivial placement; `canvas_render dpi:192` doubles the pixels to inspect
  detail (dpi 12…1200; a preview stays within 64 megapixels and says when it
  lowered the dpi). Previews render in-process through librsvg (tens of
  milliseconds); `backend:"resvg"` asks the second engine for a cross-check.
  A `figure_build` takes well under a second for a full figure, and a
  `figure_patch` less: iterate freely. To change a placed form, `component_add_form … replace:true`
  rebuilds it in place (placements and connectors kept; ports its new document
  no longer declares are dropped, ports added with `component_port` stay).
- **Z-order** is the draw order (low z behind; equal z keeps document order). Backgrounds at
  negative z (nested panels above the panel round them); connectors default to z 50.
- **Renders are opaque** for figure documents (a white page unless `background=`); an imperative
  canvas (`canvas_create`) stays transparent.

## Output locations

File-writing tools (`canvas_save_svg`, `canvas_export`, the `*_render*` tools)
take explicit `out` paths: write them into the user's figure project
directory, not into the LLVG install. Server logs go to `<tmp>/llvg_mcp.log`;
its banner states the running version (check it when tools look missing).

## Activation

The server is the binary `bin/llvg --mcp` in the LLVG install directory
(stdio JSON-RPC; the installer picks the build this CPU can run). It is
registered at **user scope** as `llvg`, so any session in any directory can use
it, and it sends a short orientation (MCP `instructions`) to a session that has
not loaded this skill. If the tools are missing, run the installer from the
install directory (it registers the server, copies this skill and checks the
machine; run it with `bash`, since a sync client may strip execute bits):

```
bash <install directory>/install.sh
```

(A release unpacks to a directory of your choice; `install.sh` prints the path
it registers.)

then restart the session. A running session keeps the server it started with;
after a redeploy, restart to pick up the new binary. `bin/llvg --doctor`
reports what is installed; `bin/llvg --build FILE.fig --out DIR` builds a
document from the shell. See `README.md` in the install dir for the runtime
requirements, the build and deploy contract, and troubleshooting.

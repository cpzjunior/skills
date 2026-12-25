# Drawing C4 views as draw.io files

A `.drawio` file is uncompressed XML. These templates use the styles of draw.io's own C4
shape library (`Sidebar-C4.js` in the jgraph/drawio repository, checked on 2026-12-23), so
the shapes behave like the ones a person drags from the C4 palette: double-click edits the
name, type, technology and description.

## Skeleton

```xml
<mxfile>
  <diagram id="context" name="System context">
    <mxGraphModel grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1"
                  fold="1" page="1" pageScale="1" pageWidth="1169" pageHeight="827"
                  math="0" shadow="0">
      <root>
        <mxCell id="0" />
        <mxCell id="1" parent="0" />
        <!-- elements, each with parent="1" -->
      </root>
    </mxGraphModel>
  </diagram>
</mxfile>
```

One `<diagram>` per view. Several views can share one file as separate pages.

## Elements

Each element is an `<object>` that holds the C4 fields and wraps an `<mxCell>`. Escape the
HTML label inside the attribute (`&lt;`, `&gt;`, `&quot;`). The `%c4Name%` placeholders are
filled by draw.io from the object's attributes, so change the attributes, not the label.

Shared label for people and systems (draw.io's own label closes only one of the two `font`
tags; this version closes both):

```
&lt;font style=&quot;font-size: 16px&quot;&gt;&lt;b&gt;%c4Name%&lt;/b&gt;&lt;/font&gt;&lt;div&gt;[%c4Type%]&lt;/div&gt;&lt;br&gt;&lt;div&gt;&lt;font style=&quot;font-size: 11px&quot;&gt;&lt;font color=&quot;#cccccc&quot;&gt;%c4Description%&lt;/font&gt;&lt;/font&gt;&lt;/div&gt;
```

Containers use `[%c4Type%: %c4Technology%]` on the second line and `#E6E6E6` for the
description color.

| Element | Size | `c4Type` | Style |
|---|---|---|---|
| Person | 200x180 | `Person` | `html=1;fontSize=11;dashed=0;whiteSpace=wrap;fillColor=#083F75;strokeColor=#06315C;fontColor=#ffffff;shape=mxgraph.c4.person2;align=center;metaEdit=1;points=[[0.5,0,0],[1,0.5,0],[1,0.75,0],[0.75,1,0],[0.5,1,0],[0.25,1,0],[0,0.75,0],[0,0.5,0]];resizable=0;` |
| External person | 200x180 | `Person` | Same as person with `fillColor=#6C6477;strokeColor=#4D4D4D;` |
| Software system (in scope) | 240x120 | `Software System` | `rounded=1;whiteSpace=wrap;html=1;labelBackgroundColor=none;fillColor=#1061B0;fontColor=#ffffff;align=center;arcSize=10;strokeColor=#0D5091;metaEdit=1;resizable=0;roundedPerimeter=1;` + POINTS |
| External system | 240x120 | `Software System` | Same as software system with `fillColor=#8C8496;strokeColor=#736782;` |
| Container | 240x120 | `Container` | `rounded=1;whiteSpace=wrap;html=1;fontSize=11;labelBackgroundColor=none;fillColor=#23A2D9;fontColor=#ffffff;align=center;arcSize=10;strokeColor=#0E7DAD;metaEdit=1;resizable=0;roundedPerimeter=1;` + POINTS |
| Database container | 240x120 | `Container` | `shape=cylinder3;size=15;whiteSpace=wrap;html=1;boundedLbl=1;rounded=0;labelBackgroundColor=none;fillColor=#23A2D9;fontSize=12;fontColor=#ffffff;align=center;strokeColor=#0E7DAD;metaEdit=1;points=[[0.5,0,0],[1,0.25,0],[1,0.5,0],[1,0.75,0],[0.5,1,0],[0,0.75,0],[0,0.5,0],[0,0.25,0]];resizable=0;` |
| System boundary | fits its children | `SystemScopeBoundary` | `rounded=1;fontSize=11;whiteSpace=wrap;html=1;dashed=1;arcSize=20;fillColor=none;strokeColor=#666666;fontColor=#333333;labelBackgroundColor=none;align=left;verticalAlign=bottom;labelBorderColor=none;spacingTop=0;spacing=10;dashPattern=8 4;metaEdit=1;rotatable=0;perimeter=rectanglePerimeter;noLabel=0;labelPadding=0;allowArrows=0;connectable=0;expand=0;recursiveResize=0;editable=1;pointerEvents=0;absoluteArcSize=1;` + POINTS |

POINTS is `points=[[0.25,0,0],[0.5,0,0],[0.75,0,0],[1,0.25,0],[1,0.5,0],[1,0.75,0],[0.75,1,0],[0.5,1,0],[0.25,1,0],[0,0.75,0],[0,0.5,0],[0,0.25,0]];`

The boundary has `c4Application="Software System"` instead of a description, and the label
`&lt;font style=&quot;font-size: 16px&quot;&gt;&lt;b&gt;&lt;div style=&quot;text-align: left&quot;&gt;%c4Name%&lt;/div&gt;&lt;/b&gt;&lt;/font&gt;&lt;div style=&quot;text-align: left&quot;&gt;[%c4Application%]&lt;/div&gt;`.
Place it before its children in the file so it is drawn behind them; keep `parent="1"` on
the children and simply draw the boundary around their coordinates.

Example element:

```xml
<object placeholders="1" c4Name="Online store" c4Type="Software System"
        c4Description="Lets customers browse and buy." label="(shared label)" id="store">
  <mxCell style="(software system style)" vertex="1" parent="1">
    <mxGeometry x="480" y="320" width="240" height="120" as="geometry" />
  </mxCell>
</object>
```

## Relationships

```xml
<object placeholders="1" c4Type="Relationship" c4Description="Places orders using"
        c4Technology="JSON/HTTPS"
        label="&lt;div style=&quot;text-align: left&quot;&gt;&lt;div style=&quot;text-align: center&quot;&gt;&lt;b&gt;%c4Description%&lt;/b&gt;&lt;/div&gt;&lt;div style=&quot;text-align: center&quot;&gt;[%c4Technology%]&lt;/div&gt;&lt;/div&gt;"
        id="rel-1">
  <mxCell style="endArrow=blockThin;html=1;fontSize=10;fontColor=#404040;strokeWidth=1;endFill=1;strokeColor=#828282;elbow=vertical;metaEdit=1;endSize=14;startSize=14;jumpStyle=arc;jumpSize=16;rounded=0;edgeStyle=orthogonalEdgeStyle;"
          edge="1" parent="1" source="customer" target="store">
    <mxGeometry relative="1" as="geometry" />
  </mxCell>
</object>
```

Give every edge fixed ports so the route in the file is the route people see: add
`exitX`, `exitY`, `entryX` and `entryY` (0 to 1 on the box) to the style, and waypoints
when the straight orthogonal route would cross another box:

```xml
<mxGeometry relative="1" as="geometry">
  <Array as="points"><mxPoint x="600" y="500" /></Array>
</mxGeometry>
```

Every relationship names what flows and how, in the direction of the arrow. Leave out
`c4Technology` and its line in the label at the context level.

## Layout

- Title at y=0, 40 px tall. All content starts at least 40 px below the title's bottom
  edge, so the first row is at y=80 or lower.
- Columns every 320 px and rows every 240 px, starting at (40, 80): a 240x120 box leaves 80
  px horizontally and 120 px vertically for labels.
- Make every edge label fit the gap it sits in. draw.io does not wrap edge labels and
  centres them on the middle of the route, so the label of an edge between two neighbouring
  columns must be narrower than the 80 px gap: about 15 letters of the bold 10 px
  description. When it is longer, break it into lines with `&lt;br&gt;` inside
  `c4Description` (draw.io shows it as a line break in the label), or move the columns
  apart (every 400 px leaves 160 px, about 30 letters), or route the edge through a wider
  gap.
- Set `pageWidth` and `pageHeight` to fit the content plus 40 px; grow the page instead of
  squeezing boxes into A4.
- People on the top row, the system in scope in the middle, external systems on the bottom
  row or the sides.
- Order boxes so arrows mostly go down or right; avoid crossing lines.
- About 12 boxes per view. Split the view instead of shrinking boxes.
- Add the title text cell: `text;html=1;strokeColor=none;fillColor=none;align=left;verticalAlign=top;whiteSpace=wrap;rounded=0;`
  with the view name and the date.

## Check before delivering

- Run `python scripts/drawio_check.py view.drawio` from the skill folder. Besides the checks
  below, it warns when two edges run on top of each other (a trunk that leaves or enters the
  same port is allowed) and when an edge label sits on a box or on another label.
- Parse the file: `python -c "import sys,xml.dom.minidom;xml.dom.minidom.parse(sys.argv[1])" view.drawio`.
- Every `id` is unique and every `source` and `target` points to an existing element.
- No two boxes overlap, and no box starts above the title's bottom edge plus 40 px. Leave
  boundaries out of the overlap check; instead check that each boundary fully contains its
  children.
- Rebuild each edge as segments from its exit port through its waypoints to its entry
  port, and check that no segment crosses a box other than its source and target. Edges
  without fixed ports cannot be checked this way: add them first.
- Never set `compressed="true"`; people and agents read the XML in reviews.

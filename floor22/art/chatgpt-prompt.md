# Prompts for ChatGPT image generation

Attach `office@3x.png` (and `catalogue.png`) as a style reference when you paste these. Image generators often slip on exact pixel sizes, so the reference image does more than the numbers.

## 1. A room scene

```
Create an isometric pixel-art room, in the exact style of the attached reference image.

STYLE
- True pixel art: hard square pixels, no anti-aliasing, no blur, no gradients, no painterly texture.
- 2:1 dimetric isometric projection. Every diagonal edge steps exactly 2 pixels across for 1 pixel down.
- Native grid: each floor tile is a 50x25 pixel diamond. Walls are 75 pixels high (three times the tile's edge). People are about 51 pixels tall and slim.
- Flat colour. Each surface uses three tones only: light top, mid left face, dark right face. Light comes from the top left.
- Outlines: every object and person has a 1-pixel outline in a darker shade of its own colour (dark olive round olive, deep brown round walnut, dark navy round navy). Never use black outlines. Floors and walls have no outlines.
- Floors are one flat colour with a sparse, regular pattern (board seams, or single-pixel dots on a grid). No random speckle or noise.
- Each piece of furniture fits inside one floor tile.
- Show the room as a cutaway: two back walls, no front walls, standing on a slab against a plain dark navy background (#1d2635).
- Render at 3x (each art pixel is a 3x3 block), 1320x864 output.

PALETTE (use only these colours)
Darks and greys: #1d2635 #232e41 #344053 #485469 #636d7b #8b9097 #aaa9a5
Bone and plaster: #d9ceba #eee3cc #f5f1d9 #e9ddc2 #d3c3a0 #b7a47f
Woods: #513736 #77483c #976251 #bf8866 #d6ae81 #c99a62 #dcb57e #b2804e #6b4a33
Olive: #7d7a3a #5d5b2d #9c9752
Terracotta and rose: #b8573a #8a3f2a #d4774f #c97a6a
Mustard and brass: #d4a23c #a87c26 #bc8a46 #dca35a #f2c87a
Teal and sky: #3f8a84 #7bbcae #cfe3e0 #9fc2c8
Navy, steel, leaf: #2f3a4f #4a6481 #6a9a4a #3e6234
Skin: #efc599 #bf8866 #976251 #77483c

SCENE
A private office in a New York architecture firm, October 1958, mid-century modern and warm, not corporate or scientific.
- Floor: oak boards, with a terracotta rug with a mustard border in the middle.
- Back right wall: cream plaster over a teak wainscot, a row of windows with venetian blinds half down and a brick hotel across the street, a small framed elevation drawing.
- Back left wall: same plaster and wainscot, a teak door with a frosted glass pane, a round brass clock.
- Furniture: a walnut desk with a green blotter, a brass desk lamp and a black telephone; an olive swivel chair; a drafting table with a white sheet of drawings and a clamp lamp; an olive plan chest with rolled drawings on top; olive filing cabinets; two walnut bookcases full of coloured spines; an architect's white tower model on a walnut plinth; a mustard lounge chair with a teak frame; a white tulip side table; a brass floor lamp; a rubber plant in a terracotta pot; a walnut coat rack with a hat and raincoat.
- People: a young architect in a navy suit and mustard tie standing at the drafting table; his secretary in a rose blouse and charcoal skirt with dark hair standing by the door.
- Every object has a soft flat contact shadow under it, one tone darker than the floor.
- No text, no logos, no UI.
```

## 2. A sprite sheet of the cast

```
Create a pixel-art character sheet in the same style as the attached reference: 2:1 isometric game sprites, hard pixels, no anti-aliasing, flat three-tone shading, light from the top left, a 1-pixel outline in a darker shade of each part's own colour (never black). Each figure is about 51 pixels tall and slim, standing on a 50x25 pixel floor diamond, facing down and to the right, shown at 3x on a plain dark navy background (#1d2635), evenly spaced in one row with no text.

Use only the palette from the room prompt.

The cast, New York, 1958:
1. Nick, 30s, project architect: navy suit, mustard tie, short brown hair.
2. Mr Pruitt, 61, senior partner: charcoal three-piece suit, navy tie, bald with grey sides, glasses.
3. Roy Hensley, 44, partner: brown suit, mustard tie, slicked black hair.
4. Dee, 29, secretary: rose blouse, charcoal pencil skirt, dark bouffant hair.
5. Mrs Ashby, 52, office manager: powder-blue twin set, grey skirt, grey bun, glasses.
6. Frank, 38, senior designer: white shirtsleeves rolled up, loosened terracotta tie, brown trousers, untidy dark hair.
7. Ruth, 26, draughtswoman: olive cardigan, brown skirt, auburn bob.
8. Arthur, 41, model maker: grey tweed jacket over a black turtleneck, glasses.
9. Teddy, 25, junior associate: light grey suit, navy tie, blond crew cut.
10. Lou, 50, lift operator: maroon uniform with brass buttons and a peaked cap with a brass band.
11. Mrs Greene, 67, neighbour: rose floral housecoat, grey hair in a bun, glasses.
```

## Tips

- If it comes out smooth or painterly, reply: "Redo as strict pixel art: hard pixels, no anti-aliasing, fewer colours, 2:1 stepped lines."
- If the outlines come out black, reply: "Outlines must be a darker shade of each object's own colour, not black."
- Ask for one room or one sheet at a time. Asking for a lot in one image makes the pixel grid drift.
- Generated images are rarely on an exact pixel grid. To use one in the game, it still has to be cleaned up to the 50x25 grid by hand or redrawn in `kit.py`.

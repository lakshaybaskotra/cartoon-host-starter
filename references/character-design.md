# Making your own character

## Before opening Blender

Answer four questions in one sentence each.

1. **Who is it?** Something you like and know well. Ten ideas in ten minutes, then throw away the first three: everybody has those.
2. **What does it want?** A character that wants something is funny by itself.
3. **What is its weakness?** Impatient, vain, afraid of birds. The jokes come from here.
4. **How does it talk?** Three words it would use and three it never would.

## Shape

- **One basic shape.** Round feels friendly, square feels solid or stubborn, pointed feels fast or dangerous.
- **The shadow test.** Fill it with black. If you still recognise it, the shape is good.
- **One odd detail** that nobody else has: a crooked ear, one big boot, a hat that is far too small.
- **Big head, big eyes, small body.** On a phone people only see the face.

## Colour

- One main colour, one light colour, one small accent.
- The background must be clearly darker, lighter or a different colour.
- Look at it in black and white: the face should still stand out.

## Building it

Work in this order and look at a preview after each step.

1. The body: one stretched ball or rounded box. Change `BODY` in `scripts/character.py`; the face follows it.
2. Eyes. Spend the most time here: size, distance, height.
3. Brows and lids, then test all moods.
4. Arms and legs. Every joint is an invisible `empty`: turn the joint and everything under it follows.
5. The odd detail, last.

## Making it look better

- **Surfaces:** shiny eyes, matt skin. Two different kinds of roughness already look less like plastic.
- **Round every edge.** Nothing real has perfectly sharp corners.
- **Light:** a warm main light from one side, a weak cool one from the other, one behind for a bright outline.
- **Small faults:** freckles, a scratch, one brow a little higher.

## The same every time

Keep `build()` in one file and never draw the character again. New video, same file, new `story.json`. If you change the design, change it there, and it changes everywhere.

## Make sure it is really yours

- Search for your idea and your name before you begin, on YouTube and in an image search.
- If a friend says "that looks like ...", change the shape or the colours.
- Do not take another channel's character, name, story type, slogan or thumbnail style, not even "a bit different".
- Keep dated sketches and versions. They show later that the character is your work.

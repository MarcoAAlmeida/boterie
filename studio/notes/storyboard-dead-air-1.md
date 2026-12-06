# Storyboard: Dead Air, Night 1 (dead-air-board-1)

Draft 2026-12-05. Plan: `pulp-novel-plan.md`. São Paulo, a cold July night in 1954, garoa and fog.

## Cast (Night 1)

- Odete: radio reporter at the (fictional) Rádio Anhangabaú news desk. Lives alone in a boarding
  house. Brunette, red lips, yellow fedora, yellow trench coat, always buttoned. About 30.
- Lauro Vidal, "a Voz de Veludo": fallen radio-soap star, the midnight voice. Not seen on Night 1,
  only his poster and his voice.
- Dr. Armando Paiva: lawyer, president of a decency league. First name announced; dead by morning.
- Dona Zilá: boarding-house owner. Knows everything, tells half.
- Delegado Bráulio: moralist police chief.

## Style lock (every frame)

Positive, after the SFW prefix from `profiles/sfw.md`:

```
pulp cover art, painted illustration, 1950s, vintage, film noir, dramatic lighting,
muted palette with yellow accent, fog, drizzle,
```

Odete, whenever she is in the frame:

```
1girl, adult woman, short wavy brown hair, red lips, yellow fedora, yellow trench coat,
buttoned coat, gloves, serious expression,
```

Negative: the generic Illustrious/NoobAI negative from `profiles/sfw.md`. Open question: its
`old, early` tags push toward modern anime and against a vintage look. They are date tags, not
rating tags, so we could drop them for this project; test both.

No readable text in images (newspaper headlines, signs, the clock): the PixiJS player overlays it.

## Frames

| # | id | Beat | Shot |
| --- | --- | --- | --- |
| 1 | `viaduto-garoa` | Opening. The city in the cold. | Wide, high angle. Viaduto do Chá at night, fog, a tram's headlights, neon, wet pavement. Odete a small yellow figure crossing. |
| 2 | `redacao-2350` | Newsroom, 23:50, the staff around a big radio set. | Medium. Odete at a typewriter, hat on the desk, coffee, colleagues gathered behind her, a wall clock near midnight. |
| 3 | `radio-meia-noite` | The voice cuts in: "Dr. Armando Paiva não verá a próxima noite." | Close-up. A glowing radio dial in the dark, a hand frozen above the knob. |
| 4 | `cafe-manha` | Morning. The headline: the lawyer is dead. | Medium. Odete at a café counter reading the paper; fog outside the window, steam from the cup. |
| 5 | `calcada-chapeu` | The scene, kept off screen. | Low angle. A man's black hat on a wet sidewalk, police trouser legs and a patrol car in fog. |
| 6 | `esquina-pistas` | Hub: three hours, four leads. | Odete under a streetlamp at a corner, looking at her notebook; the four leads are buttons over it. |
| 7a | `escritorio-paiva` | Lead: the lawyer's office. | Empty office, desk, a framed decency-league certificate, a secretary in mourning by the window. |
| 7b | `auditorio-vazio` | Lead: the old radio auditorium. | Empty stage, one microphone in a spotlight, a faded poster of Lauro Vidal. |
| 7c | `pensao-escada` | Lead: Dona Zilá. | Narrow staircase, Dona Zilá at the top with a lamp, looking down at Odete. |
| 7d | `delegacia` | Lead: the delegado. | Smoky office, Delegado Bráulio behind a desk, a crucifix and a portrait on the wall. |
| 8 | clip `antena` | Night falls; she sees where the voice comes from. | First frame: rooftops of the center in fog. Last frame: same view, an antenna on one roof with a red light. MiniMax H3 fl2va, ~5 s, fixed camera, fog drifts, the red light blinks on. |
| 9 | `quarto-meia-noite` | Cliffhanger: midnight again, a second name. | Odete alone in her rented room, coat still on, sitting by a small radio; window with fog and a streetlamp. |

## Production order

1. Style test: frames 1, 3 and 5 (no characters) with no LoRA vs the two pulp LoRA candidates.
2. Odete test: frames 2 and 6, to see how stable her look is without a character LoRA.
3. Then the rest, and the two clip end frames.

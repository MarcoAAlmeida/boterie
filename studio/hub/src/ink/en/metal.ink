// The Metal Garage, hosted by Davvy (he/him): guitars, moods and heavy covers.
Hey there. Welcome to the Metal Garage. # speaker: davvy
I keep the loud stuff in here. And the sad stuff. Sometimes both.
-> menu

=== menu ===
What'll it be?
+ [Something heavy] -> heavy
+ [Something moody] -> moody
+ [Who are you?] -> about
+ [See you, Davvy] -> bye

=== heavy ===
Heavy, alright. These two are covers squeezed into tiny Game Boy sounds. Still heavy.
+ [Only for the DMG 101 (In Flames)] Fast, angry, and very small. Love it.
  -> confirm("only-for-the-dmg-101-in-flames")
+ [Slaughter of the Toad (At The Gates)] Same idea, more teeth.
  -> confirm("slaughter-of-the-toad-at-the-gates")
+ [Something else] -> menu

=== moody ===
Not metal, I know. But a garage needs rainy days too.
+ [Radiohead: Everything in its right place] That keyboard line. Gets me every time.
  -> confirm("radiohead-everything-in-its-right-place")
+ [Radiohead: Pyramid Song] Floaty. Hard to count. Beautiful.
  -> confirm("radiohead-pyramid-song")
+ [Something else] -> menu

=== confirm(id) ===
+ [Open it!] Turn it up. # open: {id}
  -> END
+ [Something else] -> menu

=== about ===
I'm Davvy. Bass and beats in the band.
I've got the Techno Cave too, out east. Different volume, same love for low notes.
-> menu

=== bye ===
Keep it loud.
-> END

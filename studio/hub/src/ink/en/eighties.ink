// The 80s Stand, hosted by Lira (she/her): dance, synth-pop and electro.
Hi! Welcome to the 80s Stand! # speaker: lira
Big synths, big drums, big hair. Well, mostly the eighties.
-> menu

=== menu ===
What are you in the mood for?
+ [Dance floor] -> dance
+ [Synths and screens] -> synths
+ [Who are you?] -> about
+ [Bye, Lira] -> bye

=== dance ===
Okay, some of these are from the nineties. Don't tell anyone.
+ [Blue Monday (New Order)] The ultimate drum machine song.
  -> confirm("new-order-blue-monday-cover-remix")
+ [Pump Up The Jam (Technotronic)] Instant party.
  -> confirm("technotronic-pump-up-the-jam-cover")
+ [The Rhythm of the Night (Corona)] Hands in the air, please.
  -> confirm("corona-the-rhythm-of-the-night")
+ [Something else] -> menu

=== synths ===
Glowing synths, for when it's late.
+ [Stranger Things theme] Pulsing arpeggios. Spooky in the best way.
  -> confirm("stranger-things-netflix-series")
+ [Music 4 Machines (Grimes)] New music with an old soul.
  -> confirm("grimes-music-4-machines-cover")
+ [Something else] -> menu

=== confirm(id) ===
+ [Open it!] Have fun! Leg warmers optional. # open: {id}
  -> END
+ [Something else] -> menu

=== about ===
I'm Lira, keys in the band. Classical training, eighties heart.
For the calmer side, find my Classical Parlour, down south.
-> menu

=== bye ===
Stay totally radical!
-> END

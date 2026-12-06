// The Gaming Shed, hosted by Pix (they/them): game soundtracks.
// Every starter is a jaime pattern id (content/patterns/<id>.md, favorite: true).
// Check the ids against the live library with: pnpm check:ink
Oh hi! Welcome to the Gaming Shed. # speaker: pix
I collect game music. Every tune in here runs on live code.
-> menu

=== menu ===
What are you in the mood for?
+ [Pokémon] -> pokemon
+ [Toby Fox] -> toby
+ [Retro classics] -> retro
+ [Who are you?] -> about
+ [Bye, Pix] -> bye

=== pokemon ===
Pokémon! The towns had the best tunes.
+ [Lavender Town] The spooky one. Don't play it alone at night.
  -> confirm("lavender-town-pokemon-cover")
+ [Goldenrod City] Big city, bouncy bass, everybody busy.
  -> confirm("goldenrod-city-pokemon-cover")
+ [Mt. Moon] Down in the caves. All echoes.
  -> confirm("mt-moon-pokemon-cover")
+ [Something else] -> menu

=== toby ===
Toby Fox! Undertale lives in my head rent-free.
+ [Megalovania (tzwaan)] The famous one. This cover hits hard.
  -> confirm("toby-fox-megalovania-cover-tzwaan")
+ [Megalovania (MariaAreadne)] Same song, different hands. Compare them!
  -> confirm("toby-fox-megalovania-cover-mariaareadne")
+ [Home] Soft and warm. Like a blanket made of bleeps.
  -> confirm("toby-fox-home-cover")
+ [Determination] It's the one you hear when you won't give up.
  -> confirm("determination-toby-fox-cover")
+ [Something else] -> menu

=== retro ===
Old cartridges, old computers. My favourite shelf.
+ [Kraid's Lair (Metroid)] Deep, dark and very green.
  -> confirm("kraids-lair-metroid-cover")
+ [Vegetable Valley (Kirby)] Pure sunshine.
  -> confirm("vegetable-valley-kirbys-adventure")
+ [Aztec Challenge] A home-computer classic.
  -> confirm("aztec-challenge")
+ [Bug From Heaven] A cover I can't stop humming.
  -> confirm("bug-from-heaven-cover")
+ [Something else] -> menu

=== confirm(id) ===
+ [Open it!] Loading it up. Have fun in there! # open: {id}
  -> END
+ [Something else] -> menu

=== about ===
I'm Pix! They/them. I play synths and chiptune in the band.
I also run the Playground, and the Arcade once it opens. Games and music, my two favourite things.
-> menu

=== bye ===
See you, player one!
-> END

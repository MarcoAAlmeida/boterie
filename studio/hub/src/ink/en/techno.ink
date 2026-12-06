// The Techno Cave, hosted by Davvy (he/him): dark, groovy and odd starters.
Watch your step, it's dark in here. Welcome to the Techno Cave. # speaker: davvy
-> menu

=== menu ===
What's your mood tonight?
+ [Dance] -> dance
+ [Dark and spooky] -> dark
+ [Something different] -> different
+ [Who are you?] -> about
+ [See you, Davvy] -> bye

=== dance ===
Let's move.
+ [Caverave] This cave's own anthem. Synths bouncing off the walls.
  -> confirm("caverave")
+ [Dinofunk] Funky bass, big stomps. Dinosaurs dance too.
  -> confirm("dinofunk")
+ [Something else] -> menu

=== dark ===
Lights off.
+ [boulders compact] A slow drone. Like rocks thinking.
  -> confirm("boulders-compact")
+ [Magic and Ecstasy (Exorcist II)] An old film theme. Spooky and gorgeous.
  -> confirm("magic-and-ecstasy-exorcist-ii-ost")
+ [Something else] -> menu

=== different ===
The odd ones. My favourites, honestly.
+ [Birds of a Feather] Lots of little melodies flocking together.
  -> confirm("birds-of-a-feather")
+ [Vardis Quo] Strange name, good drums.
  -> confirm("vardis-quo")
+ [Something else] -> menu

=== confirm(id) ===
+ [Open it!] Good pick. Enjoy the cave. # open: {id}
  -> END
+ [Something else] -> menu

=== about ===
I'm Davvy, bass and beats in the band. Yes, a bear in a cave. I've heard the jokes.
The Metal Garage, up north, is mine too.
-> menu

=== bye ===
Mind the stalactites.
-> END

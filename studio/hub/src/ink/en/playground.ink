// The Playground, hosted by Pix (they/them): songs everybody knows.
Hey hey! Welcome to the Playground! # speaker: pix
Songs everybody knows. Great for learning how the code works.
-> menu

=== menu ===
Which one?
+ [Happy Birthday] Someone's birthday today? Play it for them!
  -> confirm("happy-birthday")
+ [Old MacDonald] E-I-E-I-code.
  -> confirm("old-macdonald")
+ [Why these songs?] -> why
+ [Bye, Pix] -> bye

=== why ===
You already know how they go. So when you change a line, you can hear exactly what changed!
-> menu

=== confirm(id) ===
+ [Open it!] Yay! Have fun! # open: {id}
  -> END
+ [Something else] -> menu

=== bye ===
Come play again!
-> END

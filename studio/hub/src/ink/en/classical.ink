// The Classical Parlour, hosted by Lira (she/her): classical pieces.
Good evening, and welcome to the Classical Parlour. # speaker: lira
Please, make yourself comfortable.
-> menu

=== menu ===
Shall I play you something?
+ [Shostakovich: Waltz #2] A waltz that sways like a ship. Grand, a little sad.
  -> confirm("dmitri-shostakovich-waltz-2")
+ [Keyboard Sonata #49, 3rd movement] Light on its feet. Perfect for an afternoon.
  -> confirm("keyboard-sonata-49-eb-maj-3rd-movement")
+ [Who are you?] -> about
+ [Goodbye, Lira] -> bye

=== confirm(id) ===
+ [Open it!] Wonderful. Enjoy every note. # open: {id}
  -> END
+ [Something else] -> menu

=== about ===
I'm Lira. I play the keys in the band.
I trained classically, but my heart lives in the eighties. Visit my 80s Stand, up north!
-> menu

=== bye ===
Do come again.
-> END

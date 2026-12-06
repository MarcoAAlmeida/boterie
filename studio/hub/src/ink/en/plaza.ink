// jah, standing on the main plaza. He greets first-time visitors on arrival
// (the hub sets `met` from the browser's storage) and chats whenever you walk up to him.
//
// Tags the hub understands (see src/scene/scene.js):
//   # speaker: <cast id>   who talks from this line on (jah, davvy, lira, pix)
//   # open: <pattern id>   open a fresh composition room with that starter
VAR met = false

{ met:
    Hey, you're back! # speaker: jah
- else:
    Hey, welcome to the neighbourhood! I'm jah. # speaker: jah
    This town is where our band lives, and every house hosts some music.
    Walk up to a glowing door and step inside. Whoever lives there will show you what they play.
}
-> menu

=== menu ===
+ [Who's in the band?] -> band
+ [How do I get around?] -> walking
+ [Change language] -> language
+ [See you around!] -> bye

=== band ===
There are four of us. Me, I sing and MC.
Davvy plays bass and beats. Big bear, bigger grooves.
Lira's on keys. Classical training, eighties heart.
And Pix does synths and chiptune. If it beeps, Pix loves it.
You'll find them in their places around town.
-> menu

=== walking ===
On a computer: arrow keys or WASD to walk, Enter or Space to go through a door.
On a phone: tap where you want to go. Tap a door and you walk right up to it.
The info booth next to me explains the rest.
-> menu

=== language ===
Sure thing! # goto: hello
-> END

=== bye ===
Have fun out there!
-> END

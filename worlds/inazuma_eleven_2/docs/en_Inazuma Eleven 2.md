# Inazuma Eleven 2

**Early version: the whole story is in the world and has been tried by the developer, not yet by other players.**

## What is randomized?

The contents of the treasure chests, the story matches, the chapter completions and five story gifts are checks. The
original items of the chests are shuffled into the multiworld, and so are two gifts, Megaton Head (chapter 4) and the
Promise pendant (chapter 8): the client takes the gift back when the scene ends. The quest items given by the story
(Deer crackers, Cloister Strip, Secret Scrapbook) stay with you. One world serves both versions, *Firestorm* and
*Blizzard*.

Chests that only appear after the end of the story are not locations yet.

With the option **Challenge Wins**, winning challenges (the mini-matches met at random while walking around, from
chapter 2 on) is also a check, at 1, 3, 5, 10, 15, 20, 25, 30, 40 and 50 wins: the option sets how many of these
tiers are locations (0, the default, for none). The game's own counter is read, so wins made while the client is
closed count too; the story's challenges are left out.

With the option **Friendly Matches**, winning a match of the **Extra Competition Route** is a check, against each of
the 12 teams the story puts on it: Occult, Secret Service, Alpine, Gemini Storm, Cloister, Royal Academy Redux, Triple
C, Epsilon, Fauxshore, Mary Times, Advanced Epsilon and Genesis. Mr Veteran offers the route on the Inazuma Bus, also
while a Progressive Chapter is awaited (not at the moment he asks whether you are ready to leave). The route has three
branches here: to play a team you first beat the one before it. A team's check belongs to the chapter after the one
where you first beat it. With **Friendly Match Grades**, the grade of your win is checked too: `a` adds grade A (win by
3 goals or more), `a_and_s` also grade S (win by 5 goals or more without conceding). The game keeps your best grade and
you can play a team again.

With the option **Friendly Match Extra Teams**, the 11 other teams of the route are checks too: Umbrella, Inazuma Kids
FC and Street Sally's (the first branch), then Wild, Brainwashing, Otaku, Royal Academy, Shuriken, Farm, Kirkwood and
Zeus (the second branch, from Occult). The story does not bring them: you find each team's captain on a map (Umbrella
Junior High, River Bank Pitch, Shopping Area Pitch, Deer Park - Statue, Northern Ridge, the Maid Cafe, the Royal
Academy gate from chapter 6, Kyoto - Main Street, Old Park, the Forest Entrance), beat him in a match, and the team
appears on the route; the captains come one after the other. Zeus comes with the story, behind Kirkwood. These checks
never hold something you need to go on.

With **Experience Multiplier** (`x1_25`, `x1_5`, `x2`, `x3`, `x4` or `x5`; `x1` by default), matches and challenges give
your players that much more experience, and they level up as usual. It works while the client is connected; parts of a
point are lost, and the end of match screen may still show the normal amount.

With **Shop Checks** (0 to 8, 0 by default), the first purchase of a good is a check, in each of the 25 shops that have
a counter (groceries, kit shops and technique manual shops), the cheapest goods first. In the shop, a good still to
check reads "item (player)" (your own items too), with the usual price; buy it and the check is sent. The game's
own good is not kept: one copy is taken back (if you buy several, the others stay). Afterwards the good is sold under
its own name as usual. The description under the list is still the original good's. Nothing needed to go on is placed
in a shop, and a good bought while the client is closed does not count. Shops only count from the chapter where you
can reach them (Inazuma Town in chapter 1, then one town per chapter).

When you open a chest, the game says what it really holds, and for whom when the item is another player's. This is
done by the client: the chest has to be opened while it is connected.

## What is the goal?

By default (option **Goal** `chapter`), finish the chapter chosen by the option **Goal Chapter** (1 to 10). 10, the
default, is the whole story: beat the Dark Emperors.

With **Goal** `premium_route`, for a very long game, you play the whole story and then the friendly matches that the
game offers after its end. Talk to the Mary Times coach in Mary Times: **Premium Competition Route 3** has three
branches, and the goal is to beat **Chaos** at the end of the middle one (Robot Guards, Prominence or Diamond Dust,
Chaos). To open that branch, after the story:

1. Talk to the person waiting in the Warehouse (Inazuma Town), then follow the story to the Fuji Forest.
2. Beat Prominence (Diamond Dust in Blizzard) in the Deep Forest Cave: they join the route.
3. Go to the Royal Academy Gate and beat the players waiting there: Chaos joins the route. The original game also asks
   for a DS wireless connection here; the client does it for you, so keep it connected. If nobody is there, leave the
   map and come back.

Every team of Premium Routes 3 and 4 (35 teams) is a
check ("Premium Match - ..."), and with **Friendly Match Grades** so are grades A and S. Nothing needed to go on is
placed in them. The "Chapter 10 Completed" check, the end of the story, is a location too. The Premium Routes 1 and 2
need the game to be finished twice and are not part of this.

## What are Progressive Chapters?

With the option **Progressive Chapters** (on by default), each new chapter waits for one more Progressive Chapter item,
9 for the whole story. The chapter starts and puts you in the Inazuma Bus, but telling them you are ready to leave does
nothing until you have the item. The Japan map still takes you to every region already visited: look there, or wait for
another player to send it. Once it arrives, go back to the bus and leave. The client must be connected when the chapter
starts, otherwise that chapter is not held.

## Which items are progression?

The Progressive Chapters, and the keys: the four card keys of the Alius Academy institute (the story goes through its security doors in chapter 9),
the Secret warehouse key and the Lighthouse room key. A key is in your bag only if you received it: one bought in the
shop is taken back.

Every region stays open on the Japan map once visited, so progression items can be anywhere, except in places you
cannot come back to: Royal Academy Redux in Ehime, the Raimon chests that disappear in chapter 9 and, when the goal is
chapter 10, the institute (it leaves the map when chapter 10 starts). With Progressive Chapters, nothing needed is
on the Challenge Wins locations either (unless the goal is chapter 2). Nothing needed is ever on a grade S.

## What does Death Link do?

With the option **Death Link**, every defeat sends a death to the other players: a match lost (friendly matches
included) and a challenge lost. Running away from a challenge and the defeats the story makes you suffer send nothing.

A death you receive:
- during a match or a challenge (its Run away / Start screen included) makes you lose it 0-40. Running away from a
  challenge then cancels the death;
- elsewhere depends on the option **Death Link Penalty**: `points` (default), you lose 20% of your Prestige and
  Friendship Points; `title_screen`, the game goes back to the title screen and you go on from your last save.

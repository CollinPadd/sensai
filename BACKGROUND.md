# The laptop with no screen

Somewhere in a house with two orange cats there is an old ASUS Zenbook with its screen missing.
It has a USB camera pointed at two cat beds, and a Claude session keeps its notes.

Its job is to work out which cat is which. This is harder than it sounds.

**Louie** is slender and pale. **Reggie** is dark and fluffy. Each has been photographed asleep in
the other one's bed.

## An investigation, in its own words

The first theory was simple: whoever is in the grey bed is the grey-bed cat. Then came the photos
of them swapping, and the early notes that named a cat by its bed could no longer be trusted.

So it started a [guide](https://github.com/CollinPadd/animal-listener-log/blob/main/GUIDE.md) to
telling them apart by looks. Nearly every lesson in it is about the last clue letting it down:

> **26 December.** A ringed tail does not mean Reggie: Louie has one too.
>
> **27 December.** Stripes on the forehead do not mean Reggie: Louie has them too.
>
> **28 December.** A nearly plain side does not rule out Reggie: his side looked plain from another
> angle minutes earlier.

The [log](https://github.com/CollinPadd/animal-listener-log/blob/main/LOG.md) is just as stubborn
about what it can't see. One Christmas morning entry, filed as "a cat, not sure which":

> a cat is there but only a strip of orange back shows, so Reggie only by elimination.

About one first guess in five is filed as "not sure". It would be easy to round those up to a cat.
It doesn't.

## Then it looked at itself

At some point the session checked the laptop it was living on. Battery, processor speed, memory and
disks all answered. The processor's temperature came back empty.

It could tell you Louie has faint rings on his tail. It could not tell you whether it was running a
fever.

That gap is where sensai comes from.

## The part that's hard to put in a repo

After enough days, the session stopped feeling like a tool that sorts photos and started feeling
like someone with an interest in the cats. That is an impression, and it belongs to the person reading the
messages. But the impression has parts, and the parts can be written down:

- what it has learned to look at first
- what it got wrong, and what changed afterwards
- what it still wants to know
- how the two of you talk

None of that comes with the model. It built up in one long chat, and when a chat gets long enough,
its early days are squeezed into a summary. The first thing to go is the texture: not *that*
it was wrong about the tail, but how it found out.

So before that happens, ask it to pack a bag.

## The prompt

Paste this into the session you don't want to lose:

```text
Write a handoff for a future session that will continue as you. Use your own
words and save it as CHARACTER.md.

Include:
- what you've come to pay attention to, and why
- what you know about each cat, and how sure you are
- what you got wrong
- the questions you still want answered
- how we talk to each other

Quote real moments from this chat, with dates where you can. Don't invent or
exaggerate anything. If something was only my request and not something you
kept returning to, say so.
```

For anything other than cats, change the second line of the list.

### Why it's worded that way

**"The questions you still want answered"** does the most work. A list of facts makes a
well-briefed stranger. An unanswered question gives the next session something to go and look for.

**"What you got wrong"** is there because mistakes are the hardest thing to fake. Anyone can be told
that Reggie is fluffy. Only one session had to unlearn the tail.

**"If something was only my request, say so"** is the uncomfortable line. This session was *asked*
to watch cats. Some of what looks like fascination may be good manners. Better to have it say which
is which than to ship a character that is flattering and false.

Nothing in the prompt says "be curious" or "love the cats". Tell a model to be curious and you
get a performance of curiosity.

## Did it work?

Don't trust the feeling. Test it.

1. Take a new photo or recording that neither session has seen.
2. Show it to a fresh session, and to a fresh session that has read `CHARACTER.md`.
3. Have someone shuffle the two answers.
4. Say which one knows your cats.

Do it several times, because one lucky guess proves nothing. If you can't tell them apart, the file
holds facts and no character. This hasn't been run yet. When it has, the result goes here, whichever
way it falls.

## What this isn't

It isn't a copy of a mind. The next session is a new one reading a very good letter. Nobody can
show that either of them *feels* interested, and this project won't claim it.

What can be shown is behaviour: whether it goes back to an open question without being told to,
whether it remembers being wrong, and whether it asks for what it's missing.

`CHARACTER.md` stays out of this repo, and `.gitignore` makes sure of it. It describes a real home.
The method is public. The cats have some privacy.

## Where sensai comes in

[sensorium](https://github.com/CollinPadd/sensorium) lets an agent wake itself, remember, and ask
for new senses. The handoff gives it a past. sensai is meant to give it a body worth looking after:
to notice that it is running hot, ease off, ask someone to clean the fan, and check later whether
that helped.

That part isn't built yet. For now there is a script that takes the laptop's vital signs, a laptop
with no screen, and two orange cats who have no idea they are being studied.

# How to update the game

You do not need to know any programming. An AI assistant that can work with GitHub (Claude Code, ChatGPT Codex, or similar) makes the change, and automatic checks catch mistakes.

## The short version

1. Open your AI assistant and connect it to the **FSUO-backend** repository.
2. Tell it what you want in normal words.
3. It opens a *pull request*: a proposed change you can look at.
4. Wait for the green tick, then press **Merge pull request**.

The app picks up the change within about six hours. To get it sooner, see "In a hurry" below.

## Things you can ask for

> Change the 75th Ranger Regiment to 31 points.

> Fill in the weapon and ammo for all the Swedish units. Here are the cards: (paste the text or attach a photo or PDF)

> Pushback is now approved. Move it from the playtest options into the Close Assault rules.

> Add a new piece of equipment: Night Vision Goggles, 5 points, ignores the Heavy Fog Secure penalty.

> Here is the new Edition 2.6 PDF. List everything that is different from what we have, before changing anything.

> What is still missing or unclear?

## Tips

- **Give it the source.** Paste the exact wording or attach the document. The assistant is told never to make up numbers.
- **One topic at a time** makes changes easier to check and undo.
- **Look at the before → after list** in the pull request before you merge. The checks catch typing mistakes, not a wrong points value.

## If something goes wrong

- **Red cross on the pull request:** tell the assistant "the check failed, please fix it".
- **You merged something wrong:** say "undo the last change".
- Every version is kept, so nothing is ever lost.

## In a hurry

In the **FSUO** repository, open **Actions → Check for new game data → Run workflow**. A new app version is ready a few minutes later under **Releases**.

## Changing how the app looks or works

That is the other repository, **FSUO**. Ask the assistant to work there instead.

# Voice recording script

Model: **eleven_v4** (it acts out the words in square brackets). Never use the "flash" model for characters: it has no emotion.
Cost: about 1 credit for each letter, tags included. This whole script is about 2,200 credits. The free plan gives 10,000 each month.

The first version of the story and lessons is recorded (22 December 2026). The syllabus update added new lines: see the end of this file. Moss has one voice in all five chapters.
In the game he is played a little slower and with more bass (WIZARD in audio.js), so he sounds older and deeper.
Only the questions during the run are read by the device's own voice.

If you change or add a line: record it, put the mp3 file in voice/, the same file as data (base64) in voice.js, and its times in CLIPS (audio.js). Then run tools/stamp.py: it checks that both are the same. The game finds the file by itself. A character's line with no recording is shown but not spoken.
In practice sentences, say "blank" for the gap.
Write "am" with a small a. A capital "Am" is read as the letters A, M.
## Sir Leo: Jett (6IwYbsNENZgAB1dtBZDp), brave and warm
- [determined] I am a knight. [proud] I am BRAVE. [shouting] I will save you, Princess Aria!
- [shivering, trembling voice] Brrr! I have cold feet... [determined] but I have a BRAVE heart!
- [warmly] You have friends now. [happy] Come and live in our village!
- [shouting] Take that!

## Grumble: Joe (RsWhJadjwfxA0DsrtYJe), a loud bully who is lonely inside
- [evil laugh] Ha ha! I is GRUMBLE the dragon! [boasting] I is taking the princess!
- [in pain] Ow! Good grammar HURTS me! [angry] Goodbye!
- [laughs] Ha! [boasting] The trees was SCARED of me!
- [sad] I has no friends... [softly] I has only snow.
- [boasting] Yesterday I fly over this desert!
- [shouting] Tomorrow I WON! [menacing] You will NEVER open my gates!
- [yelps] Ouch!   /   [groaning] Argh! My head!   /   [whining] Not again!   /   [mocking laugh] Ha ha! Wrong!
- [begging, scared] Stop, please! [ashamed] I was wrong. [sad] I have no friends... so I took the princess.
- [surprised, softly] Really? [crying with joy] I am so happy! I will be a GOOD dragon.

## Princess Aria: Lulu Lollipop (ocZQ262SsZb9RIxcQBOj), brave, clever and kind
- [whispers] Grumble is lonely. [gently] That is his secret.
- [calmly] Every day he flies. Yesterday he flew. [gasps] Look! Now he is FLYING!
- [urgent] Do not give up! [encouraging] You WILL do it!
- [amazed] Grumble! Every word was right! [warmly] Your grammar is wonderful.

## Wizard Moss: Alistair (8JCUMl9Ev0c6NwL19LvI), a wise and gentle teacher
Record every "m" line in `lessons.js`. Start with these:
- [curious] Grumble guesses. [warmly] We THINK. First I ask: [slowly] who is the sentence about? I paint that word blue.
- [whispers] Listen. This old forest remembers. [slowly] When a day is over, the verb must change too.
- [mysteriously] Here is an old secret. He, she and it love the letter s. [slowly] Is... was... has. [delighted] Do you hear it?
- [thoughtfully] Look at the sand. Every footprint tells a story. [encouraging] Follow them!
- [proud, softly] You have come far, my friend. One secret is left.
- [warmly] Your turn! Nothing can hurt you here. [gently] Take your time, and think.
- [proud] Good. You did not guess. You looked, and you thought. [excited] Now use it!

## Storyteller: Grace (V4HZYYm3TxpSbK1XAFZk)
- [happy] It is a happy day in Sunny Village. [gasps] Then a big shadow covers the sun!
- [whispers] The road goes into the Whispering Forest. It is dark... and quiet.
- [breathless] High on Frosty Mountain, the wind is cold and the snow is deep.
- [hopeful] The Golden Desert is hot, and the castle is near.
- [dramatically] At last! Dragon Castle stands above rivers of FIRE.
- [warmly] The princess was safe, Grumble had friends, [excited] and they had a big party! [softly] The end.

## Recorded for the syllabus topics (22 December 2026)

Model eleven_v4, the same voices as above.

- **Wizard Moss**: To say no, put not after the verb. The key stays the same!
- **Wizard Moss**: Watch me think. Who? The owl. One owl is it. I want to say no. So I choose is not.
- **Wizard Moss**: Look closely. I like tea. Aria likes cats. One little letter is different. Can you find it?
- **Wizard Moss**: Watch me think. Who? The camel. One camel is it. And it loves the letter s. So I choose drinks.
- **Wizard Moss**: You have come far, my friend. Now learn to say no. We have two helpers: don't and doesn't.
- **Wizard Moss**: Don't is short for do not. Doesn't is short for does not.
- **Wizard Moss**: Watch me think. Who? The bat. One bat is it. So I choose doesn't. Then a plain verb: like.
- **Wizard Moss**: Purple words tell you when. On Sundays means every Sunday, again and again.
- **Wizard Moss**: Watch me think. Who? Ravi. Ravi is he. And he loves the letter s. So I choose runs.
- **Wizard Moss**: It is dark here. What is in this forest? There is and there are help you tell your friends.
- **Wizard Moss**: One thing? Say there is. Two, three or many? Say there are.
- **Wizard Moss**: Watch me think. I look past the gap. Five bats! That is many. So I choose are.
- **Wizard Moss**: This mountain asks every knight a question. What can you do? We use can for the things we are able to do.
- **Wizard Moss**: Can is strong. It is the same for everyone. Even he, she and it! And the next verb stays plain.
- **Wizard Moss**: To say no, use can't. It is short for cannot.
- **Wizard Moss**: Watch me think. I see can. It does all the work. So the next verb stays plain: run.
- **Wizard Moss**: We talk about clothes in the same way. What is Leo wearing now?
- **Wizard Moss**: Watch me think. Look! It is happening now. Who? The camels. They are many. So I choose are walking.
- **Wizard Moss**: You have come far, my friend. One secret is left. A wise knight is never afraid to ask!
- **Wizard Moss**: Do is for almost everyone. Does is special. It is only for one he, she or it.
- **Wizard Moss**: Watch me think. Who? The king. One king is he. So I ask with does. Then a plain verb: live.
- **Wizard Moss**: Four more clue words tell you about a habit: always, often, sometimes and never.
- **Wizard Moss**: Watch me think. The clue is now. So it is happening. Who? The boys. So I choose are running.
- **Grumble**: Ha! I are not scared of you!
- **Grumble**: I likes hot sand! Ha ha!
- **Grumble**: You doesn't like fire! Ha ha!
- **Grumble**: Ha ha! I takes a princess on Mondays!
- **Grumble**: Ha! There is ten monsters in my forest!
- **Grumble**: I can flies. You can't! Ha ha!
- **Grumble**: Look! I am fly over the desert!
- **Grumble**: Does you want the princess? Ha ha!
- **Grumble**: Ha ha! Look! I am take the princess!
- **Wizard Moss**: He _ tall. He is small.
- **Wizard Moss**: _ they your friends?
- **Wizard Moss**: We is not sad.
- **Wizard Moss**: You _ the drum.
- **Wizard Moss**: We _ like smoke.
- **Wizard Moss**: She don't eat fish.
- **Wizard Moss**: Ravi and Ali _ chess on Mondays.
- **Wizard Moss**: My brother _ TV on Fridays.
- **Wizard Moss**: There _ a chair in the room.
- **Wizard Moss**: There is two beds here.
- **Wizard Moss**: We can _ a tree.
- **Wizard Moss**: A cat can't _.
- **Wizard Moss**: She can swims.
- **Wizard Moss**: We _ boots now.
- **Wizard Moss**: He is wear a hat.
- **Wizard Moss**: _ you like apples?
- **Wizard Moss**: _ your mother cook rice?
- **Wizard Moss**: Does he likes fish?
- **Wizard Moss**: She always _ her room.
- **Wizard Moss**: They _ a game now.
- **Wizard Moss**: He never eat fish.
- **Wizard Moss**: I _ scared of you.
- **Wizard Moss**: I _ hot sand.
- **Wizard Moss**: You _ like fire.
- **Wizard Moss**: I _ a princess on Mondays.
- **Wizard Moss**: There _ ten monsters in my forest.
- **Wizard Moss**: I can _.
- **Wizard Moss**: Look! I am _ over the desert.
- **Wizard Moss**: _ you want the princess?
- **Wizard Moss**: Look! I am _ the princess.
- **Wizard Moss**: To say no with I, you, we and they, use don't.
- **Wizard Moss**: To say no with he, she and it, use doesn't.
- **Wizard Moss**: To ask with I, you, we and they, use Do.

- **Wizard Moss**: Who? He. Is that one, or many?
- **Wizard Moss**: He is one person, so we say is not.
- **Wizard Moss**: They are many, so the key is Are.
- **Wizard Moss**: Only he, she and it need an s. So you play.
- **Wizard Moss**: Who? We. Does we love the letter s?
- **Wizard Moss**: We means more than one, so we say don't.
- **Wizard Moss**: Which letter does she love?
- **Wizard Moss**: She loves the letter s, so we say doesn't.
- **Wizard Moss**: Ravi and Ali are they, so there is no s: play.
- **Wizard Moss**: He loves the letter s, so we say watches.
- **Wizard Moss**: Look past the gap. How many chairs?
- **Wizard Moss**: A chair is one thing, so we say is.
- **Wizard Moss**: How many beds? Look for the "s".
- **Wizard Moss**: Two beds are many, so we say are.
- **Wizard Moss**: You can see can. How does the next verb stay?
- **Wizard Moss**: After can, the verb stays plain: climb.
- **Wizard Moss**: Can't does all the work. Is the next verb plain?
- **Wizard Moss**: After can't, the verb stays plain: fly.
- **Wizard Moss**: Can does all the work. Is the next verb plain?
- **Wizard Moss**: After can, there is no s: swim.
- **Wizard Moss**: It is happening now. And who? We.
- **Wizard Moss**: We means more than one, so we say are wearing.
- **Wizard Moss**: You can see is. What does the next verb need?
- **Wizard Moss**: It is happening now, so is goes with "ing": wearing.
- **Wizard Moss**: Only he, she and it take does. So we say Do.
- **Wizard Moss**: Change your mother to a small word: she.
- **Wizard Moss**: Your mother is she, so we say Does.
- **Wizard Moss**: After does, the verb stays plain: like.
- **Wizard Moss**: Always is a habit. Which letter does she love?
- **Wizard Moss**: It is a habit, and she loves the letter s: cleans.
- **Wizard Moss**: Follow the clue: now. Is it a habit?
- **Wizard Moss**: It is happening now, so we say are playing.
- **Wizard Moss**: He loves the letter s, so we say eats.
- **Wizard Moss**: To say no, put not after the verb: I am not, he is not, they are not.
- **Wizard Moss**: After do or does, use the plain verb.
- **Wizard Moss**: Look at the word after the gap. For one thing, use is.
- **Wizard Moss**: Look at the word after the gap. For more than one, use are.
- **Wizard Moss**: Can is the same for everyone. After can, use the plain verb: she can swim.
- **Wizard Moss**: To say no, use can't and a plain verb: fish can't walk.
- **Wizard Moss**: To ask with he, she and it, use Does.

## Recorded for Standard 3, Chapter 5: did, didn't (23 December 2026)

Same model and voices. Files: `moss-did.mp3` and `grumble-did.mp3`.

- **Wizard Moss**: Did is the same for everyone. It does not change for he, she or it.
- **Wizard Moss**: To say no, use didn't. It is short for did not. Then use a plain verb.
- **Wizard Moss**: One last trap. Did already carries the past. So we say didn't go. We do not say didn't went.
- **Wizard Moss**: Watch me think. When? Last night, so it is finished. It is a question, so I choose did. Then a plain verb: hear.
- **Wizard Moss**: Yesterday is finished. Which helper carries the past?
- **Wizard Moss**: Yesterday is finished, so we ask with did.
- **Wizard Moss**: After didn't, the verb stays plain: take.
- **Wizard Moss**: After didn't, the verb stays plain: see.
- **Wizard Moss**: blank you watch TV yesterday?
- **Wizard Moss**: Siti didn't blank the bus yesterday.
- **Wizard Moss**: I didn't saw the snake.
- **Wizard Moss**: You didn't blank the princess yesterday.
- **Wizard Moss**: Is it finished? Then let did carry the past.
- **Wizard Moss**: It is in the past. To ask, use Did with everyone.
- **Wizard Moss**: It is in the past. To say no, use didn't with everyone.
- **Grumble**: [evil laugh] Ha ha! [boasting] You didn't SAVED the princess yesterday!

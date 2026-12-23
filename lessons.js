// GRAMMAR KNIGHT: WIZARD MOSS'S LESSONS
// Each chapter is taught in four steps before the run becomes dangerous:
//   1. Meet it:  Moss explains the idea and why it works.
//   2. Watch it: he thinks aloud through one sentence.
//   3. Try it:   three sentences with no clock and no hearts to lose. The first one comes with help.
//   4. Use it:   the pupil fixes Grumble's sentence, then passes one safe gate on the road.
// Colour marks are the same as in questions.js: [who] ~verb~ {when} ^wrong^.
//
// teach: { m: what Moss says, b: lines on the board. A line in [ ] brackets as a list has a left part, a right part and a note.
// std: only for these Standards (leave out for everyone). tries: three practice sentences, or a set for each Standard.
// PLAN in questions.js says which lesson belongs to which Standard and chapter.
// { t: sentence with _, o: 'right|wrong|wrong', hint, why }
//        tip: the name of a rule in TIPS (questions.js). Leave it out when the answer is also the name of the rule.
//        or { spot: sentence with one wrong word, bad, fix, hint, why }
// ask:   what Moss says when a hint has no recording yet.
// wise:  Moss's words when the chapter is finished.

const LESSONS = {
  // ----- Standard 1 -----
  not: { // is not, are not, and questions
    teach: [
      { m: 'Grumble guesses. We think. First I ask: who is the sentence about? I paint that word blue.', b: ['[Grumble] ~is not~ kind.', '[We] ~are not~ scared.'] },
      { m: 'To say no, put ~not~ after the verb. The key stays the same!', b: [['[I]', '~am not~'], ['[he] [she] [it]', '~is not~', 'one'], ['[you] [we] [they]', '~are not~', 'you, or many']] },
      { m: 'In a question, the verb jumps to the front. Look behind it to find [who].', b: ['[She] ~is~ here.', '~Is~ [she] here?', '~Are~ [you] here?'] },
      { m: 'Watch me think. Who? The owl. One owl is [it]. I want to say no. So I choose ~is not~.', b: [['1. Who?', '[The owl]', 'one'], ['2. Say no', 'add ~not~'], ['3. The verb', '~is not~'], '[The owl] ~is not~ asleep.'] }
    ],
    tries: [
      { t: '[He] _ tall. He is small.', o: 'is not|are not|am not', hint: 'Who? [He]. Is that one, or many?', tip: 'not', why: '[He] is one person, so we say ~is not~.' },
      { t: '_ [they] your friends?', o: 'Are|Is|Am', hint: 'This is a question, so [who] comes after the verb.', why: '[They] are many, so the key is ~Are~.' },
      { spot: 'We is not sad.', bad: 'is', fix: 'are', hint: '[We] means you and me. Is that one, or many?', why: '[We] means more than one, so the key is ~are~.' }
    ],
    ask: 'First I ask: who is the sentence about?', wise: 'To say no, keep your key and add "not".'
  },
  like: { // like, likes
    teach: [
      { m: 'Look closely. [I] ~like~ tea. [Aria] ~likes~ cats. One little letter is different. Can you find it?', b: ['[I] ~like~ tea.', '[Aria] ~likes~ cats.'] },
      { m: '[He], [she] and [it] love the letter s.', b: [['[I] [you] [we] [they]', '~like~'], ['[he] [she] [it]', '~likes~', 'add s']] },
      { m: 'Long names can trick you. So change the name to a small word. Now the key is easy to find.', b: [['[My cat]', '[it] ~eats~'], ['[The boys]', '[they] ~eat~']] },
      { m: 'Watch me think. Who? The camel. One camel is [it]. And [it] loves the letter s. So I choose ~drinks~.', b: [['1. Who?', '[The camel]'], ['2. Small word', '[it]', 'loves s'], ['3. The verb', '~drinks~'], '[The camel] ~drinks~ water.'] }
    ],
    tries: [
      { t: '[You] _ the drum.', o: 'play|plays|playing', hint: 'Who? [You]. Does [you] love the letter s?', tip: 'plain', why: 'Only [he], [she] and [it] need an s. So [you] ~play~.' },
      { t: '[She] _ to school {every day}.', o: 'runs|run|running', hint: '{Every day} means again and again. And who? [She].', tip: 's', why: 'It happens again and again, and [she] loves the letter s: ~runs~.' },
      { spot: 'He play chess every day.', bad: 'play', tip: 's', fix: 'plays', hint: 'Which letter does [he] love?', why: '[He] loves the letter s, so we say ~plays~.' }
    ],
    ask: 'He, she and it love the letter s.', wise: 'He, she and it love the letter s.'
  },
  dont: { // don't, doesn't
    teach: [
      { m: "Now learn to say no. We have two helpers: ~don't~ and ~doesn't~.", b: ["[I] ~don't like~ smoke.", "[Aria] ~doesn't like~ smoke."] },
      { m: "~Don't~ is short for ~do not~. ~Doesn't~ is short for ~does not~.", b: [['[I] [you] [we] [they]', "~don't~", 'do not'], ['[he] [she] [it]', "~doesn't~", 'does not']] },
      { m: '~Do~ and ~does~ are helpers. When ~does~ comes, it takes the letter s away. So ~have~ stays plain.', b: ['[She] ~has~ a map.', '[She] ~does not have~ a map.', "[She] ~doesn't have~ a map."] },
      { m: "Watch me think. Who? The bat. One bat is [it]. So I choose ~doesn't~. Then a plain verb: ~like~.", b: [['1. Who?', '[The bat]', 'one'], ['2. Helper', "~doesn't~"], ['3. Plain verb', '~like~'], "[The bat] ~doesn't like~ the sun."] }
    ],
    tries: [
      { t: '[We] _ like smoke.', o: "don't|doesn't|isn't", hint: 'Who? [We]. Does [we] love the letter s?', tip: 'dont', why: "[We] means more than one, so we say ~don't~." },
      { t: '[He] ~does not~ _ a map.', o: 'have|has|having', hint: 'Look! ~Does~ already took the letter s.', tip: 'havedo', why: 'After ~does not~, the verb stays plain: ~have~.' },
      { spot: "She don't eat fish.", bad: "don't", fix: "doesn't", hint: 'Which letter does [she] love?', tip: 'doesntuse', why: "[She] loves the letter s, so we say ~doesn't~." }
    ],
    ask: 'He, she and it love the letter s.', wise: 'Choose your helper. Then keep the verb plain.'
  },
  // ----- Standard 2 -----
  days: { // play, plays, with days of the week
    teach: [
      { m: 'Ah, young knight. A sword wins one fight. A sharp mind wins them all. Look first. Then leap!' },
      { m: 'Does it happen again and again? Use the plain verb. But remember, [he], [she] and [it] love the letter s.', b: [['[I] [you] [we] [they]', '~walk~'], ['[he] [she] [it]', '~walks~', 'add s']] },
      { m: 'Purple words tell you when. {On Sundays} means every Sunday, again and again.', b: ['[I] ~swim~ {on Sundays}.', '[Mei Ling] ~swims~ {on Mondays}.'] },
      { m: 'Long names can trick you. So change the name to a small word. Now the key is easy to find.', b: [['[My sister]', '[she] ~plays~'], ['[My brothers]', '[they] ~play~']] },
      { m: 'Watch me think. Who? Ravi. [Ravi] is [he]. And [he] loves the letter s. So I choose ~runs~.', b: [['1. Who?', '[Ravi]'], ['2. Small word', '[he]', 'loves s'], ['3. The verb', '~runs~'], '[Ravi] ~runs~ {on Fridays}.'] }
    ],
    tries: [
      { t: '[Ravi and Ali] _ chess {on Mondays}.', o: 'play|plays|playing', hint: 'Two names. Which small word can you use?', tip: 'plain', why: '[Ravi and Ali] are [they], so there is no s: ~play~.' },
      { t: '[My brother] _ TV {on Fridays}.', o: 'watches|watch|watching', hint: '[My brother] is [he]. Which letter does [he] love?', tip: 's', why: '[He] loves the letter s, so we say ~watches~.' },
      { spot: 'My sister sing every morning.', bad: 'sing', tip: 's', fix: 'sings', hint: '[My sister] is [she]. Which letter does [she] love?', why: '[She] loves the letter s, so we say ~sings~.' }
    ],
    ask: 'He, she and it love the letter s.', wise: 'Find the small word. Then listen for the letter s.'
  },
  there: { // there is, there are
    teach: [
      { m: 'It is dark here. What is in this forest? ~There is~ and ~there are~ help you tell your friends.', b: ['~There is~ [a door].', '~There are~ [two windows].'] },
      { m: 'Sometimes the verb comes first, and [who] hides behind it. Look past the gap!', b: ['There ~is~ [one owl].', 'There ~are~ [three owls].'] },
      { m: 'One thing? Say ~there is~. Two, three or many? Say ~there are~.', b: [['[a lamp]', '~there is~', 'one'], ['[two lamps]', '~there are~', 'many']] },
      { m: 'In a question, the verb jumps to the front. Look behind it to find [who].', b: ['There ~is~ [a key].', '~Is~ there [a key]?', '~Are~ there [any keys]?'] },
      { m: 'Watch me think. I look past the gap. Five bats! That is many. So I choose ~are~.', b: [['1. Look past', '[five bats]'], ['2. One or many?', 'many'], ['3. The verb', '~are~'], 'There ~are~ [five bats] in the tree.'] }
    ],
    tries: [
      { t: 'There _ [three ducks] on the lake.', o: 'are|is|am', hint: 'Look past the gap. How many ducks?', tip: 'thereare', why: '[Three ducks] are many, so the key is ~are~.' },
      { t: 'There _ [a chair] in the room.', o: 'is|are|am', hint: 'Look past the gap. How many chairs?', tip: 'thereis', why: '[A chair] is one thing, so we say ~is~.' },
      { spot: 'There is two beds here.', bad: 'is', fix: 'are', hint: 'How many beds? Look for the "s".', tip: 'thereare', why: '[Two beds] are many, so we say ~are~.' }
    ],
    ask: '', wise: 'Look past the gap. Then count.'
  },
  can: { // can, can't
    teach: [
      { m: 'This mountain asks every knight a question. What ~can~ you do? We use ~can~ for the things we are able to do.', b: ['[I] ~can climb~.', "[I] ~can't fly~."] },
      { m: '~Can~ is strong. It is the same for everyone. Even [he], [she] and [it]! And the next verb stays plain.', b: [['[I] [you] [we] [they]', '~can jump~'], ['[he] [she] [it]', '~can jump~', 'no s']] },
      { m: "To say no, use ~can't~. It is short for ~cannot~.", b: ['[A fish] ~can swim~.', "[A fish] ~can't walk~."] },
      { m: 'In a question, the verb jumps to the front. Look behind it to find [who].', b: ['[You] ~can~ ~swim~.', '~Can~ [you] ~swim~?'] },
      { m: 'Watch me think. I see ~can~. It does all the work. So the next verb stays plain: ~run~.', b: [['1. I see', '~can~'], ['2. Next verb', 'plain', 'no s'], ['3. The verb', '~run~'], '[The goat] ~can run~.'] }
    ],
    tries: [
      { t: '[We] ~can~ _ a tree.', o: 'climb|climbs|climbing', hint: 'You can see ~can~. How does the next verb stay?', tip: 'can', why: 'After ~can~, the verb stays plain: ~climb~.' },
      { t: "[A cat] ~can't~ _.", o: 'fly|flies|flying', hint: "~Can't~ does all the work. Is the next verb plain?", tip: 'can', why: "After ~can't~, the verb stays plain: ~fly~." },
      { spot: 'She can swims.', bad: 'swims', fix: 'swim', hint: '~Can~ does all the work. Is the next verb plain?', tip: 'can', why: 'After ~can~, there is no s: ~swim~.' }
    ],
    ask: '', wise: 'Can does all the work, so the next verb stays plain.'
  },
  now: { // is wearing, are building
    teach: [
      { m: 'Look at the sand. Every footprint tells a story. In a sentence, purple clue words are the footprints. Follow them!', b: [['{on Sundays}', 'again and again'], ['{Look!} {now}', 'happening']] },
      { m: 'Is it happening in front of you? Use ~is~ or ~are~, and add "ing" to the verb.', b: ['{Look!} [He] ~is jumping~.', '{Look!} [They] ~are jumping~.'] },
      { m: 'We talk about clothes in the same way. What is [Leo] ~wearing~ {now}?', b: ['[I] ~am wearing~ a hat.', '[Leo] ~is wearing~ a helmet.', '[They] ~are wearing~ boots.'] },
      { m: 'Watch me think. Look! It is happening now. Who? The camels. They are many. So I choose ~are walking~.', b: [['1. When?', '{now}', 'happening'], ['2. Who?', '[The camels]', 'many'], ['3. The verb', '~are walking~'], '{Look!} [The camels] ~are walking~.'] }
    ],
    tries: [
      { t: '{Look!} [The dog] ~is~ _.', o: 'barking|bark|barks', hint: '{Look!} It is happening now. You can see ~is~.', tip: 'ing', why: 'It is happening now, so ~is~ goes with "ing": ~barking~.' },
      { t: '[We] _ boots {now}.', o: 'are wearing|is wearing|wears', hint: 'It is happening {now}. And who? [We].', tip: 'ing', why: '[We] means more than one, so we say ~are wearing~.' },
      { spot: 'He is wear a hat.', bad: 'wear', fix: 'wearing', hint: 'You can see ~is~. What does the next verb need?', tip: 'ing', why: 'It is happening now, so ~is~ goes with "ing": ~wearing~.' }
    ],
    ask: '', wise: 'If you can see it happening, add "ing".'
  },
  doq: { // Do you ...? Does she ...?
    teach: [
      { m: 'You have come far, my friend. One secret is left. A wise knight is never afraid to ask!', b: ['~Do~ [you] ~like~ this hat?', '~Does~ [she] ~like~ these shoes?'] },
      { m: '~Do~ is for almost everyone. ~Does~ is special. It is only for one [he], [she] or [it].', b: [['[I] [you] [we] [they]', '~Do~'], ['[he] [she] [it]', '~Does~', 'one']] },
      { m: '~Do~ and ~does~ are helpers. When ~does~ comes, it takes the letter s away. So ~have~ stays plain.', b: ['[She] ~has~ a map.', '~Does~ [she] ~have~ a map?', '~Do~ [you] ~have~ a map?'] },
      { m: 'Watch me think. Who? The king. One king is [he]. So I ask with ~does~. Then a plain verb: ~live~.', b: [['1. Who?', '[The king]', 'one'], ['2. Helper', '~Does~'], ['3. Plain verb', '~live~'], '~Does~ [the king] ~live~ here?'] }
    ],
    tries: [
      { t: '_ [you] ~like~ apples?', o: 'Do|Does|Are', hint: 'This is a question, so [who] comes after the verb.', tip: 'doq', why: 'Only [he], [she] and [it] take ~does~. So we say ~Do~.' },
      { t: '_ [your mother] ~cook~ rice?', o: 'Does|Do|Is', hint: 'Change [your mother] to a small word: [she].', tip: 'doesq', why: '[Your mother] is [she], so we say ~Does~.' },
      { spot: 'Does he likes fish?', bad: 'likes', fix: 'like', hint: 'Look! ~Does~ already took the letter s.', tip: 'helper', why: 'After ~does~, the verb stays plain: ~like~.' }
    ],
    ask: 'He, she and it love the letter s.', wise: 'You looked first. Then you leaped. I have no more to teach you!'
  },
  // ----- Standard 3 -----
  habit: { // every day or now?
    teach: [
      { m: 'Ah, young knight. A sword wins one fight. A sharp mind wins them all. Look first. Then leap!' },
      { m: 'Does it happen again and again? Use the plain verb. But remember, [he], [she] and [it] love the letter s.', b: [['[I] [you] [we] [they]', '~walk~'], ['[he] [she] [it]', '~walks~', 'add s']] },
      { m: 'Is it happening in front of you? Use ~is~ or ~are~, and add "ing" to the verb.', b: [['{every day}', '[He] ~jumps~.', 'habit'], ['{now}', '[He] ~is jumping~.', 'happening']] },
      { m: 'Four more clue words tell you about a habit: {always}, {often}, {sometimes} and {never}.', b: [['{always}', 'every time'], ['{often}', 'many times'], ['{sometimes}', 'a few times'], ['{never}', 'not one time']] },
      { m: 'Long names can trick you. So change the name to a small word. Now the key is easy to find.', b: [['[My uncle]', '[he] ~cooks~'], ['[Ali and I]', '[we] ~cook~']] },
      { m: 'Watch me think. The clue is {now}. So it is happening. Who? The boys. So I choose ~are running~.', b: [['1. The clue', '{now}', 'happening'], ['2. Who?', '[The boys]', 'many'], ['3. The verb', '~are running~'], '[The boys] ~are running~ {now}.'] }
    ],
    tries: [
      { t: '[She] {always} _ her room.', o: 'cleans|clean|cleaning', hint: '{Always} is a habit. Which letter does [she] love?', tip: 's', why: 'It is a habit, and [she] loves the letter s: ~cleans~.' },
      { t: '[They] _ a game {now}.', o: 'are playing|play|plays', hint: 'Follow the clue: {now}. Is it a habit?', tip: 'ing', why: 'It is happening {now}, so we say ~are playing~.' },
      { spot: 'He never eat fish.', bad: 'eat', fix: 'eats', hint: 'Which letter does [he] love?', tip: 's', why: '[He] loves the letter s, so we say ~eats~.' }
    ],
    ask: '', wise: 'Every day, or now? Let the clue word choose.'
  },
  // ----- Used by more than one Standard, or from the first version -----
  amis: { // am, is, are
    teach: [
      { m: 'Ah, young knight. A sword wins one fight. A sharp mind wins them all. Look first. Then leap!' },
      { m: 'Grumble guesses. We think. First I ask: who is the sentence about? I paint that word blue.', b: ['[Aria] ~is~ kind.', '[The dogs] ~are~ loud.'] },
      { m: 'Orange words are verbs. ~Am~, ~is~ and ~are~ are like three keys. Each key fits its own door.', b: [['[I]', '~am~', 'only I'], ['[he] [she] [it]', '~is~', 'one'], ['[you] [we] [they]', '~are~', 'you, or many']] },
      { m: 'Now watch me think. Who? The stars. One, or many? Many. So my key is ~are~.', b: [['1. Who?', '[The stars]'], ['2. One or many?', 'many'], ['3. The key', '~are~'], '[The stars] ~are~ bright.'] }
    ],
    tries: [
      { t: '[The sun] _ hot.', o: 'is|are|am', hint: 'Who? [The sun]. Is that one, or many?', why: '[The sun] is one thing, so the key is ~is~.' },
      { t: '[We] _ brave.', o: 'are|is|am', hint: '[We] means you and me. Is that one, or many?', why: '[We] means more than one, so the key is ~are~.' },
      { spot: 'I is a good friend.', bad: 'is', fix: 'am', hint: 'Look at the word after [I].', why: '[I] has its own key. It is ~am~.' }
    ],
    ask: 'First I ask: who is the sentence about?',
    wise: 'Look for who. Then choose your key.'
  },
  waswere: { // was, were
    teach: [
      { m: 'Listen. This old forest remembers. When a day is over, the verb must change too. Do you know why? So your friend knows it is finished.', b: [['{today}', '[I] ~am~ here.', 'now'], ['{yesterday}', '[I] ~was~ here.', 'finished']] },
      { m: 'You know these doors already. ~Am~ and ~is~ turn into ~was~. ~Are~ turns into ~were~.', b: [['~am~  ~is~', '~was~', 'I, he, she, it'], ['~are~', '~were~', 'you, we, they']] },
      { m: 'So a wise knight asks two questions. {When}? Then [who]? Purple words tell you when.', b: [['{yesterday}', 'the day is over'], ['{last night}', 'the night is over'], ['{last week}', 'the week is over']] },
      { m: 'Remember my trick for long names. Change them to a small word.', b: [['[Ravi]', '[he] ~was~'], ['[My shoes]', '[they] ~were~'], ['[Ali and I]', '[we] ~were~']] },
      { m: 'In a question, the verb jumps to the front. Look behind it to find [who].', b: ['~Were~ [you] at home?', 'There ~was~ [one owl].', 'There ~were~ [many owls].'] },
      { m: 'Watch me think. When? Last night, so it is finished. Who? The owls. They are many. So I choose ~were~.', b: [['1. When?', '{last night}'], ['2. Who?', '[The owls]', 'many'], ['3. The verb', '~were~'], '[The owls] ~were~ awake {last night}.'] }
    ],
    tries: [
      { t: 'There _ [two owls] in the tree {last night}.', o: 'were|was|are', hint: 'When? {Last night}. Now look past the gap. How many?', why: '[Two owls] are many, and the night is over. So we say ~were~.' },
      { t: '_ [your sister] sick {yesterday}?', o: 'Was|Were|Is', hint: '[Who] comes after the verb. Is it one, or many?', why: '[Your sister] is [she], and the day is over. So we say ~Was~.' },
      { spot: 'Siti and I was at home yesterday.', bad: 'was', fix: 'were', hint: 'Which small word means "Siti and I"?', why: '[Siti and I] means [we], so we say ~were~.' }
    ],
    ask: 'When? Then who?',
    wise: 'Ask when. Then ask who. Now the past is easy.'
  },
  have: { // has, have (and had in Standard 3)
    teach: [
      { std: [2, 3], m: 'You learned to say what you ~are~. Now learn to say what is yours. That is the work of ~have~ and ~has~.', b: ['[I] ~have~ a staff.', '[Aria] ~has~ a crown.'] },
      { std: [1], m: 'Now learn to say what is yours. That is the work of ~have~ and ~has~.', b: ['[I] ~have~ a staff.', '[Aria] ~has~ a crown.'] },
      { m: '~Have~ is for almost everyone. ~Has~ is special. It is only for one [he], [she] or [it].', b: [['[I] [you] [we] [they]', '~have~'], ['[he] [she] [it]', '~has~', 'one']] },
      { std: [1], m: '[He], [she] and [it] love the letter s.', b: [['[he]', '~is~  ~has~'], ['[she]', '~is~  ~has~'], ['[it]', '~is~  ~has~']] },
      { std: [3], m: 'Here is an old secret. [He], [she] and [it] love the letter s. Listen: is, was, has. Do you hear it?', b: [['[he]', '~is~  ~was~  ~has~'], ['[she]', '~is~  ~was~  ~has~'], ['[it]', '~is~  ~was~  ~has~']] },
      { std: [3], m: 'Long names? Use the trick again. Find the small word first.', b: [['[My sister]', '[she] ~has~'], ['[The girls]', '[they] ~have~'], ['[A rabbit]', '[it] ~has~']] },
      { std: [3], m: '~Do~ and ~does~ are helpers. When ~does~ comes, it takes the letter s away. So ~have~ stays plain.', b: ['[She] ~has~ a map.', '[She] ~does not have~ a map.', '~Do~ [you] ~have~ a map?'] },
      { std: [3], m: 'Two more secrets. In the past, everyone says ~had~. And [every child] means one child at a time.', b: [['{yesterday}', '[I] [she] [they] ~had~'], ['[Every child]', '~has~', 'one at a time']] },
      { m: 'Watch me think. Who? The bear. One bear is [it]. And [it] loves the letter s. So I choose ~has~.', b: [['1. Who?', '[The bear]'], ['2. Small word', '[it]', 'loves s'], ['3. The verb', '~has~'], '[The bear] ~has~ a warm cave.'] }
    ],
    tries: { 1: [
      { t: '[You] _ a warm coat.', o: 'have|has|having', hint: 'Who? [You]. Does [you] love the letter s?', why: 'Only [he], [she] and [it] take ~has~. So [you] ~have~.' },
      { t: '[She] _ a red hat.', o: 'has|have|having', hint: 'Who? [She]. Which verb ends with s?', why: '[She] loves the letter s, so we say ~has~.' },
      { spot: 'He have a big dog.', bad: 'have', fix: 'has', hint: 'Which letter does [he] love?', why: '[He] loves the letter s, so we say ~has~.' }
    ], 3: [
      { t: '[He] ~does not~ _ a map.', o: 'have|has|had', hint: 'Look! ~Does~ already took the letter s.', tip: 'havedo', why: 'After ~does not~, the verb stays plain: ~have~.' },
      { t: '[They] _ a picnic {last Sunday}.', o: 'had|have|has', hint: 'Look at the purple words first. Is it finished?', why: '{Last Sunday} is over. In the past, everyone says ~had~.' },
      { spot: 'Every pupil have a pencil.', bad: 'have', fix: 'has', hint: '[Every pupil] means one pupil at a time.', tip: 'every', why: '[Every pupil] is one at a time, so we say ~has~.' }
    ] },
    ask: 'He, she and it love the letter s.',
    wise: 'He, she and it love the letter s.'
  },
  past: { // past verbs
    teach: [
      { m: 'Look at the sand. Every footprint tells a story. In a sentence, purple clue words are the footprints. Follow them!', b: [['{every day}', 'again and again'], ['{yesterday}', 'finished'], ['{Look!} {now}', 'happening']] },
      { m: 'Does it happen again and again? Use the plain verb. But remember, [he], [she] and [it] love the letter s.', b: [['[I] [you] [we] [they]', '~walk~'], ['[he] [she] [it]', '~walks~', 'add s']] },
      { m: 'Is it finished? Then most verbs grow a tail. The tail is "ed".', b: [['{every day}', '[I] ~jump~'], ['{yesterday}', '[I] ~jumped~', 'add ed']] },
      { m: 'Is it happening in front of you? Use ~is~ or ~are~, and add "ing" to the verb.', b: ['{Look!} [He] ~is jumping~.', '{Look!} [They] ~are jumping~.'] },
      { m: 'Some old verbs do not want a tail. They change their shape. Wise knights learn them by heart.', b: [['~go~', '~went~'], ['~see~', '~saw~'], ['~eat~', '~ate~'], ['~fly~', '~flew~']] },
      { m: '~Does~ and ~did~ are helpers. They carry the s, and they carry the past. So the next verb stays plain.', b: ['[She] ~does not eat~ fish.', '~Did~ [you] ~eat~ fish?'] },
      { m: 'Watch me think. When? Yesterday, so it is finished. The verb is ~cook~. It needs a tail. ~Cooked~!', b: [['1. When?', '{yesterday}', 'finished'], ['2. The tail', 'ed'], ['3. The verb', '~cooked~'], '[Dad] ~cooked~ {yesterday}.'] }
    ],
    tries: [
      { t: '[We] _ a snake {last week}.', o: 'saw|see|seen', hint: '{Last week} is finished. ~See~ is an old verb. It changes its shape.', tip: 'irr', why: '{Last week} is finished, and ~see~ changes to ~saw~.' },
      { t: '[He] ~did not~ _ lunch.', o: 'eat|ate|eats', hint: 'Look! ~Did~ already carries the past.', tip: 'doesnt', why: 'After ~did not~, the verb stays plain: ~eat~.' },
      { spot: 'Yesterday I goed to the shop.', bad: 'goed', fix: 'went', hint: 'One of these verbs does not want a tail.', tip: 'irr', why: '~Go~ is an old verb. It changes its shape to ~went~.' }
    ],
    ask: 'Follow the footprint: yesterday. Is it finished?',
    wise: 'Follow the clue words, and the verb will find you.'
  },
  future: { // will, going to
    teach: [
      { m: 'You have come far, my friend. One secret is left. Nobody can see tomorrow. But grammar can speak about it!', b: [['{tomorrow}', 'not here yet'], ['{next week}', 'not here yet'], ['{later}', 'not here yet']] },
      { m: '~Will~ opens the door to the future. It is the same for everyone. Even [he], [she] and [it]!', b: [['[I] [you] [we] [they]', '~will help~'], ['[he] [she] [it]', '~will help~', 'no s']] },
      { m: '~Will~ is strong. It does all the work alone. So the next verb stays plain. No s. No ed.', b: ['[She] ~will help~.', '[She] ~will~ ^helps^.', '[She] ~will~ ^helped^.'] },
      { m: 'Do you have a plan? Then you can say ~going to~. After it, the verb is plain again.', b: ['[I] ~am going to swim~.', '[She] ~is going to swim~.', '[They] ~are going to swim~.'] },
      { m: 'Here is a riddle. What is the plain verb of ~am~, ~is~ and ~are~? It is ~be~! So we say ~will be~.', b: [['{now}', '[I] ~am~ eight.'], ['{next year}', '[I] ~will be~ nine.']] },
      { m: 'One last trap. Do not run to ~will~ every time. Read the clue! {Now} is not {tomorrow}.', b: [['{now}', '[They] ~are~ here.'], ['{tomorrow}', '[They] ~will be~ here.']] },
      { m: 'Watch me think. When? Tomorrow. It is not here yet, so I need ~will~. Then a plain verb: ~visit~.', b: [['1. When?', '{tomorrow}', 'not here yet'], ['2. The door', '~will~'], ['3. Plain verb', '~visit~'], '[We] ~will visit~ Grandma {tomorrow}.'] }
    ],
    tries: [
      { t: '{Tomorrow} [it] _ cold.', o: 'will be|was|were', tip: 'will', hint: 'Not here yet. And the plain verb of ~is~ is ~be~.', why: '{Tomorrow} is not here yet, so ~is~ becomes ~will be~.' },
      { t: '_ [they] ~help~ us {tomorrow}?', o: 'Will|Are|Did', hint: 'A question about the future. Which word goes with plain ~help~?', why: '{Tomorrow} is the future, and ~help~ is plain. So we say ~Will~.' },
      { spot: 'We are going to played later.', bad: 'played', fix: 'play', tip: 'going', hint: 'After ~going to~, the verb stays plain.', why: 'After ~going to~, there is no "ed": ~play~.' }
    ],
    ask: 'Will does all the work. Is the next verb plain?',
    wise: 'You looked first. Then you leaped. I have no more to teach you!'
  }
};

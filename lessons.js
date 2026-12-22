// GRAMMAR KNIGHT: WIZARD MOSS'S LESSONS
// Each chapter is taught in four steps before the run becomes dangerous:
//   1. Meet it:  Moss explains the idea and why it works.
//   2. Watch it: he thinks aloud through one sentence.
//   3. Try it:   three sentences with no clock and no hearts to lose. The first one comes with help.
//   4. Use it:   the pupil fixes Grumble's sentence, then passes one safe gate on the road.
// Colour marks are the same as in questions.js: [who] ~verb~ {when} ^wrong^.
//
// teach: { m: what Moss says, b: lines on the board. A line in [ ] brackets as a list has a left part, a right part and a note.
//          std: only for these Standards (leave out for everyone) }
// tries: for Standard 1, 2 and 3. { t: sentence with _, o: 'right|wrong|wrong', hint, why }
//        tip: the name of a rule in TIPS (questions.js). Leave it out when the answer is also the name of the rule.
//        or { spot: sentence with one wrong word, bad, fix, hint, why }
// wise:  Moss's words when the chapter is finished.

const LESSONS = [
  { // Chapter 1: am, is, are
    teach: [
      { m: 'Ah, young knight. A sword wins one fight. A sharp mind wins them all. Look first. Then leap!' },
      { m: 'Grumble guesses. We think. First I ask: who is the sentence about? I paint that word blue.', b: ['[Aria] ~is~ kind.', '[The dogs] ~are~ loud.'] },
      { m: 'Orange words are verbs. ~Am~, ~is~ and ~are~ are like three keys. Each key fits its own door.', b: [['[I]', '~am~', 'only I'], ['[he] [she] [it]', '~is~', 'one'], ['[you] [we] [they]', '~are~', 'you, or many']] },
      { std: [2, 3], m: 'Long names can trick you. So change the name to a small word. Now the key is easy to find.', b: [['[My father]', '[he] ~is~'], ['[The books]', '[they] ~are~'], ['[My brother and I]', '[we] ~are~']] },
      { std: [3], m: 'Sometimes the verb comes first, and [who] hides behind it. Look past the gap!', b: ['~Is~ [your father] here?', 'There ~is~ [one bird].', 'There ~are~ [two birds].'] },
      { m: 'Now watch me think. Who? The stars. One, or many? Many. So my key is ~are~.', b: [['1. Who?', '[The stars]'], ['2. One or many?', 'many'], ['3. The key', '~are~'], '[The stars] ~are~ bright.'] }
    ],
    tries: [0, [
      { t: '[The sun] _ hot.', o: 'is|are|am', hint: 'Who? [The sun]. Is that one, or many?', why: '[The sun] is one thing, so the key is ~is~.' },
      { t: '[We] _ brave.', o: 'are|is|am', hint: '[We] means you and me. Is that one, or many?', why: '[We] means more than one, so the key is ~are~.' },
      { spot: 'I is a good friend.', bad: 'is', fix: 'am', hint: 'Look at the word after [I].', why: '[I] has its own key. It is ~am~.' }
    ], [
      { t: '[My mother] _ at work.', o: 'is|are|am', hint: 'Change [my mother] to a small word: [she].', why: '[My mother] is [she], so the key is ~is~.' },
      { t: '[Ali and Ravi] _ funny.', o: 'are|is|am', hint: 'Two names. Which small word can you use?', why: '[Ali and Ravi] are [they], so the key is ~are~.' },
      { spot: 'The flowers is red.', bad: 'is', fix: 'are', hint: 'How many flowers? Look for the "s".', why: '[The flowers] are [they], so the key is ~are~.' }
    ], [
      { t: 'There _ [three ducks] on the lake.', o: 'are|is|am', hint: 'Look past the gap. How many ducks?', why: '[Three ducks] are many, so the key is ~are~.' },
      { t: '_ [your shoes] new?', o: 'Are|Is|Am', hint: 'This is a question, so [who] comes after the verb.', why: '[Your shoes] are [they], so the key is ~Are~.' },
      { spot: 'My sister and I is hungry.', bad: 'is', fix: 'are', hint: 'Which small word means "my sister and I"?', why: '[My sister and I] means [we], so the key is ~are~.' }
    ]],
    wise: 'Look for who. Then choose your key.'
  },
  { // Chapter 2: was, were
    teach: [
      { m: 'Listen. This old forest remembers. When a day is over, the verb must change too. Do you know why? So your friend knows it is finished.', b: [['{today}', '[I] ~am~ here.', 'now'], ['{yesterday}', '[I] ~was~ here.', 'finished']] },
      { m: 'You know these doors already. ~Am~ and ~is~ turn into ~was~. ~Are~ turns into ~were~.', b: [['~am~  ~is~', '~was~', 'I, he, she, it'], ['~are~', '~were~', 'you, we, they']] },
      { m: 'So a wise knight asks two questions. {When}? Then [who]? Purple words tell you when.', b: [['{yesterday}', 'the day is over'], ['{last night}', 'the night is over'], ['{last week}', 'the week is over']] },
      { std: [2, 3], m: 'Remember my trick for long names. Change them to a small word.', b: [['[Ravi]', '[he] ~was~'], ['[My shoes]', '[they] ~were~'], ['[Ali and I]', '[we] ~were~']] },
      { std: [3], m: 'In a question, the verb jumps to the front. Look behind it to find [who].', b: ['~Were~ [you] at home?', 'There ~was~ [one owl].', 'There ~were~ [many owls].'] },
      { m: 'Watch me think. When? Last night, so it is finished. Who? The owls. They are many. So I choose ~were~.', b: [['1. When?', '{last night}'], ['2. Who?', '[The owls]', 'many'], ['3. The verb', '~were~'], '[The owls] ~were~ awake {last night}.'] }
    ],
    tries: [0, [
      { t: '[He] _ hungry {last night}.', o: 'was|were|is', hint: 'When? {Last night}, so it is finished. Who? [He].', why: '[He] is one person, and the night is over. So we say ~was~.' },
      { t: '[We] _ happy {yesterday}.', o: 'were|was|are', hint: 'When? Then who? [We] is more than one.', why: '{Yesterday} is over, and [we] are many. So we say ~were~.' },
      { spot: 'They was late yesterday.', bad: 'was', fix: 'were', hint: 'The time is right. Does the verb fit [they]?', why: '[They] are many, so we say ~were~.' }
    ], [
      { t: '[My friends] _ here {yesterday}.', o: 'were|was|are', hint: 'When? {Yesterday}. Change [my friends] to a small word.', why: '[My friends] are [they], and the day is over. So we say ~were~.' },
      { t: '[The soup] _ hot {last night}.', o: 'was|were|is', hint: 'When? Then who? Is soup one thing, or many?', why: '[The soup] is [it], and the night is over. So we say ~was~.' },
      { spot: 'The cats was hungry last night.', bad: 'was', fix: 'were', hint: 'How many cats? Look for the "s".', why: '[The cats] are [they], so we say ~were~.' }
    ], [
      { t: 'There _ [two owls] in the tree {last night}.', o: 'were|was|are', hint: 'When? {Last night}. Now look past the gap. How many?', why: '[Two owls] are many, and the night is over. So we say ~were~.' },
      { t: '_ [your sister] sick {yesterday}?', o: 'Was|Were|Is', hint: '[Who] comes after the verb. Is it one, or many?', why: '[Your sister] is [she], and the day is over. So we say ~Was~.' },
      { spot: 'Siti and I was at home yesterday.', bad: 'was', fix: 'were', hint: 'Which small word means "Siti and I"?', why: '[Siti and I] means [we], so we say ~were~.' }
    ]],
    wise: 'Ask when. Then ask who. Now the past is easy.'
  },
  { // Chapter 3: has, have
    teach: [
      { m: 'You learned to say what you ~are~. Now learn to say what is yours. That is the work of ~have~ and ~has~.', b: ['[I] ~have~ a staff.', '[Aria] ~has~ a crown.'] },
      { m: '~Have~ is for almost everyone. ~Has~ is special. It is only for one [he], [she] or [it].', b: [['[I] [you] [we] [they]', '~have~'], ['[he] [she] [it]', '~has~', 'one']] },
      { m: 'Here is an old secret. [He], [she] and [it] love the letter s. Listen: is, was, has. Do you hear it?', b: [['[he]', '~is~  ~was~  ~has~'], ['[she]', '~is~  ~was~  ~has~'], ['[it]', '~is~  ~was~  ~has~']] },
      { std: [2, 3], m: 'Long names? Use the trick again. Find the small word first.', b: [['[My sister]', '[she] ~has~'], ['[The girls]', '[they] ~have~'], ['[A rabbit]', '[it] ~has~']] },
      { std: [3], m: '~Do~ and ~does~ are helpers. When ~does~ comes, it takes the letter s away. So ~have~ stays plain.', b: ['[She] ~has~ a map.', '[She] ~does not have~ a map.', '~Do~ [you] ~have~ a map?'] },
      { std: [3], m: 'Two more secrets. In the past, everyone says ~had~. And [every child] means one child at a time.', b: [['{yesterday}', '[I] [she] [they] ~had~'], ['[Every child]', '~has~', 'one at a time']] },
      { m: 'Watch me think. Who? The bear. One bear is [it]. And [it] loves the letter s. So I choose ~has~.', b: [['1. Who?', '[The bear]'], ['2. Small word', '[it]', 'loves s'], ['3. The verb', '~has~'], '[The bear] ~has~ a warm cave.'] }
    ],
    tries: [0, [
      { t: '[You] _ a warm coat.', o: 'have|has|having', hint: 'Who? [You]. Does [you] love the letter s?', why: 'Only [he], [she] and [it] take ~has~. So [you] ~have~.' },
      { t: '[She] _ a red hat.', o: 'has|have|having', hint: 'Who? [She]. Which verb ends with s?', why: '[She] loves the letter s, so we say ~has~.' },
      { spot: 'He have a big dog.', bad: 'have', fix: 'has', hint: 'Which letter does [he] love?', why: '[He] loves the letter s, so we say ~has~.' }
    ], [
      { t: '[Cows] _ four legs.', o: 'have|has|having', hint: 'Change [cows] to a small word.', why: '[Cows] are [they], so we say ~have~.' },
      { t: '[My brother] _ a kite.', o: 'has|have|having', hint: '[My brother] is [he]. Which letter does [he] love?', why: '[My brother] is [he], so we say ~has~.' },
      { spot: 'A cat have a soft tail.', bad: 'have', fix: 'has', hint: 'One cat. Which small word is that?', why: '[A cat] is [it], so we say ~has~.' }
    ], [
      { t: '[He] ~does not~ _ a map.', o: 'have|has|had', hint: 'Look! ~Does~ already took the letter s.', tip: 'havedo', why: 'After ~does not~, the verb stays plain: ~have~.' },
      { t: '[They] _ a picnic {last Sunday}.', o: 'had|have|has', hint: 'Look at the purple words first. Is it finished?', why: '{Last Sunday} is over. In the past, everyone says ~had~.' },
      { spot: 'Every pupil have a pencil.', bad: 'have', fix: 'has', hint: '[Every pupil] means one pupil at a time.', tip: 'every', why: '[Every pupil] is one at a time, so we say ~has~.' }
    ]],
    wise: 'He, she and it love the letter s.'
  },
  { // Chapter 4: present and past
    teach: [
      { m: 'Look at the sand. Every footprint tells a story. In a sentence, purple clue words are the footprints. Follow them!', b: [['{every day}', 'again and again'], ['{yesterday}', 'finished'], ['{Look!} {now}', 'happening']] },
      { m: 'Does it happen again and again? Use the plain verb. But remember, [he], [she] and [it] love the letter s.', b: [['[I] [you] [we] [they]', '~walk~'], ['[he] [she] [it]', '~walks~', 'add s']] },
      { m: 'Is it finished? Then most verbs grow a tail. The tail is "ed".', b: [['{every day}', '[I] ~jump~'], ['{yesterday}', '[I] ~jumped~', 'add ed']] },
      { m: 'Is it happening in front of you? Use ~is~ or ~are~, and add "ing" to the verb.', b: ['{Look!} [He] ~is jumping~.', '{Look!} [They] ~are jumping~.'] },
      { std: [1, 2], m: 'A few old verbs do not want a tail. They change their shape. ~Fly~ becomes ~flew~. Keep that one. You will need it soon!', b: [['~fly~', '~flew~', 'not "flyed"']] },
      { std: [3], m: 'Some old verbs do not want a tail. They change their shape. Wise knights learn them by heart.', b: [['~go~', '~went~'], ['~see~', '~saw~'], ['~eat~', '~ate~'], ['~fly~', '~flew~']] },
      { std: [3], m: '~Does~ and ~did~ are helpers. They carry the s, and they carry the past. So the next verb stays plain.', b: ['[She] ~does not eat~ fish.', '~Did~ [you] ~eat~ fish?'] },
      { m: 'Watch me think. When? Yesterday, so it is finished. The verb is ~cook~. It needs a tail. ~Cooked~!', b: [['1. When?', '{yesterday}', 'finished'], ['2. The tail', 'ed'], ['3. The verb', '~cooked~'], '[Dad] ~cooked~ {yesterday}.'] }
    ],
    tries: [0, [
      { t: '[She] _ to school {every day}.', o: 'runs|run|running', hint: '{Every day} means again and again. And who? [She].', tip: 's', why: 'It happens again and again, and [she] loves the letter s: ~runs~.' },
      { t: '{Yesterday} [we] _ rice.', o: 'cooked|cook|cooks', hint: 'Follow the footprint: {yesterday}. Is it finished?', tip: 'ed', why: '{Yesterday} is finished, so the verb grows a tail: ~cooked~.' },
      { spot: 'He play chess every day.', bad: 'play', tip: 's', fix: 'plays', hint: 'Which letter does [he] love?', why: '[He] loves the letter s, so we say ~plays~.' }
    ], [
      { t: '[Ravi] _ his mother {yesterday}.', o: 'helped|help|helps', hint: 'Follow the footprint: {yesterday}. Is it finished?', tip: 'ed', why: '{Yesterday} is finished, so the verb grows a tail: ~helped~.' },
      { t: '{Look!} [The dog] ~is~ _.', o: 'barking|bark|barks', hint: '{Look!} It is happening now. You can see ~is~.', tip: 'ing', why: 'It is happening now, so ~is~ goes with "ing": ~barking~.' },
      { spot: 'My sister sing every morning.', bad: 'sing', tip: 's', fix: 'sings', hint: '[My sister] is [she]. Which letter does [she] love?', why: '[She] loves the letter s, so we say ~sings~.' }
    ], [
      { t: '[We] _ a snake {last week}.', o: 'saw|see|seen', hint: '{Last week} is finished. ~See~ is an old verb. It changes its shape.', tip: 'irr', why: '{Last week} is finished, and ~see~ changes to ~saw~.' },
      { t: '[He] ~did not~ _ lunch.', o: 'eat|ate|eats', hint: 'Look! ~Did~ already carries the past.', tip: 'doesnt', why: 'After ~did not~, the verb stays plain: ~eat~.' },
      { spot: 'Yesterday I goed to the shop.', bad: 'goed', fix: 'went', hint: 'One of these verbs does not want a tail.', tip: 'irr', why: '~Go~ is an old verb. It changes its shape to ~went~.' }
    ]],
    wise: 'Follow the clue words, and the verb will find you.'
  },
  { // Chapter 5: future
    teach: [
      { m: 'You have come far, my friend. One secret is left. Nobody can see tomorrow. But grammar can speak about it!', b: [['{tomorrow}', 'not here yet'], ['{next week}', 'not here yet'], ['{later}', 'not here yet']] },
      { m: '~Will~ opens the door to the future. It is the same for everyone. Even [he], [she] and [it]!', b: [['[I] [you] [we] [they]', '~will help~'], ['[he] [she] [it]', '~will help~', 'no s']] },
      { m: '~Will~ is strong. It does all the work alone. So the next verb stays plain. No s. No ed.', b: ['[She] ~will help~.', '[She] ~will~ ^helps^.', '[She] ~will~ ^helped^.'] },
      { std: [2, 3], m: 'Do you have a plan? Then you can say ~going to~. After it, the verb is plain again.', b: ['[I] ~am going to swim~.', '[She] ~is going to swim~.', '[They] ~are going to swim~.'] },
      { std: [2, 3], m: 'Here is a riddle. What is the plain verb of ~am~, ~is~ and ~are~? It is ~be~! So we say ~will be~.', b: [['{now}', '[I] ~am~ eight.'], ['{next year}', '[I] ~will be~ nine.']] },
      { std: [3], m: 'One last trap. Do not run to ~will~ every time. Read the clue! {Now} is not {tomorrow}.', b: [['{now}', '[They] ~are~ here.'], ['{tomorrow}', '[They] ~will be~ here.']] },
      { m: 'Watch me think. When? Tomorrow. It is not here yet, so I need ~will~. Then a plain verb: ~visit~.', b: [['1. When?', '{tomorrow}', 'not here yet'], ['2. The door', '~will~'], ['3. Plain verb', '~visit~'], '[We] ~will visit~ Grandma {tomorrow}.'] }
    ],
    tries: [0, [
      { t: '[We] ~will~ _ {tomorrow}.', o: 'dance|danced|dances', hint: 'You can see ~will~. How does the next verb stay?', why: 'After ~will~, the verb stays plain: ~dance~.' },
      { t: '[He] _ ~cook~ {later}.', o: 'will|is|was', hint: '{Later} is not here yet. Which word opens the future?', why: '{Later} is not here yet, so we say ~will~.' },
      { spot: 'She will jumps tomorrow.', bad: 'jumps', fix: 'jump', hint: '~Will~ does all the work. Is the next verb plain?', why: 'After ~will~, there is no s: ~jump~.' }
    ], [
      { t: '[They] _ a film {tomorrow}.', o: 'will watch|watched|watches', hint: '{Tomorrow} is not here yet. Which word opens the future?', why: '{Tomorrow} is not here yet, so we say ~will watch~.' },
      { t: '[She] ~is going to~ _ a cake {later}.', o: 'bake|bakes|baked', hint: 'It is a plan. After ~going to~, how is the verb?', why: 'After ~going to~, the verb stays plain: ~bake~.' },
      { spot: 'I will helped you tomorrow.', bad: 'helped', fix: 'help', hint: '~Will~ does all the work. Is the next verb plain?', why: 'After ~will~, there is no "ed": ~help~.' }
    ], [
      { t: '{Tomorrow} [it] _ cold.', o: 'will be|was|were', hint: 'Not here yet. And the plain verb of ~is~ is ~be~.', why: '{Tomorrow} is not here yet, so ~is~ becomes ~will be~.' },
      { t: '_ [they] ~help~ us {tomorrow}?', o: 'Will|Are|Did', hint: 'A question about the future. Which word goes with plain ~help~?', why: '{Tomorrow} is the future, and ~help~ is plain. So we say ~Will~.' },
      { spot: 'We are going to played later.', bad: 'played', fix: 'play', hint: 'After ~going to~, the verb stays plain.', why: 'After ~going to~, there is no "ed": ~play~.' }
    ]],
    wise: 'You looked first. Then you leaped. I have no more to teach you!'
  }
];

// GRAMMAR KNIGHT: QUESTION BANK (90 questions)
// Teachers: edit or add lines freely. Each line is:
//   'Sentence with _ for the gap | right answer | wrong | wrong | tip name'
// Colour marks, used in every sentence and tip:
//   [who]   blue:   the person or thing (subject)
//   ~verb~  orange: the verb. The gap _ is always a verb.
//   {when}  purple: the time word or clue word
//   ^wrong^ red:    a wrong word
// The game mixes the order of the three answers. Tip texts are in TIPS below.
// QUESTIONS[chapter][standard]: chapters 0 to 4, standards 1 to 3.

const TIPS = {
  am: 'Use ~am~ with [I].',
  is: 'Use ~is~ for one person or thing: [he], [she], [it].',
  are: 'Use ~are~ with [you], [we], [they], and more than one.',
  was: 'It is in the {past}. Use ~was~ with [I], [he], [she], [it].',
  were: 'It is in the {past}. Use ~were~ with [you], [we], [they], and more than one.',
  have: 'Use ~have~ with [I], [you], [we], [they], and more than one.',
  has: 'Use ~has~ for one person or thing: [he], [she], [it].',
  havedo: 'After ~do~ or ~does not~, use ~have~.',
  had: 'It is in the {past}. Use ~had~ for everyone.',
  every: '[Every child] means one child at a time. Use ~has~.',
  s: '[He], [she] and [it] need an "s" on the verb: [she] ~drinks~.',
  plain: '[I], [you], [we] and [they] use the verb with no "s": [they] ~play~.',
  ed: 'It is in the {past}. Add "ed" to the verb: ~played~.',
  ing: 'It is happening {now}. Use ~is~ or ~are~ with "ing": [she] ~is singing~.',
  irr: 'It is in the {past}. Some verbs change: ~go~, ~went~. ~see~, ~saw~. ~eat~, ~ate~.',
  doesnt: 'After ~does not~ or ~did~, use the plain verb.',
  will: 'It is in the {future}. Use ~will~.',
  willv: 'After ~will~, use the plain verb: ~will help~.',
  going: 'For a {future} plan, say ~going to~ and a plain verb: ~going to swim~.',
  not: 'To say no, put ~not~ after the verb: [I] ~am not~, [he] ~is not~, [they] ~are not~.',
  dont: "To say no with [I], [you], [we] and [they], use ~don't~.",
  doesntuse: "To say no with [he], [she] and [it], use ~doesn't~.",
  helper: 'After ~do~ or ~does~, use the plain verb.',
  thereis: 'Look at the word after the gap. For one thing, use ~is~.',
  thereare: 'Look at the word after the gap. For more than one, use ~are~.',
  can: '~Can~ is the same for everyone. After ~can~, use the plain verb: [she] ~can swim~.',
  cannot: "To say no, use ~can't~ and a plain verb: [fish] ~can't walk~.",
  doq: 'To ask with [I], [you], [we] and [they], use ~Do~.',
  doesq: 'To ask with [he], [she] and [it], use ~Does~.'
};

const QUESTIONS = [
  { // Chapter 1
    1: [ // am, is, are
        '[I] _ happy {today}.|am|is|are|am',
        '[She] _ my sister.|is|am|are|is',
        '[They] _ my friends.|are|is|am|are',
        '[He] _ a teacher.|is|are|am|is',
        '[We] _ at school.|are|is|am|are',
        '[It] _ a small cat.|is|are|am|is'],
    2: [ // play, plays, on Sundays
        '[I] _ football {on Sundays}.|play|plays|playing|plain',
        '[He] _ his bike {on Mondays}.|rides|ride|riding|s',
        '[We] _ {on Fridays}.|swim|swims|swimming|plain',
        '[Siti] _ the piano {on Tuesdays}.|plays|play|playing|s',
        '[My brothers] _ TV {on Saturdays}.|watch|watches|watching|plain',
        '[My sister] _ pictures {on Sundays}.|draws|draw|drawing|s'],
    3: [ // every day or now?
        '[Ali] {always} _ his teeth.|brushes|brush|brushing|s',
        '[Mei Ling] _ a kite {now}.|is flying|flies|fly|ing',
        '[We] {never} _ litter.|drop|drops|dropping|plain',
        '{Listen!} [The birds] _.|are singing|is singing|sings|ing',
        '[My father] {often} _ rice.|cooks|cook|cooking|s',
        '[They] _ dinner {now}.|are eating|eat|eats|ing']
  },
  { // Chapter 2
    1: [ // is not, are not, and questions
        '[I] _ a dragon.|am not|is not|are not|not',
        '[She] _ sad. She is happy.|is not|are not|am not|not',
        '[They] _ at home.|are not|is not|am not|not',
        '_ [he] your friend?|Is|Are|Am|is',
        '_ [you] happy?|Are|Is|Am|are',
        '[The cat] _ big. It is small.|is not|are not|am not|not'],
    2: [ // there is, there are
        'There _ [a sofa] in the hall.|is|are|am|thereis',
        'There _ [two beds] in the bedroom.|are|is|am|thereare',
        'There _ [a lamp] on the table.|is|are|am|thereis',
        'There _ [four chairs] in the kitchen.|are|is|am|thereare',
        '_ there [a spider] in the house?|Is|Are|Am|thereis',
        '_ there [any books] on the table?|Are|Is|Am|thereare'],
    3: [ // was, were
        '_ [you] at school {yesterday}?|Were|Was|Are|were',
        'There _ [many people] at the fair {last night}.|were|was|are|were',
        'There _ [a rainbow] in the sky {yesterday}.|was|were|is|was',
        '[Ali and I] _ not tired {yesterday}.|were|was|am|were',
        '_ [the door] open {last night}?|Was|Were|Is|was',
        '[The puppies] _ very small {last year}.|were|was|are|were']
  },
  { // Chapter 3
    1: [ // has, have
        '[I] _ a red ball.|have|has|having|have',
        '[She] _ a new bag.|has|have|having|has',
        '[We] _ two cats.|have|has|having|have',
        '[He] _ a bicycle.|has|have|having|has',
        '[They] _ a big house.|have|has|having|have',
        '[It] _ a long tail.|has|have|having|has'],
    2: [ // can, can't
        '[I] ~can~ _ very high.|jump|jumps|jumping|can',
        '[The robot] ~can~ _ its arms.|lift|lifts|lifting|can',
        "[Fish] _ ~walk~. They swim.|can't|are|is|cannot",
        '[A bird] _ ~fly~.|can|is|are|can',
        '[She] ~can~ _ the piano.|play|plays|playing|can',
        '_ [you] ~swim~? Yes, I can.|Can|Are|Is|can'],
    3: [ // has, have, had
        '[Ravi] ~does not~ _ a pet.|have|has|had|havedo',
        '~Do~ [you] _ a ruler?|have|has|had|havedo',
        '[I] _ a toothache {yesterday}.|had|have|has|had',
        '[My uncle and aunt] _ a farm.|have|has|having|have',
        '[Every child] _ a book.|has|have|having|every',
        '[We] _ a party {last Friday}.|had|have|has|had']
  },
  { // Chapter 4
    1: [ // like, likes
        '[I] _ cats.|like|likes|liking|plain',
        '[She] _ milk.|likes|like|liking|s',
        '[They] _ football.|play|plays|playing|plain',
        '[He] _ an apple {every day}.|eats|eat|eating|s',
        '[We] _ to school {every day}.|walk|walks|walking|plain',
        '[My cat] _ fish.|eats|eat|eating|s'],
    2: [ // is wearing, are building
        '[She] _ a red dress {now}.|is wearing|are wearing|wear|ing',
        '[They] _ hats {now}.|are wearing|is wearing|wears|ing',
        '{Look!} [He] ~is~ _ on his coat.|putting|put|puts|ing',
        '[I] ~am~ _ blue shoes {today}.|wearing|wear|wears|ing',
        '_ [he] ~wearing~ a jacket?|Is|Are|Does|is',
        '{Look!} [The boys] ~are~ _ a sandcastle.|building|build|builds|ing'],
    3: [ // past verbs
        '[We] _ to the beach {last Sunday}.|went|go|goes|irr',
        '[I] _ a big fish {yesterday}.|saw|see|seen|irr',
        '[She] _ all the cookies {last night}.|ate|eat|eaten|irr',
        '{Listen!} [Ali] ~is~ _ a song.|singing|sings|sang|ing',
        '[My cat] ~does not~ _ fish.|eat|eats|ate|doesnt',
        '~Did~ [you] _ your homework {yesterday}?|do|did|does|doesnt']
  },
  { // Chapter 5
    1: [ // don't, doesn't
        "[I] _ like frogs.|don't|doesn't|isn't|dont",
        "[She] _ like spiders.|doesn't|don't|isn't|doesntuse",
        "[They] _ eat fish.|don't|doesn't|isn't|dont",
        "[He] _ drink tea.|doesn't|don't|isn't|doesntuse",
        "[We] ~don't~ _ mice.|like|likes|liking|helper",
        "[It] ~doesn't~ _ rice.|eat|eats|eating|helper"],
    2: [ // Do you ...? Does she ...?
        '_ [you] ~like~ this hat?|Do|Does|Are|doq',
        '_ [she] ~like~ these shoes?|Does|Do|Is|doesq',
        '_ [they] ~play~ football {on Sundays}?|Do|Does|Are|doq',
        '_ [Ravi] ~swim~ {on Fridays}?|Does|Do|Is|doesq',
        '~Does~ [he] _ the robot?|like|likes|liking|helper',
        '~Do~ [you] _ to the beach {on Sundays}?|go|goes|going|helper'],
    3: [ // will, going to
        '[They] ~are going to~ _ a new game {tomorrow}.|play|played|plays|going',
        '[I] _ not ~be~ late {tomorrow}.|will|am|was|will',
        '_ [you] ~come~ to my party {next week}?|Will|Are|Did|will',
        '{Yesterday} it rained. {Tomorrow} [it] _ sunny.|will be|was|were|will',
        '[My friends] _ here {now}.|are|were|is|are',
        'Last year I was eight. {Next year} [I] _ ten.|will be|was|were|will']
  }
];

// What each Standard learns in each chapter. It follows the Malaysian syllabus: DSKP Year 1 (2027), DSKP KSSR Year 2 and Year 3.
// The past tense starts in Year 3. "will" and "going to" are extra: they are not in the Year 3 grammar list.
// lesson: a name in lessons.js. say: Grumble's wrong sentence. ask, opts: the pupil fixes it (the first option is right).
const PLAN = [0,
  [ { topic: 'am, is, are', lesson: 'amis', say: 'Ha ha! [I] ^is^ Grumble the dragon! [I] ^is^ taking the princess!', ask: '[I] _ Grumble the dragon.', opts: ['am', 'is'], tip: 'am' },
    { topic: 'is not, are not', lesson: 'not', say: 'Ha! [I] ^are not^ scared of you!', ask: '[I] _ scared of you.', opts: ['am not', 'are not'], tip: 'not' },
    { topic: 'has, have', lesson: 'have', say: '[I] ^has^ no friends. [I] ^has^ only snow.', ask: '[I] _ no friends.', opts: ['have', 'has'], tip: 'have' },
    { topic: 'like, likes', lesson: 'like', say: '[I] ^likes^ hot sand! Ha ha!', ask: '[I] _ hot sand.', opts: ['like', 'likes'], tip: 'plain' },
    { topic: "don't, doesn't", lesson: 'dont', say: "[You] ^doesn't^ like fire! Ha ha!", ask: '[You] _ like fire.', opts: ["don't", "doesn't"], tip: 'dont' } ],
  [ { topic: 'play, plays', lesson: 'days', say: 'Ha ha! [I] ^takes^ a princess {on Mondays}!', ask: '[I] _ a princess {on Mondays}.', opts: ['take', 'takes'], tip: 'plain' },
    { topic: 'there is, there are', lesson: 'there', say: 'Ha! There ^is^ [ten monsters] in my forest!', ask: 'There _ [ten monsters] in my forest.', opts: ['are', 'is'], tip: 'thereare' },
    { topic: "can, can't", lesson: 'can', say: "[I] ~can~ ^flies^. [You] ~can't~! Ha ha!", ask: '[I] ~can~ _.', opts: ['fly', 'flies'], tip: 'can' },
    { topic: 'is wearing', lesson: 'now', say: '{Look!} [I] ~am~ ^fly^ over the desert!', ask: '{Look!} [I] ~am~ _ over the desert.', opts: ['flying', 'fly'], tip: 'ing' },
    { topic: 'Do you? Does she?', lesson: 'doq', say: '^Does^ [you] ~want~ the princess? Ha ha!', ask: '_ [you] ~want~ the princess?', opts: ['Do', 'Does'], tip: 'doq' } ],
  [ { topic: 'every day or now?', lesson: 'habit', say: 'Ha ha! {Look!} [I] ~am~ ^take^ the princess!', ask: '{Look!} [I] ~am~ _ the princess.', opts: ['taking', 'take'], tip: 'ing' },
    { topic: 'was, were', lesson: 'waswere', say: 'Ha! [The trees] ^was^ scared of me!', ask: '[The trees] _ scared of me.', opts: ['were', 'was'], tip: 'were' },
    { topic: 'has, have, had', lesson: 'have', say: '[I] ^has^ no friends. [I] ^has^ only snow.', ask: '[I] _ no friends.', opts: ['have', 'has'], tip: 'have' },
    { topic: 'past verbs', lesson: 'past', say: '{Yesterday} [I] ^fly^ over this desert!', ask: '{Yesterday} [I] _ over this desert.', opts: ['flew', 'fly'], tip: 'irr' },
    { topic: 'will, going to', lesson: 'future', say: '{Tomorrow} [I] ^won^! [You] will never open my gates!', ask: '{Tomorrow} [I] _.', opts: ['will win', 'won'], tip: 'will' } ]
];

// "plain" removes the marks; "paint" turns them into coloured words.
const plain = s => s.replace(/[\[\]{}~^]/g, '');
const paint = (s, gap = '<span class="gap"></span>') => s.replace(/[&<>"]/g, c => '&#' + c.charCodeAt(0) + ';')
  .replace(/\[(.+?)\]/g, '<span class="who-w">$1</span>').replace(/\{(.+?)\}/g, '<span class="when-w">$1</span>').replace(/~(.+?)~/g, '<span class="verb-w">$1</span>').replace(/\^(.+?)\^/g, '<span class="bad-w">$1</span>').replace('_', () => gap);

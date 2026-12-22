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
  going: 'For a {future} plan, say ~going to~ and a plain verb: ~going to swim~.'
};

const QUESTIONS = [
  { // Chapter 1: am, is, are
    1: ['[I] _ happy {today}.|am|is|are|am',
        '[She] _ my sister.|is|am|are|is',
        '[They] _ my friends.|are|is|am|are',
        '[He] _ a teacher.|is|are|am|is',
        '[We] _ at school.|are|is|am|are',
        '[It] _ a small cat.|is|are|am|is'],
    2: ['[You] _ very kind.|are|is|am|are',
        '[My father] _ a doctor.|is|are|am|is',
        '[The books] _ on the table.|are|is|am|are',
        '[I] _ not hungry.|am|is|are|am',
        '[Siti and Mei Ling] _ in the garden.|are|is|am|are',
        '[The elephant] _ big.|is|are|am|is'],
    3: ['_ [you] ready for the race?|Are|Is|Am|are',
        '[My brother and I] _ in the same team.|are|am|is|are',
        'There _ [five apples] in the basket.|are|is|am|are',
        'There _ [a spider] on the wall.|is|are|am|is',
        '[The children] _ not in the classroom.|are|is|am|are',
        '_ [your mother] at home?|Is|Are|Am|is']
  },
  { // Chapter 2: was, were
    1: ['[I] _ sick {yesterday}.|was|were|am|was',
        '[They] _ at the zoo {yesterday}.|were|was|are|were',
        '[She] _ sad {last night}.|was|were|is|was',
        '[We] _ at home {yesterday}.|were|was|are|were',
        '[He] _ late {yesterday}.|was|were|is|was',
        '[You] _ at the park {yesterday}.|were|was|are|were'],
    2: ['[The boys] _ noisy {last night}.|were|was|are|were',
        '[My shoes] _ dirty {yesterday}.|were|was|are|were',
        '[The cake] _ yummy {last night}.|was|were|is|was',
        '[Ravi] _ at the library {last Monday}.|was|were|is|was',
        '[My parents] _ in Ipoh {last week}.|were|was|are|were',
        '[It] _ very hot {yesterday}.|was|were|is|was'],
    3: ['_ [you] at school {yesterday}?|Were|Was|Are|were',
        'There _ [many people] at the fair {last night}.|were|was|are|were',
        'There _ [a rainbow] in the sky {yesterday}.|was|were|is|was',
        '[Ali and I] _ not tired {yesterday}.|were|was|am|were',
        '_ [the door] open {last night}?|Was|Were|Is|was',
        '[The puppies] _ very small {last year}.|were|was|are|were']
  },
  { // Chapter 3: has, have
    1: ['[I] _ a red ball.|have|has|having|have',
        '[She] _ a new bag.|has|have|having|has',
        '[We] _ two cats.|have|has|having|have',
        '[He] _ a bicycle.|has|have|having|has',
        '[They] _ a big house.|have|has|having|have',
        '[It] _ a long tail.|has|have|having|has'],
    2: ['[My sister] _ long hair.|has|have|having|has',
        '[You] _ a nice smile.|have|has|having|have',
        '[A rabbit] _ two long ears.|has|have|having|has',
        '[The girls] _ blue skirts.|have|has|having|have',
        '[Mei Ling] _ three pencils.|has|have|having|has',
        '[Birds] _ wings.|have|has|having|have'],
    3: ['[Ravi] ~does not~ _ a pet.|have|has|had|havedo',
        '~Do~ [you] _ a ruler?|have|has|had|havedo',
        '[I] _ a toothache {yesterday}.|had|have|has|had',
        '[My uncle and aunt] _ a farm.|have|has|having|have',
        '[Every child] _ a book.|has|have|having|every',
        '[We] _ a party {last Friday}.|had|have|has|had']
  },
  { // Chapter 4: present and past
    1: ['[I] _ to school {every day}.|walk|walks|walking|plain',
        '[She] _ milk {every morning}.|drinks|drink|drinking|s',
        '[They] _ football {every day}.|play|plays|playing|plain',
        '[He] _ his teeth {every night}.|brushes|brush|brushing|s',
        '{Yesterday} [I] _ football.|played|play|plays|ed',
        '{Look!} [The baby] ~is~ _.|sleeping|sleep|sleeps|ing'],
    2: ['[The sun] _ in the east.|rises|rise|rising|s',
        '[We] _ a movie {last night}.|watched|watch|watches|ed',
        '[Siti] _ her grandmother {last week}.|visited|visit|visits|ed',
        '{Look!} [The birds] ~are~ _.|flying|fly|flies|ing',
        '[My mother] _ rice {every day}.|cooks|cook|cooking|s',
        '[He] _ his room {yesterday}.|cleaned|clean|cleans|ed'],
    3: ['[We] _ to the beach {last Sunday}.|went|go|goes|irr',
        '[I] _ a big fish {yesterday}.|saw|see|seen|irr',
        '[She] _ all the cookies {last night}.|ate|eat|eaten|irr',
        '{Listen!} [Ali] ~is~ _ a song.|singing|sings|sang|ing',
        '[My cat] ~does not~ _ fish.|eat|eats|ate|doesnt',
        '~Did~ [you] _ your homework {yesterday}?|do|did|does|doesnt']
  },
  { // Chapter 5: future
    1: ['[I] ~will~ _ {tomorrow}.|sing|sings|sang|willv',
        '[She] _ ~come~ {tomorrow}.|will|is|was|will',
        '[We] ~will~ _ a cake {tomorrow}.|bake|baked|bakes|willv',
        '[They] _ ~play~ {tomorrow}.|will|are|were|will',
        '[He] ~will~ _ you {later}.|help|helps|helped|willv',
        '{Tomorrow} [I] _ ~go~ to the zoo.|will|am|was|will'],
    2: ['[It] _ ~rain~ {tomorrow}.|will|is|was|will',
        '[We] _ our teacher {tomorrow}.|will meet|met|meets|will',
        '[I] ~am~ _ ~to swim~ {tomorrow}.|going|go|went|going',
        '[Ravi] _ ten years old {next year}.|will be|was|were|will',
        '[They] _ to Penang {next week}.|will go|went|goes|will',
        '[She] ~is going to~ _ a picture {later}.|draw|draws|drew|going'],
    3: ['[They] ~are going to~ _ a new game {tomorrow}.|play|played|plays|going',
        '[I] _ not ~be~ late {tomorrow}.|will|am|was|will',
        '_ [you] ~come~ to my party {next week}?|Will|Are|Did|will',
        '{Yesterday} it rained. {Tomorrow} [it] _ sunny.|will be|was|were|will',
        '[My friends] _ here {now}.|are|were|is|are',
        'Last year I was eight. {Next year} [I] _ ten.|will be|was|am|will']
  }
];

// "plain" removes the marks; "paint" turns them into coloured words.
const plain = s => s.replace(/[\[\]{}~^]/g, '');
const paint = (s, gap = '<span class="gap"></span>') => s.replace(/[&<>"]/g, c => '&#' + c.charCodeAt(0) + ';')
  .replace(/\[(.+?)\]/g, '<span class="who-w">$1</span>').replace(/\{(.+?)\}/g, '<span class="when-w">$1</span>').replace(/~(.+?)~/g, '<span class="verb-w">$1</span>').replace(/\^(.+?)\^/g, '<span class="bad-w">$1</span>').replace('_', () => gap);

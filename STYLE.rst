===========================
 Crypto 101 authoring guide
===========================

This guide applies to new writing and substantive revisions. It draws on
the book's foreword, its worked attacks, and reader reports about missing
explanations. Existing prose is not automatically an example to copy.
Improve adjacent wording when it helps the explanation; keep unrelated
rewrites separate so technical and translation review remain manageable.

Audience and purpose
====================

Write for a programmer who can follow variables, loops, arrays, and byte
operations, but has no cryptography background. Introduce mathematical
ideas before relying on them. Link to an appendix for the derivation;
include enough explanation in the chapter to let the reader continue.

The purpose is to explain how practical cryptosystems work and why their
parts are necessary. A reader should be able to describe the failure a
construction prevents and the assumptions on which it depends.

Voice
=====

Use direct, conversational English. Contractions and occasional dry humor
fit the book. Use "we" for a calculation the reader can follow and "you"
for an action they can take. Prefer concrete actors and verbs: "Eve changes
the ciphertext" is easier to follow than "a modification is performed".

Avoid "obviously", "trivially", and "simply" when they stand in for an
explanation. Treat confusion as useful feedback. Do not imply that a
reader should already understand the concept the section is introducing.
Use American English consistently in new prose.

Use singular "they" for a generic attacker or programmer. Use people's
stated pronouns. Preserve the established characters: Alice, Bob, and Eve;
Mallory uses she/her in this book. Name each character's role when needed.

Building an explanation
=======================

Prefer this progression when introducing a construction:

1. State the problem and what the participants want to achieve.
2. Explain why the participants need the next step.
3. Work through a small example, naming each input and where it came from.
4. Use the same symbols in the general rule and the numerical substitution.
5. Show the relevant failure or attack and what the result means.
6. Explain the practical consequence and the construction's limits.

Use this as a guide, not mandatory section headings. Keep advanced
derivations optional with the existing advanced admonition. The main
explanation must remain understandable when that material is skipped.

Distinguish similar concepts at the point where confusion is likely:
block size versus key size; possible block values versus the number of
blocks in a message; encryption versus authentication; encoding versus
encryption. Define a permutation before discussing its cycles. State
whether an index selects a bit, byte, block, message, or participant.

For example, prefer this explanation to "a 4-bit cipher has 16 blocks":

   A 4-bit block can hold one of 16 values, from 0000 to 1111. Those
   are the possible values of one block, not 16 positions in a message.
   For a fixed key, encryption maps each value to exactly one output
   value, and no two input values have the same output.

Making the mechanism visible
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

When a draft says that a value "can encode" something, name one
construction and follow one value through it. Who computes it? What
goes into it? What does the other party actually receive? If a pair of
numbers is also a point in a diagram, tell the reader which number is
each coordinate and what moved the point. Use "encode" when you can say
what representation the sender chose and how to read it.

Make the secret earn its place in the explanation. Give the reader the
public inputs first. Then put the secret into the exact step where its
holder needs it. For example, "Bob cancels most of the calculation" leaves
the reader guessing. In the lattice example, every exact answer was a
public multiplier times Bob's secret, 4. If Alice's multipliers add to
7, their exact answers must add to 7 times 4. That's 11 modulo 17.
Subtracting 11 from Alice's noisy answer of 4 leaves 10 on the clock.
It's closer to the mark for one (8) than the mark for zero (0). A reader
can now point to the operation that required Bob's secret.

Give randomness a purpose before describing how to sample it. In the
one-bit example, Eve has the public key and could recognize a fixed
encryption of zero by computing it herself. Now Alice has a reason to
choose a fresh subset. Say how she does it (one independent fair coin
per row), who sees the flips, and what a different set of flips would
change for Bob and Eve.

When a claim ends with "it depends on the parameters", pick a parameter
that matters to this example. Keep the other inputs fixed and show a
different outcome. If increasing the error makes Bob read a one where
Alice sent a zero, work out that bit. Then connect the result to a
decision the reader might face. An engineer implementing a protocol
can budget for the ciphertext length of its named parameter set.
Knowing that a wire format rounds values to a fixed precision explains
why shortening that ciphertext would require changing the scheme.

A useful review question is "What can the reader now predict, check, or
decide?" If the answer is just the name of the concept, look for the
missing calculation or consequence before adding another analogy.

Security claims and attacks
===========================

State what the attacker knows, controls, and can query before presenting
an attack. Include assumptions about key reuse, nonces, IVs, message
formats, and authentication when they matter. Show what is recovered or
forged; distinguish an intermediate value from plaintext or a secret key.

Identify the property that fails. Recovering one message, forging a tag,
distinguishing ciphertext, and recovering a key are different outcomes.
Distinguish a weakness in a primitive from misuse of a sound primitive.
Explain why the attack matters for an application.

Name the security question before the protocol starts. Can Eve observe
traffic, submit messages, replace a public key, or see Bob's response?
Say which of those powers matter here. When a character accepts a
message, ask what they have learned about its sender. Trace an
impersonation claim to the exact asset at stake. Bob can keep his
private key and still release Alice's records to the wrong person.

Label toy parameters and deliberately vulnerable code. Explain which
properties carry over to real systems. Separate historical constructions
from present-day implementation guidance. Avoid unqualified claims such
as "unbreakable", "secure", or "no known attacks"; give assumptions,
scope, and a date or reference where the claim can change over time.

Cite primary sources for protocol behavior, attacks, security estimates,
and implementation recommendations. Use the bibliography for durable
references. Date performance measurements and state hardware, parameters,
and what was measured. An old benchmark is not a current recommendation.

Notation and terminology
========================

Define symbols before their first equation and keep meanings consistent
within an explanation. Follow the local convention unless it is confusing:
typically plaintext :math:`P`, ciphertext :math:`C`, and key :math:`k`.
State the units and lengths, including whether a displayed value is a
bit string, bytes, or an integer. Do not silently switch representations.

Introduce each symbol when someone chooses, samples, receives, or
computes its value. Give the index a job the reader can name, such as
the row of a public key. For a calculation readers need to reproduce,
use a displayed equation with ``.. math::``. Write the rule, substitute
the example's numbers, and explain what the result lets someone do.
Keep short labels inline so the reader can follow the sentence.

Use subscripts for sequence indices and say what sequence is indexed.
If both block and byte positions are needed, define a notation such as
:math:`P_{i,j}` explicitly. Do not repurpose superscripts used for powers.
Mark concatenation and XOR distinctly; explain the operators before use.

Use "plaintext", "ciphertext", "key derivation function", "nonce", and
"initialization vector (IV)" consistently. Explain acronyms on first
meaningful use. Link glossary entries with ``:term:`` where helpful, but
do not make a glossary lookup necessary to understand the first sentence.

Examples and exercises
======================

Favor short, readable Python 3 examples over clever language idioms.
Mark pseudocode as pseudocode. Make byte encodings explicit; distinguish
Python strings from bytes. Include the input and expected result for a
worked calculation. State what error or invalid input an example ignores.

An attack example should have a reproducible result and explain the
failure it demonstrates. When changing algorithmic code or an attack's
equations, check a worked example or an executable regression. Use small
fixed inputs for demonstrations, and explain that production keys require
appropriate randomness. Do not present educational code as a production
cryptography implementation.

Exercises should state prerequisites, supplied data, the objective, and
how the reader can recognize success. Hints should reveal one idea at a
time. Explain the result after the exercise so the reader can connect it
to the construction and its repair.

Figures and source markup
=========================

Keep the current reStructuredText format. Match the surrounding heading
levels and wrap ordinary prose at roughly 72--80 columns. Avoid reflowing
unmodified paragraphs. Prefer descriptive, stable reference labels over
page numbers or manually numbered figures.

Use ``:ref:``, ``:numref:``, ``:term:``, and ``:cite:`` for references.
Put equations in math roles or directives. Prefer captions that explain
what the reader should notice; supply meaningful alt text for diagrams.
Every arrow, color, and symbol needed for the explanation must have a
meaning the reader can discover without guessing or relying only on color.

Check that the rendered figure matches its source and the surrounding
explanation. Inspect figure ordering, captions, references, equations,
and advanced boxes in HTML, PDF, and EPUB. A clean source diff or a
successful build does not establish that the output is correct.

Review before merging
=====================

Read the changed explanation without assuming the missing steps. Check
definitions, attacker capabilities, units, equations, and the conclusion.
Verify claims against their sources and check example results. Review
the rendered output in the affected formats. Note any translation units
or diagram labels that need updating. Move unfinished author notes to an
issue or a reStructuredText comment rather than publishing new TODOs.

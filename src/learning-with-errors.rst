.. _learning-with-errors:

Learning with errors
--------------------

Bob wants to publish a key that Alice can use to send him a bit. Assume
Alice already has an authentic copy of Bob's public key. Eve gets to
see that key and the ciphertext, choose bits, and encrypt them herself.
She wants to tell whether Alice sent a zero or a one. Bob doesn't
decrypt messages for Eve or report what he read.

Bob's private key in our example is a pair of numbers, :math:`s=(3,5)`.
How can he give Alice something to compute with while keeping that pair
secret? He makes a table. Each row :math:`i` starts with a fresh pair
:math:`a_i` whose two entries Bob draws independently and uniformly
from 0 through 16. For each pair he multiplies matching entries of
:math:`a_i` and :math:`s` and adds the products. This sum is the *dot
product*, written :math:`a_i \cdot s`. He adds a small, independently
sampled error :math:`e_i` and wraps the result around at 17, like the
clock in the :ref:`modular arithmetic appendix <modular-arithmetic>`.
Call the result :math:`b_i`. Bob publishes the rows :math:`(a_i,b_i)`.

For example, suppose his first draw is :math:`a_1=(2,1)` and his error
is :math:`e_1=1`. Here's the rule and the row it produces:

.. math::

   \begin{aligned}
   b_i &= (a_i \cdot s + e_i) \bmod 17,\\
   b_1 &= (2 \times 3 + 1 \times 5 + 1) \bmod 17 = 12.
   \end{aligned}

Here are three examples. You get to see Bob's scratch work. Eve, who
can read everything Bob publishes, sees only the first and last columns.

==========  ==========  ==========  ==========
Pair        Exact       Error       Published
==========  ==========  ==========  ==========
(2, 1)      11          +1          12
(4, 3)      10          -1           9
(1, 3)       1          +1           2
==========  ==========  ==========  ==========

Bob uses the same secret in every row. If all the errors were zero,
each row would be an exact equation in his two unknowns. With enough
independent equations Eve could solve for both. With errors, even the
right secret usually gives her a different answer from the one on the
page. For a proposed secret, she can check whether the discrepancies
are small. Finding a secret that explains a whole stack of noisy rows
is another matter.

In *learning with errors* (LWE), Bob can use longer vectors for the
secret and each public row, and a larger modulus :math:`q` in place of
17. The error distribution concentrates on values near zero
:cite:`regev-lwe`.

Recovering the secret from those samples is *search* LWE. There's also
a *decision* question. If someone hands Eve a stack of rows, can she
tell whether the answers came from one secret with small errors, or
were picked independently at random? On our clock she can list all
:math:`17^2=289` possible secrets and inspect their discrepancies.
Cryptographic parameters put that list far beyond a classroom exercise.

How Bob reads one bit
~~~~~~~~~~~~~~~~~~~~~

Alice needs several ways to encrypt each bit. If Alice always summed the same known
subset of rows, Eve could encrypt zero and one under Bob's
public key and recognize the two results. Alice gets a fresh choice
by privately flipping one independent fair coin per row each time she
encrypts. Heads means include the row, tails means leave it out. Bob can
read the bit for any choice because the rows share his secret.

Suppose the flips come up heads, tails, heads. Alice adds the selected
rows by columns. The first column gives her a vector :math:`u`. The
second gives her a starting value to which she adds 8 for a one or 0 for
a zero. Why 8? It's about halfway around our 17-position clock. That
leaves room to recognize either bit even if there's a little error.
Writing :math:`m` for her bit and :math:`v` for that last result,
here's how she encrypts a one:

.. math::

   \begin{aligned}
   u &= a_1+a_3 = (2,1)+(1,3) = (3,4),\\
   v &= (b_1+b_3+8m) \bmod 17 = (12+2+8) \bmod 17 = 5.
   \end{aligned}

She sends :math:`(u,v)`. If only the first coin had come up heads,
she'd send :math:`((2,1),3)` for the same bit. Eve could enumerate all
eight coin outcomes in this toy. Regev's construction uses enough rows
and suitable LWE parameters for the randomness to hide the choice of bit.

Bob can reconstruct the exact part of either sum because the dot product
distributes over addition. In our first case, adding the exact answers
:math:`a_1 \cdot s` and :math:`a_3 \cdot s` gives :math:`u \cdot s`.
Bob already has :math:`u` in the ciphertext. Using his secret, he gets

.. math::

   \begin{aligned}
   u \cdot s &= 3 \times 3 + 4 \times 5 = 29,\\
   (v-u \cdot s) \bmod 17 &= (5-29) \bmod 17 = 10.
   \end{aligned}

Where did the 10 come from? Alice added 8 for the bit, and each of the
two rows contributed an error of 1. On the clock, 10 is two steps from
8 and seven steps from 0. Bob picks the closer mark, 8, and reads a one.
Try sending a zero with the same rows. Bob would receive 14 instead of
5, leaving him at 2 after subtraction. That rounds to the zero mark.

The errors have two jobs that pull in opposite directions. Eve needs
enough uncertainty that the public equations are hard to use. Bob needs
the accumulated error to stay within his rounding margin. For example,
if that error reached 5 on a zero bit, he'd be closer to 8 and would
read a one. A real scheme chooses its dimensions, modulus, and error
distribution together, and accounts for the chance of decryption
failure. Our three-row example only illustrates how cancellation works.

From noisy rows to a shared key
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Where's the lattice? Imagine listing the three exact answers as the
coordinates of a single point. Allow the secret numbers to range over
all integers, and allow each coordinate to move by any multiple of 17
to account for wraparound. The resulting points form a lattice. The
published answers give us a point displaced from one of them by the
three errors. A longer stack of rows gives us the same picture in more
dimensions.

A scheme you'll meet in protocols is ML-KEM, standardized in FIPS 203
:cite:`fips203`. It uses a structured relative of LWE called *Module-LWE*.
The entries in its rows are polynomials with modular coefficients.
Multiplying two entries combines whole blocks of coefficients according
to a fixed rule. That structure lets the scheme describe many related
calculations compactly, and it matters when assessing its security.

ML-KEM is a *key encapsulation mechanism*. Bob publishes an encapsulation
key. Alice uses it to produce two outputs, a shared secret she keeps and
a ciphertext she sends. Bob uses his private decapsulation key and that
ciphertext to obtain the same secret when the exchange succeeds. The
protocol can then derive keys for protecting messages. FIPS 203 specifies
the encoding, ciphertext checks, and other steps that our one-bit example
leaves out. Alice still needs an authentic copy of Bob's public key.

What if Eve tells Bob she's Alice? Eve can perform encapsulation herself
with Bob's public key. She gets a shared key she knows, and Bob gets the
same key when he decapsulates her ciphertext. His private decapsulation
key stays with him. But if he sends Alice's private records encrypted
under that shared key, Eve can read them. Before releasing those records
Bob needs a protocol that authenticates Alice, binds her identity to this
exchange, and checks that she's allowed to see them.

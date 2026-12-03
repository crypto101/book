.. _learning-with-errors:

Learning with errors
--------------------

Usually, if you discover that your program adds a small random number
to every answer, you've found a bug. Let's see what happens when Bob
does it on purpose.

Bob picks two secret numbers, 3 and 5. He publishes a pair of numbers,
say :math:`(2,1)`, and an answer. To get the answer, he multiplies the
first number by 3 and the second by 5, then adds the products. That
gives :math:`2 \times 3 + 1 \times 5 = 11`. He adds a small error,
in this case 1, and publishes 12. All our answers wrap around at 17,
like the clock in the :ref:`modular arithmetic appendix <modular-arithmetic>`.

Here are three examples. You get to see Bob's scratch work. Eve, who
can read everything Bob publishes, sees only the first and last columns.

================  ====================  =====  ================
Public pair       Exact answer mod 17   Error  Published answer
================  ====================  =====  ================
(2, 1)            11                    +1     12
(4, 3)            10                    -1      9
(1, 3)             1                    +1      2
================  ====================  =====  ================

Bob uses the same secret in every row. If all the errors were zero,
each row would be an exact equation in his two unknowns. With enough
independent equations Eve could solve for both. With errors, even the
right secret usually gives her a different answer from the one on the
page. For a proposed secret, she can check whether the discrepancies
are small. Finding a secret that explains a whole stack of noisy rows
is another matter.

This is the *learning with errors* (LWE) problem :cite:`regev-lwe`.
In the usual formulation Bob picks each public row uniformly at random
and samples its error independently from a distribution concentrated
near zero. Our two secret entries become a vector :math:`s`, the row of
multipliers becomes a vector :math:`a`, and the number we wrap at is the
modulus :math:`q`. The *dot product* :math:`a \cdot s` is the sum of
the pairwise products we just computed. If the error is :math:`e`,
Bob publishes :math:`a` and :math:`b=(a \cdot s + e) \bmod q`.

Recovering the secret from those samples is *search* LWE. There's also
a *decision* question. If someone hands Eve a stack of rows, can she
tell whether the answers came from one secret with small errors, or
were picked independently at random? On our clock she can list all
:math:`17^2=289` possible secrets and inspect their discrepancies.
Cryptographic parameters put that list far beyond a classroom exercise.

How Bob reads one bit
~~~~~~~~~~~~~~~~~~~~~

Why should errors help Alice send Bob anything? She knows the public
rows. If she adds some rows together, the exact parts still add up as
they should. Bob knows how to subtract that exact sum. The errors add up
too, but if they're small enough, there's room left to carry a message.

Suppose Alice wants to send one bit. She picks a random subset of Bob's
public rows. This time she happens to pick the first and third. Adding
the pairs gives her :math:`u=(3,4)`. Adding the published answers
gives her :math:`12+2=14`. For a zero bit she leaves that answer alone.
For a one bit she moves it about halfway around the clock by adding 8.
Let's send a one. The value she sends is :math:`v=(14+8)\bmod 17=5`.
Her ciphertext consists of :math:`u` and :math:`v`.

Bob multiplies the entries in :math:`u` by his secret numbers, just as
he did when he made the rows. He gets :math:`3 \times 3 + 4 \times 5
= 29`, or 12 modulo 17. Now he subtracts that from :math:`v`:

.. math::

   (5-12) \bmod 17 = 10.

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
leaves out. Alice still needs to establish whose public key she's using.

Block ciphers
-------------

   Few false ideas have more firmly gripped the minds of so many intelligent men
   than the one that, if they just tried, they could invent a cipher that no one
   could break.

       *David Kahn*

.. _description-1:

Description
~~~~~~~~~~~

A :term:`block cipher` encrypts one fixed-size sequence of bits at a
time. That sequence is called a *block*, and its length is the cipher's
*block size*. For example, a cipher with a 128-bit block size takes
128 bits of plaintext and produces 128 bits of ciphertext.

The key is a separate input. Its length is the *key size*, which need
not match the block size. :term:`Keyspace` is the set of possible keys.

For now, we're looking at what happens to one block. Encrypting a
longer message requires a way to use the block cipher repeatedly. We'll
see how to do that in the chapter on :doc:`stream-ciphers`.

We write the encryption function as :math:`E`, the plaintext block as
:math:`P`, the ciphertext block as :math:`C`, and the secret key as
:math:`k`:

.. math::

   C = E(k, P)

Decryption reverses this operation. The decryption function :math:`D`
takes the ciphertext block and the same key, and recovers the original
plaintext block:

.. math::

   P = D(k, C)

Or, visually represented in blocks:

.. figure:: Illustrations/BlockCipher/BlockCipher.svg
   :align: center
   :alt: Encryption maps a plaintext block P to a ciphertext block C using key k; decryption reverses the mapping with the same key.

A block cipher is an example of a :term:`symmetric-key encryption` scheme, also
known as a :term:`secret-key encryption` scheme. The same secret
key is used for both encryption and decryption. Later in the book, we contrast this
with :term:`public-key encryption` algorithms, which have a distinct key for
encryption and decryption.

For a fixed key, a block cipher maps each possible input block to one
output block. No two different inputs can have the same output:
otherwise, decryption couldn't tell which input to recover. This
one-to-one mapping of the possible block values is called a
*permutation*. The key selects the mapping, so a block cipher is a
*keyed permutation*.

Let's illustrate this with an impractical, tiny 4-bit block size. Each
of the four bits can be 0 or 1, so one block can have
:math:`2^4 = 16` different values, from ``0000`` to ``1111``. These are
the possible values of one block, not 16 positions in a message.

Each 4-bit value fits in one hexadecimal digit: ``0`` represents
``0000``, ``1`` represents ``0001``, and so on up to ``F``, which
represents ``1111``. :numref:`fig-BlockCipherBlocks` shows these values.


.. _fig-BlockCipherBlocks:

.. figure:: Illustrations/BlockCipher/AllNodes.svg
   :align: center
   :alt: Sixteen possible 4-bit block values, labeled 0 through F in hexadecimal.

   All 16 possible values of a 4-bit block, labeled in hexadecimal.

In :numref:`fig-BlockCipherEncryption`, an arrow goes from a plaintext
value to the ciphertext value it encrypts to under one particular key.
For example, the arrow from ``9`` to ``1`` means that encrypting
``1001`` produces ``0001``. Each value has exactly one outgoing arrow
and one incoming arrow. The cipher replaces block values; it does not
rearrange the positions of blocks in a message.

.. _fig-BlockCipherEncryption:

.. figure:: Illustrations/BlockCipher/Encryption.svg
   :align: center
   :alt: A permutation of 16 block values under one key. Arrows run from each plaintext value to its ciphertext value, including 9 to 1.

   An encryption permutation made by a block cipher under a particular key :math:`k`.

If you follow the arrows repeatedly, you eventually return to your
starting value. Such a loop is called a *cycle*. For example, ``0``
maps to ``F``, and ``F`` maps back to ``0``: a cycle of length 2.
The other cycles in this figure have lengths 7, 4, and 3. Following a
cycle is a way to inspect the mapping; it is not an instruction to
encrypt a message repeatedly.

A value can also map to itself, forming a cycle of length 1. That
means the plaintext and ciphertext block have exactly the same bits
for that value and key. Such a *fixed point* is possible in a random
permutation, so its presence alone does not show that a cipher is broken.

When you decrypt instead of encrypt, the block cipher 
computes the inverse permutation. In :numref:`fig-BlockCipherDecryption`,
we get the same illustration. The difference between the illustrations is that all arrowheads point
in the opposite direction.

.. _fig-BlockCipherDecryption:

.. figure:: Illustrations/BlockCipher/Decryption.svg
   :align: center
   :alt: The encryption arrows reversed, so each ciphertext value maps back to its original plaintext value.

   The decryption permutation produced by the block cipher under the same key
   :math:`k`. It is the inverse of the encryption permutation in that all arrowheads
   reverse.


The key defines which blocks map to which blocks. 
A different key would lead to a different set of
arrows, as you can see in :numref:`fig-BlockCipherEncryptionDifferentKey`.

.. _fig-BlockCipherEncryptionDifferentKey:

.. figure:: Illustrations/BlockCipher/Encryption2.svg
   :align: center
   :alt: A different key selects a different permutation of the same 16 block values, with two values mapping to themselves.

   An encryption permutation produced by the block cipher under a different key.

In this illustration, there are two cycles of length 1: two values
that map to themselves. These are fixed points within one permutation,
not separate permutations.

Knowing a bunch of (input, output) pairs for a given key shouldn't give
you any information about any other (input, output) pairs under that
key [#]_. As long as we're talking about a hypothetical perfect block
cipher, there's no easier way to decrypt a block other than to
“brute-force” the key: i.e. just try every single one of them until you
find the right one.

.. [#]
   The attentive reader may have noticed that this breaks in the
   extremes: if you know all but one of the pairs, then you know the
   last one by exclusion.

Our toy illustration block cipher only has 4 bit blocks, or
:math:`2^4 = 16` possibilities. Real, modern block ciphers have much
larger block sizes, such as 128 bits, or :math:`2^{128}` (slightly more
than :math:`10^{38.5}`) possible blocks. Mathematics tells us that there
are :math:`n!` (pronounced “:math:`n` factorial”) different permutations
of an :math:`n` element set. It's defined as the product of all of the
numbers from 1 up to and including :math:`n`:

.. math::

   n! = 1 \cdot 2 \cdot 3 \cdot \ldots \cdot (n - 1) \cdot n

Factorials grow incredibly quickly. For example, :math:`5! = 120`,
:math:`10! = 3628800`, and the rate continues to increase. The number of permutations
of the set of blocks of a cipher with a 128 bit block size is
:math:`(2^{128})!`. Just :math:`2^{128}` is large already (it takes 39
digits to write it down), so :math:`(2^{128})!` is a mind-bogglingly
huge number, impossible to comprehend. Common key sizes are only in the
range of 128 to 256 bits, so there are only between :math:`2^{128}` and
:math:`2^{256}` permutations a cipher can perform. That's just a tiny
fraction of all possible permutations of the blocks, but that's okay:
that tiny fraction is still nowhere near small enough for an attacker to
just try them all.

Of course, a block cipher should be as easy to compute as possible, as
long as it doesn't sacrifice any of the above properties.

AES
~~~

The most common block cipher in current use is AES.

Contrary to its predecessor DES (which we'll look at in more detail in
the next chapter), AES was selected through a public, peer-reviewed
competition following an open call for proposals. This competition
involved several rounds where all of the contestants were presented,
subject to extensive cryptanalysis, and voted upon. The AES process was
well-received among cryptographers, and similar processes are generally
considered to be the preferred way to select cryptographic standards.

Prior to being chosen as the Advanced Encryption Standard, the algorithm
was known as Rijndael, a name derived from the two last names of the
Belgian cryptographers that designed it: Vincent Rijmen and Joan Daemen.
The Rijndael algorithm defined a family of block ciphers, with block
sizes and key sizes that could be any multiple of 32 bits between 128
bits and 256 bits. :cite:`daemen:aes` When Rijndael became
AES through the FIPS standardization process, the parameters were
restricted to a block size of 128 bits and keys sizes of 128, 192 and
256 bits. :cite:`fips:aes`

There are no practical attacks known against AES. While there have been
some developments in the last few years, most of them involve
related-key attacks :cite:`cryptoeprint:2009:317`, some of
them only on reduced-round versions of AES
:cite:`cryptoeprint:2009:374`.  [#]_

.. [#]
   Symmetric algorithms usually rely on a round function to be repeated
   a number of times. Typically each invocation involves a “round key”
   derived from the main key. A reduced-round version is intentionally
   easier to attack. These attacks can give insight as to how resistant
   the full cipher is.

   A related key attack involves making some predictions about how AES
   will behave under several different keys with some specific
   mathematical relation. These relations are fairly simple, such as
   XORing with an attacker-chosen constant. If an attacker is allowed to
   encrypt and decrypt a large number of blocks with these related keys,
   they can attempt to recover the original key with significantly less
   computation than would ordinarily be necessary to crack it.

   While a theoretically ideal block cipher wouldn't be vulnerable to a
   related key attack, these attacks aren't considered practical
   concerns. In practice cryptographic keys are generated via a
   cryptographically secure pseudorandom number generator, or a
   similarly secure :term:`key agreement` scheme or key derivation scheme (we'll
   see more about those later). Therefore, the odds of selecting two
   such related keys by accident is nonexistent. These attacks are
   interesting from an academic perspective: they can help provide
   insight in the workings of the cipher, guiding cryptographers in
   designing future ciphers and attacks against current ciphers.

A closer look at Rijndael
^^^^^^^^^^^^^^^^^^^^^^^^^

.. canned_admonition::
   :from_template: advanced

AES consists of several independent steps. At a high level, AES is a
:term:`substitution-permutation network`.

Key schedule
''''''''''''

AES requires separate keys for each round in the next steps. The key
schedule is the process which AES uses to derive 128-bit keys for each
round from one master key.

First, the key is separated into 4 byte columns. The key is rotated and
then each byte is run through an S-box (substitution box) that maps it
to something else. Each column is then XORed with a round constant. The
last step is to XOR the result with the previous round key.

The other columns are then XORed with the previous round key to produce
the remaining columns.

SubBytes
''''''''

SubBytes is the step that applies the S-box (substitution box) in AES.
The S-box itself substitutes a byte with another byte, and this S-box is
applied to each byte in the AES state.

It works by taking the multiplicative inverse over the Galois field, and
then applying an affine transformation so that there are no values
:math:`x` so that :math:`x \xor S(x) = 0` or :math:`x \xor S(x)=\texttt{0xff}`.
To rephrase: there are no values of :math:`x` that the substitution box maps to
:math:`x` itself, or :math:`x` with all bits flipped. This makes the cipher
resistant to linear cryptanalysis, unlike the earlier DES algorithm,
whose fifth S-box caused serious security problems.  [#]_

.. figure:: Illustrations/AES/SubBytes.svg
   :align: center

.. [#]
   In its defense, linear attacks were not publicly known back when DES
   was designed.

ShiftRows
'''''''''

After having applied the SubBytes step to the 16 bytes of the block, AES
shifts the rows in the :math:`4 \times 4` array:

.. figure:: Illustrations/AES/ShiftRows.svg
   :align: center

MixColumns
''''''''''

MixColumns multiplies each column of the state with a fixed polynomial.

ShiftRows and MixColumns represent the diffusion properties of AES.

.. figure:: Illustrations/AES/MixColumns.svg
   :align: center

AddRoundKey
'''''''''''

As the name implies, the AddRoundKey step adds the bytes from the round
key produced by the key schedule to the state of the cipher.

.. figure:: Illustrations/AES/AddRoundKey.svg
   :align: center

DES and 3DES
~~~~~~~~~~~~

The DES is one of the oldest block ciphers that saw widespread use. It
was published as an official FIPS standard in 1977. It is no longer
considered secure, mainly due to its tiny key size of 56 bits. (The DES
algorithm actually takes a 64 bit key input, but the remaining 8 bits
are only used for parity checking, and are discarded immediately.) It
shouldn't be used in new systems. On modern hardware, DES can be brute
forced in less than a day. :cite:`sciengines:breakdes`

In an effort to extend the life of the DES algorithm, in a way that
allowed much of the spent hardware development effort to be reused,
people came up with 3DES: a scheme where input is first encrypted, then
decrypted, then encrypted again:

.. math::

   C = E_{DES}(k_1, D_{DES}(k_2, E_{DES}(k_3, p)))

This scheme provides two improvements:

-  By applying the algorithm three times, the cipher becomes harder to
   attack directly through cryptanalysis.
-  By having the option of using many more total key bits, spread over
   the three keys, the set of all possible keys becomes much larger,
   making brute-forcing impractical.

The three keys could all be chosen independently (yielding 168 key
bits), or :math:`k_3 = k_1` (yielding 112 key bits), or
:math:`k_1 = k_2 = k_3`, which, of course, is just plain old DES (with
56 key bits). In the last keying option, the middle decryption reverses
the first encryption, so you really only get the effect of the last
encryption. This is intended as a backwards compatibility mode for
existing DES systems. If 3DES had been defined as
:math:`E(k_1, E(k_2, E(k_3, p)))`, it would have been impossible to use
3DES implementations for systems that required compatibility with DES.
This is particularly important for hardware implementations, where it is
not always possible to provide a secondary, regular “single DES”
interface next to the primary 3DES interface.

Some attacks on 3DES are known, reducing their effective security. While
breaking 3DES with the first keying option is currently impractical,
3DES is a poor choice for any modern cryptosystem. The security margin
is already small, and continues to shrink as cryptographic attacks
improve and processing power grows.

Far better alternatives, such as AES, are available. Not only are they
more secure than 3DES, they are also generally much, much faster. On the
same hardware and in the same :term:`mode of operation` (we'll explain what that
means in the next chapter), AES-128 only takes 12.6 cycles per byte,
while 3DES takes up to 134.5 cycles per byte.
:cite:`cryptopp:bench` Despite being worse from a security
point of view, it is literally an order of magnitude slower.

While more iterations of DES might increase the security margin, they
aren't used in practice. First of all, the process has never been
standardized beyond three iterations. Also, the performance only becomes
worse as you add more iterations. Finally, increasing the key bits has
diminishing security returns, only increasing the security level of the
resulting algorithm by a smaller amount as the number of key bits
increases. While 3DES with keying option 1 has a key length of 168 bits,
the effective security level is estimated at only 112 bits.

Even though 3DES is significantly worse in terms of performance and
slightly worse in terms of security, 3DES is still the workhorse of the
financial industry. With a plethora of standards already in existence
and new ones continuing to be created, in such an extremely
technologically conservative industry where Fortran and Cobol still
reign supreme on massive mainframes, it will probably continue to be
used for many years to come, unless there are some large cryptanalytic
breakthroughs that threaten the security of 3DES.

.. _remaining-problems-1:

Remaining problems
~~~~~~~~~~~~~~~~~~

Even with block ciphers, there are still some unsolved problems.

For example, we can only send messages of a very limited length: the
block length of the block cipher. Obviously, we'd like to be able to
send much larger messages, or, ideally, streams of indeterminate size.
We'll address this problem with a :ref:`stream cipher <stream-ciphers>`.

Although we have reduced the key size drastically (from the total size
of all data ever sent under a one-time pad scheme versus a few bytes for
most block ciphers), we still need to address the issue of agreeing on
those few key bytes, potentially over an insecure channel. We'll address
this problem in a later chapter with a :ref:`key exchange protocol <key-exchange>`.

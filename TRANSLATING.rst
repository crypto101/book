=======================
 Translating Crypto 101
=======================

Current state
=============

The English reStructuredText files in ``src/`` are the source edition.
Sphinx extracts their translatable text into gettext templates (``.pot``).
Translations belong in ``src/locale/<language>/LC_MESSAGES/<chapter>.po``.
This checkout contains Transifex configuration, but no translation catalogs.
Recover existing community work before starting a replacement translation.

English is the only edition built by CI. A successful Sphinx build alone
does not mean a translation is complete: missing messages fall back to
English. Translated previews and translated releases have different checks.

Updating and previewing
=======================

Run these commands inside the build container, or with its dependencies
installed locally:

.. code-block:: sh

   make gettext
   sphinx-intl update -p _build_en/gettext -l fr
   ./make-lang fr html

The second command creates or updates French catalogs. Commit the ``.po``
files so a build uses a known translation revision. Review changed and
fuzzy entries against the English text and the rendered chapter. Keep
fuzzy markers until that review is complete. Use ``sphinx-intl stat -l fr``
to inspect progress.

The existing ``make tx_push`` and ``make tx_pull`` commands synchronize
with Transifex when its CLI and credentials are available. The container
does not include that CLI, and release builds do not contact Transifex.
Review and commit imported catalogs before using them for a release.

Release checks
==============

.. code-block:: sh

   ./check-translations fr
   ./build_release ./_release/ en fr

The checker extracts fresh templates in a temporary directory. GNU
gettext's ``msgcmp`` rejects missing catalogs, missing messages,
untranslated entries, and fuzzy entries. ``msgfmt --check`` validates
catalog syntax and applicable format strings. All requested languages
are checked before the release script starts rendering or packaging books.
Without language arguments, ``build_release`` packages English only.

These checks establish catalog completeness, not translation quality.
They do not verify technical accuracy, translated labels inside images,
all reStructuredText references, or external reviewer approval. A language
maintainer should review the rendered HTML, PDF, and EPUB before adding
that edition to automated releases.

Keep an older complete edition available while translating an English
update. Record the English revision and translator credits in release
notes. Do not describe a partially translated preview as a complete edition.

Authoring for translation
=========================

Follow ``STYLE.rst``. Keep terminology consistent and use stable reference
labels. Avoid unrelated prose reflow in technical edits: paragraphs are
translation units, and small source edits can create review work. Explain
what changed when revising a security claim. Check captions, alt text,
and labels embedded in diagrams as well as the surrounding paragraphs.

# REL-001 · Pages operations

Only index.html and demo/index.html are public site files. The first is the project home. The second runs the interactive demo. Both use relative navigation under the repository prefix. Keep browser inputs local.

## Baseline on 20 December 2026

The default Pages host jonesydotexe.github.io returned HTTP 404 for /cels/, /cels/index.html, /cels/demo/ and /cels/sitemap.xml. The main tree at 143dec6eb5c12c1201f96420e4af35a7f2b1a007 contained LICENSE and README.md. No prior working route was identified in this sample. It cannot establish the absence of unlinked historical content. Confirm any external bookmarks and retain the prior approved artifact before replacement. Preserve any additional required routes through an explicit reviewed allowlist change.

## Validation

On Ubuntu 24.04 x86-64 use CPython 3.12 for tools/browser.lock. Review every wheel digest when updating. Browser tests use an isolated runner. A fresh runner creates artifact.tar from the two HTML files, compares each byte with Git and rejects extra paths, missing entries, altered files, duplicates, traversal and links. Test locally from a clean checkout with python3 -I tools/pages.py /tmp/site-candidate.tar using a new output path. CSP hashes cover exact inline block bytes including whitespace. Recalculate SHA-256 in base64 when editing a block and review the new policy. Keep the default deny policy.

## Release and recovery

Review all required checks and the package job on the exact candidate. Keep the github-pages environment restricted to main. After separate release approval, validate the protected main revision by manual dispatch with Publish off. Review the archive and save the commit and file digests. Only an explicitly authorised second dispatch with Publish selected can publish. Check both routes, one interaction, console errors and HTTPS after release.

If checks fail, stop publication. If a live regression occurs, pause releases, record the failing SHA and restore the last known good site files via a reviewed PR through dev to main. Preserve current gates. Validate and compare digests before a separately authorised manual release. Never publish a PR artifact. For first publication with no known good version, use a reviewed minimal maintenance page on both routes or an owner-approved unpublish. Recheck the affected links and record the outcome.

# Releasing

Releases are tagged by the maintainer. CI never creates tags or releases.

1. **Prepare.** In a pull request to the line's branch (`main` for Vapor 5, `vapor4` for Vapor 4): move the changelog's "Unreleased" entries under the new version and date, and update the version in README.md. Update the other line's version in both READMEs too.
2. **Merge.** Merge the pull request after CI is green: Linux x86_64, Linux arm64, macOS and, on `main`, Documentation / build.
3. **Tag.** Create an annotated tag on the merge commit, without a `v` prefix:

   ```sh
   git fetch origin
   git tag -a <version> origin/<branch> -m "Swift-JSON-Vapor <version>"
   git push origin <version>
   ```

4. **Publish.** Create the GitHub release with the changelog entry as its notes. Mark betas as pre-releases, so that the stable Vapor 4 line stays "Latest" until `2.0.0`.
5. **Website.** Publishing a release of either line starts the Documentation workflow on `main`, which moves the [website](https://thorfuchs.github.io/Swift-JSON-Vapor/) to the new version. Until then the last site stays online.
6. **Verify.** Resolve the tag from a fresh SwiftPM package with `from: "<version>"` and build it.

Versioning follows [ADR 0003](Documentation/Decisions/0003-release-lines-per-vapor-major.md): the major tracks the Vapor major.

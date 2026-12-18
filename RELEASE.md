# SNIRF Release Procedure

This document describes the process for releasing a new version of the SNIRF specification.
This procedure should be completed by a steering committee member in accordance with [governance policy](GOVERNMENT.md).

1. Raise an issue at least one week prior to a planed release date to inform the community that a release is imminent.
   Ensure that the issue clearly states the exact next proposed version number (e.g., `v1.0.0`).
2. Unanimous approval is required from the steering committee.
   Ensure all steering committee members have explicitly given their approval as a public github comment in the issue.
3. Open a pull request that makes the following modifications:
   1. Modify the version number in the opening lines of the specification to match the version to be released (e.g., `1.0.0`).
4. Ensure at least one other admin approves the pull request, then it can be merged.
5. Create a new release and git tag by:
   1. Press the `Create a new release` button on the repository home page.
   2. Click on the `Choose a tag` and type in the release version proceeded by a v, for example `v1.0.0`.
   3. Set the release title to the same as the tag name.
   4. Copy the dot points for this release from the CHANGELOG.md document to the release description field.
   5. Hit `Publish release`
6. Update the README.md document to reflect the new release by:
   1. Change the path of the "View the most recent release version of the format" link to reflect the tagged version.
      This will be something like https://github.com/fNIRS/snirf/blob/v1.0/snirf_specification.md
7. Modify the repository to indicate that it is now a development version by:
   1. Increase the version number in the SNIRF specification and append the word "development" to it. E.g., `v1.1.0-development`.
      This ensures that people can differentiate between released versions of the draft and work-in-progress versions.
   2. Update the change log file by adding a link to the released version, specifying the release data, and adding the next development version.
8. Send an email out on the mailing list via: https://mailchi.mp/89a906ec22cf/snirf
9. Increase the version number listed on the Society for fNIRS website: https://fnirs.org/resources/software/snirf/


## Version Numbers

SNIRF uses the [Semantic Versioning](https://semver.org) scheme: `MAJOR.MINOR.PATCH`.
For SNIRF releases, each component is incremented as follows:

- **MAJOR** (first number): **breaking changes**, i.e., specification changes that invalidate existing SNIRF files or alter the meaning of existing fields (e.g., `1.1.0` → `2.0.0`).
- **MINOR** (second number): **specification changes** that are backward compatible, i.e., additions to or clarifications of the specification that do not invalidate existing files (e.g., `1.1.0` → `1.2.0`).
- **PATCH** (third number): **small fixes** that do not change the specification itself, such as typos, formatting, or editorial corrections (e.g., `1.1.0` → `1.1.1`).

> **Is “v1.2.3” a semantic version?**  
> No, “v1.2.3” is not a semantic version. However, prefixing a semantic version with a “v” is a common way (in English) to indicate it is a version number. Abbreviating “version” as “v” is often seen with version control. Example: git tag v1.2.3 -m "Release version 1.2.3", in which case “v1.2.3” is a tag name and the semantic version is “1.2.3”.

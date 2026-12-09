# Profile setup

The profile README uses relative SVG paths. Each image has its own dark surface and works against either GitHub theme. The hero switches to a compact composition on narrow screens. Its short CSS animation highlights a point on the orbit when the browser allows motion. The README selects a separate static SVG for reduced motion and falls back to it if the media query is unavailable. The name, role, and project descriptions are also present in the README text.

## Public activity

The [stats workflow](.github/workflows/update-profile-stats.yml) runs daily at 04:23 UTC. After the workflow is on the default branch, you can also select **Update profile stats** in the repository's **Actions** tab and choose **Run workflow** on that branch. It uses GitHub's built-in token with `contents: write` for this repository. It needs no additional secret.

- **Public source repositories** counts public repositories owned by the account, excluding forks. It includes the profile repository.
- **Public pull requests** counts PRs authored by the account in public repositories across GitHub. It uses the GitHub search index across all states.
- **Top primary languages** shows up to three languages, ranked by how many of those source repositories report each as their primary language. Ties are alphabetical. Repositories with no reported language contribute only to the repository count.

The generator uses GitHub's public REST endpoints and publishes only counts and language names. The card uses public data throughout. [Repository listing](https://docs.github.com/en/rest/repos/repos#list-repositories-for-a-user) · [Issue and pull request search](https://docs.github.com/en/rest/search/search#search-issues-and-pull-requests)

GitHub's GraphQL contribution collection requires the `read:user` scope to include private and internal contributions. Aggregate counts for repositories hidden from the viewer depend on whether the account shares private contribution counts. [Contribution collection](https://docs.github.com/en/graphql/reference/users#contributionscollection)

Run the generator locally with Python 3.10 or later.

```sh
python scripts/update_profile_stats.py Abol1644
```

The checked-in SVG is updated after all API requests succeed and GitHub reports a complete PR result. Identical metrics leave the file untouched and skip the commit. If a concurrent change advances the default branch during the job, the push can fail safely. Run the workflow again against the updated branch.

## Project links and artwork

Orbit Store and Tisheh Manager link to their public Portfolio pages. Keep any future descriptions and stack details limited to information already published for those projects.

The hero and project drawings are local SVGs. Their display lettering is outlined from Bodoni Moda under the [SIL Open Font License](assets/licenses/bodoni-moda-OFL.txt). The technology panels embed local copies of the marks used in the public Portfolio project.

- Figma, TypeScript, React, Next.js, Vite, Git, Playwright, and Vitest marks come from [Devicon v2.17.0](https://github.com/devicons/devicon/tree/v2.17.0/icons) under [MIT](assets/licenses/devicon-MIT.txt).
- The GSAP mark comes from [Simple Icons v16.40.0](https://github.com/simple-icons/simple-icons/tree/16.40.0/icons) under [CC0](assets/licenses/simple-icons-CC0.txt).

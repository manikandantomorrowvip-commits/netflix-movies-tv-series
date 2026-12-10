# Business Problems

## Problems addressed

1. **Catalog composition is difficult to compare at a glance.** The file has one row per title but no summary of movie and TV-show mix.
2. **Release history and catalog additions can be confused.** The dataset has both `release_year` and `date_added`; they answer different questions and need separate views.
3. **Geographic and category coverage is hard to summarize.** These columns can contain multiple values per title, so naive counting can mislead.
4. **Duration units are inconsistent across content types.** Movie runtime and TV season count must be reported separately.
5. **Metadata completeness affects interpretation.** Missing director, country, cast, date, rating, or duration fields should be visible.
6. **The file does not describe business outcomes.** Users may mistakenly interpret catalog counts as audience demand, content success, or financial performance.

## Questions the dataset cannot answer

- What titles are most watched or liked?
- Which genre or country drives engagement, subscriptions, or revenue?
- Did a catalog addition cause a change in viewership or retention?
- Are titles currently licensed or available in a particular country?

These require additional validated data such as title-level viewing, user activity, availability, licensing, and financial records. They are explicitly outside this project's findings.
